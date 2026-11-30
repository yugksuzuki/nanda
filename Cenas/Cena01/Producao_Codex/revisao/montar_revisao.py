import argparse
from dataclasses import dataclass
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
FPS = 24


@dataclass(frozen=True)
class Take:
    picture: Path
    sound: Path
    start: int
    frames: int
    audio_level: float = 1
    audio_start: int | None = None
    speed: float = 1


def seconds(frames):
    return f"{frames/FPS:.8f}"


def assemble(takes, output):
    command = ["ffmpeg", "-v", "error", "-y", "-filter_complex_threads", "2"]
    filters = []
    for i,take in enumerate(takes):
        sound_start = take.start if take.audio_start is None else take.audio_start
        command += ["-threads","2","-ss",seconds(take.start),"-i",str(take.picture),
                    "-threads","2","-ss",seconds(sound_start),"-i",str(take.sound)]
        picture,sound = 2*i,2*i+1
        long = seconds(take.frames)
        filters.extend([
            f"[{picture}:v]setpts=(PTS-STARTPTS)/{take.speed},fps={FPS},"
            f"tpad=stop_mode=clone:stop_duration=0.08,trim=end_frame={take.frames},"
            f"setpts=PTS-STARTPTS,setsar=1,format=yuv420p[v{i}]",
            f"[{sound}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"atempo={take.speed},atrim=duration={long},asetpts=PTS-STARTPTS,volume={take.audio_level},"
            f"afade=t=in:d=0.018,afade=t=out:st={float(long)-.033:.6f}:d=0.032[a{i}]",
        ])
    cons = "".join(f"[v{i}][a{i}]" for i in range(len(takes)))
    filters.append(f"{cons}concat=n={len(takes)}:v=1:a=1[v][a]")
    command += ["-filter_complex",";".join(filters),"-map","[v]","-map","[a]",
                "-c:v","libx264","-preset","fast","-crf","17","-threads","3","-pix_fmt","yuv420p",
                "-colorspace","bt709","-color_trc","bt709","-color_primaries","bt709",
                "-c:a","aac","-b:a","192k","-movflags","+faststart",str(output)]
    subprocess.run(command,check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--faixa",type=Path,required=True)
    parser.add_argument("--landing",type=Path,default=ROOT/"oculos_na_faixa.mp4")
    parser.add_argument("--landing-start",type=int,default=152)
    parser.add_argument("--landing-frames",type=int,default=166)
    args = parser.parse_args()
    old = ROOT.parent/"Zona_Invisivel_Cena_1_Seedance.mp4"
    arr = [
        Take(ROOT/"Vitrine_composta0001-0408.mp4",ROOT/"reflexo.mp4",0,380),
        Take(old,old,287,85,.86,speed=1.10),
        Take(args.faixa,args.faixa,80,22,.84,speed=1.41),
        Take(args.faixa,args.faixa,111,79,.82),
        Take(old,old,529,28,.36),
        Take(args.landing,ROOT/"rua.mp4",0,args.landing_frames,.65,args.landing_start),
    ]
    assemble(arr,ROOT/"cena_revisada_imagem.mp4")
    print("Duration",sum(take.frames for take in arr)/FPS)
