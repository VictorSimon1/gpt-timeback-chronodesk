from PIL import Image, ImageDraw
from render import gradient, label
from functools import lru_cache
import math, random


@lru_cache
def tree(seed, mode):
    r = random.Random(seed)
    im = Image.new("RGBA", (460, 600))
    d = ImageDraw.Draw(im)
    d.polygon([(212, 600), (225, 154), (246, 160), (244, 600)], "#43392f")
    for i in range(32):
        a = r.random() * 6.28
        x = 230 + math.cos(a) * r.uniform(25, 166)
        y = 203 + math.sin(a) * r.uniform(30, 143)
        d.line((230, 420, x, y), "#493d34", r.randint(3, 10))
    for i in range(315):
        a = r.random() * 6.28
        x = 224 + math.cos(a) * r.uniform(10, 168)
        y = 207 + math.sin(a) * r.uniform(10, 152)
        for j in range(12):
            xx = x + r.uniform(-35, 35)
            yy = y + r.uniform(-35, 35)
            rad = r.randint(3, 17)
            k = r.choice([0, 1, 1, 2]) if yy > 165 else r.choice([1, 2, 3, 4])
            d.ellipse(
                (xx, yy, xx + rad, yy + rad),
                [
                    ["#183939", "#235241", "#417741", "#74a53e", "#a5bb55"],
                    ["#112f32", "#21473f", "#28584e", "#426655", "#60905e"],
                    ["#071827", "#112838", "#142e3b", "#193646", "#294858"],
                    ["#34373a", "#46452c", "#6e602f", "#99722d", "#df9936"],
                ][mode][k],
            )
    return im


@lru_cache
def sky(m):
    return gradient(
        1050,
        460,
        *[
            ("#489ddc", "#fff6c8"),
            ("#345976", "#bed2d7"),
            ("#07152d", "#315976"),
            ("#925475", "#ffcb86"),
        ][m],
    )


def avenue(t, m, z0, turn):
    rain = m == 2
    im = sky(m).copy()
    d = ImageDraw.Draw(im, "RGBA")

    def p(x, y, z):
        a = x * math.cos(turn) - (z - z0) * math.sin(turn)
        b = max(0.4, x * math.sin(turn) + (z - z0) * math.cos(turn))
        return (round(525 + a * 560 / b), round(246 + (2.6 - y) * 560 / b))

    def face(xs, c):
        d.polygon([p(*v) for v in xs], c)

    d.rectangle((0, 246, 1050, 460), ["#839b47", "#425f4c", "#132739", "#826640"][m])
    for w, c in [
        (6, "#bcaf99"),
        (4.5, ["#777a79", "#657683", "#293747", "#896d60"][m]),
        (4.35, ["#878987", "#617485", "#253643", "#82685d"][m]),
    ]:
        face([(-w, 0, z0 + 0.5), (w, 0, z0 + 0.5), (w, 0, 150), (-w, 0, 150)], c)
    for z in range(90, int(z0), -4):
        face(
            [
                (-0.05, 0.01, z),
                (0.05, 0.01, z),
                (0.05, 0.01, z + 1.7),
                (-0.05, 0.01, z + 1.7),
            ],
            "#e8dca8",
        )
    for j in range(16):
        x0, y0 = p((j - 7) * 1.2, 0, 97)
        d.ellipse(
            (x0 - 17, y0 - 32, x0 + 13, y0),
            ["#47785a", "#21494b", "#17293a", "#79543f"][m],
        )
    for z in range(72, int(z0), -6):
        if m != 2:
            for j in range(5):
                face(
                    [
                        (-6, 0, z + j * 0.43),
                        (3, 0, z + 2.6 + j * 0.38),
                        (4, 0, z + 3.1 + j * 0.45),
                        (-6, 0, z + 0.48 + j * 0.46),
                    ],
                    (22, 51, 60, 38),
                )
    for z in [77, 53, 29, 5]:
        if z + 22 < z0:
            continue
        for s in [-1, 1]:
            if turn > 0.45 and s < 0:
                continue
            x = 12 * s

            def panel(y, h, a, b, c):
                face([(x, y, a), (x, h, a), (x, h, b), (x, y, b)], c)

            face(
                [(x, 0, z), (x, 14, z), (x * 2, 14, z), (x * 2, 0, z)],
                ["#aa6a50", "#654e4b", "#202634", "#ad6448"][m],
            )
            panel(0, 14, z, z + 22, ["#d8b98f", "#958783", "#34374a", "#d58c69"][m])
            for f in range(4):
                y = f * 3.4
                panel(y, y + 0.58, z, z + 22, "#874736" if m != 2 else "#1e2636")
                for j in range(8):
                    a = z + 0.7 + j * 2.65
                    panel(y + 1, y + 3, a, a + 1.8, "#f4dfbf" if m != 2 else "#69605e")
                    for l in [0, 0.86]:
                        panel(
                            y + 1.12,
                            y + 2.89,
                            a + 0.09 + l,
                            a + 0.85 + l,
                            "#ffcf78"
                            if m == 2 and (j + f) % 3
                            else ["#416078", "#394d61", "#162634", "#784c47"][m],
                        )
            panel(13.6, 14.3, z - 0.35, z + 22.35, "#43383a")
            if s == 1 and z == 29:
                panel(3, 6, 34, 36, "#106879")
                xx, yy = p(x, 4.5, 35)
                if 0 < xx < 1050:
                    label(d, xx, yy, "17", min(52, int(880 / (36 - z0))), "white", "mm")
    for z in range(77, int(z0 + 1), -6):
        for s in (-1, 1):
            x, y = p(5.95 * s, 0, z)
            if -450 < x < 1500:
                h = min(900, int((y - 246) * 3.9))
                if h > 5:
                    spr = tree(z % 5, m).resize(
                        (int(h * 0.91), h), Image.Resampling.BILINEAR
                    )
                    im.paste(spr, (x - spr.width // 2, y - h), spr)
            if z % 12 == 5:
                xx, yy = p(5 * s, 0, z)
                a, b = p(5 * s, 5, z)
                r = max(2, int((yy - b) * 0.045))
                d.line((xx, yy, a, b), "#27353d", max(1, r // 2))
                if m == 2:
                    for k in [6, 4, 2]:
                        d.ellipse(
                            (a - k * r, b - k * r, a + k * r, b + k * r),
                            (255, 184, 67, 32),
                        )
                    d.ellipse((xx - r, yy - r, xx + r, yy + 6 * r), (255, 196, 95, 85))
                d.ellipse((a - r, b - r, a + r, b + r), "#fff4cc")
    if rain:
        rng = random.Random(3)
        for i in range(600):
            v = rng.uniform(500, 1000)
            x = (rng.random() * 1100 - t * 120) % 1100
            y = (rng.random() * 490 + t * v) % 490
            d.line((x, y, x - 2, y + v / 65), (212, 237, 255, 90))
        for i in range(80):
            x = rng.randrange(1050)
            y = rng.randint(300, 460)
            r = ((t + rng.random()) * 23) % 11
            d.ellipse(
                (x - r, y - r / 4, x + r, y + r / 4),
                outline=(210, 232, 255, int(120 - r * 10)),
            )
    return im


from PIL import ImageFilter
import numpy as np


@lru_cache
def mask():
    y, x = np.ogrid[:460, :1050]
    return Image.fromarray(
        np.clip(((x - 525) ** 2 / 525**2 + (y - 230) ** 2 / 230**2) * 34, 0, 97).astype(
            "uint8"
        )
    )


def view(t, replay):
    z = 12 + 3.1 * t if not replay else 19 + 2 * t
    angle = 0.045 * math.sin(t) if not replay else 0.56 + 0.18 * math.sin(t * 0.96)
    k = min(1, max(0, (t - 1.05) * 1.8)) if not replay else 0
    k = k * k * (3 - 2 * k)
    im = avenue(t, 3 if replay else 0, z, angle) if k < 1 else None
    if k > 0:
        storm = avenue(t, 2, z, angle)
        im = storm if k >= 1 else Image.blend(im, storm, k)
    bloom = im.filter(ImageFilter.GaussianBlur(5))
    im = Image.blend(im, bloom, 0.14)
    im.paste((6, 18, 29), (0, 0, 1050, 460), mask())
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((23, 20, 270, 59), 6, (7, 23, 37, 180))
    label(
        d,
        39,
        39,
        "榕川大学    /    " + ("学生公寓 17 栋" if replay else "南门大道"),
        18,
        "#ffffff",
    )
    d.rounded_rectangle((788, 391, 1024, 433), 5, (7, 23, 37, 185))
    label(d, 806, 412, "R   降雨     T   切换时间", 18, "#b8ffff" if k else "white")
    return im.resize((1280, 528), Image.Resampling.LANCZOS)
