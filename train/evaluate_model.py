import numpy as np
from matplotlib import pyplot as plt

from tensorflow import keras
import tensorflow as tf
from sklearn.metrics import confusion_matrix

from sklearn.metrics import RocCurveDisplay
from sklearn.preprocessing import label_binarize

#导入预测数据集
x_input_verify_cnn = np.load("train\\verify\\x_input_CNN.npy")
y_input_verify_cnn = np.load("train\\verify\\y_input_CNN.npy")
#调整input形状
x_input_verify_cnn = np.transpose(x_input_verify_cnn,(0,2,1))
#归一化
x_input_verify_cnn[:,:,0:3] /= 4
x_input_verify_cnn[:,:,3:6] /= 500

def run_tflite(model_drr,input_verif):
    predict_label = np.zeros((len(x_input_verify_cnn)))
    predict_label_score = np.zeros((len(x_input_verify_cnn),5))

    it = tf.lite.Interpreter(model_drr)
    it.allocate_tensors()

    s,z  = it.get_input_details()[0]["quantization"]
    print('out put ',it.get_output_details()[0])
    if s == 0 :
        for i in range(0,len(input_verif)):
            in_put = np.astype(input_verif[i],it.get_input_details()[0]["dtype"])
            in_put = np.expand_dims(in_put,axis = 0)
            it.set_tensor(it.get_input_details()[0]['index'], in_put)
            it.invoke()
            predict_label_score[i] = it.get_tensor(it.get_output_details()[0]["index"])
            predict_label[i] = np.argmax(predict_label_score[i])
    else:
        print('int put',it.get_input_details()[0])
        for i in range(0,len(input_verif)):
            q = np.round(input_verif[i] / s) + z #量化
            q = np.clip(q,0,255).astype(it.get_input_details()[0]["dtype"]) #根据模型输出张量信息 对输入信息截断和类型转化
            in_put = np.expand_dims(q, axis = 0)
            it.set_tensor(it.get_input_details()[0]['index'], in_put)
            it.invoke()
            predict_label_score[i] = it.get_tensor(it.get_output_details()[0]["index"]) * 0.00390625
            predict_label[i] = np.argmax(predict_label_score[i])

    return [predict_label_score,predict_label]

def matrix_read(matrix):
    acc = np.trace(matrix) / np.sum(matrix)

    precision = np.zeros((5))
    for i in range(0,len(matrix)):
        precision[i] = float(matrix[i][i] / np.sum(matrix[:,i]))

    recall = np.zeros((5))
    for i in range(0,len(matrix)):
        recall[i] = float(matrix[i][i] / np.sum(matrix[i,:]))

    return [[acc],precision,recall]

print('----------keras----------------')
model_keras = keras.models.load_model('train\\kears.keras')

for inp in model_keras.inputs:
    print("name:", inp.name, "shape:", inp.shape, "dtype:", inp.dtype)

predict_keras_score = model_keras.predict(x_input_verify_cnn)
predict_keras = np.argmax(predict_keras_score,axis=1)
cm_keras = confusion_matrix(y_input_verify_cnn, predict_keras, labels=[0, 1,2,3,4])
print("混淆矩阵_keras：")
print(cm_keras)
cm_keras_message = matrix_read(cm_keras)
print('准确率',cm_keras_message[0],'精确率',cm_keras_message[1],'召回率',cm_keras_message[2])

y_true_bin = label_binarize(y_input_verify_cnn, classes=[0,1,2,3,4])

for i in range(0,5):
    RocCurveDisplay.from_predictions(
        y_true_bin[:, i],
        predict_keras_score[:, i],   # 模型输出的每类概率
        name=f"keras class {i}"
    ).plot()
plt.show()

print('----------tflite----------------')
tflite_model_drr = 'train\\tflite_model.tflite'
predict_tflite_score, predict_tflite = run_tflite(tflite_model_drr,x_input_verify_cnn)
cm_tflite = confusion_matrix(y_input_verify_cnn, predict_tflite, labels=[0, 1,2,3,4])
print("混淆矩阵_tflite：")
print(cm_tflite)
cm_tflite_message =  matrix_read(cm_tflite)
print('准确率',cm_tflite_message[0],'精确率',cm_tflite_message[1],'召回率',cm_tflite_message[2])


for i in range(0,5):
    RocCurveDisplay.from_predictions(
        y_true_bin[:, i],
        predict_tflite_score[:, i],   # 模型输出的每类概率
        name=f"tflite float32 class {i}"
    ).plot()
plt.show()


print('----------tflite_in8----------------')
tflite_in8_model_drr = 'train\\tflite_quant_model.tflite'
predict_tflite_in8_score, predict_tflite_in8 = run_tflite(tflite_in8_model_drr,x_input_verify_cnn)
cm_tflite_int8 = confusion_matrix(y_input_verify_cnn, predict_tflite_in8, labels=[0, 1,2,3,4])
print("混淆矩阵_tflite_in8：")
print(cm_tflite_int8)
cm_tflite_int8_message =  matrix_read(cm_tflite_int8)
print('准确率',cm_tflite_int8_message[0],'精确率',cm_tflite_int8_message[1],'召回率',cm_tflite_int8_message[2])


for i in range(0,5):
    RocCurveDisplay.from_predictions(
        y_true_bin[:, i],
        predict_tflite_in8_score[:, i],   # 模型输出的每类概率
        name=f"int8 class {i}"
    ).plot()
plt.show()
