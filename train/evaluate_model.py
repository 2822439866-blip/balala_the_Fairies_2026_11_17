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
    if s == 0 :#如果不是量化模型
        for i in range(0,len(input_verif)):
            in_put = np.astype(input_verif[i],it.get_input_details()[0]["dtype"])
            in_put = np.expand_dims(in_put,axis = 0)
            it.set_tensor(it.get_input_details()[0]['index'], in_put)
            it.invoke()
            predict_label_score[i] = it.get_tensor(it.get_output_details()[0]["index"])
            predict_label[i] = np.argmax(predict_label_score[i])
    else:#如果是量化模型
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
'''
for i in range(0,5):
    RocCurveDisplay.from_predictions(
        y_true_bin[:, i],
        predict_keras_score[:, i],   # 模型输出的每类概率
        name=f"keras class {i}"
    ).plot()
plt.show()
'''
print('----------tflite----------------')
tflite_model_drr = 'train\\tflite_model.tflite'
predict_tflite_score, predict_tflite = run_tflite(tflite_model_drr,x_input_verify_cnn)
cm_tflite = confusion_matrix(y_input_verify_cnn, predict_tflite, labels=[0, 1,2,3,4])
print("混淆矩阵_tflite：")
print(cm_tflite)
cm_tflite_message =  matrix_read(cm_tflite)
print('准确率',cm_tflite_message[0],'精确率',cm_tflite_message[1],'召回率',cm_tflite_message[2])

'''
for i in range(0,5):
    RocCurveDisplay.from_predictions(
        y_true_bin[:, i],
        predict_tflite_score[:, i],   # 模型输出的每类概率
        name=f"tflite float32 class {i}"
    ).plot()
plt.show()
'''

print('----------tflite_in8----------------')
tflite_in8_model_drr = 'train\\tflite_quant_model.tflite'
predict_tflite_in8_score, predict_tflite_in8t = run_tflite(tflite_in8_model_drr,x_input_verify_cnn)
cm_tflite_int8 = confusion_matrix(y_input_verify_cnn, predict_tflite_in8t, labels=[0, 1,2,3,4])
print("混淆矩阵_tflite_in8：")
print(cm_tflite_int8)
cm_tflite_int8_message =  matrix_read(cm_tflite_int8)
print('准确率',cm_tflite_int8_message[0],'精确率',cm_tflite_int8_message[1],'召回率',cm_tflite_int8_message[2])

'''
for i in range(0,5):
    RocCurveDisplay.from_predictions(
        y_true_bin[:, i],
        predict_tflite_in8_score[:, i],   # 模型输出的每类概率
        name=f"int8 class {i}"
    ).plot()
plt.show()
'''
print('----------end----------------')
#我们发现了在模型量化前后混淆矩阵变化：精确数量方面少了18个 其中编号3 变身动作下降得很多

predict_mistake_index = []
for i in range(0,len(predict_tflite)):
    if predict_tflite[i] != predict_tflite_in8t[i]:  #检查float32和int8模型的区别
        predict_mistake_index.append(i)
print(predict_mistake_index)

quanted_change_maritx = []#每个float32和int8预测结果不同的时候 对印的滑动窗口的index
for i in predict_mistake_index:
    quanted_change_maritx.append([i,y_input_verify_cnn[i],predict_tflite[i],predict_tflite_in8t[i]])
    ##print("index:",i,'原始值:',y_input_verify_cnn[i],'float32:',predict_tflite[i],'int8:',predict_tflite_in8[i])

#统计每个类别错误次数
statistics_quanted_change_maritx_float32_different_y = np.zeros((5,5))
statistics_quanted_change_maritx_int8_different_float32 = np.zeros((5,5))
for i in range(0,5):
    for j in range(0,5):
        statistics_quanted_change_maritx_int8_different_float32[i][j] = 0
        statistics_quanted_change_maritx_float32_different_y[i][j] = 0


#统计两个模型差距，以及float->int时 究竟有什么在变化

damage = 0
rescue = 0
w2w = 0
damage_list = []
for index, y, float32_predict, int8_predict in quanted_change_maritx:
    if float32_predict != int8_predict:
        statistics_quanted_change_maritx_int8_different_float32[int(float32_predict)][int(int8_predict)] += 1
    if y != float32_predict:
        statistics_quanted_change_maritx_float32_different_y[int(y)][int(int8_predict)] += 1

    if float32_predict == y and int8_predict != y :
        damage += 1
        damage_list.append(index)
    if float32_predict != y and int8_predict == y :rescue += 1
    if float32_predict != y and int8_predict != y :w2w += 1
print("量化前后 模型变化 伤害,",damage,"\n回补",rescue,"\n错->错",w2w)
#这里我们看看上面输出的三个信息来源是那些？
print('行是float32输出 列是int8模型预测 与 float32输出不同 的次数')
print(statistics_quanted_change_maritx_int8_different_float32)
print('---------')
print('行是原始 列是float模型预测 与 原始不同 的次数')
print(statistics_quanted_change_maritx_float32_different_y)

#我们要看这些量化的掉点 是量化的固有成本 还是量化的scale zeropint配置问题（input被clip削顶）
lo, hi = (0 - 143) * 0.005224, (255 - 143) * 0.005224
out = (x_input_verify_cnn > hi) | (x_input_verify_cnn < lo)
cnt = out.reshape(len(x_input_verify_cnn), -1).sum(axis=1)
names = ["空闲","变身","防御","攻击","找敌"]
for c in range(5):
    m = (y_input_verify_cnn == c)
    print(names[c], m.sum(), (cnt[m] > 0).mean(), cnt[m].max())

print("--------")
top2 = np.sort(predict_tflite_score, axis=1)[:, -2:]
margin = top2[:, 1] - top2[:, 0]
for i in damage_list:
    print(i, names[int(y_input_verify_cnn[i])], round(margin[i], 3), cnt[i])

