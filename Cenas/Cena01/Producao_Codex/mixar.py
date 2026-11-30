from pathlib import Path
import subprocess
import wave

import numpy as np

ROOT = Path(__file__).resolve().parent
RATE = 48000
LENGTH = 30 * RATE


def read(name):
    args = ["ffmpeg", "-v", "error", "-i", str(ROOT / "audio" / (name + ".mp3")),
            "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-"]
    return np.frombuffer(subprocess.check_output(args), dtype="<f4").reshape(-1, 2).copy()


def place(name, start, duration, gain, fade_in=.08, fade_out=.18, offset=0):
    signal = read(name)
    a = round(offset * RATE)
    n = min(round(duration * RATE), len(signal) - a, LENGTH - round(start * RATE))
    signal = signal[a:a+n]
    amp = max(np.percentile(np.abs(signal), 99.6), 0.002)
    signal *= (10 ** (gain / 20)) / amp
    fi, fo = min(round(fade_in*RATE), n), min(round(fade_out*RATE), n)
    if fi:
        signal[:fi] *= np.linspace(0, 1, fi)[:,None]
    if fo:
        signal[-fo:] *= np.linspace(1, 0, fo)[:,None]
    result = np.zeros((LENGTH, 2), dtype=np.float32)
    pos = round(start*RATE)
    result[pos:pos+n] = signal
    return result


def write(name, signal):
    max_amplitude = np.max(np.abs(signal))
    if max_amplitude > .89:
        signal = signal * (.89 / max_amplitude)
    with wave.open(str(ROOT / (name + ".wav")), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((signal * 32767).astype("<i2").tobytes())


dry = (
    place("vento_1", 0, 23.6, -27, .25, .35)
    + place("chuva_1", 24.28, 5.72, -28, .67, .45, offset=10)
    + place("plano01_sfx_1", 0, 4.91, -11, .03, .3)
    + place("plano02_sfx_1", 4.88, 4.12, -11, .1, .3)
    + place("plano03_sfx_1", 8.84, 3.27, -12, .13, .27)
    + place("plano04_sfx_1", 11.95, 4.98, -12, .1, .18)
    + place("plano04_sfx_1", 16.62, 1.41, -17, .20, .45, offset=1.3)
    + place("plano05_sfx_1", 20.39, 3.21, -9, .12, .19)
    + place("plano06_sfx_1", 21.67, 1.97, -14, .35, .10, offset=1.7)
    + place("plano07_sfx_1", 23.57, .67, -4, .004, .10)
    + place("plano08_sfx_1", 24.4, 2.27, -12, .018, .4)
)
write("som_cena1_ambiente", dry)
score = (place("trilha_1", 0, 8.9, -29, .6, .9)
         + place("trilha_1", 12.15, 11.35, -24, 1.1, .14, offset=12.15))
write("som_cena1_trilha", dry + score)
