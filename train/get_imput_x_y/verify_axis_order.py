"""同样 600 个数字，三种喂法 → 精度差多少（证明"轴顺序 + 归一化"必须和训练端一致）

模型输入 shape = [1,100,6]。TFLM 里 input->data.uint8 只是一段连续 600 字节的指针：
第 i 个字节被解释成 (frame = i/6, channel = i%6)。
形状信息在 dims 里，不在指针里 —— 所以"铺平"不是丢掉二维，而是必须按模型要的次序铺。

用法：
    D:\\TinyML\\balala_the_Fairies_2026_11_17\\.venv\\Scripts\\python.exe verify_axis_order.py
"""
import os
import numpy as np
import tensorflow as tf

HERE = os.path.dirname(os.path.abspath(__file__))
X = np.load(os.path.join(HERE, "verify", "train/x_input_CNN.npy")).astype(np.float32)  # (N, 6, 100) 通道主序
Y = np.load(os.path.join(HERE, "verify", "train/y_input_CNN.npy"))

it = tf.lite.Interpreter(model_content=open(os.path.join(HERE, "tflite_quant_model.tflite"), "rb").read())
it.allocate_tensors()
din, dout = it.get_input_details()[0], it.get_output_details()[0]
scale, zp = din["quantization"]

names = ["ax(g)", "ay(g)", "az(g)", "gx(deg/s)", "gy(deg/s)", "gz(deg/s)"]
print("原始各通道范围（这就是为什么训练里 0:3 除 4、3:6 除 500）：")
for c in range(6):
    print("  %-10s min=%9.3f max=%9.3f" % (names[c], X[:, c, :].min(), X[:, c, :].max()))


def infer(win100x6):
    """win100x6: (100,6) float 数组，按行主序铺平 → 量化 → 推理，返回 (pred, p0, p1)"""
    flat = np.ascontiguousarray(win100x6).reshape(-1)
    q = np.clip(np.round(flat / scale) + zp, 0, 255).astype(din["dtype"])
    it.set_tensor(din["index"], q.reshape(1, 100, 6))
    it.invoke()
    o = it.get_tensor(dout["index"])[0]
    os_, oz_ = dout["quantization"]
    p = (o.astype(np.float32) - oz_) * os_
    return int(p.argmax()), float(p[0]), float(p[1])


def run(title, builder):
    preds, ps = [], []
    for n in range(len(X)):
        pr, p0, p1 = infer(builder(X[n]))
        preds.append(pr)
        ps.append(max(p0, p1))
    preds = np.array(preds)
    tn = int(((Y == 0) & (preds == 0)).sum()); fp = int(((Y == 0) & (preds == 1)).sum())
    fn = int(((Y == 1) & (preds == 0)).sum()); tp = int(((Y == 1) & (preds == 1)).sum())
    n0, n1 = tn + fp, fn + tp
    print("%-56s acc=%.4f  0类召回=%.3f  1类召回=%.3f  平均置信度=%.3f"
          % (title, (tn + tp) / len(X), tn / max(n0, 1), tp / max(n1, 1), float(np.mean(ps))))


def norm(w):                      # w: (6,100) 通道主序
    w = w.copy()
    w[0:3] /= 4.0                 # 加速度 ±4g
    w[3:6] /= 500.0               # 陀螺仪 ±500°/s
    return w


print("\n同一份数据，三种喂法：")
# ① 正确：归一化 → 转置成 (100,6) → 行主序铺平
run("① 正确  归一化 + transpose(6,100)->(100,6) 后铺平",
    lambda w: norm(w).T)
# ② 轴顺序错：归一化了，但把 (6,100) 的 600 个数原序铺平（= C 里双层循环把通道写在外面）
run("② 错    归一化 + 直接按 (6,100) 原序铺平（时间↔通道互换）",
    lambda w: norm(w).reshape(100, 6))
# ③ 归一化漏了：轴顺序对，但把 g 和 °/s 原值直接喂进去
run("③ 错    轴顺序对，但忘了 /4 和 /500",
    lambda w: w.T)

# ④ 逐窗口看：铺平顺序错了以后，softmax 数值差多少（比准确率更直观）
diffs, flips = [], 0
for n in range(len(X)):
    a = infer(norm(X[n]).T)
    b = infer(norm(X[n]).reshape(100, 6))
    diffs.append(max(abs(a[1] - b[1]), abs(a[2] - b[2])))
    flips += int(a[0] != b[0])
diffs = np.array(diffs)
print("\n① vs ② 同一窗口的输出概率差：平均 %.3f  最大 %.3f  （1.0 = 完全相反）"
      % (diffs.mean(), diffs.max()))
print("① vs ② 判定结果不同的窗口数：%d / %d = %.1f%%" % (flips, len(X), 100.0 * flips / len(X)))

print("\n参考：验证集正样本(变身)占比 = %.4f  ← 全猜 1 也能拿这个分" % float((Y == 1).mean()))
