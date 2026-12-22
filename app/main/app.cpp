
#include <math.h>
#include <algorithm>
#include <iterator>
#include <string.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_timer.h"
#include "esp_heap_caps.h"
#include "esp_log.h"
#include "driver/i2c.h"
#include "driver/i2c_master.h"


#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/micro/micro_log.h"
#include "tensorflow/lite/micro/system_setup.h"
#include "tensorflow/lite/micro/schema/schema_generated.h"

#include "tflite_quant_model.cc"



#define I2C_MASTER_SCL_IO           22          // SCL 引脚
#define I2C_MASTER_SDA_IO           21          // SDA 引脚
#define I2C_MASTER_NUM              0           // I2C 端口号
#define I2C_MASTER_FREQ_HZ          400000      // 400kHz 快速模式

// MPU6050 寄存器地址
#define MPU6050_DEV_ADDR            0x68        // MPU6050 I2C  slave 地址
#define MPU6050_REG_WHO_AM_I        0x75        // WHO_AM_I 寄存器 (默认返回 0x68)
#define MPU6050_REG_PWR_MGMT_1      0x6B        // 电源管理寄存器
#define MPU6050_REG_ACCEL_XOUT_H    0x3B        // 加速度计 X 轴高位地址
#define MPU6050_GYRO_CONFIG    0x1B        //  陀螺仪 量程
#define MPU6050_ACCEL_CONFIG   0x1C        //  加速度计 量程

namespace {
    
    constexpr int kTensorArenaSize = 11 * 1024;
    uint8_t tensor_arena[kTensorArenaSize];

    // 修复③：这两个大数组放在全局（.bss），不要放 app_main 的栈上
    float win[100][6];          // 600 个 float = 2400 字节

    i2c_master_dev_handle_t dev_handle;
    static float windows[100][6];
    static float cache_data[6] = {0};
    volatile int curr = 0;
    TaskHandle_t TF_task_handle = NULL;
    static int staff_history_message[5] = {0};
    volatile static int out_put;
    static int curr_staff_history_message_index = 0;

}  // namespace


static void build_win_from_windows()
{
    for (int i = 0; i < 100; ++i) {
        for (int j = 0; j < 6; ++j) {
            win[i][j] = windows[(curr + i + 1) % 100][j];
        }
    }
}


static void init_mpu6050(){
    //配置 I2C 总线
    i2c_master_bus_config_t i2c_mst_config = {};
    i2c_mst_config.clk_source = I2C_CLK_SRC_DEFAULT;//I2C 外设的时钟源选择
    i2c_mst_config.i2c_port = I2C_MASTER_NUM;//指定使用哪一个 I2C 硬件端口
    i2c_mst_config.scl_io_num = (gpio_num_t)I2C_MASTER_SCL_IO;
    i2c_mst_config.sda_io_num = (gpio_num_t)I2C_MASTER_SDA_IO;
    i2c_mst_config.glitch_ignore_cnt = 7;
    i2c_mst_config.flags.enable_internal_pullup = true;
    
    i2c_master_bus_handle_t bus_handle;
    ESP_ERROR_CHECK_WITHOUT_ABORT(i2c_new_master_bus(&i2c_mst_config, &bus_handle));

    //将 MPU6050 挂载到 I2C 总线上
    i2c_device_config_t dev_cfg = {};
    dev_cfg.dev_addr_length = I2C_ADDR_BIT_LEN_7;
    dev_cfg.device_address = MPU6050_DEV_ADDR;
    dev_cfg.scl_speed_hz = I2C_MASTER_FREQ_HZ;
    
    ESP_ERROR_CHECK_WITHOUT_ABORT(i2c_master_bus_add_device(bus_handle, &dev_cfg, &dev_handle));

    //唤醒 MPU6050(默认上电是睡眠模式，往 0x6B 写入 0x00)
    uint8_t wake_cmd[2] = {MPU6050_REG_PWR_MGMT_1, 0x00};
    ESP_ERROR_CHECK_WITHOUT_ABORT(i2c_master_transmit(dev_handle, wake_cmd, sizeof(wake_cmd), -1));
    uint8_t GYRO_500[2] = {MPU6050_GYRO_CONFIG, 0x08};
    ESP_ERROR_CHECK_WITHOUT_ABORT(i2c_master_transmit(dev_handle, GYRO_500, sizeof(GYRO_500), -1));
    uint8_t ACCEL_4[2] = {MPU6050_ACCEL_CONFIG, 0x08};
    ESP_ERROR_CHECK_WITHOUT_ABORT(i2c_master_transmit(dev_handle, ACCEL_4, sizeof(ACCEL_4), -1));
}

static void read_mpu6050_data_put_cache() {
    
    uint8_t datalist[14];
    uint8_t reg_addr = MPU6050_REG_ACCEL_XOUT_H;
    esp_err_t ret = i2c_master_transmit_receive(dev_handle, &reg_addr, 1, datalist, 14, -1);
    if(ret == ESP_OK){ 
        cache_data[0] = ((int16_t)(datalist[0] << 8 | datalist[1])/8192.0f)/4.0f;
        cache_data[1] = ((int16_t)(datalist[2] << 8 | datalist[3])/8192.0f)/4.0f;
        cache_data[2] = ((int16_t)(datalist[4] << 8 | datalist[5])/8192.0f)/4.0f;
        cache_data[3] = ((int16_t)(datalist[8] << 8 | datalist[9])/65.5)/500.0f;
        cache_data[4] = ((int16_t)(datalist[10] << 8 | datalist[11])/65.5)/500.0f;
        cache_data[5] = ((int16_t)(datalist[12] << 8 | datalist[13])/65.5)/500.0f;
    }else{ESP_LOGI("read_mpu6050_data_put_cache()","读取数据错误");}
}
static void put_cache_in_windows(){
    for (int i =0;i<=5;i++){
        windows[curr][i] = cache_data[i];
    }
}



void mpu6050_task(void *arg){
    TickType_t last = xTaskGetTickCount();
    const TickType_t period = pdMS_TO_TICKS(20);
    while(true){
        read_mpu6050_data_put_cache();
        put_cache_in_windows();
        curr += 1;
        curr = (curr)%100;

        vTaskDelayUntil(&last, period);
    }
    
}
void get_ptected_Invoke_task(void *arg){
    
    //导入模型
    const tflite::Model* model = tflite::GetModel(g_model);
    if (model->version() != TFLITE_SCHEMA_VERSION) {
        MicroPrintf("schema mismatch: %d vs %d", model->version(), TFLITE_SCHEMA_VERSION);
        return;
    }

    //注册算子
    static tflite::MicroMutableOpResolver<7> resolver;
    bool ok = true;
    ok = ok && (resolver.AddQuantize()      == kTfLiteOk);
    ok = ok && (resolver.AddExpandDims()    == kTfLiteOk);  
    ok = ok && (resolver.AddReshape()       == kTfLiteOk);
    ok = ok && (resolver.AddConv2D()        == kTfLiteOk);
    ok = ok && (resolver.AddMean()          == kTfLiteOk);
    ok = ok && (resolver.AddFullyConnected() == kTfLiteOk);
    ok = ok && (resolver.AddSoftmax()       == kTfLiteOk);
    if (!ok) {                      
        MicroPrintf("Failed to add operations to resolver");
        return;
    }

    //tensor_arena里分配所有张量
    static tflite::MicroInterpreter interpreter(
        model, resolver, tensor_arena, kTensorArenaSize);
    if (interpreter.AllocateTensors() != kTfLiteOk) {
        MicroPrintf("AllocateTensors() failed (arena too small? now %d)", kTensorArenaSize);
        return;
    }

    static TfLiteTensor* input = interpreter.input(0);    // uint8 [1,100,6]
    static TfLiteTensor* output = interpreter.output(0);  // uint8 [1,2]

    // 只打印一次
    MicroPrintf("dims=%d [%d,%d,%d] bytes=%d type=%d(3=uint8)",
                input->dims->size, input->dims->data[0], input->dims->data[1],
                input->dims->data[2], (int)input->bytes, (int)input->type);
    MicroPrintf("in  scale=%.9f zp=%d", input->params.scale, input->params.zero_point);
    MicroPrintf("out scale=%.9f zp=%d", output->params.scale, output->params.zero_point);
    MicroPrintf("arena used = %d / %d", (int)interpreter.arena_used_bytes(), kTensorArenaSize);
    vTaskDelay(pdMS_TO_TICKS(2020));

    TickType_t last = xTaskGetTickCount();
    const TickType_t period = pdMS_TO_TICKS(240);

    //测试arena
    MicroPrintf("arena used = %d / %d", (int)interpreter.arena_used_bytes(), kTensorArenaSize);


    while(true){
        build_win_from_windows();//准备数据

        for(int i=0;i<=99;i++){//量化
            for(int j=0;j<=5;j++){
                int32_t q = (int32_t)roundf((win[i][j]/input->params.scale)) + input->params.zero_point;
                if(q>255){q=255;}
                if(q<0){q=0;}
                input->data.uint8[i*6+j] = (uint8_t)q;
            }
        }
        
        uint16_t start_time = esp_timer_get_time();
        if(interpreter.Invoke() != kTfLiteOk){//推理
            MicroPrintf("win Invoke failed"); continue;
        }
        uint16_t end_time = esp_timer_get_time();
        MicroPrintf("Invoke time: %d us", end_time - start_time);
        auto out_it = std::max_element(output->data.uint8, output->data.uint8 + 5);//整理output数据
        out_put = (int)(std::distance(output->data.uint8,out_it));
        staff_history_message[curr_staff_history_message_index] = out_put;
        curr_staff_history_message_index += 1;
        curr_staff_history_message_index = (curr_staff_history_message_index) % 5;

        vTaskDelayUntil(&last, period);
    }
}
void get_message_to_user_task(void *arg){
    while(true){

        bool falg = true;
        int last = staff_history_message[0];
        for(int i = 1;i<=4;i++){
            if(staff_history_message[i] != last){
                falg = false;
                break;
            }
        }
        if(falg){
            switch(staff_history_message[0]){
                case 1: MicroPrintf("魔仙变身 ฅ^•ﻌ•^ฅ","ฅ^•ﻌ•^ฅ"); break;
                case 2: MicroPrintf("盾牌 反弹~~~ (=^･ω･^=) ","(=^･ω･^=)"); break;
                case 3: MicroPrintf("攻击！！ (｡･ω･｡)ﾉ♡","(｡･ω･｡)ﾉ♡"); break;
                case 4: MicroPrintf("敌人在哪里呢？ 找一下吧 (・_・ヾ"); break;
            }

            //冷却期
            memset(staff_history_message,0,sizeof(staff_history_message));
            vTaskDelay(pdMS_TO_TICKS(1500));
        }

        //
        //MicroPrintf("------------------------------------");
        //for(int i = 0;i<=5;i++){
        //    MicroPrintf("staff_history_message:  %d",staff_history_message[i]);
        //}
        //

        vTaskDelay(pdMS_TO_TICKS(200));
    }
}
extern "C" void app_main()
{
    init_mpu6050();
    
    if(xTaskCreate(mpu6050_task, "mpu6050_task", 4096, nullptr, 5, nullptr) != pdPASS ){ESP_LOGE("mpu6050_task","mpu6050_task 创建失败"); return;}
    if(xTaskCreatePinnedToCore(get_ptected_Invoke_task, "get_ptected_Invoke_task", 9*1024, nullptr, 5, &TF_task_handle,1) != pdPASS ){ESP_LOGE("get_ptected_Invoke_task","get_ptected_Invoke_task 创建失败"); return;}
    if(xTaskCreate(get_message_to_user_task, "get_message_to_user_task", 4096, nullptr, 5, nullptr) != pdPASS ){ESP_LOGE("get_message_to_user_task","get_message_to_user_task 创建失败"); return;}
    vTaskDelay(pdMS_TO_TICKS(60*1000)); 
    int task_stack_size = uxTaskGetStackHighWaterMark(TF_task_handle);
    ESP_LOGI("get_ptected_Invoke_task","get_ptected_Invoke_task stack size = %d", task_stack_size);

}
