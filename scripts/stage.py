"""Reusable desktop and UI primitives extracted from the episode renderer."""

import random

from desktop_ui import desktop, folder, font, ink, label, white, window
from PIL import ImageDraw


def text(d, x, y, s, n=21, c=ink, w=820, anchor="lm"):
    while n > 13 and font(n).getlength(s) > w:
        n -= 1
    label(d, x, y, s, n, c, anchor)


def avatar(d, x, y, name):
    r = random.Random(name)
    h = r.choice(["#af6736", "#334966", "#326877", "#ad7a53", "#703c31"])
    d.rounded_rectangle((x, y, x + 46, y + 46), 3, h, "#eee")
    d.ellipse((x + 14, y + 6, x + 32, y + 26), "#e7d3bb")
    d.pieslice((x + 12, y + 4, x + 34, y + 22), 180, 360, "#332924")
    d.pieslice((x + 4, y + 27, x + 42, y + 62), 180, 360, "#dfded3")


def qqicon(d, x, y):
    d.ellipse((x, y, x + 47, y + 52), "#101720")
    d.ellipse((x + 6, y + 19, x + 41, y + 49), "white")
    for z in [13, 24]:
        d.ellipse((x + z, y + 7, x + z + 9, y + 19), "white")
        d.ellipse((x + z + 3, y + 11, x + z + 7, y + 16), "#15181c")
    d.ellipse((x + 11, y + 17, x + 36, y + 24), "#f3a522")
    d.rounded_rectangle((x + 1, y + 24, x + 46, y + 30), 3, "#e72726")


def decorate(d, system):
    qqicon(d, 28, 337)

    d.rectangle((32, 138, 72, 171), "#c8e4f4")
    d.line((42, 142, 48, 159, 64, 146), "#2475a4", 4)
    for y, n in [(456, "文件夹"), (537, "学习资料")]:
        folder(d, 53, y, n)
    if system != "win7":
        return
    for j, c in enumerate(["#cc3634", "#285997", "#e5ab2d"]):
        x = 326 + j * 60
        d.rounded_rectangle((x, 683, x + 34, 715), 4, c)
        text(d, x + 3, 699, ["PDF", " W", " 文"][j], 14, white)


def framewin(im, x, y, w, h, title):
    window(im, title, x, y, w, h)
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((x + 8, y + 40, x + w - 8, y + h - 8), "#fefefe")


def fileline(d, x, y, s, dark=False):
    d.rounded_rectangle(
        (x, y - 24, x + min(674, int(font(19).getlength(s)) + 129), y + 24),
        6,
        "#303235" if dark else "#eef7fd",
        "#474c51" if dark else "#c1ddec",
    )
    d.rounded_rectangle((x + 10, y - 15, x + 50, y + 15), 3, "#b82b38")
    text(d, x + 14, y, "PDF" if "pdf" in s else "文件", 15, white)
    text(d, x + 64, y, s, 19, white if dark else ink, 593)
