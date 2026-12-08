import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
data = pd.read_csv("T:\\Project\\TinyML\\balala_the_Fairies_2026_11_17\\data_collection\\data.csv",header=None)
shape = (row,loc) = data.shape

#检查数据
list = data.values.tolist()
data_np = np.array(list)
count_0_times = 0
count_0_times_list = []
for i in range(0,row-1):
    if np.sum(data_np[i]) == 0:
        count_0_times += 1
        count_0_times_list.append(i+1)
#print(count_0_times) #断点次数


#数据标注
hand_move = [] #以我打的断点分割数据段 下标 0up  1down  2up   3down  4up 2的倍数即上升
last_zero = 0
for i in range(0,row):
    if np.sum(data_np[i]) == 0:
        if last_zero == 0:
            last_zero = i
            continue
        else:
            hand_move.append([last_zero,i])
            last_zero = i
    if i == row-1:
        hand_move.append([last_zero,i])


#print(hand_move)
#print(len(hand_move))


for i in range(0,len(hand_move)):
    if i%2 == 0: #偶数 向上阶段 动作核心
        for j in range(hand_move[i][0],hand_move[i][1]):
            data_np[j][6] = 3
        #print("开始写入 从：",hand_move[i][0])

    else:#奇数 down  lable = 0
        for j in range(hand_move[i][0],hand_move[i][1]):
            data_np[j][6] = 0
np.savetxt("data_标注后.csv", data_np, delimiter=",", fmt="%.6f")


#把我打的断点全部去除 垃圾数据
change_csv_del_zero_row_file = pd.read_csv('data_标注后.csv',header=None)

for i in range(0,row):
    if np.sum(data_np[i][0:6:1]) == 0:
        change_csv_del_zero_row_file = change_csv_del_zero_row_file.drop(index = i)

change_csv_del_zero_row_file = change_csv_del_zero_row_file.reset_index(drop=True)

change_csv_del_zero_row_file.to_csv("del_zero_row.csv",index = False,header=None)














'''
hand_move_start = []
last_hand_not_move_count = 0
bool_last_hand_move = False
bool_curr_hand_move = False

for i in range(0,len(data_np)-1):
    if data_np[i][6] == 0:
        bool_curr_hand_move = True
    else: bool_curr_hand_move = False
    if bool_last_hand_move == False and bool_curr_hand_move == True:#开始动
        hand_move_start.append(i)


    bool_last_hand_move = bool_curr_hand_move

print(hand_move_start)
'''
