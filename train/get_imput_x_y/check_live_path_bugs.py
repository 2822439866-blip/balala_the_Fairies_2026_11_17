"""体检：把 app.cpp 实时路径里的三个疑点量化出来
  A. 全 0 窗口（I2C 没读到东西时会一直喂 0）模型输出什么
  B. 陀螺仪刻度写错（用了 /500 而不是 /65.5）会造成多大精度损失
  C. 量化时用 (int32_t) 截断 而不是 roundf() 的影响
用法：
    D:\\TinyML\\balala_the_Fairies_2026_11_17\\.venv\\Scripts\\python.exe check_live_path_bugs.py
"""
import os
import numpy as np
import tensorflow as tf

PROJ = r"D:\TinyML\balala_the_Fairies_2026_11_17"
MODEL = os.path.join(PROJ, "train", "get_imput_x_y", "tflite_quant_model.tflite")

it = tf.lite.Interpreter(model_content=open(MODEL, "rb").read())
it.allocate_tensors()
din, dout = it.get_input_details()[0], it.get_output_details()[0]
scale, zp = din["quantization"]
os_, oz_ = dout["quantization"]


def infer(wn, round_mode="round"):
    """wn: (100,6) 已归一化 float"""
    raw = wn.reshape(-1) / scale + zp
    q = np.clip(np.round(raw) if round_mode == "round" else np.trunc(raw), 0, 255).astype(np.uint8)
    it.set_tensor(din["index"], q.reshape(1, 100, 6))
    it.invoke()
    oq = it.get_tensor(dout["index"])[0]
    p = (oq.astype(np.float32) - oz_) * os_
    return int(p.argmax()), int(oq[0]), int(oq[1]), p


# ---------- A. 全 0 窗口 ----------
pr, o0, o1, p = infer(np.zeros((100, 6), np.float32))
print("A. 全 0 窗口（= I2C 读不到数据的后果）→ out=(%d,%d) pred=%d  p=(%.3f,%.3f)" % (o0, o1, pr, p[0], p[1]))
q0 = np.clip(np.round(np.zeros(600) / scale + zp), 0, 255).astype(np.uint8)
print("   全 0 会被量化成常数 %d（因为 zero_point=%d），模型看到的是一条完全平直的线" % (q0[0], int(zp)))

# ---------- B. 陀螺仪刻度错误 ----------
X = np.load(os.path.join(PROJ, "train", "get_imput_x_y", "verify", "train/x_input_CNN.npy")).astype(np.float32)
Y = np.load(os.path.join(PROJ, "train", "get_imput_x_y", "verify", "train/y_input_CNN.npy"))
wn = np.transpose(X, (0, 2, 1)).copy()
wn[:, :, 0:3] /= 4.0
wn[:, :, 3:6] /= 500.0          # 训练端的正确归一化

K = 65.5 / 500.0                # 板子上多除了一次 500 → 等效把陀螺仪缩小 K 倍
print("\nB. 板子把陀螺仪算成 raw/500/500，等效于正确值 × %.4f（即小了 %.2f 倍）" % (K, 1 / K))


def evaluate(arr, title):
    preds = np.array([infer(arr[i])[0] for i in range(len(arr))])
    tn = int(((Y == 0) & (preds == 0)).sum()); fp = int(((Y == 0) & (preds == 1)).sum())
    fn = int(((Y == 1) & (preds == 0)).sum()); tp = int(((Y == 1) & (preds == 1)).sum())
    print("   %-34s acc=%.4f  0类召回=%.3f  1类召回=%.3f"
          % (title, (tn + tp) / len(arr), tn / max(tn + fp, 1), tp / max(fn + tp, 1)))
    return preds


good = wn.copy()
bad = wn.copy()
bad[:, :, 3:6] *= K            # 只把陀螺仪通道按板子的错误缩放
evaluate(good, "正确 raw/65.5/500")
evaluate(bad, "你现在代码 raw/500/500")

# 只用加速度（把陀螺仪清零）会怎样
no_gyro = wn.copy(); no_gyro[:, :, 3:6] = 0.0
evaluate(no_gyro, "极端：陀螺仪全 0")

# ---------- C. 截断 vs 四舍五入 ----------
a = np.array([infer(wn[i])[0] for i in range(len(wn))])
b = np.array([infer(wn[i], "trunc")[0] for i in range(len(wn))])
maxdiff = 0
for i in range(len(wn)):
    _, A0, A1, _ = infer(wn[i]); _, B0, B1, _ = infer(wn[i], "trunc")
    maxdiff = max(maxdiff, abs(A0 - B0), abs(A1 - B1))
print("\nC. (int32_t) 截断 与 roundf() 四舍五入 的差别：判定翻转 %d / %d 个窗口，输出字节最大差 %d"
      % (int((a != b).sum()), len(wn), maxdiff))

# ---------- D. 算力账：28 到底是 µs 还是 ms ----------
mac = 100 * 16 * 5 * 6 + 100 * 32 * 5 * 16 + 32 * 2
print("\nD. 模型 MAC 数 = 100*16*5*6 + 100*32*5*16 + 32*2 = %d（约 %.0f 万次乘加）" % (mac, mac / 1e4))
for freq, mips in [(160, 0.06), (240, 0.12), (240, 0.4)]:
    us = mac / (mips * freq * 1e6) * 1e6
    print("   %dMHz、每周期 %.2f MAC → %.0f us" % (freq, mips, us))
print("   → 28 微秒需要 %.0f MAC/周期，LX6 做不到（一条 mul16 最多 2 个 16bit MAC）"
      % (mac / (28e-6 * 160e6)))
