"""Draw a period desktop, calendar and typeset worksheet assets."""

import calendar
import math
from functools import lru_cache
from io import BytesIO
from pathlib import Path

import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.mathtext import math_to_image
from PIL import Image, ImageDraw
from render import gradient, label


@lru_cache
def logo(size):
    return (
        Image.open(Path(__file__).resolve().parents[2] / "assets/chat.png")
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


def desktop():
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
    for y, name in [(25, "计算机"), (130, "回收站"), (235, "浏览器"), (340, "校园通")]:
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
    icon = logo(54)
    im.paste(icon, (115, 213), icon)
    d.rectangle((113, 252, 128, 267), "white")
    label(d, 120, 258, "↗", 14, "#1364a2", "mm")
    label(d, 142, 282, "ChatGPT", 16, "white", "mm", 1)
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
            im.paste(logo(27), (x + 15, 685), logo(27))
        else:
            d.ellipse(
                (x + 13, 684, x + 44, 715),
                ["#0c94ed", "#74a332", "#238ccc"][i],
                "#effaff",
            )
            label(d, x + 29, 698, ["e", "↓", "…"][i], 23, "white", "mm")
    return im


@lru_cache
def formula(text, size):
    stream = BytesIO()
    math_to_image(
        "$" + text + "$",
        stream,
        prop=FontProperties(size=size, math_fontfamily="stix"),
        dpi=115,
        format="png",
        color="#16283c",
    )
    stream.seek(0)
    return Image.open(stream).convert("RGB")


def calendar_panel(im, d, now):
    d.rounded_rectangle((740, 336, 1268, 676), 6, "#b6d8ef", "#345577", 2)
    d.rectangle((747, 343, 1261, 669), "#fbfdff")
    label(
        d,
        1000,
        370,
        now.strftime("%Y 年 %m 月 %d 日") + "   星期日",
        19,
        "#0755a5",
        "mm",
    )
    for row, week in enumerate(
        [list("一二三四五六日")] + calendar.monthcalendar(now.year, now.month)
    ):
        for col, num in enumerate(week):
            x, y = 774 + col * 36, 410 + row * 29
            if num == now.day:
                d.rectangle((x - 15, y - 12, x + 15, y + 12), "#b6e0ff", "#1781bc")
            if num:
                label(d, x, y, str(num), 16, "#172c40", "mm")
    x, y = 1142, 491
    d.ellipse((x - 83, y - 83, x + 83, y + 83), "#f8fafc", "#909da9", 4)

    def point(value, r):
        return (
            x + r * math.sin(value * math.pi / 30),
            y - r * math.cos(value * math.pi / 30),
        )

    for i in range(60):
        d.line((*point(i, 77), *point(i, 68 if i % 5 == 0 else 74)), "#304665", 2)
    for n, r, width in [
        (now.hour * 5 + now.minute / 12, 43, 5),
        (now.minute, 64, 3),
        (now.second, 68, 1),
    ]:
        d.line((x, y, *point(n, r)), "#b82918" if width == 1 else "#172736", width)
    label(d, x, 599, now.strftime("%H:%M:%S"), 18, "#172736", "mm")
    label(d, 1000, 646, "更改日期和时间设置…", 17, "#0755a5", "mm")
