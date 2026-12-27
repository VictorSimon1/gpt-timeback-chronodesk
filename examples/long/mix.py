from pathlib import Path
import json, subprocess, sys
import soundfile as sf, numpy as np
from scipy.signal import butter, sosfilt, resample_poly
from functools import lru_cache

D = int(sys.argv[1]) if len(sys.argv) > 1 else 688
R = 48000
n = R * D
rng = np.random.default_rng(75)


def put(buf, t, w, level):
    k = round(R * t)
    if k < 0 or k >= len(buf):
        return
    m = min(len(w), len(buf) - k)
    buf[k : k + m] += w[:m] * level


fx = np.zeros(n, "f")


@lru_cache
def sound(name):
    w, r = sf.read("../../assets/" + name, dtype="float32")
    if w.ndim > 1:
        w = w.mean(axis=1)
    w = resample_poly(w, R, r)
    idx = np.where(abs(w) > 0.003)[0]
    return w[max(0, idx[0] - 270) : idx[-1] + 2500]


events, typing, pings = json.load(open("events.json"))
for t, x, y, k in events:
    if k and t > 25:
        put(fx, t, sound("mouse.wav"), 0.28)
for t in [1.2, 9.45, 14.4, 16.1, 18, 20.1, 47.3, 51.7, 105, 112, 575, 615]:
    put(fx, t, sound("mouse.wav"), 0.25)
for a, b, s in typing:
    if a < 25:
        continue
    for t in np.arange(a, b, 0.139):
        put(
            fx,
            t + rng.uniform(0, 0.038),
            sound(f"keypress-00{rng.integers(1, 8)}.wav"),
            rng.uniform(0.1, 0.24),
        )
for t in sorted(set(pings)):
    if 25 <= t and not 202 <= t <= 205:
        put(fx, t, sound("confirmation_001.ogg"), 0.13)
for t in [202, 203.25, 204.5]:
    x = np.arange(int(R * 0.7)) / R
    ring = (
        (np.sin(x * 2 * np.pi * 440) + np.sin(x * 2 * np.pi * 475))
        * np.minimum(1, x * 45)
        * np.minimum(1, (0.7 - x) * 18)
    )
    put(fx, t, ring, 0.026)
for t in [205.47, 266.9, 585.49, 685.35]:
    put(fx, t, sound("error_003.ogg"), 0.117)
for i in range(D):
    put(fx, i, rng.normal(0, 0.00093, R), 1)
rain = sosfilt(
    butter(2, [400, 12000], fs=R, btype="bandpass", output="sos"),
    rng.standard_normal(2 * R),
) * np.hanning(2 * R)
put(fx, 10.43, rain, 0.019)
rows = json.load(open("lines.json"))
vo = np.zeros(n, "f")
gain = np.ones(100 * D)


def tempo(w, ratio):
    return np.frombuffer(
        subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "f32le",
                "-ar",
                str(R),
                "-i",
                "-",
                "-af",
                f"atempo={ratio:.6f}",
                "-f",
                "f32le",
                "-",
            ],
            input=w.astype("f").tobytes(),
        ),
        "<f4",
    ).copy()


prev = 0
report = []
for j, (i, a, b, role, txt) in enumerate(rows):
    if a >= D:
        break
    if not Path(f"takes/{i:03}.wav").exists():
        continue
    w, r = sf.read(f"takes/{i:03}.wav", dtype="float32")
    assert r == R and np.std(w) > 0.002, i
    idx = np.where(abs(w) > 0.005)[0]
    w = w[max(0, idx[0] - 1850) : idx[-1] + 3650]
    start = max(prev + 0.065 if prev else 0, a - 0.05)
    end = min(rows[j + 1][1] - 0.12 if j + 1 < len(rows) else D, b + 0.4, D)
    if len(w) / R > end - start:
        start = max(prev + 0.06, a - 0.26, 0)
    ratio = max(0.92, min(1, len(w) / R / (b - a)), len(w) / R / (end - start - 0.03))
    if ratio > 1.22:
        print("long", i, round(ratio, 2), txt)
    if ratio != 1:
        w = tempo(w, ratio)
    if 205.5 <= a < 267 or i == 131:
        if role == "teacher":
            w = sosfilt(butter(3, [190, 4800], fs=R, btype="bandpass", output="sos"), w)
            if i == 131:
                w = w + np.r_[np.zeros(5000), w[:-5000]] * 0.21
    w = np.tanh(w * 0.102 / max(0.001, np.std(w)))
    f = min(340, len(w) // 3)
    w[:f] *= np.linspace(0, 1, f)
    w[-f:] *= np.linspace(1, 0, f)
    prev = start + len(w) / R
    report.append([i, round(start, 3), round(prev, 3), round(ratio, 3), role, txt])
    put(vo, start, w, 1)
    gain[max(0, int(start * 100) - 16) : int(prev * 100) + 20] = 0.46


def write(name, x):
    sf.write(("开场" if D < 688 else "") + name + ".wav", x, R, subtype="PCM_24")


write("配音", vo)
write("操作声", fx)
gain = np.convolve(np.pad(gain, 14, mode="edge"), np.ones(29) / 29, "valid")
Path("排音.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
with (
    sf.SoundFile("../../assets/music/E003.flac") as mus,
    sf.SoundFile(
        ("开场" if D < 688 else "") + "独立混音.wav",
        mode="w",
        samplerate=R,
        channels=2,
        subtype="PCM_24",
    ) as out,
):
    for j in range(D):
        g = np.interp(np.arange(R) / 480 + j * 100, np.arange(len(gain)), gain)
        sl = slice(j * R, (j + 1) * R)
        music = resample_poly(mus.read(24000, dtype="float32"), 2, 1, axis=0)
        out.write(
            np.tanh(1.6 * ((vo[sl] + fx[sl])[:, None] + 1.38 * music * g[:, None]))
            * 0.87
        )
