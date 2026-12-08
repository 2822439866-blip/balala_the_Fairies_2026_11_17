import pandas as pd
import numpy as np

f1 = pd.read_csv("del_zero_row.csv", header = None)
list1 = f1.values.tolist()
data1 = np.array(list1)
print(data1.shape)

f2 = pd.read_csv("del_zero_row_.csv", header = None)
list2 = f2.values.tolist()
data2 = np.array(list2)
print(data2.shape)

data = np.vstack((data1, data2))
np.savetxt("../train/get_imput_x_y/del_zero_row.csv", data, delimiter =",", fmt="%.6f")