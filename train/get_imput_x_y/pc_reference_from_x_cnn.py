"""从 app/main/x_cnn.h 反解出 123 个窗口，确认量级 + 生成 PC 端参考输出（给板子逐字节对比用）

用法：
    D:\\TinyML\\balala_the_Fairies_2026_11_17\\.venv\\Scripts\\python.exe pc_reference_from_x_cnn.py
"""
import os
import re
import numpy as np
import tensorflow as tf

PROJ = r"D:\TinyML\balala_the_Fairies_2026_11_17"
HDR = os.path.join(PROJ, "app", "main", "x_cnn.h")
MODEL = os.path.join(PROJ, "train", "get_imput_x_y", "tflite_quant_model.tflite")
OUT = os.path.join(PROJ, "app", "main", "pc_reference.csv")

txt = open(HDR, encoding="utf-8", errors="ignore").read()
body = txt.split("= {", 1)[1]
nums = [float(v) for v in re.findall(r"-?\d+\.\d+(?:e-?\d+)?", body)]
arr = np.array(nums, dtype=np.float32)
n = len(arr) // 600
arr = arr[:n * 600].reshape(n, 6, 100)
print("解析出 %d 个窗口, shape %s" % (n, arr.shape))

names = ["ax", "ay", "az", "gx", "gy", "gz"]
print("各通道范围（判断单位：加速度应 ~±4，陀螺仪应 ~±500）：")
for c in range(6):
    print("  %-3s min=%9.3f max=%9.3f" % (names[c], arr[:, c, :].min(), arr[:, c, :].max()))

# /4 与 /500 归一化 → 转置成 (100,6)
wn = arr.copy()
wn[:, 0:3] /= 4.0
wn[:, 3:6] /= 500.0
wn = np.transpose(wn, (0, 2, 1))          # (123,100,6)
print("归一化后整体范围: min=%.4f max=%.4f" % (wn.min(), wn.max()))

it = tf.lite.Interpreter(model_content=open(MODEL, "rb").read())
it.allocate_tensors()
din, dout = it.get_input_details()[0], it.get_output_details()[0]
scale, zp = din["quantization"]
os_, oz_ = dout["quantization"]

rows = []
for i in range(n):
    q = np.clip(np.round(wn[i].reshape(-1) / scale) + zp, 0, 255).astype(np.uint8)
    it.set_tensor(din["index"], q.reshape(1, 100, 6))
    it.invoke()
    oq = it.get_tensor(dout["index"])[0]
    p = (oq.astype(np.float32) - oz_) * os_
    rows.append((i, int(oq[0]), int(oq[1]), int(p.argmax()), round(float(p[0]), 4), round(float(p[1]), 4),
                 int(q[0]), int(q[1]), int(q[599])))

print("\n--- CSV: win,out0,out1,pred,p0,p1,in0,in1,in599 ---")
for r in rows:
    print(",".join(str(v) for v in r))

# 直接生成可以 #include 的固件参考表（板子上自动比对，省掉人肉看日志）
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    f.write("win,out0,out1,pred,p0,p1,in0,in1,in599\n")
    for r in rows:
        f.write(",".join(str(v) for v in r) + "\n")

HDR_OUT = os.path.join(PROJ, "app", "main", "pc_reference.h")
with open(HDR_OUT, "w") as f:
    f.write("// 自动生成，勿手改：train/get_imput_x_y/pc_reference_from_x_cnn.py\n")
    f.write("// PC 端 tf.lite int8 推理对 x_cnn[123] 每个窗口输出的两个 uint8 字节\n")
    f.write("#ifndef _PC_REFERENCE_H_\n#define _PC_REFERENCE_H_\n#include <stdint.h>\n\n")
    f.write("#define PC_REF_WINDOWS %d\n" % n)
    f.write("static const uint8_t g_pc_ref[%d][2] = {\n" % n)
    for r in rows:
        f.write("    {%d, %d},   // win %d -> pred %d\n" % (r[1], r[2], r[0], r[3]))
    f.write("};\n\n#endif  // _PC_REFERENCE_H_\n")

print("已写出 PC 参考：%s  和  %s" % (OUT, HDR_OUT))
print("前 5 个窗口 (out0,out1,pred)：", [r[1:4] for r in rows[:5]])
print("预测为 1(变身) 的窗口数：%d / %d" % (sum(1 for r in rows if r[3] == 1), n))
