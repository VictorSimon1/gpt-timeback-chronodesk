"""Offline VoxCPM2 voice design and local reference conditioning."""

import argparse
import os
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
import mlx.core as mx
import numpy as np
import soundfile as sf
from mlx_audio.tts.utils import load_model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model", type=Path)
    parser.add_argument("script", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--ref", type=Path)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    if not args.model.is_dir():
        parser.error("需要本地模型目录")
    lines = [
        s[3:]
        for s in args.script.read_text(encoding="utf8").splitlines()
        if s.startswith("口播｜")
    ]
    if not lines:
        parser.error("未找到口播行")
    args.output.mkdir(exist_ok=True, parents=True)
    model = load_model(str(args.model.resolve()))
    reference = str(args.ref.resolve()) if args.ref else None
    out = []
    for i, line in enumerate(lines[: args.limit]):
        mx.random.seed(107 + i)
        options = (
            {"ref_audio": reference}
            if reference
            else {
                "instruct": "年轻男大学生，普通话，清亮自然的中低音，像跟室友说话，轻松，语速稍快"
            }
        )
        chunk = next(
            model.generate(text=line, max_tokens=360, inference_timesteps=8, **options)
        )
        rate = chunk.sample_rate
        a = np.array(chunk.audio).flatten()
        p = args.output / f"{i + 1:02}.wav"
        sf.write(p, a, rate)
        print(i + 1, round(len(a) / rate, 2), line, flush=True)
        if not reference:
            reference = str(p)
        out.extend([a, np.zeros(int(0.38 * rate), dtype=np.float32)])
        mx.clear_cache()
    sf.write(args.output / "read.wav", np.concatenate(out), rate)


if __name__ == "__main__":
    main()
