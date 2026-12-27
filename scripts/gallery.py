"""Render a local, offline picker using the production frame function."""

from pathlib import Path
import json
from PIL import Image, ImageDraw
from desktop_ui import label
from studio import frame
from themes import SYSTEMS, BOTS

out = Path(__file__).resolve().parents[1] / "gallery"
out.mkdir(exist_ok=True)
scenes = {
    "AI": (
        "研究笔记    /    孪生素数猜想",
        [
            "发送|如果把上界从 246 降到 186，最难的是哪一步？",
            "回复|筛法的权重需要重选。我把三组参数都跑了一遍。",
            "重点|第三组通过了数值检验。还需要严格证明。",
            "附件|素数间隔  ·  参数对照表.pdf",
        ],
    ),
    "桌面": ("", []),
    "聊天": (
        "周老师（高等数学）",
        [
            "消息|你昨晚发的表格，我看过了。",
            "发送|老师，第三组是不是有问题？",
            "消息|你先告诉我，这些数据是怎么算的。",
            "附件|周老师的批注.pdf",
        ],
    ),
    "文件夹": (
        "研究草稿",
        [
            "消息|01  原始数据.csv",
            "消息|02  筛法参数.py",
            "重点|03  素数间隔上界.pdf",
            "消息|04  验算记录.txt",
            "附件|投稿材料.zip",
        ],
    ),
    "邮件": (
        "关于第三组参数的复核意见",
        [
            "消息|发件人      周老师     <zhou@example.edu>",
            "消息|陈默，你好。",
            "消息|我把第三组参数代回去了。请再核对第 17 页。",
            "重点|明天下午三点，带上你的电脑来办公室。",
            "附件|复核意见.pdf",
        ],
    ),
    "终端": (
        "命令提示符    —    verify.py",
        [
            r"消息|C:\Users\Chen> python verify.py",
            "消息|Loading  3 parameter sets ...",
            "消息|[01]  bound = 246     OK",
            "消息|[02]  bound = 210     OK",
            "消息|[03]  bound = 186     OK",
            "消息|Completed in  00:04:17",
        ],
    ),
    "网页": (
        "榕川大学 · 教务处",
        [
            "消息|关于举办校内数学建模竞赛的通知",
            "重点|报名截止时间    11 月 15 日  18:00",
            "消息|每队三人，可跨专业组队。",
            "附件|报名表.pdf",
        ],
    ),
    "文档": (
        "关于素数间隔的一个上界",
        [
            "消息|摘要     本文讨论一组新的筛法参数。",
            "消息|表 3     不同权重下的数值试验",
            "重点|第三组      H = 186      有待验证",
            "消息|注     此处尚缺误差项估计。",
        ],
    ),
    "表格": (
        "筛法参数对照表.xlsx",
        [
            "消息|参数组；初始上界；计算耗时；状态",
            "消息|A；246；01:03；通过",
            "消息|B；210；01:32；通过",
            "重点|C；186；01:42；待复核",
        ],
    ),
    "来电": ("周老师", "语音通话中"),
}


def draw(k, os, bot):
    h, rows = scenes[k]
    acts = (
        []
        if isinstance(rows, str)
        else [
            dict(at=0, end=0, kind=r.split("|")[0], body=r.split("|")[1]) for r in rows
        ]
    )
    sh = dict(
        kind=k,
        title=h,
        body=rows if isinstance(rows, str) else "",
        at=0,
        end=60,
        actions=acts,
    )
    cfg = dict(
        date="2013-11-13 20:17:00",
        assistant=bot,
        system=os,
        model=BOTS[bot][1],
        protagonist="陈默",
    )
    return frame(out, dict(series=cfg, events=[(0, 952, 446, "")], scenes=[sh]), 16, [])


def sheet(items, cols, w, name):
    h = w * 9 // 16
    canvas = Image.new(
        "RGB",
        (cols * (w + 18) + 18, ((len(items) + cols - 1) // cols) * (h + 60) + 10),
        "#101520",
    )
    d = ImageDraw.Draw(canvas)
    for i, (key, title) in enumerate(items):
        x = 18 + i % cols * (w + 18)
        y = i // cols * (h + 60)
        label(d, x, y + 27, title, 19, "#e2ebf4")
        with Image.open(out / (key + ".jpg")) as im:
            canvas.paste(im.resize((w, h), Image.Resampling.LANCZOS), (x, y + 49))
    canvas.save(out / (name + ".jpg"), quality=94)


if __name__ == "__main__":
    groups = [[], [], []]
    for i, (os, system) in enumerate(SYSTEMS.items()):
        for bot, b in BOTS.items():
            for k in ["AI", "桌面"]:
                key = f"{os}-{bot}-{k}"
                draw(k, os, bot).save(out / (key + ".jpg"), quality=94)
                if k == "AI":
                    groups[0].append((key, system + "   /   " + b[0]))
                elif bot == "chatgpt":
                    groups[1].append((key, system))
        for k in list(scenes)[2:]:
            for bot in BOTS:
                key = f"{os}-{bot}-{k}"
                draw(k, os, bot).save(out / (key + ".jpg"), quality=91)
            if i == list(scenes).index(k) % 4:
                groups[2].append((key, system + "   /   " + k))
    for group, n, w, name in zip(
        groups, [3, 2, 2], [512, 590, 580], ["assistants", "systems", "scenes"]
    ):
        sheet(group, n, w, name)
