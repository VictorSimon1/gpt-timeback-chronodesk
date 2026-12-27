"""Original score. Cues use only our episode clock, synthesized instruments and seeded noise."""

import numpy as np, soundfile as sf
from functools import lru_cache
from scipy.signal import butter, sosfilt

R = 24000
bus = np.zeros((688 * R, 2), "f")
rng = np.random.default_rng(311)


@lru_cache(512)
def voice(key, style):
    n = [2.2, 1.1, 3.2, 0.42, 1.4, 4.4][style]
    t = np.arange(int(R * n)) / R
    phase = 2 * np.pi * 440 * 2 ** ((key - 69) / 12) * t
    if style == 0:
        v = sum(
            np.sin(phase * h * (1 + 0.0003 * h)) * amp * np.exp(-t * (1.9 + 0.84 * h))
            for h, amp in [(1, 1), (2, 0.42), (3, 0.21), (4, 0.09), (6, 0.06)]
        ) * (1 - np.exp(-t * 230))
    elif style == 1:
        v = (
            (np.sin(phase) + 0.23 * np.sin(phase * 2) + 0.18 * np.sin(phase * 3))
            * np.exp(-5 * t)
            * np.minimum(t * 100, 1)
        )
    elif style == 2:
        v = (
            np.sin(phase) + 0.44 * np.sin(phase * 1.003) + 0.24 * np.sin(phase * 2)
        ) * np.sin(t * np.pi / n) ** 2
    elif style == 3:
        v = (
            (np.sin(phase) + 0.45 * np.sin(phase * 2.58) + 0.08 * np.sin(phase * 4.26))
            * np.exp(-17 * t)
            * np.minimum(t * 800, 1)
        )
    elif style == 4:
        v = (
            np.sin(phase + 0.85 * np.exp(-3 * t) * np.sin(phase * 3.006))
            * np.exp(-3.8 * t)
            * np.minimum(t * 230, 1)
        )
    else:
        v = (np.sin(phase + np.sin(31 * t) * 0.1) + 0.15 * np.sin(phase * 3)) * np.sin(
            np.pi * t / n
        ) ** 2
    return (v * np.minimum((n - t) * 13, 1)).astype("f")


def put(at, v, level, pan=0):
    i = round(at * R)
    v = v[: len(bus) - i]
    if i < 0 or i >= len(bus):
        return
    bus[i : i + len(v), 0] += v * level * np.sqrt(1 - pan)
    bus[i : i + len(v), 1] += v * level * np.sqrt(1 + pan)


def play(at, key, style, lev, pan=0):
    put(at, voice(key, style), lev, pan)


def taps():
    t = np.arange(5000) / R
    return np.sin(2 * np.pi * (51 * t + 1.5 * (1 - np.exp(-46 * t)))) * np.exp(
        -22 * t
    ), sosfilt(
        butter(2, 5500, fs=R, btype="highpass", output="sos"),
        rng.normal(0, 0.34, len(t)),
    ) * np.exp(-52 * t)


kick, hat = taps()
# Root, third and upper chord color.
cycles = [
    [
        (50, 3, 10),
        (46, 4, 11),
        (53, 4, 9),
        (48, 4, 9),
        (50, 3, 10),
        (43, 3, 10),
        (46, 4, 11),
        (45, 4, 10),
    ],
    [(48, 4, 11), (52, 3, 10), (45, 3, 10), (50, 3, 10), (53, 4, 11), (43, 4, 10)],
    [
        (45, 3, 10),
        (41, 4, 11),
        (48, 4, 9),
        (43, 4, 9),
        (50, 3, 10),
        (45, 3, 10),
        (41, 4, 11),
        (40, 4, 10),
    ],
]
for start, end, bpm, mode in [
    (0, 25.4, 114, 0),
    (26, 84, 122, 1),
    (87, 94.8, 102, 0),
    (112, 134.6, 101, 1),
    (138, 148, 91, 1),
    (149, 194, 105, 0),
    (272, 304, 110, 1),
    (307, 323, 76, 2),
    (325, 347, 127, 0),
    (358, 392, 78, 2),
    (396, 407, 101, 1),
    (414, 436, 82, 2),
    (440, 460, 119, 1),
    (474, 493, 86, 2),
    (494, 534, 129, 0),
    (537, 571, 103, 2),
    (587, 603, 106, 0),
    (625, 660, 116, 1),
    (661, 683.7, 123, 1),
]:
    beat = 60 / bpm
    for j, u in enumerate(np.arange(start, end - 0.9, 4 * beat)):
        root, third, color = cycles[mode][j % len(cycles[mode])]
        ch = [
            root,
            root + third,
            root + 7,
            root + color,
            root + 12,
            root + 12 + third,
            root + 19,
            root + 24,
        ]
        if mode != 1 or j % 4 == 3:
            for y in [1, 2, 3]:
                play(u, ch[y], 2 if mode != 2 else 5, 0.011, (y - 2) * 0.52)
        for pos in [0, 2.5] if mode == 0 else [0, 1.5, 3] if mode == 1 else [0]:
            play(
                u + beat * pos,
                root - 12 + (7 if pos == 3 else 0),
                1,
                0.066 if pos == 0 else 0.03,
            )
        pattern = [
            [4, 2, 5, 3, 6, 3, 5, 1],
            [2, 4, 3, 5, 4, 2, 6, 4],
            [5, 3, 1, 4, 2, 5, 4, 3],
        ][mode]
        for i, k in enumerate(pattern):
            if (
                mode == 2
                and i not in [0, 3, 6]
                or mode == 1
                and i in [0, 2, 5]
                or i == 7
                and j % 3 == 2
            ):
                continue
            at = u + beat * (i * 0.5 + (0.074 if i % 2 and mode == 1 else 0))
            play(
                at,
                ch[k],
                (0, 3, 4)[mode],
                (0.052 if i in (0, 4) else 0.031) * rng.uniform(0.76, 1.1),
                rng.uniform(-0.5, 0.5),
            )
            if mode == 0 and j % 4 >= 1:
                if i in [0, 4]:
                    put(at, kick, 0.05)
                if i % 2:
                    put(at, hat, 0.035, 0.34)
        if j % 4 in [1, 2]:
            for i, k in enumerate(([6, 5, 4], [4, 3, 5])[j % 4 - 1]):
                play(
                    u + beat * [0.5, 1.75, 2.5][i],
                    ch[k] + (12 if mode == 1 else 0),
                    4,
                    0.037,
                    -0.27,
                )
    lo = int(start * R)
    hi = int(end * R)
    bus[hi - int(0.85 * R) : hi] *= np.linspace(1, 0, int(0.85 * R))[:, None]
    bus[hi : hi + 6 * R] = 0
for at, k in [
    (23.38, 74),
    (23.58, 81),
    (151, 65),
    (151.2, 72),
    (684.91, 62),
    (685.16, 69),
    (685.63, 74),
]:
    play(at, k, 4, 0.06)
for channel, delay, amp in [(0, 0.19, 0.13), (1, 0.286, 0.12), (0, 0.36, 0.065)]:
    n = int(delay * R)
    bus[n:, channel] += amp * bus[:-n, 1 - channel]
sf.write("原创配乐.wav", bus, R, subtype="PCM_24")
