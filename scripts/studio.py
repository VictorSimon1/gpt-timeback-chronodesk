"""Draw episode scenes and mix separate dialogue, music and Foley tracks."""

import math
import subprocess
import wave
from datetime import datetime, timedelta
from functools import lru_cache

import numpy as np
from desktop_ui import (
    ASSETS,
    FPS,
    RATE,
    blue,
    button,
    gradient,
    ink,
    label,
    mint,
    muted,
    pointer,
    read,
    timestamp,
    white,
)
from PIL import Image, ImageDraw, ImageOps
from series import musicfile, voicepath
from stage import avatar, fileline, text
from desktop_ui import desktop
from themes import BOTS, APPS
from skins import app, chrome, conversation


@lru_cache(5)
def picture(path):
    with Image.open(path) as im:
        return ImageOps.contain(im.convert("RGB"), (936, 420))


def frame(ep, story, t, cues):
    sh = next(s for s in story["scenes"] if s["at"] <= t < s["end"])
    k, h, v = sh["kind"], sh["title"], sh["body"]
    cfg = story["series"]
    system, bot = cfg["system"], cfg["assistant"]
    im = desktop(system, bot).copy()

    def framewin(*args):
        chrome(*args, system)

    clock = "#182337" if system == "win11" else white
    d = ImageDraw.Draw(im, "RGBA")
    now = datetime.fromisoformat(cfg["date"]) + timedelta(seconds=t)
    label(d, 1199, 689, now.strftime("%H:%M:%S"), 15, clock, "mm")
    label(d, 1199, 709, now.strftime("%Y/%m/%d"), 15, clock, "mm")
    if k in ("片名", "片尾", "回顾"):
        im = gradient(1280, 720, "#07111c", "#143954")
        d = ImageDraw.Draw(im, "RGBA")
        if k == "回顾":
            text(d, 68, 65, "«   前情提要", 26, mint)
            d.line((265, 65, 1203, 65), "#426578", 4)
            d.line(
                (265, 65, 265 + 938 * (t - sh["at"]) / (sh["end"] - sh["at"]), 65),
                mint,
                4,
            )
        text(
            d,
            640,
            287,
            f"第 {story['number']} 集     /     {cfg['name']}" if k == "片名" else h,
            40,
            mint,
            1080,
            "mm",
        )
        text(
            d,
            640,
            384,
            story["title"] if k == "片名" else v,
            48 if k == "片名" else 32,
            white,
            1100,
            "mm",
        )
    elif k == "来电":
        framewin(im, 422, 132, 436, 424, "语音通话")
        d.rectangle((430, 172, 850, 548), "#123655")
        avatar(d, 617, 202, h)
        label(d, 640, 291, h, 28, white, "mm")
        sec = int(t - sh["at"])
        label(d, 640, 344, f"{v}     {sec // 60:02}:{sec % 60:02}", 19, muted, "mm")
        active = any(a <= t < b for a, b, _ in cues)
        for j in range(51):
            x = 491 + j * 6
            amp = 4 + int(active) * 28 * abs(
                math.sin(t * 8 + j * 0.26) * math.sin(t * 11 - j * 0.17)
            )
            d.line((x, 412 - amp, x, 412 + amp), mint, 3)
        button(d, 640, 498, "挂断", 112, "#bd4c48", white)
    elif k != "桌面":
        ai = k == "AI"
        chat = k == "聊天"
        framewin(
            im,
            156,
            47,
            968,
            562,
            BOTS[bot][0] + "     –     " + cfg["model"] if ai else h,
        )
        if ai or k in APPS:
            pass
        elif chat:
            im.paste(gradient(951, 80, "#81cef1", "#e1f4ff"), (164, 87))
            avatar(d, 183, 103, h)
            text(d, 252, 112, h, 22)
            text(
                d,
                253,
                144,
                "语音通话       发送文件       远程协助       消息记录",
                17,
                blue,
            )
            d.rectangle((165, 455, 1115, 488), "#e4f3ff")
            text(d, 202, 471, "A     表情      截图       发送图片", 17, blue)
            button(d, 1001, 551, "发送 (S)")
        elif k == "图片":
            pic = picture(ep / v)
            im.paste(pic, (640 - pic.width // 2, 340 - pic.height // 2))
        else:
            d.rectangle((164, 88, 1115, 141), "#deecf6")
            text(
                d,
                207,
                114,
                "‹     ›       地址栏     /     " + h
                if k == "网页"
                else "文件    编辑    视图        1 / 1       –     125%     +",
                18,
            )
            text(d, 640, 188, h, 29, ink, 850, "mm")
        visible = []
        draft = ""
        if v and k != "图片":
            visible.append(("消息", v))
        for a in sh["actions"]:
            if a["at"] > t:
                break
            s = a["body"]
            if t < a["end"] or a["kind"] == "草稿":
                draft = (
                    s[: int(len(s) * min(1, (t - a["at"]) / (a["end"] - a["at"])))]
                    + "|"
                )
            else:
                draft = ""
                if a["kind"] == "回复":
                    s = s[: int((t - a["at"]) * 13) + 1]
                visible.append((a["kind"], s))
        if ai:
            conversation(im, bot, cfg["model"], h, visible, draft)
        elif k in APPS:
            app(im, k, h, visible)
        if ai or k in APPS:
            visible = []
        if chat:
            text(
                d,
                242,
                511,
                draft or ("输入消息…" if ai else ""),
                20,
                muted if ai and not draft else white if ai else ink,
                689,
            )
        for j, (action, s) in enumerate(visible[-4:]):
            y = (190 if ai else 204 if chat else 262) + j * (72 if ai or chat else 83)
            me = action == "发送"
            if action == "附件":
                fileline(d, 240, y, s, ai)
            else:
                if chat:
                    text(
                        d,
                        198,
                        y - 13,
                        cfg["protagonist"] if me else h,
                        15,
                        "#078b66" if me else blue,
                    )
                if action == "重点":
                    d.rounded_rectangle(
                        (222, y - 23, 1045, y + 25), 5, "#255043" if ai else "#fff0b0"
                    )
                text(d, 239, y + 14 if chat else y, s, 22, white if ai else ink, 795)
    if k not in ("片名", "回顾", "片尾"):
        x, y = pointer(story["events"], t)
        d.polygon(
            [
                (x, y),
                (x, y + 24),
                (x + 6, y + 18),
                (x + 13, y + 29),
                (x + 18, y + 26),
                (x + 12, y + 15),
                (x + 22, y + 15),
            ],
            white,
            ink,
            2,
        )
    label(d, 1177, 23, "架空剧情", 16, white, "mm", 1)
    for a, b, line in cues:
        if a <= t < b:
            text_size = min(32, 1120 // len(line))
            label(d, 640, 648, line, text_size, white, "mm", 3)
            break
    return im


def decode(p):
    return np.frombuffer(
        subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(p),
                "-ac",
                "1",
                "-ar",
                str(RATE),
                "-f",
                "f32le",
                "-",
            ]
        ),
        "<f4",
    )


def wav(p, x):
    with wave.open(str(p), "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", ""))
        f.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def mix(ep, s, out, preview):
    n = round(s["duration"] * RATE)
    vo = np.zeros(n, "f")
    music = vo.copy()
    fx = vo.copy()
    cfg = s["audio"]
    master = cfg.get("master")
    cues = []

    def put(x, t, w, g):
        i = round(t * RATE)
        size = min(len(w), n - i)
        if size > 0:
            x[i : i + size] += w[:size] * g

    if master and not preview:
        a = decode(ep / master)
        if abs(len(a) - n) > RATE * 0.15:
            raise ValueError("master 与剧本时长差超过 150 毫秒")
    for r in s["dialogue"]:
        t = r["at"]
        end = min(r["until"], t + max(1, len(r["line"]) / 5))
        if not master and not preview:
            p = voicepath(ep, s, r)
            if not p.is_file():
                raise ValueError(f"请先运行 voice 或配置录音 {p}")
            a = decode(p)
            end = t + len(a) / RATE
            if end > r["until"] + 0.001:
                raise ValueError(f"{t} 秒对白越界，至少留到 {end:.2f} 秒")
            put(vo, t, a, min(4, 0.086 / max(np.std(a), 0.001)))
        cues.append((t, end, r["line"]))
    (out / "captions.srt").write_text(
        "\n".join(
            f"{i}\n{timestamp(a * FPS)} --> {timestamp(b * FPS)}\n{s}\n"
            for i, (a, b, s) in enumerate(cues, 1)
        ),
        encoding="utf-8",
    )
    if master and not preview:
        return ep / master, cues
    rng = np.random.default_rng(233)
    for t, _, _, act in s["events"]:
        if act:
            put(fx, t, read(ASSETS / "mouse.wav"), 0.26)
    for sh in s["scenes"]:
        for a in sh["actions"]:
            if a["kind"] in ["消息", "附件"]:
                put(fx, a["at"], read(ASSETS / "confirmation_001.ogg"), 0.14)
            for t in np.arange(a["at"], a["end"], 0.14):
                put(fx, t, read(ASSETS / f"keypress-00{rng.integers(1, 8)}.wav"), 0.19)
    for m in cfg.get("music", []):
        a = decode(musicfile(ep, m["file"]))
        offset = round(m.get("offset", 0) * RATE)
        a = a[offset : offset + round((m["end"] - m["start"]) * RATE)].copy()
        if not len(a):
            raise ValueError("配乐偏移超出文件")
        z = min(RATE // 4, len(a) // 2)
        if z:
            a[:z] *= np.linspace(0, 1, z)
            a[-z:] *= np.linspace(1, 0, z)
        put(music, m["start"], a, m.get("gain", 0.4))
    for a, b, _ in cues:
        music[round(a * RATE) : round(b * RATE)] *= 0.36
    for name, data in [
        ("dialogue", vo),
        ("music", music),
        ("foley", fx),
        ("mix", np.tanh(vo + music + fx)),
    ]:
        wav(out / (name + ".wav"), data)
    return out / "mix.wav", cues


def produce(ep, s, cmd, preview):
    out = ep / "build"
    if preview:
        out = out / "preview"
        out.mkdir(exist_ok=True)
    scenes = s["scenes"]
    for start in range(0, len(scenes), 24):
        rows = scenes[start : start + 24]
        g = Image.new("RGB", (1200, 225 * math.ceil(len(rows) / 3)))
        for j, sh in enumerate(rows):
            t = sh["end"] - 0.05 if sh["end"] - sh["at"] > 0.05 else sh["at"]
            g.paste(
                frame(ep, s, t, []).resize((400, 225)), (400 * (j % 3), 225 * (j // 3))
            )
        g.save(out / f"board-{start // 24 + 1:02}.jpg", quality=92)
    if cmd == "board":
        return
    audio, cues = mix(ep, s, out, preview)
    dest = out / "film.mp4"
    temp = out / "partial.mp4"
    args = (
        f"ffmpeg -y -v error -f rawvideo -pixel_format rgb24 -video_size 1280x720 -framerate {FPS} -i - -i".split()
        + [str(audio)]
        + f"-map 0:v -map 1:a:0 -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 160k -af apad -t {s['duration']} -movflags +faststart".split()
        + [str(temp)]
    )
    with subprocess.Popen(args, stdin=subprocess.PIPE) as proc:
        for j in range(math.ceil(s["duration"] * FPS)):
            proc.stdin.write(frame(ep, s, j / FPS, cues).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("渲染失败")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(temp), "-f", "null", "-"],
        check=True,
    )
    temp.replace(dest)
    print(dest)
