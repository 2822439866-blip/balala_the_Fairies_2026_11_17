import numpy as np
import tensorflow as tf
from tensorflow import keras

model_keras = keras.models.load_model('train\\kears.keras')
x_input_train_cnn = np.load("train\\train\\x_input_CNN.npy")
y_input_train_cnn = np.load("train\\train\\y_input_CNN.npy")

x_input_train_cnn = np.transpose(x_input_train_cnn,(0,2,1))

#归一化
x_input_train_cnn[:,:,0:3] /= 4
x_input_train_cnn[:,:,3:6] /= 500


def representative_dataset_gen():
  #加载排序后的越界次数的窗口号
  window_index_over_line_count_storede = np.load('T:\\Project\\TinyML\\balala_the_Fairies_2026_11_17\\train\\window_inedx_train_over_line_count_stored.npy')
  window_index_over_line_count_storede_curr_index = len(window_index_over_line_count_storede) - 151

  #获取标签是0的数据
  label_0_y = (y_input_train_cnn == 0)
  label_0_x_window_index = np.array(np.where(label_0_y == True)[0])
  label_0_x_window_index_curr_index = 0


  for i in range(0, 201):
    if i <= 150:
      curr_window_index = window_index_over_line_count_storede[window_index_over_line_count_storede_curr_index]
      window_index_over_line_count_storede_curr_index += 1

      in_put = x_input_train_cnn[curr_window_index]
      in_put = np.expand_dims(in_put,axis = 0)
      yield [in_put.astype(np.float32)]
    if i > 150:
      in_put = x_input_train_cnn[label_0_x_window_index[label_0_x_window_index_curr_index]]
      label_0_x_window_index_curr_index += 1
      in_put = np.expand_dims(in_put, axis=0)
      yield [in_put.astype(np.float32)]



int8_converter = tf.lite.TFLiteConverter.from_keras_model(model_keras)#选择要转换的模型

int8_converter.optimizations = [tf.lite.Optimize.DEFAULT]#授权量化 允许修改模型 具体压缩到哪种程度？ 见下方
int8_converter.representative_dataset = representative_dataset_gen#scale 和 zeropoint 从这里来 除了权重以外的所有张量量化

int8_converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]#（支持运算）目标设备 吃int8数据 算子都必须有 int8 内核版本
int8_converter.inference_input_type = tf.uint8#边界张量
int8_converter.inference_output_type = tf.uint8#边界张量

tflite_quant_model_v2 = int8_converter.convert()#开始转换 执行上面所有约束

with open("tflite_quant_model_v2.tflite", "wb") as f:  # 字节写文件用 open+write
  f.write(tflite_quant_model_v2)


it = tf.lite.Interpreter('tflite_quant_model_v2.tflite')
it.allocate_tensors()
print(it.get_input_details()[0])


