from base import *
import base
from PIL import ImageEnhance
import glob

cues = json.loads(Path("cues.json").read_text())
from avenue import view


def cursor3(d, x, y):
    d.polygon(
        [
            (x, y),
            (x, y + 34),
            (x + 9, y + 26),
            (x + 17, y + 42),
            (x + 24, y + 38),
            (x + 16, y + 22),
            (x + 30, y + 22),
        ],
        white,
        ink,
        2,
    )


def opening(t):
    im = Image.new("RGB", (1280, 720), "#090f15")
    d = ImageDraw.Draw(im, "RGBA")
    if t < 3.61:
        im.paste(
            bg.crop((0, 189, 500, 393)).resize((1280, 524), Image.Resampling.LANCZOS),
            (0, 92),
        )
        d.rectangle((0, 92, 1280, 616), (0, 55, 95, 23))
        d.rounded_rectangle((240, 133, 479, 402), 10, (175, 230, 255, 70), "#b8e4fa", 2)
        label(d, 825, 294, "2013", 117, white, "mm", 1)
        text(d, 988, 324, "年", 43, white)
        d.line((674, 378, 1040, 378), "#d4f1ff", 2)
        label(d, 858, 447, "大一新生    陈默", 36, white, "mm", 1)
        cursor3(d, int(368 + 220 * max(0, 1 - t * 2) ** 2), 261)
    elif t < 9.45:
        d.rectangle((0, 92, 1280, 616), "#1c1c1e")
        text(d, 78, 155, "孪生素数猜想，我没能证明。", 37, white)
        text(d, 78, 237, "不过，按你说的，我把上界往下挪了一点。", 37, white)
        text(d, 77, 358, "4680    →    186", 93, mint)
        d.rounded_rectangle((77, 463, 1189, 583), 13, "#2a2b2d", "#424447")
        d.rounded_rectangle((100, 486, 181, 561), 8, "#b52940")
        text(d, 109, 523, "PDF", 29, white)
        text(d, 207, 503, "素数间隔的一个新上界.pdf", 31, white)
        text(d, 207, 550, "38 页    ·    证明草稿，待核查", 24, muted)
        cursor3(
            d,
            *pointer(
                [
                    (4, 921, 532, ""),
                    (5.7, 835, 509, ""),
                    (7.5, 557, 351, ""),
                    (9, 611, 372, ""),
                ],
                t,
            ),
        )
    elif t < 12.42:
        im.paste(view(t - 9.45, False), (0, 92))
    elif t < 20.07:
        d.rectangle((0, 92, 1280, 616), "#fff")
        off = int(min(1, max(0, (t - 15.28) / 0.66)) * 414)
        if off < 414:
            text(d, 176, 192 - off, "发表数学论文有稿费吗？_百度知道", 41, "#132d94")
            d.line((176, 220 - off, 855, 220 - off), "#132d94", 2)
            text(
                d, 177, 292 - off, "满意回答                  2012-11-19", 26, "#377659"
            )
            text(d, 175, 383 - off, "我那篇一分稿费没拿着，", 40)
            if 14.42 < t < 15.4:
                d.rectangle((215, 438 - off, 297, 492 - off), "#3a8bdb")
            text(d, 175, 466 - off, "还倒贴了三百块版面费。", 40)
        y = 702 - off
        text(d, 92, y, "千禧年七大数学难题", 42, "#162d83")
        if t > 18:
            d.rectangle(
                (537, y - 27, 537 + int(164 * min(1, (t - 18) * 1.9)), y + 27),
                "#3b85ce",
            )
        text(d, 537, y, "每题悬赏", 40, white if t > 18.5 else "#162d83")
        text(d, 742, y, "100 万美元", 44, "#b92528")
        text(d, 93, y + 111, "2000 年，克雷数学研究所公布了七个数学难题。", 31)
        text(
            d,
            93,
            y + 187,
            "科学探索      ·      数学天地        2013-04-17",
            23,
            "#377659",
        )
        cursor3(
            d,
            *pointer(
                [
                    (12.5, 575, 321, ""),
                    (14.7, 295, 478, ""),
                    (16.6, 920, 304, ""),
                    (18, 542, 292, "drag"),
                    (18.6, 701, 292, ""),
                    (19.8, 868, 327, ""),
                ],
                t,
            ),
        )
    elif t < 23.28:
        d.rectangle((0, 92, 1280, 616), "#1c1c1e")
        dy = int(min(1, max(0, (t - 20.62) / 0.66)) * 282)
        for j, v in enumerate(
            [
                "黎曼猜想",
                "P 与 NP 问题",
                "纳维–斯托克斯方程",
                "杨–米尔斯存在性与质量间隙",
                "霍奇猜想",
                "BSD 猜想",
            ]
        ):
            y = 209 + 65 * j - dy
            text(d, 178, y, "›   " + v, 30, white)
            text(
                d,
                957,
                y,
                str(int([1539, 570, 902, 427, 387, 500][j] + (t - 20) * 61)),
                28,
                mint,
            )
        text(d, 634, 142 - dy, "6 个研究组     ·     运行中", 24, white)
        text(d, 935, 142 - dy, f"{int(4360 + (t - 20) * 366):,}", 32, mint)
        d.rounded_rectangle((762, 673 - dy, 1137, 746 - dy), 28, "#393939")
        text(d, 795, 709 - dy, "我是让你挑一道。", 33, white)
        if t > 21.5:
            text(d, 189, 847 - dy, "我在挑。", 39, white)
    else:
        im = gradient(1280, 720, "#080e15", "#143049")
        d = ImageDraw.Draw(im, "RGBA")
        label(d, 640, 311, "第    3    集", 67, white, "mm")
        label(d, 640, 428, "2013 年 10 月 14 日    19:26", 29, "#c0d0dd", "mm")
        for x in [276, 830]:
            d.line((x, 309, x + 170, 309), "#69869b", 2)
        return im
    d.rectangle((0, 0, 1280, 91), "#0b1016")
    d.rectangle((0, 616, 1280, 720), "#0b1016")
    text(d, 52, 44, "◀◀", 23, mint)
    text(d, 118, 44, "前情提要", 31, white)
    d.line((302, 45, 1227, 45), "#394455", 3)
    d.line((302, 45, 302 + int(t / 23.28 * 925), 45), mint, 4)
    return im


def block(im, t, heading, lines):
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((225, 141, 1086, 476), "#1d1e20")
    text(d, 278, 174, heading, 23, mint)
    for j, v in enumerate(lines):
        if not v:
            continue
        text(d, 281, 233 + j * 57, v, 21, white, 752)


def actual(t):
    if t < 25:
        im = opening(t)
    else:
        u = t
        for a, b, n in [
            (103, 106, 101),
            (112, 113, 113),
            (150.7, 152, 152),
            (205.5, 207, 207),
            (220, 225, 217),
            (224.4, 225, 225),
            (236.6, 244, 244),
            (344.5, 347, 347),
            (352.6, 353, 353),
            (588.4, 590, 590),
            (609, 611, 608),
            (656, 658, 658),
            (671, 672, 672),
        ]:
            if a <= t < b:
                u = n
        im = render(u)
        d = ImageDraw.Draw(im, "RGBA")
        if 47.3 <= t < 51.7:
            framewin(im, 330, 112, 651, 418, "Windows 任务管理器")
            text(
                d,
                357,
                183,
                "应用程序      进程      服务      性能      联网      用户",
                18,
            )
            text(d, 369, 235, "CPU 使用率", 19)
            d.rectangle((375, 269, 507, 435), "#061615")
            for i in range(11):
                d.rectangle(
                    (390, 411 - i * 12, 491, 417 - i * 12),
                    "#81e880" if i < 1 else "#194220",
                )
            text(d, 414, 464, "3%", 26)
            text(d, 537, 235, "CPU 使用记录", 19)
            d.rectangle((538, 269, 932, 435), "#09180d")
            for j in range(10):
                d.line((538, 270 + j * 18, 932, 270 + j * 18), "#18572a")
            for j in range(21):
                d.line((538 + j * 19, 269, 538 + j * 19, 435), "#18572a")
            d.line(
                [
                    (539 + i * 4, 424 - int(4 * abs(math.sin(i * 73 + int(t * 2)))))
                    for i in range(98)
                ],
                "#5ded65",
                2,
            )
            text(d, 563, 469, "进程数  47        物理内存  32%", 17)
        if 104.9 < t < 107.4:
            im = Image.new("RGB", (1280, 720), "black")
        if 157 <= t < 159.7:
            im = render(210)
            ImageDraw.Draw(im).rectangle((396, 0, 868, 48), "#074690")
        if 207 <= t < 220:
            d.rectangle((225, 206, 1075, 587), "white")
            label(d, 640, 240, "摘    要", 30, ink, "mm")
            for j, v in enumerate(
                [
                    "本文研究三维不可压缩纳维–斯托克斯方程的整体正则性问题。",
                    "在全空间和三维平坦环面上，分别构造光滑无散初值与外力，",
                    "使局部光滑解在有限时间内失去正则性。",
                    "由此证明了（C）与（D）两个命题。",
                    "上述构造依赖非零外力，尚不能确定无外力情形。",
                ]
            ):
                if j == 3 and t > 209:
                    d.rectangle((331, 416, 471, 449), "#c2dffa")
                text(d, 241, 294 + 46 * j, v, 23, ink, 789)
            text(d, 241, 552, "1    引言与基本记号", 24)
            cursor3(d, 501, 434)
        if 226 <= t < 236:
            d.rectangle((202, 292, 1080, 350), "white")
            text(d, 237, 321, "We ask for a proof of", 23)
            if t > 228.2:
                d.rectangle((472, 302, 520, 339), "#b6dbff")
            text(d, 475, 321, "one", 23)
            text(d, 529, 321, "of the following statements.", 23)
            cursor3(d, 497, 332)
        if 444.7 <= t < 472:
            d.rectangle((370, 282, 514, 313), (53, 125, 213, 110))
        if 535 <= t < 541:
            text(d, 280, 455, "进度记录    /    11 月 9 日    22:36", 17, muted)
        if 573 <= t < 576.6:
            im = render(247)
            im = ImageEnhance.Color(im).enhance(0.18)
            ImageDraw.Draw(im, "RGBA").rectangle((0, 0, 1280, 720), (0, 10, 20, 62))
            label(
                ImageDraw.Draw(im),
                640,
                92,
                "10 月 19 日    ·    那通电话",
                24,
                white,
                "mm",
                1,
            )
        if 497 <= t < 535:
            d = ImageDraw.Draw(im, "RGBA")
            d.rounded_rectangle((985, 49, 1226, 94), 6, (0, 0, 0, 160))
            text(
                d,
                1011,
                71,
                "10 月 26 日" if t < 507 else "11 月 3 日" if t < 520 else "11 月 8 日",
                22,
                white,
            )
        if 612 < t < 614.65:
            d.rectangle((127, 54, 895, 85), "#afd5ed")
            text(d, 137, 70, "榕川大学   -   Windows Internet Explorer", 19)
            d.rectangle((127, 90, 1152, 141), "#edf4fb")
            text(d, 146, 115, "‹    ›           D:  /  榕川大学  /  榕川大学.html", 19)
            im.paste(
                view(t - 612, True).resize((1042, 459)),
                (119, 142),
            )
        if 614.65 <= t < 617.5:
            im = ImageEnhance.Color(render(48.4)).enhance(0.25)
            block(
                im,
                t,
                "10 月 9 日     /     执行记录",
                [
                    "IE 10 不支持 WebGL。",
                    "已切换到 CPU 渲染。",
                    "自制 3D 渲染引擎      测试通过",
                    "榕川大学.html         611 KB",
                ],
            )
        if 534.9 <= t < 535.3:
            pass
        if 620 <= t < 623.7:
            d.rectangle((198, 290, 1120, 319), "#dceafa")
            text(d, 233, 304, "    return M(X, Y, Z);", 19, blue)
        if 671 <= t < 685.7:
            d = ImageDraw.Draw(im, "RGBA")
            if 675 < t < 681:
                d.line((392, 247, 474, 247), "#3596d0", 3)
        if t >= 686:
            im = Image.new("RGB", (1280, 720), "black")
            label(ImageDraw.Draw(im), 640, 359, "下 集 待 续", 49, white, "mm")
    d = ImageDraw.Draw(im, "RGBA")
    if 494 <= t < 535:
        from study import lesson

        im = lesson(t)
        d = ImageDraw.Draw(im, "RGBA")
    if 25 <= t < 686:
        label(d, 1188, 14, "架空剧情  ·  AI 配音", 14, white, "mm", 1)
    for a, b, s in cues:
        if a <= t < b:
            label(
                d,
                640,
                661 if t < 25 else 666,
                s,
                min(32, 1124 // len(s)),
                white,
                "mm",
                2 if t < 25 else 3,
            )
            break
    return im


def check():
    for n, times in enumerate(
        [
            [1, 5, 10, 13, 18, 22, 24, 26, 49, 67, 84, 93],
            [113, 145, 158, 210, 230, 319, 354, 447, 543, 575, 621, 684],
        ]
    ):
        g = Image.new("RGB", (1200, 900))
        for j, t in enumerate(times):
            g.paste(actual(t).resize((400, 225)), (400 * (j % 3), 225 * (j // 3)))
        g.save(f"检查{n}.jpg", quality=92)


if __name__ == "__main__":
    check()
