"""Episode authoring from a Markdown timeline. All paths relative to project or episode."""

from themes import APPS, resolve, task_x
import argparse
import hashlib
import json
import math
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
T = ROOT / "templates"
SCENES = [
    *APPS,
    "回顾",
    "片名",
    "聊天",
    "文档",
    "网页",
    "AI",
    "来电",
    "桌面",
    "片尾",
    "图片",
]
ACTS = ["发送", "消息", "回复", "附件", "重点", "草稿", "移动", "点击"]


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def save(p, v):
    p.write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def init(root, n, title):
    if n < 1:
        raise ValueError("集号从 1 开始")
    ep = root / "episodes" / f"E{n:03d}"
    ep.mkdir(parents=True, exist_ok=False)
    if not (root / "series.json").exists():
        shutil.copy(T / "series.json", root)
    for name in ("voices", "music"):
        (root / name).mkdir(exist_ok=True)
    (ep / "media").mkdir()
    shutil.copy(T / "audio.json", ep)
    (ep / "剧本.md").write_text(
        (T / "episode.md").read_text(encoding="utf-8").replace("{title}", title),
        encoding="utf-8",
    )
    (ep / "连续性.md").write_text(
        f"# 第 {n} 集\n\n- 上集未解问题\n- 谁知道什么\n- 物件、日期和文件名\n- 本集结尾改变了什么\n- 留给下集的动作\n",
        encoding="utf-8",
    )
    print(ep)


def ref(root, role):
    for p in [
        root / "voices" / role / "ref.wav",
        ROOT / "assets/voices" / role / "ref.wav",
    ]:
        if p.is_file():
            return p
    raise ValueError(f"缺少参考音色 {role}/ref.wav")


def load(ep):
    root = ep.parent.parent
    cfg = read(root / "series.json")
    override = read(ep / "episode.json") if (ep / "episode.json").is_file() else {}
    cfg.update(override)
    resolve(cfg, override)
    from datetime import datetime

    datetime.fromisoformat(cfg["date"])
    audio = read(ep / "audio.json")
    lines = (ep / "剧本.md").read_text(encoding="utf-8").splitlines()
    title = lines[0].removeprefix("# ").strip()
    shots = []
    speech = []
    events = []
    last = -1
    duration = None
    for n, l in enumerate(lines, 1):
        if not l.startswith("|") or l.startswith(("| 秒", "|---")):
            continue
        parts = [v.strip() for v in l.strip()[1:-1].split("|")]
        if len(parts) != 4 or not l.rstrip().endswith("|"):
            raise ValueError(f"第{n}行需要四列")
        v, k, h, s = parts
        t = float(v)
        if not math.isfinite(t) or t < 0 or t < last or duration is not None:
            raise ValueError(f"第{n}行时间或顺序错误")
        last = t
        if k == "结束":
            if not shots or t <= shots[-1]["at"] or t <= 0:
                raise ValueError("结束时间错误")
            duration = t
            continue
        if k in SCENES:
            if shots and t == shots[-1]["at"]:
                raise ValueError("两个场景不能同秒开场")
            if k == "图片" and not (ep / s).is_file():
                raise ValueError(f"缺图片 {s}")
            shots.append({"at": t, "kind": k, "title": h, "body": s, "actions": []})
            if t:
                events.append((t, task_x(cfg["system"], k), 698, "click"))
        elif k == "对白":
            if not s or h not in cfg["voices"] or len(s) > 36:
                raise ValueError(f"第{n}行角色未配置、空白或台词超过36字")
            speech.append({"at": t, "role": h, "line": s})
        elif k in ACTS and shots:
            sh = shots[-1]
            mode = sh["kind"]
            if k in ("移动", "点击"):
                x, y = map(int, s.split(","))
                if not (0 <= x < 1280 and 0 <= y < 720):
                    raise ValueError(f"第{n}行坐标越界")
                events.append((t, x, y, "click" if k == "点击" else ""))
                continue
            if mode not in ("聊天", "AI", "文档", "网页", *APPS) or (
                mode in ("文档", "网页", *APPS) and k not in ("重点", "消息", "附件")
            ):
                raise ValueError(f"第{n}行动作不适用")
            if not s or len(s) > 38:
                raise ValueError(f"第{n}行屏幕文字需1至38字")
            delta = min(2.5, max(0.45, len(s) * 0.105)) if k in ("发送", "草稿") else 0
            if sh["actions"] and t < sh["actions"][-1]["end"]:
                raise ValueError(f"第{n}行打字尚未完成")
            sh["actions"].append({"at": t, "end": t + delta, "kind": k, "body": s})
            if k == "发送":
                events.append((t + delta, 996, 548, "click"))
        else:
            raise ValueError(f"第{n}行未知轨道或缺场景 {k}")
    if not shots or shots[0]["at"] != 0 or not duration:
        raise ValueError("需要 0 秒场景和结束行")
    for i, sh in enumerate(shots):
        sh["end"] = shots[i + 1]["at"] if i + 1 < len(shots) else duration
        if any(x["end"] >= sh["end"] for x in sh["actions"]):
            raise ValueError(f"{sh['title']} 动作超出镜头")
    for i, row in enumerate(speech):
        row["until"] = speech[i + 1]["at"] if i + 1 < len(speech) else duration
        if row["until"] <= row["at"]:
            raise ValueError("对白时间冲突")
    for m in audio.get("music", []):
        if not 0 <= m["start"] < m["end"] <= duration:
            raise ValueError("配乐时间越界，检查 audio.json")
        if not musicfile(ep, m["file"]).is_file():
            raise ValueError("找不到配乐 " + m["file"])
    for path in [audio.get("master"), *audio.get("recordings", {}).values()]:
        if path and not (ep / path).is_file():
            raise ValueError("缺少音频 " + path)
    return {
        "series": cfg,
        "title": title,
        "number": int(ep.name[1:]),
        "duration": duration,
        "scenes": shots,
        "dialogue": speech,
        "events": sorted(events),
        "audio": audio,
    }


def musicfile(ep, s):
    return ROOT / "assets/music" / s[1:] if s.startswith("@") else ep / s


def key(row):
    return f"{row['at']:g}"


def voicepath(ep, story, row):
    custom = story["audio"].get("recordings", {}).get(key(row))
    if custom:
        return ep / custom
    name = story["series"]["voices"][row["role"]]
    p = ref(ep.parent.parent, name)
    token = hashlib.sha256(p.read_bytes() + row["line"].encode()).hexdigest()[:16]
    return ep / "takes" / f"{name}-{token}.wav"


def synth(ep, story, modelpath):
    if story["audio"].get("master"):
        raise ValueError("已设置 master，清空后才能重新配音")
    os.environ["HF_HUB_OFFLINE"] = "1"
    import mlx.core as mx
    import numpy as np
    import soundfile as sf
    from mlx_audio.tts.utils import load_model

    if not modelpath.is_dir():
        raise ValueError("需要本地 VoxCPM2 MLX 模型目录")
    model = load_model(str(modelpath.resolve()))
    (ep / "takes").mkdir(exist_ok=True)
    for i, row in enumerate(story["dialogue"]):
        dest = voicepath(ep, story, row)
        if dest.is_file():
            continue
        voice = ref(ep.parent.parent, story["series"]["voices"][row["role"]])
        mx.random.seed(771 + i)
        a = next(
            model.generate(
                text=row["line"],
                ref_audio=str(voice),
                inference_timesteps=8,
                max_tokens=340,
            )
        )
        data = np.array(a.audio).flatten()
        if (
            len(data) < 0.25 * a.sample_rate
            or not np.isfinite(data).all()
            or np.std(data) < 0.001
        ):
            raise ValueError("合成异常 " + row["line"])
        tmp = dest.with_suffix(".tmp.wav")
        sf.write(tmp, data, a.sample_rate)
        tmp.replace(dest)
        print(dest.name, len(data) / a.sample_rate, flush=True)
        mx.clear_cache()


def main():
    cli = argparse.ArgumentParser()
    cmd = cli.add_subparsers(dest="cmd", required=True)
    for k in ["new", "check", "voice", "board", "render"]:
        a = cmd.add_parser(k)
        a.add_argument("path", type=Path)
        if k == "new":
            a.add_argument("number", type=int)
            a.add_argument("title")
        elif k == "voice":
            a.add_argument("--model", type=Path, required=True)
        elif k == "render":
            a.add_argument("--preview", action="store_true")
    args = cli.parse_args()
    ep = args.path.resolve()
    if args.cmd == "new":
        return init(ep, args.number, args.title)
    story = load(ep)
    out = ep / "build"
    out.mkdir(exist_ok=True)
    save(out / "timeline.json", story)
    if args.cmd == "check":
        print(
            f"{story['duration']} 秒，{len(story['scenes'])} 个场景，{len(story['dialogue'])} 句对白"
        )
        return
    if args.cmd == "voice":
        return synth(ep, story, args.model.expanduser())
    from studio import produce

    produce(ep, story, args.cmd, getattr(args, "preview", False))


if __name__ == "__main__":
    main()
