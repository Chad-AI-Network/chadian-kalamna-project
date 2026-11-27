#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Le nuage des langues : les 127 langues du catalogue, un point par langue,
regroupées par famille puis par branche (classification Glottolog du
catalogue). Écrit _includes/_nuage.qmd, inclus en tête de la page Recherche.

Ce que le nuage affirme : l'appartenance de chaque langue à sa famille et à
sa branche, et lesquelles sont documentées par le projet. Ce qu'il n'affirme
PAS : la position d'un point n'a aucune valeur géographique ni linguistique
à l'intérieur de son groupe — c'est une spirale, choisie pour la lisibilité.

Source : assets/data/langues.json (lui-même issu de data/langues_tchad.csv).
À relancer quand le catalogue change :  python3 scripts/build_nuage.py

Note technique : les points sont des <g data-href>, pas des <a>. Un <a> SVG
expose href comme objet, ce qui fait échouer le script de navigation de
Quarto. Le clic est géré par assets/js/recherche.js ; sans JavaScript, le
lien « Explorer les 127 langues » sous le nuage mène au catalogue.
"""
from __future__ import annotations

import html
import json
import math
import pathlib
import random

ROOT = pathlib.Path(__file__).resolve().parent.parent
L, H, PAS = 640, 500, 10.4

# branche Glottolog -> libellé français
BRANCHES = {
    "Chadic": "Tchadique", "Semitic": "Sémitique", "Central Sudanic": "Sara-Bongo-Baguirmi", "Maban": "Maban",
    "Saharan": "Saharien", "Furan": "Fur", "Tamaic": "Tama", "Dajuic": "Dadjo", "Volta-Congo": "Volta-Congo",
    "North-Central Atlantic": "Atlantique",
}
# famille -> (classe CSS, centre du groupe principal)
FAMILLES = {
    "Afro-asiatique": ("aa", (198, 150)),
    "Nilo-saharienne": ("ns", (452, 262)),
    "Niger-Congo": ("nc", (196, 392)),
}
# angles (degrés) où poser les branches secondaires autour de la principale
ANGLES = {"Afro-asiatique": [-28, 34], "Nilo-saharienne": [-152, -98, -44, -5, 40, 118], "Niger-Congo": [-158]}
# branche -> libellé hors arbre
BRANCHES["Bookkeeping"] = "Hors arbre Glottolog"


def branche(l):
    c = [p.strip() for p in l["classification"].split(">")]
    if l["phylum"] == "Nilo-saharienne":
        return c[0]
    return c[1] if len(c) > 1 and c[1] else (c[0] if c else "")


def spirale(n, cx, cy):
    """n points en spirale de Fermat autour de (cx, cy)."""
    return [(cx + PAS * math.sqrt(i + 0.6) * math.cos(i * 2.39996323),
             cy + PAS * math.sqrt(i + 0.6) * math.sin(i * 2.39996323)) for i in range(n)]


def main():
    d = json.loads((ROOT / "assets" / "data" / "langues.json").read_text(encoding="utf-8"))
    langues = d["langues"]
    rnd = random.Random(127)
    points, cercles, etiquettes = [], [], []

    for fam, (classe, (cx, cy)) in FAMILLES.items():
        groupe = {}
        for l in langues:
            if l["phylum"] == fam:
                groupe.setdefault(branche(l), []).append(l)
        ordre = sorted(groupe.items(), key=lambda kv: -len(kv[1]))
        (nom0, grand), autres = ordre[0], ordre[1:]
        r0 = PAS * math.sqrt(len(grand))
        blocs = [(nom0, grand, cx, cy, r0)]
        for (nom, ls), angle in zip(autres, ANGLES[fam]):
            r = PAS * math.sqrt(len(ls))
            dist = r0 + r + 26
            a = math.radians(angle)
            blocs.append((nom, ls, cx + dist * math.cos(a), cy + dist * math.sin(a), r))
        for nom, ls, bx, by, r in blocs:
            # les langues documentées d'abord : elles occupent le cœur de la spirale
            ls = sorted(ls, key=lambda l: (not l["documentee"], l["nom"]))
            for l, (x, y) in zip(ls, spirale(len(ls), bx, by)):
                points.append((l, classe, x, y, BRANCHES.get(nom, nom)))
            lib = BRANCHES.get(nom, nom)
            # seuls les groupes d'au moins cinq langues sont cerclés et nommés ;
            # les autres se lisent au survol de leurs points
            if len(ls) >= 5:
                cercles.append((bx, by, r + 9))
                if nom == "Central Sudanic":          # sous le groupe : le dessus est occupé
                    etiquettes.append((bx - 26, by + r + 24, f"{lib} · {len(ls)}".upper(), "middle"))
                else:
                    etiquettes.append((bx, by - r - 16, f"{lib} · {len(ls)}".upper(), "middle"))

    # les trois langues hors des grandes familles
    seules = [l for l in langues if l["phylum"] not in FAMILLES]
    for l, (x, y) in zip(sorted(seules, key=lambda l: l["phylum"]), [(338, 418), (398, 446), (458, 420)]):
        points.append((l, "seule", x, y, l["phylum"]))
        etiquettes.append((x, y + 19, l["phylum"].upper(), "middle"))

    assert len(points) == len(langues) == 127, len(points)

    svg = [f'<svg class="kn-nuage__svg" viewBox="0 0 {L} {H}" role="img" aria-labelledby="kn-nuage-titre" '
           f'xmlns="http://www.w3.org/2000/svg">',
           '<title id="kn-nuage-titre">Les 127 langues du Tchad, un point par langue, regroupées par famille '
           'et par branche. Afro-asiatique : 55. Nilo-saharienne : 46. Niger-Congo : 23. Trois langues hors de '
           'ces familles.</title>']
    for x, y, r in cercles:
        svg.append(f'<circle class="kn-nuage__cercle" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>')
    for x, y, t, ancre in etiquettes:
        svg.append(f'<text class="kn-nuage__lib" x="{x:.1f}" y="{y:.1f}" text-anchor="{ancre}">{html.escape(t)}</text>')
    for i, (l, classe, x, y, lib) in enumerate(points):
        doc = " est-doc" if l["documentee"] else ""
        info = ""
        if l["corpus_audio"] and l["nb_audios"]:
            info = f"{int(l['nb_audios']):,}".replace(",", " ") + " segments audio"
        elif l["documentee"]:
            info = "Corpus textuel"
        dx, dy = rnd.uniform(-70, 70), rnd.uniform(-70, 70)
        svg.append(
            f'<g class="kn-nuage__pt kn-nuage__pt--{classe}{doc}" data-href="langues.html#{l["iso"]}" '
            f'data-nom="{html.escape(l["nom"])}" data-iso="{l["iso"]}" '
            f'data-branche="{html.escape(lib)}" data-info="{html.escape(info)}" '
            f'style="--dx:{dx:.0f}px;--dy:{dy:.0f}px;--i:{i};--t:{rnd.uniform(5, 9):.1f}s;--r:{rnd.uniform(-4, 0):.1f}s">'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{5.2 if l["documentee"] else 3.3}"/>'
            + (f'<circle class="kn-nuage__halo" cx="{x:.1f}" cy="{y:.1f}" r="9"/>' if l["documentee"] else "")
            + "</g>")
    svg.append("</svg>")

    ndoc = sum(1 for l in langues if l["documentee"])
    sortie = (
        "```{=html}\n"
        "<!-- Généré par scripts/build_nuage.py — ne pas éditer à la main. -->\n"
        '<figure class="kn-nuage" data-nuage>\n' + "\n".join(svg) + "\n"
        '<div class="kn-nuage__bulle" data-nuage-bulle hidden></div>\n'
        '<figcaption>\n'
        '  <span class="kn-nuage__leg kn-nuage__leg--aa">Afro-asiatique <b>55</b></span>\n'
        '  <span class="kn-nuage__leg kn-nuage__leg--ns">Nilo-saharienne <b>46</b></span>\n'
        '  <span class="kn-nuage__leg kn-nuage__leg--nc">Niger-Congo <b>23</b></span>\n'
        f'  <span class="kn-nuage__leg kn-nuage__leg--doc">Documentée par Kalam-na <b>{ndoc}</b></span>\n'
        '  <span class="kn-nuage__note">127 langues, regroupées par famille</span>\n'
        '  <a class="kn-nuage__lien" href="langues.html">Explorer les 127 langues <span aria-hidden="true" translate="no">&rarr;</span></a>\n'
        '</figcaption>\n'
        "</figure>\n"
        "```\n")
    (ROOT / "_includes" / "_nuage.qmd").write_text(sortie, encoding="utf-8")
    print(f"nuage : {len(points)} langues, {ndoc} documentées, {len(cercles)} cercles")
    for l in langues:
        if "Bookkeeping" in l["classification"]:
            print("  hors arbre Glottolog :", l["nom"], l["iso"])


if __name__ == "__main__":
    main()
