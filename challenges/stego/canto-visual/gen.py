"""Dibuja la flag en el espectrograma de un .wav."""
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FLAG = "flag{LIR4_D3_APOLO_REVELADA}"
RATE = 44100
F_MIN, F_MAX = 2000, 9000
COL_SECONDS = 0.012


def build(out_dir: Path):
    font = ImageFont.load_default(size=56)
    w = int(font.getlength(FLAG)) + 40
    img = Image.new("L", (w, 90), 0)
    ImageDraw.Draw(img).text((20, 12), FLAG, fill=255, font=font)
    rows = 120
    img = img.resize((w, rows))
    px = np.asarray(img, dtype=np.float32) / 255.0          # (rows, cols)

    n = int(px.shape[1] * COL_SECONDS * RATE)
    t = np.arange(n) / RATE
    col_idx = np.minimum((t / COL_SECONDS).astype(int), px.shape[1] - 1)
    freqs = np.linspace(F_MAX, F_MIN, rows)                   # fila 0 = arriba = agudo
    rng = np.random.default_rng(13)
    sig = np.zeros(n, dtype=np.float64)
    for r in range(rows):
        amp = px[r, col_idx]
        if amp.max() > 0:
            sig += amp * np.sin(2 * np.pi * freqs[r] * t + rng.uniform(0, 2 * np.pi))

    # zumbido de la lira + algo de ruido para que al oído no se entienda nada
    hum = 0.25 * np.sin(2 * np.pi * 220 * t) + 0.15 * np.sin(2 * np.pi * 330 * t)
    sig = sig / np.abs(sig).max() * 0.6 + hum + rng.normal(0, 0.02, n)
    pad = np.zeros(RATE // 2)
    sig = np.concatenate([pad, sig, pad])
    data = (sig / np.abs(sig).max() * 32000).astype("<i2")

    out_dir.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_dir / "profecia_apolo.wav"), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(RATE)
        wf.writeframes(data.tobytes())
