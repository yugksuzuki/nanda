import argparse
import json
from pathlib import Path
import subprocess

import numpy as np


def read_small_rgb(path, start, length):
    args = ["ffmpeg", "-v", "error", "-threads", "2", "-ss", str(start),
            "-t", str(length), "-i", str(path), "-an", "-vf", "fps=24,scale=108:192",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    return np.frombuffer(subprocess.check_output(args), dtype=np.uint8).reshape(-1, 192, 108, 3)


def video_seconds(path):
    args = ["ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=duration", "-of", "csv=p=0", str(path)]
    return float(subprocess.check_output(args))


def inspect(first, second):
    end = video_seconds(first)
    start = max(0, end - .42)
    frames = read_small_rgb(first, start, .42)
    begin = read_small_rgb(second, 0, .42)
    scores = []
    for i, a in enumerate(frames):
        for j, b in enumerate(begin):
            abs_error = np.mean(np.abs(a.astype(np.float32) - b))
            trim = (len(frames)-1-i) + j
            scores.append((float(abs_error + .18*trim), i, j, float(abs_error)))
    return [
        {"time_first": round(start+i/24,3), "time_second": round(j/24,3),
         "difference_0_255": round(error,2)}
        for _,i,j,error in sorted(scores)[:10]
    ]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("first", type=Path)
    p.add_argument("second", type=Path)
    a = p.parse_args()
    print(json.dumps(inspect(a.first, a.second), indent=2))


if __name__ == "__main__":
    main()
