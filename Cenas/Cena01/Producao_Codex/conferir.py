from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw

video = Path(sys.argv[1])
out = video.parent / "checagem"
out.mkdir(exist_ok=True)
times = (0, 2.5, 5, 7.5, 10, 12.5, 15, 17.5, 20, 22.5, 25, 29)
w, h, count = 156, 277, 4
sheet = Image.new("RGB", (count*w, 3*(h+22)), (18, 21, 24))
draw = ImageDraw.Draw(sheet)
for i, t in enumerate(times):
    thumb = out / f"t-{t:g}.jpg"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i",str(video),
                    "-frames:v","1","-vf",f"scale={w}:{h}",str(thumb)], check=True)
    x,y = i%count*w, i//count*(h+22)
    sheet.paste(Image.open(thumb),(x,y))
    draw.text((x+8,y+h+4),f"{t:g} s",fill=(237,239,240))
sheet.save(out / "Contato.jpg", quality=90)
