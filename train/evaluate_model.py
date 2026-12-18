import numpy as np
from matplotlib import pyplot as plt

from tensorflow import keras
import tensorflow as tf
from sklearn.metrics import confusion_matrix

from sklearn.metrics import RocCurveDisplay
from sklearn.preprocessing import label_binarize

#导入数据集
x_input_verify_cnn = np.load("train\\verify\\x_input_CNN.npy")
y_input_verify_cnn = np.load("train\\verify\\y_input_CNN.npy")

x_input_train_cnn = np.load("train\\train\\x_input_CNN.npy")
y_input_train_cnn = np.load("train\\train\\y_input_CNN.npy")

#调整input形状
x_input_verify_cnn = np.transpose(x_input_verify_cnn,(0,2,1))
x_input_train_cnn = np.transpose(x_input_train_cnn,(0,2,1))
#归一化
x_input_verify_cnn[:,:,0:3] /= 4
x_input_verify_cnn[:,:,3:6] /= 500
x_input_train_cnn[:,:,0:3] /= 4
x_input_train_cnn[:,:,3:6] /= 500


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

'''
y_true_bin = label_binarize(y_input_verify_cnn, classes=[0,1,2,3,4])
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
print('预测错误的滑动窗口号')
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


#统计两个模型差距，以及float->int时 究竟有什么在变化 得出伤害
damage = 0
rescue = 0
w2w = 0
damage_list = []#如果float32对 int8错 的情况下 滑动窗口的index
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
print("-----------------------------------------")
print('行是原始 列是float模型预测 与 原始不同 的次数')
print(statistics_quanted_change_maritx_float32_different_y)



#我们要看这些量化的掉点 是量化的固有成本 还是量化的scale zeropint配置问题（input被clip削顶）
lo, hi = (0 - 143) * 0.005224, (255 - 143) * 0.005224
in_put_data_over_line_bool = (x_input_verify_cnn > hi) | (x_input_verify_cnn < lo)     #数据是否异常的bool类型的矩阵
window_inedx_over_line_count = in_put_data_over_line_bool.reshape(len(x_input_verify_cnn),-1).sum(axis = 1)
names = ["空闲","变身","防御","攻击","找敌"]
print('以下输出 在所有窗口中的 input 越界情况')
for label in range(0,5):
    y_qeual_label_bool = (y_input_verify_cnn == label)
    print('---------')
    print("标签：",names[label],
          '越界总次数',window_inedx_over_line_count[y_qeual_label_bool].sum(),
          '存在异常点的窗口 占 总窗口的比值',(window_inedx_over_line_count[y_qeual_label_bool] > 0).mean(),
          '时间窗口越界次数最大值', window_inedx_over_line_count[y_qeual_label_bool].max()
          )


'''
#我们创建越界次数递增的矩阵给 convert_v2.py用 窗口数 做量化的train越界排序
in_put_data_over_line_bool_train_data = (x_input_train_cnn > hi) | (x_input_train_cnn < lo)
in_put_data_over_line_bool_train_data_reshaped = in_put_data_over_line_bool_train_data.reshape(len(in_put_data_over_line_bool_train_data),-1)
in_put_data_over_line_bool_train_data_count = in_put_data_over_line_bool_train_data_reshaped.sum(axis = 1)
window_inedx_train_over_line_count_stored = np.argsort(in_put_data_over_line_bool_train_data_count)
np.save('window_inedx_train_over_line_count_stored.npy',window_inedx_train_over_line_count_stored)
'''
print("-----------------------------------------")
print('以下输出在所有 出现伤害窗口中 margin 和 越界数')
top2 = np.sort(predict_tflite_score, axis=1)[:, 3:5]#float模型预测数据 第二大 第一大概率排列 margin 我们这里看同一个float模型输出分辨能力  以及输入数据是否越界（推理时是否被clip）
score_distance = top2[:, 1] - top2[:, 0]
for i in damage_list:
    print('窗口index:',i, names[int(y_input_verify_cnn[i])], round(score_distance[i], 3), window_inedx_over_line_count[i])



print("我们看看float模型 和int模型输出标签的置信度差距")
difference_predict_score = np.abs(predict_tflite_score - predict_tflite_in8_score).max(axis = 1)
difference_predict_score_sorted = np.sort(difference_predict_score)
long = len(difference_predict_score_sorted)



plt.rcParams["font.family"] = ["SimHei", "Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.hist(difference_predict_score, bins=50)
plt.yscale('log')
plt.axvline(0.0078, color='r')
plt.xlabel("每个滑动窗口 float与int8输出标签置信度 的最大概率差（量化前后的置信度差 掉了多少）")
plt.title("差异分布")
plt.show()

print('中位数：',difference_predict_score[int( long / 2 )],
      '90分位数',np.percentile(difference_predict_score,90),
      '99分位数',np.percentile(difference_predict_score,99),
      '最大值',difference_predict_score.max(),
      '超过两倍scale的窗口数',(difference_predict_score > 0.00390625*2).sum()
      )


#融合上反转窗（int float不同）  类型， 越界情况， margin， deltmax
print("----------------------------------------")
print("融合上反转窗（int float不同）  类型， 越界情况， margin， deltmax")
print("idx 真值 float判 int8判 类型 margin 真截断 dmax")
s, z = 0.005223946180194616,143
for row in quanted_change_maritx:
    i, y, fp, ip = [int(x) for x in row]
    q_raw = np.round(x_input_verify_cnn[i]/s) + z
    clipn = int((q_raw > 255).sum() + (q_raw < 0).sum())
    t = "伤害" if fp==y else ("回补" if ip==y else "错→错")
    print(i, y, fp, ip, t, round(score_distance[i],3), clipn, round(difference_predict_score[i],4))


print('换了rap 量化数据集 更改了scale 看看效果')#模型来源：train/tflite_quant_model_v2.tflite
tflite_in8v2_model_drr = 'T:\\Project\\TinyML\\balala_the_Fairies_2026_11_17\\train\\tflite_quant_model_v2.tflite'
predict_tflite_in8v2_score, predict_tflite_in8tv2 = run_tflite(tflite_in8v2_model_drr,x_input_verify_cnn)
cm_tflite_int8v2 = confusion_matrix(y_input_verify_cnn, predict_tflite_in8tv2, labels=[0, 1,2,3,4])
print("混淆矩阵_tflite_in8v2：")
print(cm_tflite_int8v2)
cm_tflite_int8v2_message =  matrix_read(cm_tflite_int8v2)
print('准确率',cm_tflite_int8v2_message[0],'精确率',cm_tflite_int8v2_message[1],'召回率',cm_tflite_int8v2_message[2])

#看看反转窗

#统计每个类别错误次数
print('这里统计float 和 int8_v2 差距')
statistics_quanted_change_maritx_float32_different_y_v2 = np.zeros((5,5))
statistics_quanted_change_maritx_int8_different_float32_v2 = np.zeros((5,5))
for i in range(0,5):
    for j in range(0,5):
        statistics_quanted_change_maritx_int8_different_float32_v2[i][j] = 0
        statistics_quanted_change_maritx_float32_different_y_v2[i][j] = 0

predict_mistake_index_v2 = []
for i in range(0,len(predict_tflite)):
    if predict_tflite[i] != predict_tflite_in8tv2[i]:  #检查float32和int8v2模型的区别
        predict_mistake_index_v2.append(i)
print('预测错误的滑动窗口数')
print(predict_mistake_index_v2)

quanted_change_maritx_v2 = []#每个float32和int8_v2
for i in predict_mistake_index_v2:
    quanted_change_maritx_v2.append([i,y_input_verify_cnn[i],predict_tflite[i],predict_tflite_in8tv2[i]])

damage_v2 = 0
rescue_v2 = 0
w2w_v2 = 0
damage_list_v2 = []#如果float32对 int8错 的情况下 滑动窗口的index
for index, y, float32_predict, int8_predict in quanted_change_maritx_v2:
    if float32_predict != int8_predict:
        statistics_quanted_change_maritx_int8_different_float32_v2[int(float32_predict)][int(int8_predict)] += 1
    if y != float32_predict:
        statistics_quanted_change_maritx_float32_different_y_v2[int(y)][int(int8_predict)] += 1

    if float32_predict == y and int8_predict != y :
        damage_v2 += 1
        damage_list_v2.append(index)
    if float32_predict != y and int8_predict == y :rescue_v2 += 1
    if float32_predict != y and int8_predict != y :w2w_v2 += 1
print("量化前后 模型变化 伤害,",damage_v2,"\n回补",rescue_v2,"\n错->错",w2w_v2)

#再看看掉点和clip情况
print('再看看被clip情况')
lo_v2, hi_v2 = (0 - 128) * 0.007847, (255 - 128) * 0.007847
in_put_data_over_line_bool_v2 = (x_input_verify_cnn > hi_v2) | (x_input_verify_cnn < lo_v2)     #数据是否异常的bool类型的矩阵
window_inedx_over_line_count_v2 = in_put_data_over_line_bool_v2.reshape(len(x_input_verify_cnn),-1).sum(axis = 1)
names = ["空闲","变身","防御","攻击","找敌"]
print('以下输出 在所有窗口中的 input 越界情况')
for label in range(0,5):
    y_qeual_label_bool = (y_input_verify_cnn == label)
    print('---------')
    print("标签：",names[label],
          '越界总次数',window_inedx_over_line_count_v2[y_qeual_label_bool].sum(),
          '存在异常点的窗口 占 总窗口的比值',(window_inedx_over_line_count_v2[y_qeual_label_bool] > 0).mean(),
          '时间窗口越界次数最大值', window_inedx_over_line_count_v2[y_qeual_label_bool].max()
          )

print("-----------------------------------------")
print('以下输出在所有 出现伤害窗口中 margin 和 越界数')
for i in damage_list_v2:
    print('窗口index:',i, names[int(y_input_verify_cnn[i])], round(score_distance[i], 3), window_inedx_over_line_count_v2[i])



difference_predict_score_v2 = np.abs(predict_tflite_score - predict_tflite_in8v2_score).max(axis = 1)
difference_predict_score_sorted_v2 = np.sort(difference_predict_score_v2)
long_v2 = len(difference_predict_score_sorted_v2)

plt.rcParams["font.family"] = ["SimHei", "Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.hist(difference_predict_score_v2, bins=50)
plt.yscale('log')
plt.xlabel("每个滑动窗口 float与int8_v2输出标签置信度 的最大概率差（量化前后的置信度差 掉了多少）")
plt.title("差异分布")
plt.show()

print('中位数：',difference_predict_score_v2[int( long / 2 )],
      '90分位数',np.percentile(difference_predict_score_v2,90),
      '99分位数',np.percentile(difference_predict_score_v2,99),
      '最大值',difference_predict_score_v2.max(),
      '超过两倍scale的窗口数',(difference_predict_score_v2 > 0.00390625*2).sum()
      )

print("idx 真值 float判 int8判 类型 margin 真截断 dmax")
