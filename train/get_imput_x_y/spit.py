import numpy as np
import pandas as pd

#这个文件是根据data_clean__.py文件生成的del_zero_row文件 根据label = 你要求的 来划分哪些是动作核心区 哪些不是
data = pd.read_csv("del_zero_row.csv", header = None)
shape_data = (data_row,data_loc) = data.shape
list = data.values.tolist()
data_np = np.array(list)

hand_move = []#清洗标注后的数据 整理实际为你设置的 的index
start_1_index = 0
last_1 = False
curr_1 = False
for i in range(0,data_row):
    if data_np[i][6] != 0:#########################
        curr_1 = True
    else: curr_1 = False

    if last_1 == False and curr_1 == True:#开始1
        start_1_index = i
    if last_1 == True and curr_1 == False:
        hand_move.append([start_1_index,i-1])
    last_1 = curr_1
print("hand_move{不包含0的动作 下标（起始-结束）}: ",hand_move)
print("hand_move 长度： ",len(hand_move))



#整理完整的滑动窗口 在滑动窗口内 有完整的动作核心
complete_move_windows = []
hand_move_index = 0
start_1_index, end_1_index = hand_move[0][0],hand_move[0][1]
last_1_end_index = -1
for i in range(0,len(data_np)-99,12):
    start, end = i, i+99 #当前滑动窗口

    # 防止 上一轮窗口左侧马上离开动作核心 start_1_index, end_1_index更换防止 complete_move_windows入上一次的 动作核心index
    if start < last_1_end_index:
        continue

    #入窗口逻辑
    if end < start_1_index:
        complete_move_windows.append([start,end])
    if start <= start_1_index and end_1_index < end:
        complete_move_windows.append([start,end])

    #被包含时 选择下一个串口逻辑·
    if start > start_1_index:
        hand_move_index += 1
        if hand_move_index < len(hand_move):
            last_1_end_index = end_1_index
            start_1_index, end_1_index = hand_move[hand_move_index][0], hand_move[hand_move_index][1]
        else:break
print(complete_move_windows)



#整理成输入模型的数据：

#MLP:
print("-----MLP--------")
input_x_MLP = []
input_y_MLP = []

move_index = 0
for i in range(0,len(complete_move_windows)):#选择滑动窗口
    curr_input = []
    flag = False
    label = 0
    for j in range(complete_move_windows[i][0],complete_move_windows[i][1]+1):#选择行

        for k in range(0,6):#选择列
            curr_input.append(data_np[j][k])
            if data_np[j][6] != 0:
                flag = True
                label = data_np[j][6]

    input_x_MLP.append(curr_input)
    if flag == True:
        input_y_MLP.append(label)
    else:
        input_y_MLP.append(0)




input_x_MLP = np.array(input_x_MLP)
input_y_MLP = np.array(input_y_MLP)


print('input_x_MLP ',input_x_MLP.shape)
print('input_y_MLP ',input_y_MLP.shape)


#CNN：
print("-----CNN--------")
x_input_CNN = []
y_input_CNN = []
for i in range(0,len(input_x_MLP)):
    x_input_CNN_same_window = [[0 for _ in range(6)] for _ in range(100)] #声明二维数组
    same_window_input_x_MLP_index = 0
    for j in range(0,100):
        for k in range(0,6):
            x_input_CNN_same_window[j][k] = input_x_MLP[i][same_window_input_x_MLP_index]
            same_window_input_x_MLP_index += 1
    arr = np.array(x_input_CNN_same_window)
    arr_T = arr.T#转置
    x_input_CNN_same_window = arr_T.tolist()
    x_input_CNN.append(x_input_CNN_same_window)

x_input_CNN = np.array(x_input_CNN)
y_input_CNN = input_y_MLP
print("x_input_CNN:",x_input_CNN.shape)
print("y_input_CNN:",y_input_CNN.shape)

#保存输入数据
#np.save("input_x_MLP",input_x_MLP)
#np.save("input_y_MLP",input_y_MLP)


np.save('x_input_CNN',x_input_CNN)
np.save('y_input_CNN',y_input_CNN)




