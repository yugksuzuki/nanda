import argparse
from pathlib import Path
import subprocess

import numpy as np

ROOT = Path(__file__).resolve().parent
RATE = 48000


def decode(path):
    command = ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0",
               "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"]
    try:
        audio = subprocess.check_output(command, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        return np.empty((0, 2), dtype=np.float32)
    return np.frombuffer(audio, dtype="<f4").reshape(-1, 2).copy()


def taper(data, fade_in, fade_out):
    start = min(len(data), round(fade_in * RATE))
    end = min(len(data), round(fade_out * RATE))
    if start:
        data[:start] *= np.linspace(0, 1, start)[:, None]
    if end:
        data[-end:] *= np.linspace(1, 0, end)[:, None]


def bed(path, count):
    material = decode(path)[:count]
    out = np.zeros((count, 2), dtype=np.float32)
    out[:len(material)] = material
    return out


class Mix:
    def __init__(self, duration):
        self.samples = round(duration * RATE)
        self.time = np.arange(self.samples) / RATE
        self.signal = np.zeros((self.samples, 2), dtype=np.float32)

    def add(self, data, time=0, offset=0, duration=None, peak=None,
            gain=1, fades=(0, 0), pan=None):
        start = round(time * RATE)
        stop_offset = len(data) if duration is None else round((offset + duration) * RATE)
        audio = data[round(offset * RATE):stop_offset].copy()
        if start < 0:
            audio = audio[-start:]
            start = 0
        audio = audio[:self.samples - start]
        if not len(audio):
            return
        if peak is not None:
            audio *= (10 ** (peak / 20)) / max(np.quantile(np.abs(audio), .998), 0.00015)
        if pan is not None:
            motion = np.linspace(pan[0], pan[1], len(audio))
            mono = audio.mean(axis=1).copy()
            audio[:, 0] = mono * np.sqrt((1 - motion) / 2)
            audio[:, 1] = mono * np.sqrt((1 + motion) / 2)
        taper(audio, *fades)
        self.signal[start:start + len(audio)] += gain * audio

    def effect(self, name, **kwargs):
        self.add(decode(ROOT / "som" / (name + ".mp3")), **kwargs)

    def write(self, path):
        # Saturate only very loud brief coincidences instead of scaling down the whole scene.
        audio = self.signal
        threshold, max_peak = .66, .84
        absolute = np.abs(audio)
        loud = absolute > threshold
        audio[loud] = np.sign(audio[loud]) * (
            threshold + (max_peak - threshold) *
            np.tanh((absolute[loud] - threshold) / (max_peak - threshold))
        )
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2",
                        "-ar", str(RATE), "-i", "-", "-c:a", "pcm_s24le", str(path)],
                       input=audio.astype("<f4").tobytes(), check=True)


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("--picture", type=Path, required=True)
    parser.add_argument("--duration", type=float, required=True)
    parser.add_argument("--corner", type=float, required=True)
    parser.add_argument("--vanishes", type=float, required=True)
    parser.add_argument("--reappears", type=float, required=True)
    parser.add_argument("--horn", type=float, required=True)
    parser.add_argument("--impact", type=float, required=True)
    parser.add_argument("--drop", type=float, required=True)
    return parser.parse_args()


def main():
    args = arguments()
    mix = Mix(args.duration)
    native = bed(args.picture, mix.samples)
    # Keep breath and cloth close. Duck the production track behind the catalog car.
    native_level = np.interp(mix.time, [
        0, args.corner - .3, args.corner + .55, args.horn - .30,
        args.horn + .25, args.impact + .18, args.duration,
    ], [.76, .71, .48, .39, .28, .52, .67])
    mix.signal += native * native_level[:, None]

    mix.effect("rain", offset=31, duration=args.duration, peak=-27, fades=(.28, .45))
    mix.effect("steps", time=0, offset=1.27, duration=2.4, peak=-25, fades=(.025, .18),
               pan=(.03, -.04))
    mix.effect("ofego", time=0, offset=1.45, duration=2.92, peak=-19,
               fades=(.08, .68), pan=(.04, 0))
    mix.effect("ofego", time=args.corner - .82, offset=9.6, duration=4.83, peak=-15.5,
               fades=(.29, .72), pan=(.06, -.04))
    mix.effect("steps", time=args.corner + .23, offset=1.7, duration=2.38, peak=-22,
               fades=(.06, .36), pan=(-.06, .1))
    mix.effect("engine", time=args.impact - 7.0, offset=.0, duration=7.72,
               peak=-10.5, fades=(.58, .34), pan=(.76, .08))
    mix.effect("horn", time=args.horn - .08, offset=7.95, duration=1.18,
               peak=-11, fades=(.07, .29), pan=(.52, .19))
    mix.effect("impacto", time=args.impact - .03, duration=.77, peak=-9,
               fades=(.004, .16), pan=(.23, .06))
    mix.effect("frames", time=args.drop - .035, offset=0, duration=.61,
               peak=-17, fades=(.002, .12), pan=(.11, -.06))

    score = bed(ROOT / "som" / "partitura.mp3", mix.samples)
    score_peak = max(np.quantile(np.abs(score), .998), .00015)
    score *= 10 ** (-16.5 / 20) / score_peak
    envelope = np.interp(mix.time, [
        0, 2.4, args.vanishes - .6, args.vanishes, args.reappears - .15,
        args.reappears + .26, args.corner, args.horn - .23, args.horn - .025,
        args.horn + .43, args.impact - .30, args.impact,
        args.impact + 2.5, args.duration - 2, args.duration,
    ], [.22, .47, .82, .08, .08, .89, .66, .79, .29, .37, .65, 0, 0, .21, 0])
    mix.signal += score * envelope[:, None]
    mix.write(ROOT / "Cena_01_som_final.wav")


if __name__ == "__main__":
    main()
