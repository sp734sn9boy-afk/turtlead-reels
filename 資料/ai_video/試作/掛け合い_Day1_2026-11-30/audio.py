# 声・効果音・BGMを1本の音にまとめる
import json, sys, wave, numpy as np, os
B = os.path.dirname(os.path.abspath(__file__)); V = sys.argv[1]
tm = json.load(open(f"{B}/out/timing_{V}.json")); SR = 48000
N = int(tm["END"] * SR) + SR
mix = np.zeros(N)
def load(p):
    with wave.open(p) as w:
        sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
    return np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a)
def add(sig, t, g=1.0):
    k = int(t * SR); mix[k:k + len(sig)] += sig[:max(0, N - k)] * g
for i, t in enumerate(tm["T0"]):
    add(load(f"{B}/voice/{(4 if i == 10 else i):02d}.wav"), t, 1.0)
tt = lambda d: np.arange(int(d * SR)) / SR
def boing(): x = tt(0.45); f = 300 + 500 * np.exp(-x * 6) * np.cos(x * 40); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 5)
def pop(): x = tt(0.09); return np.sin(2 * np.pi * (900 - 4000 * x) * x) * np.exp(-x * 40)
def hit():
    x = tt(0.25); rng = np.random.default_rng(1); return (rng.standard_normal(len(x)) * 0.8 + np.sin(2*np.pi*180*x)) * np.exp(-x * 22)
def chime():
    out = np.zeros(int(0.9 * SR))
    for j, f in enumerate([1046, 1318, 1568]):
        x = tt(0.6); s = np.sin(2 * np.pi * f * x) * np.exp(-x * 6); k = int(j * 0.08 * SR); out[k:k + len(s)] += s
    return out
T = tm["T0"]; D = tm["DUR"]
start = T[0]
if V != "D":
    add(boing(), start - (0.15 if V == "C" else 0), 0.35)
cuts = ([1.6] if V == "C" else []) + [T[1] - 0.1, T[2] - 0.1, T[2] + D[2] + 0.05, T[3] + 0.32 * D[3] - 0.05, T[4] - 0.4, T[5] - 0.15, T[6] - 0.1, T[7] - 0.05, T[8] - 0.1]
for c in cuts: add(pop(), c, 0.25)
add(hit(), T[7] + 0.1, 0.4)
add(chime(), T[9] - 0.05, 0.25)
# BGM：明るい2和音のループ（はじく音）。踊る場面だけ少し大きく
bpm = 128; beat = 60 / bpm
chords = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
bgm = np.zeros(N); n = 0; t = 0.0
while t < tm["END"]:
    ch = chords[(n // 4) % 4]
    for f in ch:
        x = tt(beat * 0.9); s = np.sin(2 * np.pi * f * x) * np.exp(-x * 7) + 0.3 * np.sin(4 * np.pi * f * x) * np.exp(-x * 12)
        k = int(t * SR); bgm[k:k + len(s)] += s[:max(0, N - k)] * (0.5 if n % 2 else 0.8)
    x = tt(0.18); b = np.sin(2 * np.pi * ch[0] / 2 * x) * np.exp(-x * 10); k = int(t * SR); bgm[k:k + len(b)] += b[:max(0, N - k)]
    n += 1; t += beat / (1 if n % 2 else 1)
dance = (T[2] + D[2] + 0.05, T[4] + D[4])
env = np.full(N, 0.045); a, b = int(dance[0] * SR), int(T[3] * SR); env[a:b] = 0.12
if V == "D":  # 文字が1行着くごとにドン（最後の行は大きく）
    for j in range(3):
        land = 0.08 + 0.15 * j + 0.16
        x = tt(0.9 if j == 2 else 0.35)
        add((np.sin(2 * np.pi * (55 + 40 * np.exp(-x * 8)) * x) + np.random.default_rng(4 + j).standard_normal(len(x)) * np.exp(-x * 12) * 0.6) * np.exp(-x * (3 if j == 2 else 9)), land, 0.95 if j == 2 else 0.55)
    env[: int(0.6 * SR)] = 0.0
if V == "C":  # 0秒目から音楽を大きく。1.2秒から早戻しの音
    env[: int(1.2 * SR)] = 0.16; env[int(1.2 * SR): int(1.6 * SR)] = 0.0
    x = tt(0.4); add(np.sin(2 * np.pi * np.cumsum(1800 - 3500 * x) / SR) * 0.5 + np.random.default_rng(2).standard_normal(len(x)) * 0.15, 1.2, 0.35)
mix += bgm * env
mix = mix[: int(tm["END"] * SR)]
mix = mix / max(1.0, np.abs(mix).max() / 0.95)
with wave.open(f"{B}/out/mix_{V}.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok", len(mix) / SR)
