#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sons provisoires pour « D'autres voix du Tchad » (page d'accueil).

Ce ne sont PAS des enregistrements de langue, et ils ne cherchent pas à en
imiter : un court motif de trois notes, différent pour chaque voix, tient la
place de l'extrait en attendant le vrai. La page les signale comme
« Son provisoire » (colonne « provisoire » de data/voix_regions.csv).

Le script ne remplace JAMAIS un fichier existant : il ne crée que les sons
qui manquent, pour les lignes marquées provisoires. Un vrai enregistrement
déposé à la place n'est donc jamais écrasé.

Format : MP3 si le chemin finit par .mp3 et que ffmpeg est installé,
sinon WAV (16 bits, mono, 22 050 Hz).

Usage :  python3 scripts/build_sons_provisoires.py
"""
from __future__ import annotations

import csv
import math
import pathlib
import shutil
import struct
import subprocess
import tempfile
import wave

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "voix_regions.csv"
TAUX = 22050
# gamme pentatonique (Hz) ; chaque voix y prend trois notes différentes
GAMME = [392.00, 440.00, 523.25, 587.33, 659.25, 783.99, 880.00]


def note(freq: float, duree: float) -> list[float]:
    n = int(TAUX * duree)
    out = []
    for i in range(n):
        t = i / TAUX
        env = min(1.0, t / 0.012) * math.exp(-t * 5.5)          # attaque brève, extinction douce
        v = (math.sin(2 * math.pi * freq * t) * 0.75
             + math.sin(2 * math.pi * freq * 2 * t) * 0.18 * math.exp(-t * 9)
             + math.sin(2 * math.pi * freq * 3 * t) * 0.07 * math.exp(-t * 14))
        out.append(v * env)
    return out


def motif(rang: int) -> list[float]:
    i = rang * 2
    notes = [GAMME[(i) % 7], GAMME[(i + 2 + rang % 2) % 7], GAMME[(i + 4) % 7]]
    echantillons: list[float] = []
    for k, f in enumerate(notes):
        echantillons += note(f, 0.42 if k < 2 else 0.8)
    echantillons += [0.0] * int(TAUX * 0.15)
    crete = max(abs(x) for x in echantillons) or 1.0
    return [x / crete * 0.55 for x in echantillons]


def ecrire_wav(chemin: pathlib.Path, ech: list[float]) -> None:
    with wave.open(str(chemin), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TAUX)
        w.writeframes(b"".join(struct.pack("<h", int(x * 32767)) for x in ech))


def main() -> None:
    ffmpeg = shutil.which("ffmpeg")
    crees, gardes = [], []
    for rang, v in enumerate(csv.DictReader(SRC.open(encoding="utf-8", newline=""))):
        if (v.get("provisoire") or "").strip().lower() not in ("oui", "1", "true", "x"):
            continue
        cible = ROOT / v["audio"].strip()
        if cible.exists():
            gardes.append(cible.name)
            continue
        cible.parent.mkdir(parents=True, exist_ok=True)
        ech = motif(rang)
        if cible.suffix.lower() == ".mp3" and ffmpeg:
            with tempfile.TemporaryDirectory() as tmp:
                wav = pathlib.Path(tmp) / "son.wav"
                ecrire_wav(wav, ech)
                subprocess.run([ffmpeg, "-loglevel", "error", "-y", "-i", str(wav), "-ac", "1",
                                "-codec:a", "libmp3lame", "-b:a", "48k", str(cible)], check=True)
        elif cible.suffix.lower() == ".wav":
            ecrire_wav(cible, ech)
        else:
            raise SystemExit(f"{cible.name} : ffmpeg est nécessaire pour ce format ; "
                             "mettez un chemin en .wav dans data/voix_regions.csv")
        crees.append(cible.name)
    print(f"sons provisoires créés : {', '.join(crees) or 'aucun'}")
    if gardes:
        print(f"déjà présents, laissés tels quels : {', '.join(gardes)}")


if __name__ == "__main__":
    main()
