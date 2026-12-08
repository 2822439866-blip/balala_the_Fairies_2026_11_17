import serial
import csv
import keyboard
import threading
ser = serial.Serial("COM6", 115200, timeout= 1)
f = open("data.csv", "a", newline="")
w = csv.writer(f)

def keyboard_monitor():
    # 注册按键按下事件的回调函数
    keyboard.on_press(callback)
def callback(event):
    w.writerow(['0','0','0','0','0','0','0'])
    print("11")
keyboard_thread = threading.Thread(target=keyboard_monitor)# 创建新线程
keyboard_thread.start()#启动线程

while True:
    line = ser.readline().decode("utf-8", errors="ignore").strip()
    if not line:
        continue
    arr = line.split(",")
    w.writerow(arr)
