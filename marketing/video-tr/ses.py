# Reklam videosunun sesini üretir (ses.wav): alarm, geçiş, yazma, başarı, geri sayım sesleri ve hafif müzik.
import numpy as np, wave
SR = 44100; DUR = 22.0
n = int(SR * DUR); L = np.zeros(n); R = np.zeros(n)
rng = np.random.default_rng(3)
def add(sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR); j = min(n, i + len(sig))
    if i >= n: return
    s = sig[: j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))
def tt(d): return np.arange(int(d * SR)) / SR
def env(d, a=0.005, r=0.1):
    t = tt(d); e = np.minimum(1, t / a) * np.minimum(1, (d - t) / r); return np.clip(e, 0, 1)
def tone(f, d, a=0.005, r=0.1, harm=(1,)):
    t = tt(d); s = sum(np.sin(2*np.pi*f*(k+1)*t) / (k+1) ** 1.2 for k in range(len(harm)))
    return s * env(d, a, r)
def whoosh(d=0.5):
    x = rng.standard_normal(int(d * SR)); t = tt(d)
    # basit alçak geçiren süzgeç, süpürülen kesim
    out = np.zeros_like(x); y = 0
    for i in range(len(x)):
        c = 0.02 + 0.35 * np.sin(np.pi * t[i] / d) ** 2
        y += c * (x[i] - y); out[i] = y
    return out * np.sin(np.pi * t / d) ** 1.5 * 1.6
# 1) Çalan alarm: 0–3.2 sn, dört vuruşluk bip grubu
for k in range(0, 14):
    t0 = k * 0.25 + (0.25 if (k // 4) % 2 else 0) * 0
    if k % 4 == 3: continue
    add(tone(1760, 0.11, 0.003, 0.04, harm=(1, 2)) * 0.5, t0, 0.55)
# 2) Müzik yatağı: 3.0 sn'den; Am–F–C–G
chords = [[220, 261.63, 329.63], [174.61, 220, 261.63], [261.63, 329.63, 392], [196, 246.94, 392]]
for ci in range(4):
    t0 = 3.0 + ci * 4.8
    for f in chords[ci]:
        d = 5.4
        s = (tone(f, d, 1.2, 1.6, harm=(1, 2, 3)) + tone(f * 2, d, 1.5, 1.8) * 0.3)
        add(s, t0, 0.055, pan=(f % 7 - 3) / 6)
    # hafif arpej
    for m, f in enumerate([chords[ci][0] * 2, chords[ci][1] * 2, chords[ci][2] * 2, chords[ci][1] * 2]):
        add(tone(f, 0.5, 0.01, 0.4) * 0.5, t0 + m * 1.2, 0.05, pan=0.3)
# 3) Geçiş "vuuş" sesleri
for t0 in (2.85, 5.85, 9.85, 12.85, 15.85, 18.85): add(whoosh(0.55), t0, 0.22)
# 4) Yazma sesi ve başarı
for t0 in (7.5, 8.1): add(tone(900, 0.04, 0.001, 0.03, harm=(1, 2)), t0, 0.35)
for k, f in enumerate((523.25, 659.25, 783.99, 1046.5)): add(tone(f, 0.7, 0.005, 0.6, harm=(1, 2)), 9.1 + k * 0.09, 0.22)
# 5) Seçenek balonları
for i in range(4): add(tone(600 + 120 * i, 0.12, 0.004, 0.08), 10.5 + i * 0.25, 0.3)
for i in range(4): add(tone(600 + 120 * i, 0.12, 0.004, 0.08), 16.3 + i * 0.25 - 0.0, 0.0)
# 6) Uyanıklık kontrolü bildirimi ve geri sayım tıkları
add(tone(1174.7, 0.5, 0.005, 0.45, harm=(1, 2)), 14.0, 0.3); add(tone(1568, 0.6, 0.005, 0.55, harm=(1, 2)), 14.18, 0.3)
for k in range(10): add(tone(1000, 0.03, 0.001, 0.02), 14.6 + k * 0.28, 0.2)
# 7) Kapanış
for k, f in enumerate((523.25, 659.25, 783.99)): add(tone(f, 1.6, 0.01, 1.4, harm=(1, 2, 3)), 19.3 + k * 0.12, 0.2)
# Genel sönüş ve normalizasyon
fade = np.minimum(1, (DUR - np.arange(n) / SR) / 1.2); L *= fade; R *= fade
m = max(abs(L).max(), abs(R).max()); L, R = L / m * 0.85, R / m * 0.85
pcm = (np.stack([L, R], 1) * 32767).astype("<i2")
with wave.open("ses.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
