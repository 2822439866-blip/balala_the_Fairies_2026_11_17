#include <Arduino.h>
#include <Wire.h>
#include <stdlib.h>

#define MPU6050_ADDR 0x68

// MPU6050 寄存器地址
#define PWR_MGMT_1   0x6B
#define ACCEL_XOUT_H 0x3B
#define GYRO_XOUT_H  0x43

// 刻度系数
//+- 4g
const float ACC_SCALE = 8192;
// 陀螺仪 +-500°/s
const float GYRO_SCALE = 65.5;

// 原始值
int16_t ax_raw, ay_raw, az_raw;
int16_t gx_raw, gy_raw, gz_raw;
// 物理值
float ax, ay, az;
float gx, gy, gz;


// 写单个寄存器
void mpu6050_write_reg(uint8_t reg, uint8_t val)
{
  Wire.beginTransmission(MPU6050_ADDR);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission(true);
}

// 读多个连续寄存器
void mpu6050_read_regs(uint8_t reg, uint8_t *buf, uint8_t len)
{
  Wire.beginTransmission(MPU6050_ADDR);
  Wire.write(reg);
  Wire.endTransmission(false); // 不发停止，重复起始
  Wire.requestFrom(MPU6050_ADDR, len, true);

  for(int i=0; i<len; i++){
    buf[i] = Wire.read();
  }
}

void mpu6050_init()
{
  // 唤醒设备，默认上电休眠
  mpu6050_write_reg(PWR_MGMT_1, 0x00);
  mpu6050_write_reg(0x1B,0x08);
  mpu6050_write_reg(0x1c,0x08);
  delay(100);
}

// 一次性读取加速度+陀螺仪 6轴
void mpu6050_fetch()
{
  uint8_t buff[14];
  mpu6050_read_regs(ACCEL_XOUT_H, buff, 14);

  // 拼接高低字节
  ax_raw = (int16_t)(buff[0] << 8 | buff[1]);
  ay_raw = (int16_t)(buff[2] << 8 | buff[3]);
  az_raw = (int16_t)(buff[4] << 8 | buff[5]);

  gx_raw = (int16_t)(buff[8] << 8 | buff[9]);
  gy_raw = (int16_t)(buff[10] << 8 | buff[11]);
  gz_raw = (int16_t)(buff[12] << 8 | buff[13]);

  // 转物理单位
  ax = ax_raw / ACC_SCALE;
  ay = ay_raw / ACC_SCALE;
  az = az_raw / ACC_SCALE;

  gx = gx_raw / GYRO_SCALE;
  gy = gy_raw / GYRO_SCALE;
  gz = gz_raw / GYRO_SCALE;
}

void setup()
{
  Serial.begin(115200);
  Wire.begin();
  mpu6050_init();
  Serial.println("MPU6050 ready!");
}

void loop()
{
  mpu6050_fetch();
  int label = 0;
  Serial.printf("%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%d\n",
                ax, ay, az, gx, gy, gz, label);
  delay(20); 
}
