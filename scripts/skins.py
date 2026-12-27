"""Original procedural wallpapers and application chrome."""

from functools import lru_cache
from math import sin, cos, pi
import numpy as np
from PIL import Image, ImageDraw
from desktop_ui import label, gradient, flag, logo, font
from themes import BOTS


@lru_cache
def badge(bot, size):
    if bot == "chatgpt":
        return logo(size)
    a = Image.new("RGBA", (256, 256))
    d = ImageDraw.Draw(a)
    if bot == "claude":
        for j, r in enumerate(
            [
                119,
                98,
                121,
                113,
                122,
                107,
                117,
                106,
                124,
                106,
                122,
                112,
                116,
                101,
                119,
                108,
            ]
        ):
            u = j * pi / 8 + 0.12 + 0.055 * sin(j * 7)
            d.polygon(
                [
                    (128 + cos(u + v) * l, 128 + sin(u + v) * l)
                    for l, v in [(24, -1.1), (r, -0.082), (r - 4, 0.091), (24, 1.1)]
                ],
                "#d7714b",
            )
    else:
        yy, xx = np.mgrid[-128:128, -128:128] / 126
        mask = abs(xx) ** 0.68 + abs(yy) ** 0.68 <= 1
        t = (xx + yy + 2) / 4
        a = Image.fromarray(
            np.stack(
                [
                    np.interp(t, [0, 0.45, 1], c)
                    for c in [[75, 80, 235], [193, 107, 103], [248, 243, 154]]
                ]
                + [255 * mask],
                axis=-1,
            ).astype("uint8")
        )
    return a.resize((size, size), Image.Resampling.LANCZOS)


def stamp(im, bot, x, y, n):
    a = badge(bot, n)
    im.paste(a, (x, y), a)


@lru_cache
def wallpaper(system):
    y, x = np.mgrid[:720, :1280]
    rng = np.random.default_rng(731)
    if system == "xp":
        sky = np.stack([19 + y * 0.32, 83 + y * 0.30, 189 + y * 0.126], axis=-1)
        cloud = np.zeros_like(x, dtype=float)
        for _ in range(35):
            cx, cy = rng.uniform(-100, 1400), rng.uniform(32, 392)
            for j in range(7):
                u, v = cx + rng.normal() * 69, cy + rng.normal() * 12
                cloud += (
                    np.exp(
                        -(((x - u) / rng.uniform(24, 100)) ** 2)
                        - ((y - v) / rng.uniform(10, 41)) ** 2
                    )
                    * 0.48
                )
        noise = sum(
            np.asarray(
                Image.fromarray(rng.normal(size=(i, i * 2)).astype("f")).resize(
                    (1280, 720), Image.Resampling.BICUBIC
                )
            )
            / i**0.45
            for i in [12, 35, 80, 220]
        )
        c = np.clip((cloud + noise * 0.51 - 0.4) * 0.93, 0, 1)[..., None]
        a = sky * (1 - c) + np.array([251, 253, 255]) * c
        for i in range(3):
            h = [
                405 + 19 * np.sin(x / 87) + noise * 18,
                483 + 71 * np.sin(x / 305),
                510 - 124 * np.cos((x - 230) / 480),
            ][i]
            f = (y - h) / 350
            light = np.clip(
                0.85
                - f * 0.71
                + 0.15 * np.cos(x / 130)
                + 0.12 * noise
                + rng.normal(size=x.shape) * 0.038,
                0,
                1,
            )
            col = (
                np.array([[63, 101, 112], [57, 106, 41], [32, 76, 10]][i])
                + light[..., None] * [[36, 40, 46], [61, 57, 10], [117, 112, 25]][i]
            )
            a = np.where((y >= h)[..., None], col, a)
    elif system == "win10":
        glow = np.exp(-(((x - 825) / 510) ** 2) - ((y - 337) / 372) ** 2)
        rays = (
            np.where(
                x < 839,
                np.maximum(0, np.cos((y - 340) / (940 - x + 0.01) * 32)) ** 12,
                0,
            )
            * 0.09
        )
        a = np.array([1, 18, 44]) + (glow + rays)[..., None] * [0, 126, 198]
        dx = x - 835
        dy = y - 339
        pane = (
            (abs(dx) < 124)
            & (abs(dx) > 5)
            & (abs(dy) > 5)
            & (abs(dy) < 125 + dx * 0.18)
        )
        a[pane] = [95, 215, 255]
    else:
        a = np.broadcast_to([204, 227, 252], (720, 1280, 3)).astype(float)
        for i in range(16):
            u = (x - 640 - 125 * sin(i * 1.64)) / 430
            v = (y - 512 - 58 * cos(i * 1.37)) / 424
            q = np.arctan2(v, u) + i * 0.47
            r = np.hypot(u, v) + 0.14 * np.cos(q * 3) + 0.075 * np.sin(q * 5)
            z = 1.1 - i * 0.044 - r
            light = (
                0.25
                + 0.28 * np.cos(q * 2 + i)
                + 0.32 * np.cos(z * 8 + q * 2)
                + 0.41 * np.exp(-abs(z) * 32)
            )
            col = np.stack(
                [10 + 106 * light**2, 44 + 131 * light, 145 + 123 * light], axis=-1
            )
            a = np.where((z >= 0)[..., None], col, a)
    return Image.fromarray(a.clip(0, 255).astype("uint8"))


def bar(im, system, bot):
    d = ImageDraw.Draw(im, "RGBA")
    if system == "xp":
        im.paste(gradient(1280, 42, "#438ef8", "#1545bd"), (0, 678))
        d.rounded_rectangle((-11, 678, 94, 725), 13, "#329334", "#9bd575", 2)
        flag(d, 9, 690, 12)
        label(d, 40, 699, "开始", 21, "white")
        d.rectangle((1116, 679, 1280, 720), "#148ae1", "#86d0ff")
        start, step = 133, 74
    else:
        start, step = (581, 60) if system == "win11" else (93, 60)
        d.rectangle((0, 678, 1280, 720), "#e6f0fc" if system == "win11" else "#151923")
        for j in range(4):
            x = start - 71 + j % 2 * 13
            y = 688 + j // 2 * 13
            d.rectangle(
                (x, y, x + 10, y + 10), "#1575e9" if system == "win11" else "white"
            )
    for i in range(4):
        x = start + step * i
        if system == "xp":
            d.rounded_rectangle((x - 33, 682, x + 33, 716), 3, "#2566cc", "#76b1ff")
        if i == 3:
            if bot == "chatgpt":
                d.rounded_rectangle((x - 15, 684, x + 15, 714), 7, "#191919")
            stamp(im, bot, x - 12, 687, 24)
        elif i == 2:
            d.rectangle((x - 14, 688, x, 696), "#e59027")
            d.rectangle((x - 14, 692, x + 14, 709), "#ffd051")
        else:
            d.ellipse((x - 14, 685, x + 14, 713), ["#148be0", "#1db49b"][i])
            label(d, x, 698, ["e", "···"][i], 22, "white", "mm")
    label(d, 1080, 699, "中", 15, "#243957" if system == "win11" else "white", "mm")


def chrome(im, x, y, w, h, title, system):
    if system == "win7":
        from stage import framewin

        return framewin(im, x, y, w, h, title)
    d = ImageDraw.Draw(im, "RGBA")
    xp = system == "xp"
    r = {"xp": 9, "win10": 0, "win11": 11}[system]
    for i in range(11, 0, -1):
        d.rounded_rectangle(
            (x - i, y + 4 - i, x + w + i, y + h + i + 4), r + i, (0, 9, 43, 9)
        )
    d.rounded_rectangle(
        (x, y, x + w, y + h), r, "#074ee2" if xp else "#f8f9fc", "#647d9c"
    )
    if xp:
        im.paste(gradient(w - 6, 36, "#2582ff", "#0740dc"), (x + 3, y + 3))
        d.line((x + 8, y + 2, x + w - 8, y + 2), "#a6caff", 2)
    label(d, x + 16, y + 20, title, 18, "white" if xp else "#192332")
    for j, s in enumerate(["×", "□", "−"]):
        u = x + w - 22 - j * (32 if xp else 46)
        if xp:
            d.rounded_rectangle(
                (u - 14, y + 6, u + 13, y + 33),
                4,
                "#dd4625" if not j else "#417bf2",
                "white",
            )
        label(d, u, y + 19, s, 21, "white" if xp else "#253043", "mm")
    d.rectangle(
        (x + 7, y + 39, x + w - 7, y + h - 7), "white", "#91a5c6" if xp else "#e7e8ef"
    )


def conversation(im, bot, model, h, visible, draft):
    from stage import text, fileline

    name, _, paper, fg, dim, box, bubble, accent, highlight = BOTS[bot]
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((164, 87, 1116, 601), paper)
    stamp(im, bot, 191, 105, 30)
    text(d, 232, 120, name, 21, fg)
    text(d, 366, 120, h, 18, dim, 430)
    text(d, 1060, 120, model, 17, dim, 263, "rm")
    d.line([(1070, 117), (1076, 123), (1082, 117)], dim, 2)
    d.line((187, 150, 1094, 150), dim + "51")
    d.rounded_rectangle(
        (219, 482, 1061, 582),
        {"claude": 14, "chatgpt": 25, "gemini": 36}[bot],
        box,
        dim + "55",
    )
    text(
        d,
        243,
        510,
        draft
        or {
            "claude": "回复 Claude…",
            "chatgpt": "询问任何问题",
            "gemini": "问问 Gemini",
        }[bot],
        20,
        fg if draft else dim,
        753,
    )
    text(
        d,
        243,
        555,
        {
            "claude": "＋     附加文件",
            "chatgpt": "＋    使用工具",
            "gemini": "＋     工具       Deep Research",
        }[bot],
        16,
        dim,
    )
    d.rounded_rectangle(
        (976, 528, 1016, 568),
        10 if bot == "claude" else 20,
        "#ffffff" if bot == "chatgpt" else accent,
    )
    col = "#111111" if bot == "chatgpt" else "white"
    d.line((996, 558, 996, 538), col, 3)
    d.line([(987, 547), (996, 538), (1005, 547)], col, 3)
    for j, (action, s) in enumerate(visible[-4:]):
        y = 190 + j * 72
        if action == "附件":
            fileline(d, 240, y, s, bot == "chatgpt")
        elif action == "发送":
            w = min(681, font(21).getlength(s) + 50)
            d.rounded_rectangle((1044 - w, y - 26, 1044, y + 26), 16, bubble)
            text(d, 1017, y, s, 21, fg, 620, "rm")
        else:
            stamp(im, bot, 193, y - 14, 28)
            if action == "重点":
                d.rounded_rectangle((228, y - 23, 1053, y + 25), 6, highlight)
            text(d, 242, y, s, 22, fg, 795)


def app(im, k, h, visible):
    from stage import text

    d = ImageDraw.Draw(im, "RGBA")
    if k == "终端":
        d.rectangle((164, 87, 1116, 601), "#0c1017")
        for i, s in enumerate(
            ["Microsoft Windows  [命令提示符]", ""]
            + [s for a, s in visible[-9:]]
            + ["C:\\Users\\Chen>  _"]
        ):
            text(
                d,
                187,
                119 + i * 39,
                s,
                20,
                "#83ebbb" if s.startswith("C:") else "#dee4e9",
                899,
            )
        return
    if k == "表格":
        d.rectangle((164, 87, 1116, 132), "#207448")
        text(
            d,
            183,
            110,
            "文件      开始      插入      公式      数据      审阅      视图",
            17,
            "white",
        )
        d.rectangle((164, 133, 1116, 176), "#f2f5f4")
        text(d, 188, 154, "A1       │       fx       " + h, 18)
        for i in range(10):
            y = 177 + i * 39
            a, s = visible[-9:][i - 1] if 0 < i <= len(visible[-9:]) else ("", "")
            cells = s.split("；") if i else list("ABCD")
            d.rectangle(
                (164, y, 1116, y + 39),
                "#eff3f1" if not i else "#d9f2db" if a == "重点" else "white",
                "#c5d4cb",
            )
            if i:
                text(d, 187, y + 19, str(i), 16, "#557364", 36, "mm")
            for j in range(4):
                x = 211 + j * 226
                d.line((x, y, x, y + 39), "#c5d4cb")
                if j < len(cells):
                    text(d, x + 113, y + 19, cells[j], 18, "#244637", 208, "mm")
        text(d, 213, 583, "‹     ›       Sheet1       ＋", 16, "#207448")
        return
    mail = k == "邮件"
    d.rectangle((164, 87, 1116, 139), "#e8eff7")
    text(
        d,
        192,
        114,
        "写信       收信       通讯录       回复       转发       删除"
        if mail
        else "‹      ›       计算机      ›      我的文档      ›      " + h,
        18,
    )
    d.rectangle((164, 140, 362, 600), "#f4f7fc")
    for i, s in enumerate(
        ["收件箱", "星标邮件", "已发送", "草稿箱", "已删除"]
        if mail
        else ["收藏夹", "桌面", "下载", "最近访问", "文档", "计算机", "网络"]
    ):
        if i == (0 if mail else 4):
            d.rectangle((171, 159 + i * 46, 354, 196 + i * 46), "#d6e9fb")
        text(d, 194, 178 + i * 46, s, 18)
    text(d, 391, 174, h if mail else "名称", 21, w=650)
    d.line((382, 202, 1091, 202), "#d3dfeb")
    for i, (a, s) in enumerate(visible[-7:]):
        y = 234 + 50 * i
        if a == "重点":
            d.rectangle((381, y - 20, 1092, y + 21), "#dcefff")
        if not mail or a == "附件":
            ext = s.rsplit(".", 1)[-1].upper()[:3] if "." in s else "DOC"
            d.rounded_rectangle(
                (393, y - 15, 434, y + 15),
                3,
                {"PDF": "#cd4539", "ZIP": "#bc842d", "PY": "#3876bd"}.get(
                    ext, "#378676"
                ),
            )
            text(d, 414, y, ext, 13, "white", 38, "mm")
        text(d, 450 if not mail or a == "附件" else 394, y, s, 19, w=620)
