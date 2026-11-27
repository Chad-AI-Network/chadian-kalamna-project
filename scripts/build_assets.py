#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Génère les visuels d'identité de Kalam-na à partir des enregistrements réels
du corpus (images/*.wav).

Sorties (assets/img/) :
  - onde-bebote.svg        onde de l'échantillon bebote (hero)
  - onde-ngambay.svg       onde de l'échantillon ngambay (filet de section)
  - onde-sar.svg           onde de l'échantillon sar (filet de section)
  - spectrogramme-ngambay.png  spectrogramme STFT réel (section Recherche)

Aucune donnée n'est inventée : tout est calculé depuis les fichiers audio
versionnés dans le dépôt.

Usage :  python3 scripts/build_assets.py
"""
from __future__ import annotations

import pathlib
import wave

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "images"
OUT = ROOT / "assets" / "img"
OUT.mkdir(parents=True, exist_ok=True)


def read_wav(path: pathlib.Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        raw = w.readframes(n)
        dtype = {1: np.uint8, 2: np.int16, 4: np.int32}[w.getsampwidth()]
        x = np.frombuffer(raw, dtype=dtype).astype(np.float64)
        if w.getnchannels() > 1:
            x = x.reshape(-1, w.getnchannels()).mean(axis=1)
    if x.size:
        peak = np.abs(x).max()
        if peak:
            x = x / peak
    return x, sr


def envelope(x: np.ndarray, bars: int) -> np.ndarray:
    """RMS par tranche, normalisé, avec un plancher visuel."""
    edges = np.linspace(0, x.size, bars + 1).astype(int)
    env = np.array(
        [np.sqrt(np.mean(x[a:b] ** 2)) if b > a else 0.0 for a, b in zip(edges[:-1], edges[1:])]
    )
    if env.max():
        env = env / env.max()
    # léger gamma pour rendre les parties faibles lisibles
    return np.clip(env**0.62, 0.012, 1.0)


def svg_wave(
    name: str,
    wav: str,
    bars: int = 240,
    width: int = 1600,
    height: int = 320,
    gap_ratio: float = 0.42,
    label: str = "",
) -> None:
    x, sr = read_wav(SRC / wav)
    env = envelope(x, bars)
    step = width / bars
    bw = step * (1 - gap_ratio)
    mid = height / 2
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" preserveAspectRatio="none" '
        f'aria-label="{label}" fill="currentColor">'
    ]
    for i, v in enumerate(env):
        h = max(v * (height * 0.94), 1.4)
        xx = i * step + (step - bw) / 2
        parts.append(
            f'<rect x="{xx:.2f}" y="{mid - h / 2:.2f}" width="{bw:.2f}" '
            f'height="{h:.2f}" rx="{min(bw / 2, 1.5):.2f}"/>'
        )
    parts.append("</svg>")
    (OUT / name).write_text("".join(parts), encoding="utf-8")
    print(f"  {name}  ({bars} barres, {x.size / sr:.2f} s)")


def spectrogram_png(
    name: str,
    wav: str,
    width: int = 1400,
    height: int = 360,
    n_fft: int = 1024,
    fmax: int = 8000,
) -> None:
    """STFT réelle, rendue avec la rampe chromatique de Kalam-na (encre → sarcelle → ambre)."""
    x, sr = read_wav(SRC / wav)
    hop = max(1, (x.size - n_fft) // width)
    win = np.hanning(n_fft)
    cols = []
    for start in range(0, max(1, x.size - n_fft), hop):
        seg = x[start : start + n_fft] * win
        mag = np.abs(np.fft.rfft(seg))
        cols.append(mag)
    S = np.array(cols).T  # (freq, time)
    freqs = np.fft.rfftfreq(n_fft, 1 / sr)
    S = S[freqs <= fmax]
    S = 20 * np.log10(S + 1e-9)
    S = np.clip((S - S.max() + 72) / 72, 0, 1)  # 72 dB de dynamique

    # rééchantillonnage vers la taille cible
    fi = np.linspace(0, S.shape[0] - 1, height).astype(int)
    ti = np.linspace(0, S.shape[1] - 1, width).astype(int)
    S = S[fi][:, ti][::-1]  # graves en bas

    # rampe : encre profonde → sarcelle → ambre → crème
    stops = np.array(
        [
            [0.00, 0x0B, 0x0E, 0x13],
            [0.32, 0x0C, 0x3A, 0x40],
            [0.58, 0x0A, 0x5F, 0x67],
            [0.78, 0xC2, 0x74, 0x0E],
            [1.00, 0xF6, 0xE4, 0xC3],
        ]
    )
    pos, cols_rgb = stops[:, 0], stops[:, 1:]
    rgb = np.stack(
        [np.interp(S.ravel(), pos, cols_rgb[:, c]) for c in range(3)], axis=-1
    ).reshape(height, width, 3)
    Image.fromarray(rgb.astype(np.uint8)).save(OUT / name, optimize=True)
    print(f"  {name}  ({width}×{height}, 0–{fmax} Hz, {x.size / sr:.2f} s)")


if __name__ == "__main__":
    print("Génération des visuels depuis les enregistrements du corpus :")
    svg_wave(
        "onde-bebote.svg",
        "Beb1SS01.wav",
        bars=260,
        label="Onde de l'échantillon bebote du corpus Kalam-na",
    )
    svg_wave(
        "onde-ngambay.svg",
        "Nga2190SS01.wav",
        bars=180,
        height=200,
        label="Onde de l'échantillon ngambay du corpus Kalam-na",
    )
    svg_wave(
        "onde-sar.svg",
        "Sar595SS01.wav",
        bars=180,
        height=200,
        label="Onde de l'échantillon sar du corpus Kalam-na",
    )
    spectrogram_png("spectrogramme-ngambay.png", "Nga2190SS01.wav")
    print("Terminé.")
