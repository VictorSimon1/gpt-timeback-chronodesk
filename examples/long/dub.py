import os, json, sys
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
import numpy as np, soundfile as sf, mlx.core as mx
from mlx_audio.tts.utils import load_model

rows = json.loads(Path("lines.json").read_text())
Path("takes").mkdir(exist_ok=True)
m = load_model(str(Path.home() / "Models/VoxCPM2-4bit"))
for i, a, b, role, text in rows:
    p = Path(f"takes/{i:03}.wav")
    if p.exists():
        continue
    if i == 131 and Path("takes/068.wav").exists():
        import shutil

        shutil.copyfile("takes/068.wav", p)
        continue
    mx.random.seed(420 + i + int(os.getenv("RETRY", 0)))
    clip = next(
        m.generate(
            text=text,
            ref_audio=str(Path(f"../../assets/voices/{role}/ref.wav").resolve()),
            max_tokens=max(40, int(12 * (b - a + 2))),
            inference_timesteps=7,
        )
    )
    v = np.array(clip.audio).flatten()
    sf.write(p, v, clip.sample_rate)
    print(
        i, role, round(len(v) / clip.sample_rate, 2), round(b - a, 2), text, flush=True
    )
    mx.clear_cache()
