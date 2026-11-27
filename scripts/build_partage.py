#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Images d'aperçu pour le partage (Facebook, LinkedIn, WhatsApp, X…).

Les réseaux sociaux n'affichent pas les images SVG. Ce script rend en PNG :
  - la couverture de chaque article (champ « couverture » de posts/*.qmd)
    -> assets/img/partage/couv-*.png, 1200 × 675 ;
  - l'image par défaut du site : le logotype et le panorama du Tchad
    -> assets/img/partage/kalam-na.png, 1200 × 630.
Chaque article déclare son image dans son en-tête :  image: "../assets/img/partage/couv-….png"
L'image par défaut est déclarée dans _quarto.yml (website > image).

Outils nécessaires : rsvg-convert (paquet librsvg2-bin) et Pillow.
Les PNG sont versionnés avec le site : ce script ne tourne pas au déploiement,
seulement quand une couverture change.

Usage :  python3 scripts/build_partage.py
"""
from __future__ import annotations

import pathlib
import re
import shutil
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "partage"
FOND = (33, 31, 30)          # --kn-marine


def rsvg(src: pathlib.Path, dest: pathlib.Path, largeur: int, hauteur: int | None = None) -> None:
    cmd = [shutil.which("rsvg-convert") or "rsvg-convert", "-w", str(largeur)]
    if hauteur:
        cmd += ["-h", str(hauteur)]
    subprocess.run(cmd + ["-o", str(dest), str(src)], check=True)


def main() -> None:
    from PIL import Image

    OUT.mkdir(parents=True, exist_ok=True)
    faits = []
    for post in sorted((ROOT / "posts").glob("*.qmd")):
        m = re.search(r'^couverture:\s*"?([^"\n]+)"?', post.read_text(encoding="utf-8"), re.M)
        if not m:
            continue
        svg = ROOT / m.group(1).strip()
        png = OUT / (svg.stem + ".png")
        rsvg(svg, png, 1200, 675)
        attendu = f"../assets/img/partage/{png.name}"
        if attendu not in post.read_text(encoding="utf-8"):
            print(f"  à ajouter dans l'en-tête de {post.name} :  image: \"{attendu}\"")
        faits.append(png.name)

    # image par défaut : logotype clair au centre, panorama en bas
    with tempfile.TemporaryDirectory() as tmp:
        logo, pano = pathlib.Path(tmp) / "logo.png", pathlib.Path(tmp) / "pano.png"
        rsvg(ROOT / "assets" / "img" / "logo-kalam-na-clair.svg", logo, 560)
        rsvg(ROOT / "assets" / "img" / "panorama-tchad.svg", pano, 1200)
        toile = Image.new("RGB", (1200, 630), FOND)
        l = Image.open(logo).convert("RGBA")
        p = Image.open(pano).convert("RGBA")
        p = p.crop((0, 0, p.width, int(p.height * 48 / 63)))      # le paysage, sans les noms de provinces
        toile.paste(p, (0, 630 - p.height), p)
        toile.paste(l, ((1200 - l.width) // 2, (630 - p.height - l.height) // 2), l)
        toile.save(OUT / "kalam-na.png", optimize=True)
    faits.append("kalam-na.png")
    print("images de partage :", ", ".join(faits))


if __name__ == "__main__":
    main()
