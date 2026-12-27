"""Render a screenlife episode from timed dialogue and desktop actions."""

import argparse
import json
import math
import os
import subprocess
import tempfile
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


@lru_cache
def desktop(date, assistant_name):
    y, x = np.mgrid[:720, :1280]
    glow = np.exp(-((x - 300) ** 2 + (y - 505) ** 2) / 230000)
    rgb = np.stack([9 + 12 * glow, 52 + 146 * glow, 129 + 122 * glow], axis=-1)
    im = Image.fromarray(rgb.astype("uint8"))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(80):
        d.arc(
            (-480, -780 + i * 3, 1620, 640 + i), 0, 170, (180, 250, 255, 2 + i // 9), 2
        )
    for i, name in enumerate(["计算机", "相册", "消息", assistant_name]):
        y = 34 + i * 109
        if i == 0:
            d.rectangle((29, y, 77, y + 34), "#e3effc")
            d.rectangle((32, y + 3, 74, y + 30), "#166d99")
            d.rectangle((44, y + 35, 62, y + 40), "#dbe4ed")
        elif i == 1:
            d.rectangle((29, y + 3, 48, y + 22), "#ffc455")
            d.rounded_rectangle(
                (27, y + 9, 78, y + 44), 4, "#ffe19b", outline="#ce8c33"
            )
        else:
            d.ellipse(
                (29, y, 76, y + 47),
                ["#1bb889", "#192534"][i - 2],
                outline="white",
                width=2,
            )
            label(d, 52, y + 22, ["…", "光"][i - 2], 30, "white", "mm")
        label(d, 53, y + 63, name, 17, "white", "mm", 1)
    im.paste(gradient(1280, 42, "#3b84b7", "#092e5a"), (0, 678))
    d.ellipse((10, 679, 49, 718), "#72b9e9", outline="white")
    for i, name in enumerate(["相册", "消息", assistant_name]):
        x = 66 + i * 106
        d.rounded_rectangle((x, 681, x + 97, 717), 4, "#225184", outline="#88bbda")
        label(d, x + 48, 699, name, 17, "white", "mm")
    label(d, 1090, 699, "CH    ▴", 16, "white")
    label(d, 1202, 689, "17:26", 15, "white", "mm")
    label(d, 1202, 708, date, 15, "white", "mm")
    return im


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
