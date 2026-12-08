"""校验 app/main/pc_reference.h 是否与 PC 端真实推理结果一致（防手抄错）

用法：
    D:\\TinyML\\balala_the_Fairies_2026_11_17\\.venv\\Scripts\\python.exe check_pc_reference_h.py
"""
import os
import re
import numpy as np
import tensorflow as tf

PROJ = r"D:\TinyML\balala_the_Fairies_2026_11_17"
HDR = os.path.join(PROJ, "app", "main", "pc_reference.h")
XCNN = os.path.join(PROJ, "app", "main", "x_cnn.h")
MODEL = os.path.join(PROJ, "train", "get_imput_x_y", "tflite_quant_model.tflite")

# 1. 读 x_cnn.h
txt = open(XCNN, encoding="utf-8", errors="ignore").read().split("= {", 1)[1]
vals = [float(v) for v in re.findall(r"-?\d+\.\d+(?:e-?\d+)?", txt)]
n = len(vals) // 600
arr = np.array(vals[:n * 600], dtype=np.float32).reshape(n, 6, 100)

# 2. PC 推理
it = tf.lite.Interpreter(model_content=open(MODEL, "rb").read())
it.allocate_tensors()
din, dout = it.get_input_details()[0], it.get_output_details()[0]
s, z = din["quantization"]
ref = []
for i in range(n):
    w = arr[i].copy()
    w[0:3] /= 4.0
    w[3:6] /= 500.0
    win = np.transpose(w, (1, 0))                       # (100,6)
    q = np.clip(np.round(win.reshape(-1) / s) + z, 0, 255).astype(np.uint8)
    it.set_tensor(din["index"], q.reshape(1, 100, 6))
    it.invoke()
    ref.append(tuple(int(v) for v in it.get_tensor(dout["index"])[0]))

# 3. 读头文件里的表
body = open(HDR, encoding="utf-8").read().split("= {", 1)[1].split("};", 1)[0]
got = [tuple(int(v) for v in m) for m in re.findall(r"\{\s*(\d+)\s*,\s*(\d+)\s*\}", body)]

print("PC 端窗口数 = %d，头文件条目数 = %d" % (len(ref), len(got)))
bad = [(i, ref[i], got[i]) for i in range(min(len(ref), len(got))) if ref[i] != got[i]]
if len(ref) != len(got):
    print("FAIL: 条目数不一致")
elif bad:
    print("FAIL: %d 条不符，前 5 条：" % len(bad))
    for i, a, b in bad[:5]:
        print("   win %d  PC=%s  HDR=%s" % (i, a, b))
else:
    print("PASS ✅ pc_reference.h 与 PC 端 int8 输出逐字节一致")
    print("      pred=1 的窗口数：%d / %d" % (sum(1 for r in ref if r[1] > r[0]), len(ref)))
