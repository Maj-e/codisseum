"""Codifica una imagen con la flag en SSTV Martin M1 (VIS 44)."""
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FLAG = "flag{3c0_d3_l4_z0n4_nul4}"
RATE = 22050
W, H = 320, 256


def make_image() -> Image.Image:
    img = Image.new("RGB", (W, H), (10, 10, 30))
    d = ImageDraw.Draw(img)
    d.text((W // 2, 50), "ZONA NULA", fill=(255, 200, 0), font=ImageFont.load_default(size=36), anchor="mm")
    d.text((W // 2, 130), FLAG, fill=(255, 255, 255), font=ImageFont.load_default(size=20), anchor="mm")
    d.text((W // 2, 210), "CODISSEUM", fill=(120, 180, 255), font=ImageFont.load_default(size=24), anchor="mm")
    return img


def build(out_dir: Path):
    px = np.asarray(make_image(), dtype=np.float64)
    segs = []  # (frecuencia o array de frecuencias, duración en s)

    def tone(f, ms):
        segs.append((f, ms / 1000))

    tone(1900, 300); tone(1200, 10); tone(1900, 300); tone(1200, 30)
    vis = 44
    bits = [(vis >> i) & 1 for i in range(7)]
    for b in bits + [sum(bits) % 2]:
        tone(1100 if b else 1300, 30)
    tone(1200, 30)

    scan = 0.146432
    for y in range(H):
        tone(1200, 4.862); tone(1500, 0.572)
        for ch in (1, 2, 0):  # G, B, R
            segs.append((1500 + 800 * px[y, :, ch] / 255, scan))
            tone(1500, 0.572)

    # síntesis con fase continua, con tiempo acumulado exacto
    freq = []
    t_acc, n_acc = 0.0, 0
    for f, dur in segs:
        t_acc += dur
        n = int(round(t_acc * RATE)) - n_acc
        n_acc += n
        if np.isscalar(f):
            freq.append(np.full(n, f, dtype=np.float64))
        else:
            idx = np.minimum((np.arange(n) * len(f) / n).astype(int), len(f) - 1)
            freq.append(f[idx])
    freq = np.concatenate(freq)
    phase = 2 * np.pi * np.cumsum(freq) / RATE
    data = (np.sin(phase) * 28000).astype("<i2")

    out_dir.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_dir / "transmision_zona_nula.wav"), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(RATE)
        wf.writeframes(data.tobytes())
