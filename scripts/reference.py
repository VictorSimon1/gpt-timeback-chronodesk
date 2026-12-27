"""Extract local reference audio or prepare a private voice slot."""

import argparse
import json
import subprocess
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("media", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--seconds", type=float)
    p.add_argument("--transcript")
    a = p.parse_args()
    src = a.media.resolve(strict=True)
    info = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration:stream=codec_type",
                "-of",
                "json",
                str(src),
            ]
        )
    )
    if not any(s["codec_type"] == "audio" for s in info["streams"]):
        p.error("输入没有音轨")
    if a.start < 0 or a.start >= float(info["format"]["duration"]):
        p.error("起点超出素材范围")
    if a.seconds is not None and (
        a.seconds <= 0 or a.start + a.seconds > float(info["format"]["duration"]) + 0.02
    ):
        p.error("片段时长越界")
    if a.transcript and (not a.seconds or not 3 <= a.seconds <= 10):
        p.error("请截取 3–10 秒单人干声")
    out = a.output
    out.mkdir(parents=True, exist_ok=True)
    name = "ref.wav" if a.transcript else "audio.wav"
    if (out / name).exists() or (a.transcript and (out / "prompt.txt").exists()):
        p.error("输出已存在，请另选目录")
    cmd = [
        "ffmpeg",
        "-n",
        "-v",
        "error",
        "-ss",
        str(a.start),
        "-i",
        str(src),
        "-map",
        "0:a:0",
    ]
    if a.seconds:
        cmd += ["-t", str(a.seconds)]
    if a.transcript:
        cmd += ["-ac", "1", "-ar", "48000"]
    subprocess.run(cmd + [str(out / name)], check=True)
    if a.transcript:
        (out / "prompt.txt").write_text(a.transcript + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
