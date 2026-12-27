"""Fixed desktop with a continuous pointer, Foley and an independent narration track."""

import argparse
import json
import subprocess
from datetime import datetime, timedelta
from functools import lru_cache
from pathlib import Path

import numpy as np
from aero import calendar_panel, desktop, logo
from PIL import Image, ImageDraw
from render import FPS, RATE, gradient, label, window


ASSETS = Path(__file__).resolve().parents[2] / "assets"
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


@lru_cache
def base(date):
    im = desktop()
    folder(ImageDraw.Draw(im), 53, 472, "高数错题")
    return im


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
