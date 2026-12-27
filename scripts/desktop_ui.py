"""Desktop drawing primitives and local Foley decoder."""

import math
import os
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

FPS = 30
RATE = 48000
FONT = os.environ.get("CJK_FONT", "/System/Library/Fonts/STHeiti Medium.ttc")


@lru_cache
def font(size):
    return ImageFont.truetype(
        FONT,
        size,
        index=int(os.environ.get("FONT_INDEX", "1" if "STHeiti" in FONT else "0")),
    )


def label(d, x, y, value, size=24, color="#17304c", anchor="lm", stroke=0):
    d.text(
        (x, y),
        value,
        font=font(size),
        fill=color,
        anchor=anchor,
        stroke_width=stroke,
        stroke_fill="#07141f",
    )


def gradient(width, height, top, bottom):
    return ImageOps.colorize(
        Image.linear_gradient("L").resize((width, height)), top, bottom
    )


def window(im, title, x, y, w, h):
    d = ImageDraw.Draw(im, "RGBA")
    for r in range(12, 0, -1):
        d.rounded_rectangle(
            (x - r, y + 5 - r, x + w + r, y + h + 5 + r), 10, (0, 9, 31, 12)
        )
    d.rounded_rectangle((x, y, x + w, y + h), 9, "#aed6f1", "#183858", 2)
    im.paste(gradient(w - 6, 36, "#e3f6ff", "#91c3e8"), (x + 3, y + 3))
    label(d, x + 14, y + 21, title, 19)
    label(d, x + w - 145, y + 15, "—    □", 17)
    d.rounded_rectangle(
        (x + w - 72, y + 2, x + w - 14, y + 27), 4, "#cd5742", "#84332a"
    )
    label(d, x + w - 43, y + 14, "×", 24, "white", "mm")
    d.rectangle((x + 7, y + 39, x + w - 7, y + h - 7), "white", "#487495")


def timestamp(frame_no):
    seconds, ms = divmod(round(frame_no * 1000 / FPS), 1000)
    minutes, sec = divmod(seconds, 60)
    return f"{minutes // 60:02}:{minutes % 60:02}:{sec:02},{ms:03}"


@lru_cache
def logo(size):
    return (
        Image.open(Path(__file__).resolve().parents[1] / "assets/chat.png")
        .convert("RGBA")
        .resize((size, size), Image.Resampling.LANCZOS)
    )


def flag(d, x, y, size):
    for j, color in enumerate(["#fa5c22", "#9cd11f", "#39baff", "#ffc323"]):
        start = x + (j % 2) * size
        for i in range(size - 2):
            top = (
                y
                + size * (j // 2)
                + int(0.19 * size * math.sin((i / size + j % 2) * math.pi + 3.2))
            )
            xx = start + i
            d.line((xx, top, xx - size * 0.2, top + size - 3), color, 2)


@lru_cache(12)
def desktop(system="win7", bot="chatgpt"):
    from skins import wallpaper, bar, badge, stamp
    from themes import BOTS

    if system == "win7":
        y, x = np.mgrid[:720, :1280]
        bright = np.exp(-((x - 310) ** 2 / 230000 + (y - 562) ** 2 / 105000))
        halo = np.exp(-((x - 690) ** 2 + (y - 308) ** 2) / 47000)
        band = np.exp(-(((y - 665 + 0.3 * x + 0.00012 * x * x) / 55) ** 2))
        pixels = np.stack(
            [
                4 + 96 * bright**3 + 86 * halo,
                65 + 168 * bright + 118 * halo + 13 * band,
                146 + 127 * bright + 96 * halo + 23 * band,
            ],
            axis=-1,
        )
        im = Image.fromarray(pixels.clip(0, 255).astype("uint8"))
        d = ImageDraw.Draw(im, "RGBA")
        for i in range(25):
            d.arc(
                (-670, -1050 + i * 3, 1180 + i * 14, 721 - i * 1.6),
                4,
                100,
                (255, 255, 255, 24),
                1,
            )
            d.arc((-545, 602 + i * 1.6, 1325, 1366), 191, 337, (255, 255, 255, 31), 1)
        for i in range(5):
            d.arc((-580, -1200, 1400 + i * 7, 686), 14, 87, (255, 255, 255, 94), 2)
        flag(d, 584, 249, 104)
        for i in range(43):
            a = 100 + i * 3
            b = 680 - i * 3.5 + 17 * math.sin(i * 0.72)
            d.ellipse((a, b, a + 4, b + 4), (255, 255, 255, 150))
    else:
        im = wallpaper(system).copy()
        d = ImageDraw.Draw(im, "RGBA")
    for y, name in [(25, "计算机"), (130, "回收站"), (235, "浏览器"), (340, "腾讯QQ")]:
        if y == 25:
            d.rounded_rectangle((24, y, 80, y + 39), 3, "#e7f5ff", "#24324c", 2)
            im.paste(gradient(48, 29, "#86cfff", "#163665"), (28, y + 4))
            d.rectangle((47, y + 39, 57, y + 45), "#cadbe5")
            d.ellipse((34, y + 44, 70, y + 49), "#cbd7e1")
        elif y == 130:
            d.polygon(
                [(31, y), (75, y), (70, y + 46), (36, y + 46)],
                (238, 253, 255, 178),
                "#d9f4fe",
            )
            d.ellipse((30, y - 3, 76, y + 8), "#92b6cf", "white", 2)
            label(d, 53, y + 25, "♻", 23, "#126c94", "mm")
        elif y == 235:
            d.ellipse((28, y, 76, y + 48), "#059be3", "#b3ecff", 2)
            label(d, 52, y + 19, "e", 51, "white", "mm")
            d.arc((20, y + 12, 84, y + 42), 132, 345, "#ffda52", 3)
        else:
            d.ellipse((26, y, 78, y + 48), "#1575d1", "#d1fbff", 2)
            d.rounded_rectangle((34, y + 10, 70, y + 35), 10, "white")
            label(d, 52, y + 18, "…", 23, "#298bcc", "mm")
        label(d, 53, y + 65, name, 16, "white", "mm", 1)
    d.rounded_rectangle(
        (22, 600, 84, 658), 13, "#151619" if bot == "chatgpt" else "white"
    )
    icon = badge(bot, 48)
    im.paste(icon, (29, 604), icon)
    d.rectangle((22, 643, 37, 658), "white")
    label(d, 29, 650, "↗", 14, "#1364a2", "mm")
    label(d, 53, 668, BOTS[bot][0], 16, "white", "mm", 1)
    from stage import decorate

    decorate(d, system)
    if system != "win7":
        bar(im, system, bot)
        return im
    im.paste(gradient(1280, 42, "#4587b9", "#093661"), (0, 678))
    d.line((0, 678, 1280, 678), "#95defc")
    d.ellipse((8, 677, 50, 719), "#0c5581", "#d1faff", 2)
    d.ellipse((12, 679, 45, 697), (255, 255, 255, 65))
    flag(d, 19, 688, 11)
    for i in range(4):
        x = 65 + i * 61
        d.rounded_rectangle((x, 680, x + 57, 718), 4, (17, 47, 68, 112), "#9dd2ea")
        d.rectangle((x + 2, 681, x + 54, 695), (255, 255, 255, 44))
        if i == 3:
            d.rounded_rectangle((x + 12, 683, x + 44, 715), 7, "#16171b")
            stamp(im, bot, x + 15, 685, 27)
        else:
            d.ellipse(
                (x + 13, 684, x + 44, 715),
                ["#0c94ed", "#74a332", "#238ccc"][i],
                "#effaff",
            )
            label(d, x + 29, 698, ["e", "…", "↓"][i], 23, "white", "mm")
    return im


ASSETS = Path(__file__).resolve().parents[1] / "assets"
white = "#f6f8fa"
mint = "#77e4be"
muted = "#b7c1c9"
ink = "#18202a"
blue = "#1364a2"


def button(d, x, y, value, width=122, bg="#e0effb", color=ink):
    d.rounded_rectangle(
        (x - width // 2, y - 20, x + width // 2, y + 20), 5, bg, "#7194ac"
    )
    label(d, x, y, value, 19, color, "mm")


def folder(d, x, y, title):
    d.rectangle((x - 22, y - 18, x - 2, y - 7), "#ffcc65")
    d.rounded_rectangle((x - 23, y - 12, x + 22, y + 18), 3, "#ffdc83", "#9c6b25")
    d.rectangle((x - 20, y - 8, x + 18, y + 10), "#fffced")
    d.polygon(
        [(x - 23, y + 18), (x - 17, y - 4), (x + 27, y - 4), (x + 22, y + 18)],
        "#ffd164",
        "#e0a430",
    )
    label(d, x, y + 37, title, 16, "white", "mm", 1)


def pointer(events, t):
    last = (0, 967, 587, "")
    for e in events:
        if e[0] > t:
            start = last[0] if last[3] == "drag" else max(last[0], e[0] - 0.77)
            u = max(0, (t - start) / (e[0] - start))
            ease = u * u * (3 - 2 * u)
            return (
                round(last[1] + (e[1] - last[1]) * ease),
                round(last[2] + (e[2] - last[2]) * ease),
            )
        last = e
    return last[1:3]


@lru_cache
def read(path):
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-ac",
            "1",
            "-ar",
            str(RATE),
            "-f",
            "f32le",
            "-",
        ]
    )
    wave = np.frombuffer(raw, dtype="<f4")
    active = np.flatnonzero(abs(wave) > 0.002)
    return wave[max(0, active[0] - 600) : active[-1] + 3000]
