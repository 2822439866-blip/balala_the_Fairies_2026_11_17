import numpy as np
import tensorflow as tf
from tensorflow import keras
from sklearn.metrics import confusion_matrix, classification_report

#train数据
x_input_train_cnn = np.load("T:\\Project\\TinyML\\balala_the_Fairies_2026_11_17\\train\\get_imput_x_y\\train\\x_input_CNN.npy")
y_input_train_cnn = np.load("T:\\Project\\TinyML\\balala_the_Fairies_2026_11_17\\train\\get_imput_x_y\\train\\y_input_CNN.npy")
print(x_input_train_cnn.shape)
print(y_input_train_cnn.shape)

#verify数据
x_input_verify_cnn = np.load("T:\\Project\\TinyML\\balala_the_Fairies_2026_11_17\\train\\get_imput_x_y\\verify\\x_input_CNN.npy")
y_input_verify_cnn = np.load("T:\\Project\\TinyML\\balala_the_Fairies_2026_11_17\\train\\get_imput_x_y\\verify\\y_input_CNN.npy")
print(x_input_verify_cnn.shape)
print(y_input_verify_cnn.shape)

'''
#对数据归一化
x_input_train_cnn[:,0:3,:] /= 2
x_input_train_cnn[:,3:6,:] /= 500

x_input_verify_cnn[:,0:3,:] /= 2
x_input_verify_cnn[:,3:6,:] /= 500
'''
'''
#对数据采用一阶低通滤波
def lfp(data_time,alpha):
    output = np.zeros_like(data_time)
    output[0] = data_time[0]
    for i in range(1,len(output)):
        output[i] = alpha*data_time[i] + (1 - alpha)*output[i-1]
    return output

alpha = [0.5,0.5,0.5,0.25,0.25,0.25]
for h in range(0,len(x_input_train_cnn)):
    for ch in range(0,6):
        x_input_train_cnn[h,ch,:] = lfp(x_input_train_cnn[h,ch,:], alpha[ch])

for h in range(0, len(x_input_verify_cnn)):
    for ch in range(0, 6):
        x_input_verify_cnn[h,ch,:] = lfp(x_input_verify_cnn[h,ch,:], alpha[ch])


print(x_input_train_cnn.shape)
print(x_input_verify_cnn.shape)
'''
#训练
'''#MLP
model = tf.keras.Sequential([
    tf.keras.layers.Flatten(input_shape=(6,100)),
    tf.keras.layers.Dense(4, activation='relu'),
    tf.keras.layers.Dense(2)
])
model.compile(optimizer='adam',
              loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True),
              metrics=['accuracy'])
model.fit(x_input_train_cnn, y_input_train_cnn,validation_data=(x_input_verify_cnn, y_input_verify_cnn),epochs=50)
'''

#CNN
#因为我的x_input_np数组shape 是 window_num, 6, 100
#但是TensorFlow /keras 的时间轴 和 通道数是 window_num, 100, 6 所以要转换 转换如下
x_input_train_cnn = np.transpose(x_input_train_cnn,(0,2,1))
x_input_verify_cnn = np.transpose(x_input_verify_cnn,(0,2,1))

#归一化
x_input_train_cnn[:,:,0:3] /= 4
x_input_train_cnn[:,:,3:6] /= 500
x_input_verify_cnn[:,:,0:3] /= 4
x_input_verify_cnn[:,:,3:6] /= 500

cal = x_input_train_cnn[400:601]          #校验representative_dataset_gen的示例数据的scanle 和 zeropoint
print(cal.min(), cal.max())
print((cal.max() - cal.min()) / 255)
print(np.round(-128 - cal.min() / ((cal.max()-cal.min())/255)))
'''
#数据量化
def get_int8_x(data_once_window):
    int8_data_once_window = np.zeros_like(data_once_window)
    max,min = np.max(data_once_window), np.min(data_once_window)
    scale = (max - min)/255
    zero = np.round(-min/scale)
    for i in range(0,100):
        for j in range(0,6):
            int8_data_once_window[i][j] = np.round( data_once_window[i][j]/scale ) + zero
    return int8_data_once_window
def get_input_data_int8(input_data):
    input_data_int8 = np.zeros_like(input_data)
    for window_index in range(0,len(input_data)):
        input_data_int8[window_index] = get_int8_x(input_data[window_index])
    return input_data_int8
INT8_x_input_train_cnn =  get_input_data_int8(x_input_train_cnn)
INT8_x_input_verify_cnn = get_input_data_int8(x_input_verify_cnn)
'''
model = tf.keras.Sequential([
    tf.keras.Input(shape=(100, 6)),
    # 第一层卷积：学习局部时间特征
    tf.keras.layers.Conv1D(
        filters=16,
        kernel_size=5,
        activation='relu',
        padding='same'
    ),
    # 第二层卷积：组合更复杂的特征
    tf.keras.layers.Conv1D(
        filters=32,
        kernel_size=5,
        activation='relu',
        padding='same'
    ),
    # 将时间维度汇总为特征向量
    tf.keras.layers.GlobalAveragePooling1D(),
    # 输出类别的分数
    tf.keras.layers.Dense(5, activation='softmax')
])

model.compile(
    optimizer='adam',
    loss=tf.keras.losses.SparseCategoricalCrossentropy(),
    metrics=['accuracy']
)
model.summary()

history = model.fit(
    x_input_train_cnn,
    y_input_train_cnn,
    validation_data=(
        x_input_verify_cnn,
        y_input_verify_cnn
    ),
    epochs = 150,
    batch_size=32
)


#保存kears 模型
tf.keras.models.save_model(model,filepath= 'kears.keras')



test_loss, test_acc = model.evaluate(x_input_verify_cnn,  y_input_verify_cnn, verbose=2)
predict_y = model.predict(x_input_verify_cnn)
y_hat = np.argmax(predict_y, axis = 1)
cm = confusion_matrix(y_input_verify_cnn, y_hat, labels=[0, 1,2,3,4])
print("混淆矩阵：")
print(cm)
# 查看每个类别的精确率、召回率和 F1 分数
print(classification_report(
    y_input_verify_cnn,
    y_hat,
    labels=[0, 1,2,3,4],
    target_names=["动作核心之外", "动作核心"],
    zero_division=0
))
print('\nTest accuracy:', test_acc)


#保存float32
float32_converter = tf.lite.TFLiteConverter.from_keras_model(model)
float32_tflite_model = float32_converter.convert()
with open("tflite_model.tflite", "wb") as f:      # 字节写文件用 open+write
    f.write(float32_tflite_model)

# 转换器 int8
def representative_dataset_gen():
  for i in range(400,601):
    data = x_input_train_cnn[i]
    data = np.expand_dims(data, axis=0)
    yield [data.astype(np.float32)]

int8_converter = tf.lite.TFLiteConverter.from_keras_model(model)#选择要转换的模型

int8_converter.optimizations = [tf.lite.Optimize.DEFAULT]#授权量化 允许修改模型 具体压缩到哪种程度？ 见下方
int8_converter.representative_dataset = representative_dataset_gen#scale 和 zeropoint 从这里来 除了权重以外的所有张量量化

int8_converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]#（支持运算）目标设备 吃int8数据 算子都必须有 int8 内核版本
int8_converter.inference_input_type = tf.uint8#边界张量
int8_converter.inference_output_type = tf.uint8#边界张量

tflite_quant_model = int8_converter.convert()#开始转换 执行上面所有约束
'''
interp = tf.lite.Interpreter(model_content=tflite_quant_model)
interp.allocate_tensors()
for d in interp.get_tensor_details():
    print(d['index'], d['name'], np.dtype(d['dtype']), d['shape'], d['quantization'])
'''
with open("tflite_quant_model.tflite", "wb") as f:      # 字节写文件用 open+write
    f.write(tflite_quant_model)

print('---------------------------------')
interpreter = tf.lite.Interpreter(model_content=tflite_quant_model)
interpreter.allocate_tensors()
output = interpreter.get_output_details()[0]  # Model has single output.
input = interpreter.get_input_details()[0]
print(output)
print(input)
print('---------------------------------')

def run_int8(tflite_bytes, X_float, y_true):
    it = tf.lite.Interpreter(model_content=tflite_bytes)
    it.allocate_tensors()
    din  = it.get_input_details()[0]
    dout = it.get_output_details()[0]
    scale, zp = din["quantization"]
    print(din["quantization"] )
    y_hat = np.zeros(len(X_float), dtype=int)
    for i in range(len(X_float)):
        q = np.round(X_float[i] / scale) + zp
        q = np.clip(q, 0, 255).astype(din["dtype"])
        it.set_tensor(din["index"], np.expand_dims(q, axis=0))
        it.invoke()
        y_hat[i] = it.get_tensor(dout["index"])[0].argmax()

    print(confusion_matrix(y_true, y_hat, labels=[0,1, 2, 3, 4]))
    print(classification_report(y_true, y_hat, labels=[0,1, 2, 3, 4],
                                target_names=["动作核心之外", "变身", "防御", "攻击", "找敌人"], zero_division=0))
    return y_hat

y_int8_hat = run_int8(tflite_quant_model, x_input_verify_cnn, y_input_verify_cnn)


