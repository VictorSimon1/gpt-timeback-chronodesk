from pathlib import Path
import os, sys, json, math, subprocess, bisect, random

os.chdir(Path(__file__).parent)

from pilot import *
from render import font
from aero import formula
from PIL import ImageOps, ImageFilter
from functools import lru_cache
import calendar

D = 688
shots = [l.split("|") for l in Path("镜头.txt").read_text().splitlines()]
starts = [int(s[0]) for s in shots] + [D]
bg = desktop()
d = ImageDraw.Draw(bg)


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


qqicon(d, 28, 337)
label(d, 53, 405, "腾讯QQ", 16, "white", "mm", 1)
d.rectangle((32, 138, 72, 171), "#c8e4f4")
d.line((42, 142, 48, 159, 64, 146), "#2475a4", 4)
for y, n in [(456, "文件夹"), (551, "学习资料")]:
    folder(d, 53, y, n)
for j, c in enumerate(["#cc3634", "#285997", "#e5ab2d"]):
    x = 326 + j * 60
    d.rounded_rectangle((x, 683, x + 34, 715), 4, c)
    text(d, x + 3, 699, ["PDF", " W", " 文"][j], 14, white)
events = []
typing = []
pings = []


def ev(t, x, y, kind="click"):
    events.append((t, x, y, kind))


def timing(i, j):
    t = starts[i]
    a = shots[i]
    n = len(a) - 3
    schedule = {
        56: [57.1, 58.7, 60.3, 63.7, 64.7],
        41: [41, 41, 41, 53, 54.3],
        70: [72, 72.65, 73.3],
        87: [87, 87, 92, 92.7],
        119: [119, 124, 125, 127],
        140: [140, 140, 140, 140, 145.5],
        152: [152, 152, 156, 161, 163.3],
        166: [166, 166, 170, 171],
        193: [193, 193, 193, 196],
        266: [266, 266, 269, 273],
        276: [276, 277, 282, 284],
        290: [290, 292, 294, 298],
        317: [317, 317, 317, 317, 322],
        327: [327, 328, 331],
        335: [335, 336, 337, 342],
        353: [353, 353, 354],
        375: [375, 375, 378, 379],
        383: [383, 383.6, 386, 387],
        388: [388, 388, 390, 391],
        418: [421, 422, 426, 429],
        439: [439, 440, 442],
        472: [480.4, 481.3, 482, 483],
        582: [582, 589.6],
        607: [607, 607, 607],
        658: [658, 658.8],
        672: [672, 673, 682],
    }
    if t in schedule:
        return schedule[t][j]
    if a[1] not in ["AI", "QQ"] or t in (244, 637):
        return t
    if t == 672:
        return [672, 674, 682][j]
    if t == 582:
        return [582, 585.5, 588][j]
    if t == 658:
        return [658, 661, 668][j]
    if t == 564:
        return [567, 570, 575, 579][j]
    if t == 193:
        return [193, 193, 196, 199][j]
    if t == 177:
        return [181, 184, 188, 191][j]
    if t == 394:
        return [394, 396, 400, 403, 406][j]
    if t == 624:
        return [628, 633][j]
    if t == 646:
        return [646, 646, 651, 655][j]
    if t == 0:
        return [0, 2, 4, 6, 9][j]
    if j == 0 and not a[3].startswith(">"):
        return t
    return t + (starts[i + 1] - t) * (j + 0.72) / (n + 0.36)


for i, (_, k, h, *rows) in enumerate(shots):
    a, b = starts[i : i + 2]
    x, y = {
        "QQ": (162, 698),
        "AI": (277, 699),
        "进度": (277, 699),
        "学习": (277, 699),
        "文档": (346, 696),
        "网页": (91, 697),
        "文件": (454, 698),
        "日期": (91, 699),
    }.get(k, (587, 425))
    ev(
        a,
        x,
        y,
        ""
        if k in ["转场", "黑", "关机", "来电"] or i == 0 or k == shots[i - 1][1]
        else "click",
    )
    if k in ["AI", "QQ"]:
        for j, line in enumerate(rows):
            at = timing(i, j)
            if line.startswith(">") and at > a and a != 582:
                begin = max(
                    a + 0.1,
                    at - min(2.8, (at - timing(i, j - 1) if j else at - a) * 0.82),
                )
                typing.append((begin, at, line[1:]))
                ev(begin, 395, 523, "")
                ev(
                    at,
                    968 if k == "AI" else 953,
                    539 if k == "AI" else 565,
                    "click" if at != 682 else "",
                )
            elif k == "QQ" and at > a:
                pings.append(at)
            elif k == "AI":
                ev(at + 0.25, 391, 182 + j * 59, "")
    else:
        ev(a + (b - a) * 0.43, 483, 252, "")
        ev(b - 1.25, 794, 415, "")
for a, x, y, c in [
    (35, 507, 326, "click"),
    (83, 1198, 704, "click"),
    (87, 939, 489, ""),
    (100, 32, 696, "click"),
    (152, 326, 212, ""),
    (195, 385, 287, "drag"),
    (196, 505, 489, "drop"),
    (206.8, 567, 389, "click"),
    (229, 339, 317, "drag"),
    (233, 666, 317, "drop"),
    (286, 882, 255, "click"),
    (310, 420, 240, "drag"),
    (314, 571, 240, "drop"),
    (357, 912, 133, "click"),
    (395, 454, 295, ""),
    (541, 658, 228, "click"),
    (580.6, 320, 205, "drag"),
    (585.5, 320, 205, "drop"),
    (596.8, 470, 300, "click"),
    (681, 387, 500, ""),
    (684.6, 281, 490, ""),
]:
    ev(a, x, y, c)
events.sort()
pings += [
    112,
    151,
    177,
    202,
    203,
    204,
    205,
    276,
    327,
    335,
    394,
    535,
    564,
    646,
    658,
    672,
]


def draft(t):
    for a, b, s in typing:
        if a <= t < b:
            return s[: int(len(s) * (t - a) / (b - a))] + "|"
    return ""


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


def qq(im, i, t, x=184, y=59, back=False):
    _, _, title, *rows = shots[i]
    w = 865
    h = 544
    framewin(im, x, y, w, h, "")
    im.paste(gradient(w - 12, 100, "#65c5ef", "#d6f2ff"), (x + 6, y + 5))
    d = ImageDraw.Draw(im, "RGBA")
    avatar(d, x + 16, y + 12, title)
    text(d, x + 76, y + 24, title, 21)
    text(
        d,
        x + 77,
        y + 48,
        "在线   |   榕川大学   ·   " + ("计算机系" if "王" in title else "数学系"),
        14,
        "#365d70",
    )
    text(
        d,
        x + 22,
        y + 83,
        "视频通话        语音       发送文件       远程协助       消息记录",
        17,
        "#154465",
    )
    text(d, x + 753, y + 18, "—     □      ×", 18, blue)
    for j, s in enumerate(rows):
        at = timing(i, j)
        if at > t:
            break
        if (starts[i] == 672 and j == 2) or (starts[i] == 582 and j == 1):
            break
        me = s.startswith(">")
        v = s.lstrip(">")
        who = (
            ("王老师" if starts[i] == 624 else "周老师" if starts[i] == 646 else "陈默")
            if me
            else title.split("（")[0].split("  ")[0]
        )
        yy = y + 123 + j * (54 if len(rows) > 4 else 66)
        text(
            d,
            x + 29,
            yy,
            who + "    " + clock(at)[1],
            15,
            "#008264" if me else "#166392",
        )
        if v.startswith("@"):
            if "添加好友" in v:
                avatar(d, x + 65, yy + 8, v)
                text(d, x + 130, yy + 27, v[1:], 18, blue)
            else:
                fileline(d, x + 64, yy + 29, v[1:])
        else:
            text(d, x + 63, yy + 27, v, 21, ink, 767)
    d.rectangle((x + 8, y + 394, x + w - 8, y + 428), "#e4f4fc")
    text(
        d,
        x + 28,
        y + 412,
        "A     表情      截图       发送图片         消息记录",
        16,
        blue,
    )
    text(d, x + 27, y + 510, "Enter 发送", 14, "#8ea3ae")
    for l, c in [(w - 202, "关闭(C)"), (w - 107, "发送(S)")]:
        d.rounded_rectangle(
            (x + l, y + 490, x + l + 84, y + 525), 3, "#eaf4fa", "#849ead"
        )
        text(d, x + l + 10, y + 508, c, 16)
    if back:
        return
    v = draft(t)
    if 682 <= t < 685:
        v = "王老师刚才"
    if 684 <= t < 685:
        d.rectangle((x + 22, y + 439, x + 139, y + 472), "#1964aa")
    text(d, x + 23, y + 455, v, 22, white if 684 <= t < 685 else ink)
    if 286 <= t < 289:
        framewin(im, 620, 249, 340, 166, "添加好友")
        avatar(d, 642, 302, "许")
        text(d, 708, 322, "许微亮   ·   数论研究组", 18)
        button(d, 786, 379, "发送申请")


def clock(t):
    for a, day, hms in marks:
        if t >= a:
            v = datetime.strptime(
                "2013/" + day + " " + hms, "%Y/%m/%d %H:%M:%S"
            ) + timedelta(seconds=t - a)
            return v.strftime("%Y/%m/%d"), v.strftime("%H:%M:%S")


marks = [
    (658, "11/13", "12:08:11"),
    (604, "11/13", "11:41:43"),
    (535, "11/09", "22:35:30"),
    (520, "11/08", "20:24:13"),
    (507, "11/03", "21:14:51"),
    (495, "10/26", "19:33:35"),
    (484, "10/25", "18:40:20"),
    (394, "10/24", "20:57:08"),
    (323, "10/24", "07:12:01"),
    (302, "10/23", "21:25:01"),
    (276, "10/19", "15:20:50"),
    (148, "10/19", "09:10:10"),
    (136, "10/15", "21:08:00"),
    (108, "10/15", "08:05:15"),
    (97, "10/14", "23:24:00"),
    (0, "10/14", "19:25:36"),
]


def chat(im, i, t):
    _, k, h, *rows = shots[i]
    framewin(im, 157, 42, 966, 568, "ChatGPT")
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((165, 81, 1115, 602), "#1d1e20")
    d.rectangle((165, 81, 215, 602), "#171719")
    for j in range(4):
        y = 110 + j * 52
        if j == 2:
            d.ellipse((181, y - 9, 195, y + 5), outline=muted, width=2)
            d.line((195, y + 5, 201, y + 11), muted, 2)
        else:
            d.rounded_rectangle((179, y - 8, 200, y + 9), 3, outline=muted)
    text(d, 236, 107, h, 18, white)
    text(d, 974, 106, "···       分享", 17, muted)
    if k == "学习":
        text(d, 291, 172, rows[0], 23, white)
        text(d, 291, 218, rows[1], 21, muted)
        if i and t - starts[i] > 2:
            if starts[i] == 484:
                d.line((300, 376, 945, 376), muted, 2)
                d.line((600, 254, 600, 401), muted, 2)
                d.line((335, 370, 600, 370), mint, 4)
                d.line((600, 280, 917, 280), mint, 4)
                d.ellipse((595, 365, 605, 375), mint)
                d.ellipse((595, 275, 605, 285), "#1d1e20", mint, 2)
            elif starts[i] == 495:
                for x, w, ht in [(330, 180, 102), (595, 337, 51)]:
                    d.polygon(
                        [(x, 377), (x + w // 2, 377 - ht), (x + w, 377)],
                        (92, 171, 222, 65),
                        outline="#96d4f5",
                        width=2,
                    )
                    text(d, x + w - 7, 395, "L" if w < 220 else "2L", 17, white)
            elif starts[i] == 520:
                for n in range(1, 101):
                    x = 293 + (n - 1) * 7
                    ok = all(n % q for q in (2, 3, 5))
                    if n < (t - 522) * 18:
                        d.line(
                            (x, 330, x, 286 if ok else 311),
                            mint if ok else "#676d71",
                            4,
                        )
                text(
                    d,
                    293,
                    360,
                    "1                         30                         60                       90",
                    17,
                    muted,
                )
            else:
                s = (
                    r"\int_{-\infty}^{+\infty}\frac{dx}{1+x^2}=-2\pi i\cdot\frac{1}{-2i}=\pi"
                    if starts[i] == 507
                    else r"f(x)=\frac{1}{1+x}+\frac{1}{x-1}"
                )
                f = ImageOps.invert(formula(s, 24).convert("L"))
                im.paste("#fafafa", (340, 283, 340 + f.width, 283 + f.height), f)
        if t - starts[i] > 5:
            text(d, 291, 427, rows[2][1:], 22, mint)
        if t - starts[i] > 8:
            text(d, 291, 477, rows[3], 20, white)
    else:
        for j, s in enumerate(rows):
            at = timing(i, j)
            if t < at:
                break
            y = 173 + j * 62
            if s.startswith(">"):
                v = s[1:]
                w = min(681, int(font(21).getlength(v)))
                d.rounded_rectangle((983 - w, y - 23, 1026, y + 23), 17, "#343538")
                text(d, 1004 - w, y, v, 21, white, 681)
            elif s.startswith("@"):
                fileline(d, 275, y, s[1:], True)
            else:
                v = s.lstrip("#")
                if k == "AI" and at > starts[i]:
                    v = part3(v, t, at, min(1.45, (starts[i + 1] - at) * 0.72))
                if s.startswith("#"):
                    d.rounded_rectangle((265, y - 25, 1030, y + 25), 6, "#22312f")
                text(
                    d,
                    282,
                    y,
                    v,
                    32 if i == 0 and j == 3 else 22,
                    mint if s.startswith("#") else white,
                    743,
                )
                if k == "进度" and j and t < at + 3:
                    d.ellipse((1004, y - 4, 1012, y + 4), mint)
    d.rounded_rectangle((263, 487, 1046, 583), 22, "#2c2d30", "#424445")
    text(d, 287, 514, draft(t) or "输入消息…", 20, white if draft(t) else muted, 710)
    text(d, 287, 556, "＋    使用工具", 16, muted)
    text(d, 767, 556, "GPT-6.3 Astra     高", 17, muted)
    d.ellipse((966, 534, 1000, 568), "#f4f4f4")
    text(d, 975, 550, "↑", 20)


def part3(v, t, at, dur):
    return v[: int(len(v) * min(1, (t - at) / dur))]


def paper(im, d, i, t):
    _, k, h, *rows = shots[i]
    web = k in ("日期", "网页")
    file = k == "文件"
    framewin(
        im,
        118,
        49,
        1044,
        564,
        "Windows 资源管理器"
        if file
        else "Windows Internet Explorer"
        if web
        else "Notepad++   -   campus.html"
        if k == "代码"
        else h + "   -   Adobe Reader",
    )
    d.rectangle((127, 91, 1153, 133), "#f0f3f6")
    text(
        d,
        150,
        110,
        "‹     ›       http://math.rcu.edu.cn/preprints/2013/186.htm"
        if web
        else "组织      打开        新建文件夹"
        if file
        else "文件    编辑    查看    工具    窗口    帮助                2  /  6         –     125%     +",
        17,
    )
    if file:
        d.rectangle((128, 135, 310, 604), "#e7f0f8")
        for j, v in enumerate(
            ["收藏夹", "桌面", "下载", "最近访问的位置", "库", "文档", "计算机"]
        ):
            text(d, 151, 170 + j * 43, v, 18, blue)
        text(
            d,
            346,
            155,
            "名称                                               修改日期                     类型            大小",
            16,
            blue,
        )
        for j, v in enumerate(rows):
            y = 205 + j * 65
            if not j:
                d.rectangle((318, y - 27, 1146, y + 27), "#cce6fd")
            fileline(d, 334, y, v)
            text(
                d,
                720,
                y,
                ("2013/11/09" if t > 500 and not j else "2013/10/19")
                + "          PDF 文件       "
                + ("3.28 MB" if not j else "306 KB"),
                17,
            )
        return
    if k == "代码":
        d.rectangle((127, 134, 210, 604), "#efefef")
        idx = int((t - 609) * 4)
        for j in range(17):
            y = 150 + j * 27
            text(d, 157, y, str(73 + j + idx), 17, "#868686")
            text(d, 231, y, rows[(j + idx) % len(rows)], 19, "#305588")
        return
    if web:
        d.rectangle((126, 134, 1153, 176), "#143d55")
        text(
            d,
            168,
            155,
            "榕川大学    数学系                                        学术研究    /    预印本    /    2013",
            18,
            white,
        )
    else:
        d.rectangle((127, 135, 1153, 604), "#939596")
        d.rectangle((186, 141, 1092, 604), "white")
    text(d, 640, 204, h, 30, ink, 845, "mm")
    for j, s in enumerate(rows):
        y = 258 + j * 63
        if s.startswith("#") or (225 <= t < 237 and j == 1 and t >= 229):
            d.rectangle(
                (
                    235,
                    y - 20,
                    235 + int(720 * min(1, (t - 229) / 4) if j == 1 else 365),
                    y + 20,
                ),
                "#cde8ff",
            )
        if web and j == 0 and 310 <= t < 318:
            d.rectangle(
                (245, y - 18, 245 + min(118, int((t - 310) * 34)), y + 16), "#acd7f9"
            )
        text(d, 248, y, s.lstrip("#"), 23, "#16638b" if s.startswith("#") else ink, 800)
    if 229 <= t < 237:
        d.rectangle((232, 297, 1045, 339), "white")
        text(d, 248, 321, rows[1], 23, ink)
        d.rectangle(
            (248, 300, 248 + int(703 * min(1, (t - 229) / 3)), 342), (103, 167, 240, 88)
        )
    if 349 <= t < 352.8:
        d.rectangle((752, 99, 1132, 190), "#e1edf8", "#91aabc")
        text(d, 778, 126, "查找     陈默                  ×", 18)
        text(d, 778, 164, "0 个匹配项", 19, "#b23022")
    if 81 <= t < 87:
        now = datetime.strptime("2013-10-14 " + clock(t)[1], "%Y-%m-%d %H:%M:%S")
        calendar_panel(im, d, now)
        d.rectangle((818, 350, 1186, 389), "#fbfdff")
        text(d, 850, 370, "2013 年 10 月 14 日   星期一", 19, blue)
        d.rectangle((939, 481, 971, 511), outline="#287ab4", width=2)


def panel(i, t):
    a = starts[i]
    _, k, h, *rows = shots[i]
    im = bg.copy()
    d = ImageDraw.Draw(im, "RGBA")
    if k in ("转场", "黑", "关机"):
        if k == "关机":
            im = gradient(1280, 720, "#0d273d", "#21628a")
            d = ImageDraw.Draw(im, "RGBA")
            for j in range(11):
                u = t * 5 + j * 0.41
                x = 545 + math.cos(u) * 18
                y = 324 + math.sin(u) * 18
                d.ellipse((x, y, x + 5, y + 5), (255, 255, 255, 25 + j * 21))
        else:
            d.rectangle((0, 0, 1280, 720), (1, 9, 17, 208 if k == "转场" else 255))
        label(d, 651, 326, h, 40 if k == "关机" else 52, white, "mm")
        if k != "黑":
            label(d, 640, 636 if k == "关机" else 396, rows[0], 23, white, "mm")
        return im
    if k in ("QQ", "来电"):
        if 244 <= t < 266:
            paper(im, d, starts.index(237), t)
        if 672 <= t:
            qq(im, starts.index(658), 671, 394, 25, True)
        if 564 <= t < 590 or 193 <= t < 202:
            paper(im, d, starts.index(559 if t > 500 else 172), t)
        if k == "QQ":
            x = 42 if t >= 672 else 349 if 564 <= t < 590 else 184
            qq(im, i, t, x, 81 if t >= 672 else 59)
        else:
            qq(im, i - 1, 201)
            framewin(im, 452, 194, 378, 256, "QQ 语音")
            avatar(d, 616, 249, "周老师")
            text(d, 509, 329, "周老师邀请你语音通话", 22)
            button(d, 568, 391, "接听", 113, "#2ba376", white)
            button(d, 711, 391, "拒绝", 113, "#d35449", white)
    elif k in ("AI", "进度", "学习"):
        chat(im, i, t)
    else:
        paper(im, d, i, t)
    if 205.5 <= t < 267:
        d.rounded_rectangle((402, 2, 859, 47), 6, "#c5e6f9", "#436e88")
        text(
            d,
            419,
            24,
            "QQ 语音      周老师       通话中     "
            + f"{int(t - 205.5) // 60:02}:{int(t - 205.5) % 60:02}",
            19,
        )
        for j in range(8):
            y = 4 + abs(math.sin(t * 17 + j)) * 9
            d.line((803 + j * 5, 25 - y, 803 + j * 5, 25 + y), "#168a82", 3)
    day, hms = clock(t)
    label(d, 1197, 690, hms, 15, white, "mm")
    label(d, 1197, 709, day, 15, white, "mm")
    if 0 <= t < 25:
        d.rectangle((0, 0, 1280, 38), "#0a1318")
        text(d, 37, 19, "«   前情提要", 20, white)
        d.line((187, 20, 187 + int(t / 26 * 1050), 20), mint, 2)
    if 195 < t < 196 or 580.6 < t < 585.5:
        x, y = (
            pointer(events, t)
            if not 580.6 < t < 585.5
            else (
                320 + int(290 * math.sin((t - 580.6) * math.pi / 4.9)),
                205 + int(290 * math.sin((t - 580.6) * math.pi / 4.9)),
            )
        )
        fileline(d, x - 23, y, "准黎曼猜想.pdf" if t > 500 else "Navier-Stokes.pdf")
    if False:
        x = 406 + min(370, 15 * len(draft(t)))
        d.rectangle((x, 531, x + 195, 591), "#fffffa", "#9099a4")
        text(d, x + 7, 546, "shi", 16, blue)
        text(d, x + 7, 575, "1. 是    2. 时    3. 师", 16)
    x, y = (
        pointer(events, t)
        if not 580.6 < t < 585.5
        else (
            320 + int(290 * math.sin((t - 580.6) * math.pi / 4.9)),
            205 + int(290 * math.sin((t - 580.6) * math.pi / 4.9)),
        )
    )
    if 207 <= t < 220 or 226 <= t < 236:
        x, y = -60, -60
    d.polygon(
        [
            (x, y),
            (x + 1, y + 24),
            (x + 7, y + 18),
            (x + 13, y + 30),
            (x + 18, y + 27),
            (x + 12, y + 15),
            (x + 22, y + 15),
        ],
        white,
        ink,
        2,
    )
    if 28 <= t < 41 or 56 <= t < 70 or 484 <= t < 535:
        im = im.crop((117, 21, 1189, 624)).resize(
            (1280, 720), Image.Resampling.BILINEAR
        )
    if 302 <= t < 317 or 409 <= t < 418:
        im = im.crop((120, 45, 1144, 621)).resize(
            (1280, 720), Image.Resampling.BILINEAR
        )
    d = ImageDraw.Draw(im, "RGBA")
    if False:
        label(d, 1182, 23, "架空剧情  ·  AI 配音", 15, white, "mm", 1)
    for b, e, s in []:
        if b <= t < e:
            label(d, 640, 650, s, min(32, 1136 // len(s)), white, "mm", 3)
    return im


def render(t):
    return panel(bisect.bisect_right(starts, t) - 1, t)
