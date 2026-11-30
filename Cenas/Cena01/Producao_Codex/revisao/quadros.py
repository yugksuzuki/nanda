import argparse
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("times", nargs="+", type=float)
    parser.add_argument("--cols", type=int, default=5)
    parser.add_argument("--width", type=int, default=168)
    args = parser.parse_args()

    w = args.width
    h = int(w * 16 / 9)
    gap = 24
    rows = (len(args.times) + args.cols - 1) // args.cols
    sheet = Image.new("RGB", (args.cols * w, rows * (h + gap)), "#131820")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    temp = args.output.parent / (args.output.stem + "_tmp")
    temp.mkdir(parents=True, exist_ok=True)

    for i, t in enumerate(args.times):
        frame = temp / f"{i:02d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-y", "-ss", str(t),
                        "-i", str(args.video), "-frames:v", "1", "-vf", f"scale={w}:{h}",
                        "-q:v", "2", str(frame)], check=True)
        x, y = (i % args.cols) * w, (i // args.cols) * (h + gap)
        if frame.is_file():
            sheet.paste(Image.open(frame), (x, y))
        draw.text((x + 5, y + h + 4), f"{t:.2f} s", font=font, fill="#ffffff")
    sheet.save(args.output, quality=91)


if __name__ == "__main__":
    main()
