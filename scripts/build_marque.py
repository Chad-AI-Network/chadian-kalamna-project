#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Le logotype de Kalam-na : le nom seul, en pixels, en deux couleurs.

« Kalam » dans la couleur du texte, « -na » en orange. Pas d'icône : le
nom est la marque. Les lettres sont dessinées case par case (fûts de deux
cases, traverses d'une case), dans le même esprit que les pictogrammes et
les illustrations en mosaïque du site.

Sorties (assets/img/)
  logo-kalam-na-encre.svg   pour fond clair  : « Kalam » anthracite, « -na » orange soutenu
  logo-kalam-na-clair.svg   pour fond sombre : « Kalam » blanc, « -na » orange
  favicon.svg               l'initiale et le trait d'union, sur carré anthracite

L'en-tête charge l'un ou l'autre selon le thème (section 4 de
assets/css/kalam-na.css) ; le pied de page, toujours sombre, utilise la
version claire.

Pour retoucher une lettre : modifier sa grille ci-dessous (« # » = case
pleine), puis  python3 scripts/build_marque.py
"""
from __future__ import annotations

import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"

ENCRE, BLANC = "#211f1e", "#ffffff"
ORANGE, ORANGE_SOUTENU = "#f8a959", "#dd6b12"

# Neuf rangées. Les minuscules occupent les six du bas.
LETTRES = {
    "K": ["##...##",
          "##..##.",
          "##.##..",
          "####...",
          "###....",
          "####...",
          "##.##..",
          "##..##.",
          "##...##"],
    "a": ["......",
          "......",
          "......",
          ".####.",
          "....##",
          ".#####",
          "##..##",
          "##..##",
          ".#####"],
    "l": ["##"] * 9,
    "m": ["........",
          "........",
          "........",
          "#######.",
          "##.##.##",
          "##.##.##",
          "##.##.##",
          "##.##.##",
          "##.##.##"],
    "-": ["....",
          "....",
          "....",
          "....",
          "....",
          "####",
          "####",
          "....",
          "...."],
    "n": ["......",
          "......",
          "......",
          "#####.",
          "##..##",
          "##..##",
          "##..##",
          "##..##",
          "##..##"],
}
RANGS = 9
ESPACE = 1          # une case entre deux lettres
MOT = [("K", 0), ("a", 0), ("l", 0), ("a", 0), ("m", 0), ("-", 1), ("n", 1), ("a", 1)]   # 0 : « Kalam », 1 : « -na »


def cases(grille, x0, y0=0):
    """Rectangles d'une lettre : les suites de cases pleines d'une rangée sont fusionnées."""
    out = []
    for y, rang in enumerate(grille):
        x = 0
        while x < len(rang):
            if rang[x] == "#":
                debut = x
                while x < len(rang) and rang[x] == "#":
                    x += 1
                out.append((x0 + debut, y0 + y, x - debut, 1))
            else:
                x += 1
    return out


def rects(liste, k=1.0, dx=0.0, dy=0.0):
    return "".join(f'<rect x="{dx + x * k:g}" y="{dy + y * k:g}" width="{w * k:g}" height="{h * k:g}"/>' for x, y, w, h in liste)


def mot():
    parts, x = ([], []), 0
    for lettre, part in MOT:
        g = LETTRES[lettre]
        assert len(g) == RANGS and len({len(r) for r in g}) == 1, lettre
        parts[part].extend(cases(g, x))
        x += len(g[0]) + ESPACE
    return parts, x - ESPACE


def main() -> None:
    (kalam, na), largeur = mot()
    for nom, c1, c2 in (("encre", ENCRE, ORANGE_SOUTENU), ("clair", BLANC, ORANGE)):
        (IMG / f"logo-kalam-na-{nom}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largeur} {RANGS}" shape-rendering="crispEdges">'
            f"<title>Kalam-na</title><g fill=\"{c1}\">{rects(kalam)}</g><g fill=\"{c2}\">{rects(na)}</g></svg>\n",
            encoding="utf-8")
    # icône d'onglet : le K (7 × 9 cases de 2,5) et le trait d'union en orange
    k = 2.5
    initiale = cases(LETTRES["K"], 0)
    (IMG / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="32" height="32">'
        '<rect width="32" height="32" rx="7" fill="#211f1e"/>'
        f'<g fill="{BLANC}" shape-rendering="crispEdges">{rects(initiale, k=k, dx=4.5, dy=4.75)}</g>'
        f'<rect x="19.5" y="14.75" width="8" height="2.5" fill="{ORANGE}" shape-rendering="crispEdges"/></svg>\n',
        encoding="utf-8")
    ancien = IMG / "marque.svg"
    if ancien.exists():
        ancien.unlink()                 # l'ancienne icône n'est plus utilisée nulle part
    print(f"logotype : {largeur} × {RANGS} cases (rapport {largeur / RANGS:.3f}) "
          f"-> logo-kalam-na-encre.svg, logo-kalam-na-clair.svg, favicon.svg")


if __name__ == "__main__":
    main()
