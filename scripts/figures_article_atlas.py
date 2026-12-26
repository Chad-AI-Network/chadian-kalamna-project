#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Figures de l'article atlas calculées à partir ...data/carte.json.
"""
from __future__ import annotations
import json, pathlib, re
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "blog" / "atlas"
OUT.mkdir(parents=True, exist_ok=True)
D = json.loads((ROOT / "assets/data/carte.json").read_text(encoding="utf-8"))

INK, INK2, INK3, RULE, PAPER = "#0c1222", "#3b4254", "#6b7183", "#d9dbe2", "#f6f5f1"
ACCENT = "#0a7446"
# rampe de verts du site (du plus clair au plus foncé)
RAMPE = ["#e3f4ea", "#bfe6cd", "#8fd3a9", "#4fbf83", "#0fb96f", "#0a7446"]
FONT = "Inter, 'Helvetica Neue', Arial, sans-serif"
SERIF = "Newsreader, Georgia, serif"

cnt = Counter()
for l in D["langues"]:
    for z in l.get("zones", []):
        cnt[z] += 1
REG = {r["id"]: r for r in D["regions"]}


def couleur(n: int) -> str:
    seuils = [2, 5, 9, 13, 20]
    for i, s in enumerate(seuils):
        if n <= s:
            return RAMPE[i]
    return RAMPE[-1]


# ------------------------------------------------------------- 1. carte
def carte() -> None:
    W, H = D["cadre"]["largeur"], D["cadre"]["hauteur"]
    x0, y0, x1, y1 = 40, 40, 1000, 1478           # recadrage sur le Tchad
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0 - 20} {y0} {x1 - x0 + 40} {y1 - y0 + 150}" font-family="{FONT}">',
             f'<rect x="{x0 - 20}" y="{y0}" width="{x1 - x0 + 40}" height="{y1 - y0 + 150}" fill="#ffffff"/>']
    for v in D["fond"]["voisins"]:
        parts.append(f'<path d="{v["d"]}" fill="{PAPER}" stroke="{RULE}" stroke-width="1.2"/>')
    for r in D["regions"]:
        n = cnt[r["id"]]
        parts.append(f'<path d="{r["d"]}" fill="{couleur(n)}" stroke="#ffffff" stroke-width="2.2"/>')
    for l in D["fond"]["lacs"]:
        parts.append(f'<path d="{l["d"]}" fill="#cfe0ee" stroke="#7ea7c9" stroke-width="1"/>')
    parts.append(f'<path d="{D["fond"]["tchad"]}" fill="none" stroke="{INK2}" stroke-width="2"/>')
    for r in D["regions"]:
        x, y = r["etiquette"]
        n = cnt[r["id"]]
        fonce = n > 9
        coul = "#ffffff" if fonce else INK
        nom = r["nom"].replace("Ville de ", "")
        parts.append(f'<text x="{x}" y="{y - 4}" text-anchor="middle" font-size="24" font-weight="700" fill="{coul}">{n}</text>')
        parts.append(f'<text x="{x}" y="{y + 16}" text-anchor="middle" font-size="12.5" fill="{coul}" stroke="{couleur(n)}" stroke-width="3.5" stroke-linejoin="round" paint-order="stroke">{nom}</text>')
    # légende
    ly = y1 + 40
    parts.append(f'<text x="{x0}" y="{ly}" font-size="15" font-weight="600" fill="{INK}">Langues parlées dans la région (hors arabe tchadien, véhiculaire partout)</text>')
    bornes = ["1-2", "3-5", "6-9", "10-13", "14-20", "21 et +"]
    for i, (c, b) in enumerate(zip(RAMPE, bornes)):
        x = x0 + i * 118
        parts.append(f'<rect x="{x}" y="{ly + 16}" width="110" height="16" fill="{c}"/>')
        parts.append(f'<text x="{x}" y="{ly + 52}" font-size="13" fill="{INK2}">{b}</text>')
    parts.append(f'<text x="{x0}" y="{ly + 90}" font-size="11.5" fill="{INK3}">Sources : catalogue Kalam-na et compléments sourcés (déc. 2026). Limites des régions : OCHA (2016). Pays voisins : Natural Earth.</text>')
    parts.append("</svg>")
    (OUT / "carte-langues-par-region.svg").write_text("\n".join(parts), encoding="utf-8")


# ------------------------------------------------------------- 2. barres
def barres() -> None:
    rows = sorted(((REG[k]["nom"].replace("Ville de ", ""), v) for k, v in cnt.items()), key=lambda x: -x[1])
    W, lh, gauche = 820, 30, 190
    H = 70 + lh * len(rows) + 50
    mx = max(v for _, v in rows)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="{FONT}">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<text x="0" y="26" font-size="17" font-weight="600" fill="{INK}">Nombre de langues par région</text>',
         f'<text x="0" y="48" font-size="12.5" fill="{INK3}">+ l\'arabe tchadien, langue véhiculaire dans les 23 régions</text>']
    for i, (nom, v) in enumerate(rows):
        y = 70 + i * lh
        w = (W - gauche - 60) * v / mx
        p.append(f'<text x="{gauche - 10}" y="{y + 19}" text-anchor="end" font-size="13.5" fill="{INK2}">{nom}</text>')
        p.append(f'<rect x="{gauche}" y="{y + 5}" width="{w:.1f}" height="20" rx="2" fill="{couleur(v)}" stroke="{ACCENT}" stroke-opacity="0.25"/>')
        p.append(f'<text x="{gauche + w + 8:.1f}" y="{y + 20}" font-size="13.5" font-weight="600" fill="{INK}">{v}</text>')
    p.append(f'<text x="0" y="{H - 14}" font-size="11.5" fill="{INK3}">Une langue parlée dans plusieurs régions compte dans chacune. Source : catalogue Kalam-na, décembre 2026.</text>')
    p.append("</svg>")
    (OUT / "barres-langues-par-region.svg").write_text("\n".join(p), encoding="utf-8")


# ---------------------------------------------------------- 3. frise
def frise() -> None:
    W, H = 900, 285
    jalons = [
        (1993, "RGPH-1", "avril 1993", "6 279 931 hab.", "répartition par ethnie"),
        (2009, "RGPH-2", "mai-juin 2009", "11 039 873 hab.", "chiffre définitif"),
        (2025, "Cartographie", "avril 2025", "RGPH-3", "lancement"),
        (2026, "Dénombrement", "20 juin - 6 août 2026", "4 314 752 ménages", "résultats à venir"),
    ]
    a0, a1, xg, xd = 1990, 2028, 50, 860
    def X(a): return xg + (a - a0) / (a1 - a0) * (xd - xg)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="{FONT}">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<line x1="{xg}" y1="120" x2="{xd}" y2="120" stroke="{INK3}" stroke-width="2"/>']
    for a in range(1990, 2029, 5):
        p.append(f'<text x="{X(a):.0f}" y="146" text-anchor="middle" font-size="11" fill="{INK3}">{a}</text>')
    hauts = [True, True, False, True]
    for (a, t, d, c, n), haut in zip(jalons, hauts):
        x = X(a + (0.4 if a == 2026 else 0))
        coul = ACCENT if a >= 2025 else INK
        p.append(f'<circle cx="{x:.1f}" cy="120" r="8" fill="{coul}" stroke="#fff" stroke-width="2"/>')
        y = 40 if haut else 175
        anchor = "end" if a == 2026 else ("start" if a == 1993 else "middle")
        dx = 6 if a == 2026 else 0
        p.append(f'<text x="{x + dx:.1f}" y="{y}" text-anchor="{anchor}" font-size="15" font-weight="700" fill="{coul}">{t}</text>')
        p.append(f'<text x="{x + dx:.1f}" y="{y + 18}" text-anchor="{anchor}" font-size="12" fill="{INK2}">{d}</text>')
        p.append(f'<text x="{x + dx:.1f}" y="{y + 36}" text-anchor="{anchor}" font-size="12.5" font-weight="600" fill="{INK}">{c}</text>')
        p.append(f'<text x="{x + dx:.1f}" y="{y + 52}" text-anchor="{anchor}" font-size="11.5" fill="{INK3}">{n}</text>')
    p.append(f'<text x="{xg}" y="{H - 6}" font-size="11" fill="{INK3}">Sources : INSEED, UNFPA Tchad, presse tchadienne (Onama, Tchadinfos, Alwihda). Aucun résultat démographique du RGPH-3 publié au 21 décembre 2026.</text>')
    p.append("</svg>")
    (OUT / "frise-recensements.svg").write_text("\n".join(p), encoding="utf-8")


# ---------------------------------------------------- 4. vignette mosaïque
def mosaique() -> None:
    """48 × 27 cases : la silhouette du Tchad, chaque case colorée selon le
    nombre de langues de la région qu'elle recouvre (fond sombre des autres
    vignettes du blog)."""
    from shapely.geometry import Point
    from shapely.geometry import Polygon, MultiPolygon
    def parse(d):
        polys = []
        for sous in re.findall(r"M([^MZ]+)Z", d):
            pts = [tuple(map(float, p.split(","))) for p in sous.split("L")]
            if len(pts) >= 3:
                polys.append(Polygon(pts))
        return MultiPolygon(polys) if len(polys) > 1 else polys[0]
    formes = {r["id"]: parse(r["d"]) for r in D["regions"]}
    x0, x1, y0, y1 = 40, 1000, 50, 1480
    sc = min(26 * 1.0 / (y1 - y0), 46 / (x1 - x0))
    ox = (48 - (x1 - x0) * sc) / 2
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 27" shape-rendering="crispEdges"><rect width="48" height="27" fill="#211f1e"/>']
    vifs = ["#3a5a47", "#3f8f62", "#0fb96f", "#5fd39a", "#f8a959", "#fecb00"]
    for j in range(27):
        for i in range(48):
            x = x0 + (i + 0.5 - ox) / sc
            y = y0 + (j + 0.5 - 0.5) / sc
            pt = Point(x, y)
            for rid, g in formes.items():
                if g.contains(pt):
                    n = cnt[rid]
                    k = 0 if n <= 2 else 1 if n <= 5 else 2 if n <= 9 else 3 if n <= 13 else 4 if n <= 20 else 5
                    out.append(f'<rect x="{i}" y="{j}" width="1" height="1" fill="{vifs[k]}"/>')
                    break
    out.append("</svg>")
    (ROOT / "assets/img/mosaique/couv-atlas.svg").write_text("".join(out), encoding="utf-8")


if __name__ == "__main__":
    carte(); barres(); frise(); mosaique()
    print("figures écrites dans", OUT.relative_to(ROOT))
    print(sorted(((REG[k]["nom"], v) for k, v in cnt.items()), key=lambda x: -x[1]))
