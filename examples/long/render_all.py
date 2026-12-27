from new import *
from concurrent.futures import ThreadPoolExecutor

cuts = [0, 25, 95, 152, 207, 266, 323, 394, 472, 535, 604, 688]


def chunk(i):
    a, b = cuts[i : i + 2]
    out = f"part{i:02}.mp4"
    cmd = f"ffmpeg -v error -y -f rawvideo -pixel_format rgb24 -video_size 1280x720 -framerate 30 -i - -an -c:v libx264 -threads 3 -preset veryfast -crf 15 -pix_fmt yuv420p {out}"
    with subprocess.Popen(cmd.split(), stdin=subprocess.PIPE) as p:
        for j in range(a * 30, b * 30):
            p.stdin.write(actual(j / 30).tobytes())
        p.stdin.close()
        if p.wait():
            raise RuntimeError(out)
    print("OK", i, flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        chunk(int(sys.argv[1]))
    else:

        def run(i):
            subprocess.run([sys.executable, "render_all.py", str(i)], check=True)

        with ThreadPoolExecutor(3) as pool:
            list(pool.map(run, range(len(cuts) - 1)))
        Path("parts.txt").write_text(
            "".join(f"file 'part{i:02}.mp4'\n" for i in range(len(cuts) - 1))
        )
        subprocess.run(
            "ffmpeg -y -v error -f concat -safe 0 -i parts.txt -i 独立混音.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart 第三集_独立制作.mp4".split(),
            check=True,
        )
