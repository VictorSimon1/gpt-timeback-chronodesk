"""Make a contact sheet of a local reference, with exact sample positions."""

import argparse
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

parser = argparse.ArgumentParser()
parser.add_argument("video", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
metadata = json.loads(
    subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=width,height,codec_name",
            "-of",
            "json",
            str(args.video),
        ]
    )
)
duration = float(metadata["format"]["duration"])
print(metadata)
sheet = Image.new("RGB", (1280, 1000))
draw = ImageDraw.Draw(sheet)
for i in range(20):
    second = duration * i / 20
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-ss",
            str(second),
            "-i",
            str(args.video),
            "-frames:v",
            "1",
            "-vf",
            "scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    x, y = i % 4 * 320, i // 4 * 200
    sheet.paste(Image.frombytes("RGB", (320, 180), raw), (x, y))
    draw.text(
        (x + 5, y + 182),
        f"{int(second // 60):02}:{second % 60:05.2f}",
        fill="white",
        font_size=14,
    )
sheet.save(args.output, quality=92)
