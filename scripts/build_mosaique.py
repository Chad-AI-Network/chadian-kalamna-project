#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
La mosaïque de Kalam-na : portraits, pictogrammes, couvertures et panorama
du Tchad, tous dessinés case par case et écrits en SVG.

Pourquoi une mosaïque : le site n'a pas (encore) de photographies de terrain
faites avec l'accord des personnes. Plutôt que d'emprunter des images, il
dessine les siennes, dans un style assumé — des carrés, comme un tissage.
Les portraits sont des ILLUSTRATIONS : ils ne représentent aucune personne
réelle et ne sont rattachés à aucun peuple.

Sorties (assets/img/mosaique/) :
  portrait-1.svg … portrait-14.svg  portraits illustrés (7 à 14 : autres voix)
  picto-*.svg                       pictogrammes (axes, pied de page)
  couv-*.svg                        couvertures des contributions
  spectro-*.png                     spectrogrammes RÉELS des échantillons
  ../panorama-tchad.svg             le Tchad du nord au sud
et  _includes/_portraits.json       les mêmes portraits, pour l'inclusion
                                    en ligne (bouche et yeux animables).

Usage :  python3 scripts/build_mosaique.py
Dépendances : numpy, scipy, Pillow (pour les seuls spectrogrammes).
"""
from __future__ import annotations

import json
import math
import pathlib
import random
import wave

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "mosaique"
OUT.mkdir(parents=True, exist_ok=True)

# ----------------------------------------------------------------- palette
ENCRE, VERT, VERT_F, ORANGE, ORANGE_F = "#211f1e", "#0fb96f", "#0a7446", "#f8a959", "#d9853a"
GRIS, BLANC, SABLE, INDIGO, ROUGE, JAUNE = "#d5d6df", "#f8f8fa", "#ecdcc3", "#2b3a8c", "#c8412b", "#f2c230"
CHEVEUX = "#1b1513"


def svg_cases(grille, couleurs, classes=None, cote=1):
    """Grille de caractères -> <rect> fusionnés par plages horizontales."""
    out = []
    for y, ligne in enumerate(grille):
        x = 0
        while x < len(ligne):
            c = ligne[x]
            if c == "." or c == " ":
                x += 1
                continue
            x0 = x
            while x < len(ligne) and ligne[x] == c:
                x += 1
            attr = f' class="{classes[c]}"' if classes and c in classes else ""
            out.append(f'<rect x="{x0*cote}" y="{y*cote}" width="{(x-x0)*cote}" height="{cote}" fill="{couleurs[c]}"{attr}/>')
    return "".join(out)


def ecrire_svg(nom, largeur, hauteur, corps, fond=None, titre=None):
    f = f'<rect width="{largeur}" height="{hauteur}" fill="{fond}"/>' if fond else ""
    t = f"<title>{titre}</title>" if titre else ""
    (OUT / nom).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largeur} {hauteur}" '
        f'shape-rendering="crispEdges">{t}{f}{corps}</svg>\n', encoding="utf-8")


# =============================================================== PORTRAITS
# 16 × 18 cases. s peau · d peau ombrée · h cheveux · e œil · m bouche
# w étoffe claire · c étoffe · p motif · g or
PORTRAITS = [
    dict(id=1, fond=ORANGE, peau="#7a4a2c", c=INDIGO, p=JAUNE, w=BLANC, grille=[
        "................",
        "....wwwwwwww....",
        "...wwwwwwwwww...",
        "..wwwwwwwwwwww..",
        "..wwwwwwwwwwww..",
        "..wwsssssssswww.",
        "..wwssssssssww..",
        "..wwssessessww..",
        "..wwssssssssww..",
        "..wwsssmmsssww..",
        "...wwsssssswww..",
        "....wwwddwwww...",
        "....wwwwwwwww...",
        "...cccwwwwwccc..",
        "..cccccwwwccccc.",
        ".cccccccccccccc.",
        "cccccccccccccccc",
        "cccccccccccccccc"]),
    dict(id=2, fond=VERT, peau="#8d5a3b", c="#f4d9a0", p=ROUGE, w=BLANC, grille=[
        "................",
        ".....cccccc.....",
        "...cccccccccc...",
        "..cccccccccccc..",
        "..ccchhhhhhccc..",
        "..ccsssssssscc..",
        "..ccsssssssscc..",
        "..ccssessesscc..",
        "..ccsssssssscc..",
        "..ccgssmmssgcc..",
        "..cccssssssccc..",
        ".ccccccddcccccc.",
        ".ccccccddcccccc.",
        "cccccccppccccccc",
        "ccccccppppcccccc",
        "cccccccccccccccc",
        "ccpccccccccccpcc",
        "cccccccccccccccc"]),
    dict(id=3, fond=SABLE, peau="#5f3a22", c=ROUGE, p=JAUNE, w=BLANC, grille=[
        "................",
        ".....hhhhhh.....",
        "...hhhhhhhhhh...",
        "..hhhhhhhhhhhh..",
        "..hhhhhhhhhhhh..",
        "..hhsssssssshh..",
        "..hhsssssssshh..",
        "..hhssessesshh..",
        "..hhsssssssshh..",
        "..hgsssmmsssgh..",
        "..hh.ssssss.hh..",
        "..hh...dd...hh..",
        "..gh...dd...hg..",
        "...ccccddcccc...",
        "..cpccccccccpc..",
        ".cccpccccccpccc.",
        "ccpcccpccpcccpcc",
        "cccccccccccccccc"]),
    dict(id=4, fond=INDIGO, peau="#8a5636", c=BLANC, p=VERT, w="#f4d9a0", grille=[
        "................",
        "................",
        "....wwwwwwww....",
        "...wpwpwpwpww...",
        "...wwwwwwwwww...",
        "...hssssssssh...",
        "...hssssssssh...",
        "....ssessess....",
        "....ssssssss....",
        "....sssmmsss....",
        "....hhsssshh....",
        ".....hhhhhh.....",
        ".......dd.......",
        "...cccpddpccc...",
        "..ccccppppcccc..",
        ".ccccccppcccccc.",
        "cccccccppccccccc",
        "cccccccccccccccc"]),
    dict(id=5, fond=GRIS, peau="#6b4126", c=VERT_F, p=BLANC, w=BLANC, grille=[
        "................",
        "................",
        "....hhhhhhhh....",
        "...hhhhhhhhhh...",
        "...hhhhhhhhhh...",
        "...hssssssssh...",
        "....ssssssss....",
        "....ssessess....",
        "....ssssssss....",
        "....sssmmsss....",
        ".....ssssss.....",
        "......ssss......",
        ".......dd.......",
        "...ccccddcccc...",
        "..cccccppccccc..",
        ".cccccccccccccc.",
        "cccccccccccccccc",
        "cccccccccccccccc"]),
    dict(id=6, fond="#f4d9a0", peau="#9a6541", c=VERT_F, p=ORANGE, w=BLANC, grille=[
        "......pp........",
        "....pcccccp.....",
        "...cccpcccpccc..",
        "..cccccccccccc..",
        "..ccpcccccpccc..",
        "...hssssssssh...",
        "....ssssssss....",
        "....ssessess....",
        "...gssssssssg...",
        "....sssmmsss....",
        ".....ssssss.....",
        "......ssss......",
        ".......dd.......",
        "...wwwwddwwww...",
        "..wwpwwwwwwpww..",
        ".wwwwwpwwpwwwww.",
        "wwpwwwwwwwwwwpww",
        "wwwwwwwwwwwwwwww"]),

    # --- 7 à 14 : les « autres voix du Tchad » de la page d'accueil
    # (data/voix_regions.csv). Des illustrations, pas des personnes réelles ;
    # vêtements et coiffures évoquent des régions, sans prétendre à l'exactitude
    # ethnographique. Lettre b : barbe grise.
    # 7 · un homme du Tibesti, chèche indigo enroulé, face découverte
    dict(id=7, fond=SABLE, peau="#6e4329", c=INDIGO, p="#8fa8e0", w=BLANC, grille=[
        "................",
        ".....cccccc.....",
        "...cccccccccc...",
        "..cccccccccccc..",
        "..cpcpcpcpcpcc..",
        "..ccsssssssscc..",
        "..ccsssssssscc..",
        "..ccssessesscc..",
        "..ccsssssssscc..",
        "..ccsssmmssscc..",
        "..cccssssssccc..",
        "...cccccccccc...",
        "....cccccccc....",
        "...wwwccccwww...",
        "..wwwwwccwwwww..",
        ".wwwwwwwwwwwwww.",
        "wwwwwwwwwwwwwwww",
        "wwwwwwwwwwwwwwww"]),
    # 8 · une femme de l'Est, voile drapé à motifs, boucles d'oreilles en or
    dict(id=8, fond="#f4d9a0", peau="#5a3620", c="#9e3a28", p=JAUNE, w=BLANC, grille=[
        "................",
        "......cccc......",
        "....cccpcccc....",
        "...cccccccpcc...",
        "..ccpccccccccc..",
        "..cchsssssshcc..",
        "..ccsssssssscc..",
        "..ccssessesscc..",
        "..cgssssssssgc..",
        "..ccsssmmssscc..",
        "..cccssssssccc..",
        ".ccccccddcccccc.",
        ".cccpccddccpccc.",
        "cccpccccccccpccc",
        "cccccpccccpccccc",
        "ccpccccccccccpcc",
        "cccccccpcccccccc",
        "cccccccccccccccc"]),
    # 9 · un ancien, turban blanc, barbe grise
    dict(id=9, fond=INDIGO, peau="#5c3824", c="#5d86b5", p="#d9d6cf", w=BLANC, b="#dcd6cc", grille=[
        "................",
        "....wwwwwwww....",
        "...wwwwwwwwww...",
        "..wwwwwwwwwwww..",
        "..wwwwpwwwwwww..",
        "...wssssssssw...",
        "....ssssssss....",
        "....ssessess....",
        "....ssssssss....",
        "....bssmmssb....",
        "....bbbssbbb....",
        ".....bbbbbb.....",
        "......bbbb......",
        "...ccccbbcccc...",
        "..cccccccccccc..",
        ".cccccccccccccc.",
        "cccccccccccccccc",
        "cccccccccccccccc"]),
    # 10 · une femme du Centre, tresses perlées
    dict(id=10, fond="#12808a", peau="#7a4a2c", c=JAUNE, p=ROUGE, w=BLANC, grille=[
        "................",
        ".....hhhhhh.....",
        "...hhhhhhhhhh...",
        "..hhhhhhhhhhhh..",
        "..hhhhhhhhhhhh..",
        "..hhsssssssshh..",
        "..hhsssssssshh..",
        "..hgssessessgh..",
        "..hhsssssssshh..",
        "..hpsssmmsssph..",
        "..h..ssssss..h..",
        "..g....dd....g..",
        "..h....dd....h..",
        "...cccpddpccc...",
        "..ccpccccccpcc..",
        ".ccccccppcccccc.",
        "cccpccccccccpccc",
        "cccccccccccccccc"]),
    # 11 · un homme du lac, chapeau de paille conique
    dict(id=11, fond="#8fc1c9", peau="#6b4126", c=ORANGE_F, p="#b98a3e", w="#e6c88a", grille=[
        ".......ww.......",
        "......wwww......",
        ".....wwwwww.....",
        "...wwwpwwpwww...",
        ".wwwwwwwwwwwwww.",
        "....ssssssss....",
        "....ssssssss....",
        "....ssessess....",
        "....ssssssss....",
        "....sssmmsss....",
        ".....ssssss.....",
        "......ssss......",
        ".......dd.......",
        "...ccccddcccc...",
        "..cccccccccccc..",
        ".ccpccccccccpcc.",
        "cccccccccccccccc",
        "cccccccccccccccc"]),
    # 12 · une femme de l'Ouest, haute coiffe nouée, boucles d'oreilles
    dict(id=12, fond=ORANGE, peau="#6a3f25", c="#6b3a7d", p=JAUNE, w=BLANC, grille=[
        "....cccccccc....",
        "...ccpccccpcc...",
        "...cccccccccc...",
        "...cccccpcccc...",
        "..cccccccccccc..",
        "...hssssssssh...",
        "....ssssssss....",
        "....ssessess....",
        "...gssssssssg...",
        "....sssmmsss....",
        ".....ssssss.....",
        "......ssss......",
        ".......dd.......",
        "...cccpddpccc...",
        "..cccccccccccc..",
        ".cccccccccccccc.",
        "ccpccccccccccpcc",
        "cccccccccccccccc"]),
    # 13 · un jeune homme de la capitale, calotte brodée
    dict(id=13, fond=VERT, peau="#80502f", c=BLANC, p=VERT_F, w=BLANC, grille=[
        "................",
        "................",
        "....wwwwwwww....",
        "...wpwwpwwpww...",
        "...wwwwwwwwww...",
        "...hssssssssh...",
        "....ssssssss....",
        "....ssessess....",
        "....ssssssss....",
        "....sssmmsss....",
        ".....ssssss.....",
        "......ssss......",
        ".......dd.......",
        "...cccpddpccc...",
        "..cccccppccccc..",
        ".ccccccppcccccc.",
        "cccccccppccccccc",
        "cccccccccccccccc"]),
    # 14 · une femme du Sud-Ouest, foulard à motifs
    dict(id=14, fond=GRIS, peau="#4f2f1c", c=VERT_F, p=JAUNE, w=BLANC, grille=[
        "................",
        ".....cccccc.....",
        "...ccpccccpcc...",
        "..cccccccccccc..",
        "..cpcccccccpcc..",
        "..hhsssssssshh..",
        "...hssssssssh...",
        "....ssessess....",
        "...gssssssssg...",
        "....sssmmsss....",
        ".....ssssss.....",
        "......ssss......",
        ".......dd.......",
        "...wwwwddwwww...",
        "..wwwwwwwwwwww..",
        ".wwpwwwwwwwwpww.",
        "wwwwwwwwwwwwwwww",
        "wwwwwwwwwwwwwwww"]),
]


def assombrir(hexa, k=0.82):
    r, g, b = (int(hexa[i:i+2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r*k), int(g*k), int(b*k))


def portraits():
    donnees = []
    for p in PORTRAITS:
        for ligne in p["grille"]:
            assert len(ligne) == 16, (p["id"], ligne, len(ligne))
        assert len(p["grille"]) == 18, p["id"]
        coul = dict(s=p["peau"], d=assombrir(p["peau"]), h=CHEVEUX, e="#120d0b", m=assombrir(p["peau"], 0.62),
                    w=p["w"], c=p["c"], p=p["p"], g=JAUNE, b=p.get("b", "#d8d2c8"))
        # La peau est dessinée d'abord, pleine ; les yeux et la bouche viennent
        # par-dessus. On peut ainsi les faire disparaître (clin d'œil) ou
        # agrandir la bouche (parole) par simple opacité, sans rien déplacer.
        fond_peau = [l.replace("e", "s").replace("m", "s") for l in p["grille"]]
        traits = ["".join(c if c in "em" else "." for c in l) for l in p["grille"]]
        ouverte = ["".join("M" if (c == "m" or (y > 0 and p["grille"][y - 1][x] == "m")) else "."
                           for x, c in enumerate(l)) for y, l in enumerate(p["grille"])]
        coul["M"] = "#2a1410"
        fixe = svg_cases(fond_peau, coul) + svg_cases(traits, coul, dict(e="oeil", m="bouche"))
        corps = fixe + svg_cases(ouverte, coul, dict(M="bouche-ouverte"))   # version animable, en ligne
        ecrire_svg(f"portrait-{p['id']}.svg", 16, 18, fixe, fond=p["fond"], titre="Portrait illustré")
        donnees.append(dict(id=p["id"], fond=p["fond"], peau=p["peau"], svg=corps))
    (ROOT / "_includes" / "_portraits.json").write_text(json.dumps(donnees, ensure_ascii=False), encoding="utf-8")
    return donnees


# ============================================================ PICTOGRAMMES
PICTOS = {
    "micro": (ORANGE, ENCRE, [
        "....####....",
        "...#aaaa#...",
        "...#aaaa#...",
        "...#aaaa#...",
        "...#aaaa#...",
        ".#.#aaaa#.#.",
        ".#.#aaaa#.#.",
        ".#..####..#.",
        "..#......#..",
        "...######...",
        ".....##.....",
        "...######..."]),
    "traduction": (VERT, ENCRE, [
        "............",
        "aaaa....bbbb",
        "aaaa....bbbb",
        "aaaa..#.bbbb",
        "aaaa####bbbb",
        "aaaa..#.bbbb",
        "aaaa....bbbb",
        "aaaa.#..bbbb",
        "aaaa####bbbb",
        "aaaa.#..bbbb",
        "aaaa....bbbb",
        "............"]),
    "jetons": (JAUNE, ENCRE, [
        "............",
        "aaaa.bbb.aa.",
        "aaaa.bbb.aa.",
        "............",
        "bb.aaaaa.bbb",
        "bb.aaaaa.bbb",
        "............",
        "aaa.bb.aaaa.",
        "aaa.bb.aaaa.",
        "............",
        "b.aaa.bbbbb.",
        "b.aaa.bbbbb."]),
    "livre": (GRIS, ENCRE, [
        "............",
        "#####.#####.",
        "#aaa#.#aaa#.",
        "#a#a#.#a#a#.",
        "#aaa#.#aaa#.",
        "#a#a#.#a#a#.",
        "#aaa#.#aaa#.",
        "#a#a#.#a#a#.",
        "#aaa###aaa#.",
        "###########.",
        "............",
        "............"]),
    "onde": (VERT, ENCRE, [
        "............",
        ".....a......",
        ".....a..b...",
        "..b..a..b...",
        "..b..a..b.a.",
        "a.b.aa.bb.a.",
        "a.b.aa.bb.a.",
        "..b..a..b.a.",
        "..b..a..b...",
        ".....a..b...",
        ".....a......",
        "............"]),
    "code": (GRIS, ENCRE, [
        "............",
        "............",
        "...a....b...",
        "..a......b..",
        ".a...##...b.",
        "a....##....b",
        ".a...##...b.",
        "..a......b..",
        "...a....b...",
        "............",
        "............",
        "............"]),
    "bulle": (ORANGE, ENCRE, [
        "............",
        ".##########.",
        "#aaaaaaaaaa#",
        "#a##a##a##a#",
        "#aaaaaaaaaa#",
        "#a####a###a#",
        "#aaaaaaaaaa#",
        ".####aa####.",
        "....#aa#....",
        "....#a#.....",
        "....##......",
        "............"]),
    "nuage": (GRIS, ENCRE, [
        "............",
        "..........b.",
        "....###..b..",
        "...#aaa#b...",
        "..#aaaab##..",
        ".#aaaabaaa#.",
        "#aaaabaaaaa#",
        "#aaabaaaaaa#",
        ".##b#######.",
        "..b.........",
        ".b..........",
        "............"]),
    "boite": (ORANGE, ENCRE, [
        "............",
        "############",
        "#aaaaaaaaaa#",
        "############",
        ".#........#.",
        ".#..bbbb..#.",
        ".#........#.",
        ".#........#.",
        ".#........#.",
        ".##########.",
        "............",
        "............"]),
    "sablier": (ORANGE, ENCRE, [
        "............",
        ".##########.",
        "..#aaaaaa#..",
        "...#aaaa#...",
        "....#aa#....",
        ".....##.....",
        "....#.a#....",
        "...#..a.#...",
        "..#..aaa.#..",
        "..#aaaaaa#..",
        ".##########.",
        "............"]),
    "ecran": (GRIS, ENCRE, [
        "............",
        ".##########.",
        ".#aaaaaaaa#.",
        ".#abaaaaba#.",
        ".#aabaabaa#.",
        ".#aaabbaaa#.",
        ".#aabaabaa#.",
        ".#abaaaaba#.",
        ".##########.",
        "....####....",
        "..########..",
        "............"]),
    "personnes": (VERT, ENCRE, [
        "............",
        "..aa....bb..",
        ".aaaa..bbbb.",
        ".aaaa..bbbb.",
        "..aa....bb..",
        "............",
        ".aaaa..bbbb.",
        "aaaaaabbbbbb",
        "aaaaaabbbbbb",
        "aaaaaabbbbbb",
        "............",
        "............"]),
    "donnees": (ORANGE, ENCRE, [
        "............",
        "..########..",
        ".#aaaaaaaa#.",
        ".##########.",
        ".#........#.",
        ".##########.",
        ".#bbbbbbbb#.",
        ".##########.",
        ".#........#.",
        ".##########.",
        "............",
        "............"]),
    "partage": (VERT, ENCRE, [
        "............",
        "........bbb.",
        "........bbb.",
        "......##bbb.",
        "....##......",
        "aaa#........",
        "aaa.........",
        "aaa#........",
        "....##......",
        "......##bbb.",
        "........bbb.",
        "........bbb."]),
}


def pictos():
    for nom, (a, trait, grille) in PICTOS.items():
        for ligne in grille:
            assert len(ligne) == 12, (nom, ligne)
        b = {ORANGE: VERT, VERT: ORANGE, JAUNE: VERT, GRIS: ORANGE, INDIGO: ORANGE}[a]
        # « # » : trait clair (les pictogrammes vivent sur fond sombre ou coloré)
        corps = svg_cases(grille, {"#": "currentColor", "a": a, "b": b})
        (OUT / f"picto-{nom}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 12 12" shape-rendering="crispEdges" '
            f'color="{BLANC}">{corps}</svg>\n', encoding="utf-8")
        corps_sombre = svg_cases(grille, {"#": ENCRE, "a": a, "b": b})
        (OUT / f"picto-{nom}-encre.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 12 12" shape-rendering="crispEdges">'
            f'{corps_sombre}</svg>\n', encoding="utf-8")


# ========================================================= SPECTROGRAMMES
ECHANTILLONS = {"ngambay": "Nga2190SS01.wav", "sar": "Sar595SS01.wav", "bebote": "Beb1SS01.wav"}
RAMPE = [(0.00, (8, 12, 18)), (0.30, (9, 44, 54)), (0.55, (16, 118, 128)), (0.74, (36, 176, 150)),
         (0.88, (248, 169, 89)), (1.00, (253, 232, 196))]


def rampe(t):
    for (t0, c0), (t1, c1) in zip(RAMPE, RAMPE[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0)
            return tuple(int(c0[i] + (c1[i] - c0[i]) * k) for i in range(3))
    return RAMPE[-1][1]


def spectrogrammes():
    """Spectrogrammes réels des trois échantillons du corpus (0–8 kHz)."""
    import numpy as np
    from PIL import Image
    from scipy import signal

    grilles = {}
    for nom, fichier in ECHANTILLONS.items():
        with wave.open(str(ROOT / "images" / fichier)) as w:
            fe = w.getframerate()
            x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)
            duree = w.getnframes() / fe
        f, t, S = signal.spectrogram(x, fs=fe, window="hann", nperseg=1024, noverlap=1024 - 96, mode="psd")
        S = S[f <= 8000]
        D = 10 * np.log10(S + 1e-9)
        bas, haut = np.percentile(D, 30), np.percentile(D, 99.7)
        N = np.clip((D - bas) / (haut - bas), 0, 1) ** 1.25
        N = N[::-1]                                   # les graves en bas
        lut = np.array([rampe(i / 255) for i in range(256)], dtype=np.uint8)
        img = Image.fromarray(lut[(N * 255).astype(np.uint8)], "RGB").resize((1200, 420), Image.BICUBIC)
        img.save(OUT / f"spectro-{nom}.png", optimize=True)
        g = Image.fromarray((N * 255).astype(np.uint8), "L").resize((48, 27), Image.BOX)
        grilles[nom] = (np.asarray(g) / 255.0, round(duree, 2))
    return grilles


# ============================================================ COUVERTURES
def couvertures(grilles):
    L, H = 48, 27
    # 1. l'étude des langues sara : le spectrogramme ngambay, en mosaïque
    g, _ = grilles["ngambay"]
    tons = ["#0b1118", "#0b3a44", "#12808a", VERT, ORANGE, "#fde8c4"]
    cases = []
    for y in range(H):
        ligne = ""
        for x in range(L):
            ligne += "012345"[min(5, int(g[y][x] * 6))]
        cases.append(ligne)
    ecrire_svg("couv-sara.svg", L, H, svg_cases(cases, dict(zip("012345", tons))), fond=tons[0])

    # 2. la collecte : à gauche des fragments épars, à droite un tableau rangé
    rnd = random.Random(2025)
    grille = [["."] * L for _ in range(H)]
    for _ in range(58):
        x, y = rnd.randrange(1, 21), rnd.randrange(2, H - 2)
        for dx in range(rnd.choice([1, 2, 3])):
            if x + dx < 22:
                grille[y][x + dx] = rnd.choice("aabbc")
    for y in range(4, H - 3, 3):
        for x in range(28, L - 3):
            col = (x - 28) // 5
            if (x - 28) % 5 != 4:
                grille[y][x] = "abcab"[col % 5] if y > 4 else "e"
                grille[y + 1][x] = grille[y][x]
    m = H // 2
    for x in range(22, 27):
        grille[m][x] = "e"
    for dy, x in ((1, 25), (2, 24)):
        grille[m - dy][x] = grille[m + dy][x] = "e"
    ecrire_svg("couv-collecte.svg", L, H,
               svg_cases(["".join(l) for l in grille], dict(a=ORANGE, b=ORANGE_F, c=BLANC, e=ENCRE)), fond=SABLE)

    # 3. la tokenisation : l'exemple de l'article, découpé en jetons
    jetons = [["Za", "hra", "inda", "ha"], ["kha", "lag", "as", "far"]]
    teintes = [VERT, ORANGE, BLANC, JAUNE]
    corps, k = "", 0
    for r, rang in enumerate(jetons):
        x = 3
        for mot in rang:
            larg = 5 + 2 * len(mot)
            corps += f'<rect x="{x}" y="{6 + r * 9}" width="{larg}" height="6" fill="{teintes[k % 4]}"/>'
            corps += (f'<text x="{x + larg / 2}" y="{10.2 + r * 9}" text-anchor="middle" font-family="ui-monospace, '
                      f'Menlo, Consolas, monospace" font-size="3.6" font-weight="700" fill="{ENCRE}">{mot}</text>')
            x += larg + 1
            k += 1
    ecrire_svg("couv-jetons.svg", L, H, corps, fond=VERT_F)

    # 4. le ton : le spectrogramme de l'extrait sar, en teintes chaudes
    g, _ = grilles["sar"]
    chauds = ["#17120f", "#3a2417", "#7a4a22", ORANGE_F, ORANGE, "#fde8c4"]
    cases = ["".join("012345"[min(5, int(g[y][x] * 6))] for x in range(L)) for y in range(H)]
    ecrire_svg("couv-tons.svg", L, H, svg_cases(cases, dict(zip("012345", chauds))), fond=chauds[0])

    # 5. le catalogue : 127 cases, une par langue, par famille
    #    (afro-asiatique 55, nilo-saharienne 46, niger-congo 23, autres 3)
    familles = [ORANGE] * 55 + [VERT] * 46 + [GRIS] * 23 + ["#6b6866"] * 3
    corps = ""
    for i, teinte in enumerate(familles):
        cx, cy = i % 16, i // 16
        corps += f'<rect x="{1 + cx * 3 - (0 if cx else 0)}" y="{2 + cy * 3}" width="2" height="2" fill="{teinte}"/>'
    ecrire_svg("couv-catalogue.svg", L, H, corps, fond=ENCRE)

    # 6. le corpus : une barre par langue sara enregistrée, les segments audio
    #    (ordre décroissant), lus dans data/langues_tchad.csv
    import csv
    segments = sorted((int(float(r["nb_audios"])) for r in
                       csv.DictReader((ROOT / "data" / "langues_tchad.csv").open(encoding="utf-8"))
                       if r.get("corpus_audio") == "oui" and r.get("nb_audios")), reverse=True)
    pas = 3 if len(segments) > 12 else 4
    marge = (L - (len(segments) * pas - 1)) / 2          # barres centrées
    corps = f'<rect x="0" y="{H - 3}" width="{L}" height="1" fill="{ENCRE}"/>'
    for i, n in enumerate(segments):
        h = max(1, round(n / segments[0] * 20))
        corps += f'<rect x="{marge + i * pas:g}" y="{H - 3 - h}" width="{pas - 1}" height="{h}" fill="{ORANGE_F if i % 2 else VERT_F}"/>'
    ecrire_svg("couv-corpus.svg", L, H, corps, fond=SABLE)

    # 7. l'écriture : des lettres des alphabets ngambay et sar, en tuiles
    lettres = [["a̰", "ɓ", "ɗ", "ə", "ɨ"], ["ↄ", "mb", "nd", "ng", "nj"]]
    teintes = [BLANC, ORANGE, JAUNE, VERT, GRIS]
    corps = ""
    for r, rang in enumerate(lettres):
        for c, lettre in enumerate(rang):
            x, y = 3 + c * 8.6, 4 + r * 10
            corps += f'<rect x="{x}" y="{y}" width="7.6" height="8" fill="{teintes[(c + r * 2) % 5]}"/>'
            corps += (f'<text x="{x + 3.8}" y="{y + 5.7}" text-anchor="middle" font-family="Charis SIL, Gentium Plus, '
                      f'DejaVu Serif, Georgia, serif" font-size="{4.6 if len(lettre) > 1 else 5.2}" font-weight="700" '
                      f'fill="{ENCRE}">{lettre}</text>')
    ecrire_svg("couv-alphabet.svg", L, H, corps, fond=INDIGO)


# ================================================================ PANORAMA
# Le Tchad du nord au sud, en une bande : Tibesti, Ennedi, Sahel, lac Tchad,
# N'Djamena, puis le Sud. C'est une ILLUSTRATION, pas une carte : les
# distances et les proportions ne signifient rien.
SPRITES = {
    "chameau": ["........cc", "..cc....c.", ".cccc..cc.", "cccccccc..", "cccccccc..", "c.c..c.c..", "c.c..c.c.."],
    "acacia": ["...AAAAAAA...", ".AAAAAAAAAAA.", "AAAAAAAAAAAAA", ".AAAAAAAAAAA.", ".....t.t.....",
               "......t......", "......t......", "......t......", "......t......"],
    "case": ["....r....", "...rrr...", "..rrrrr..", ".rrrrrrr.", "rrrrrrrrr", ".wwwdwww.", ".wwwdwww."],
    "ronier": ["P.P.P.P.P", ".PPPPPPP.", "PPPPPPPPP", ".PPPPPPP.", "P..PtP..P", "....t....", "....t....",
               "....t....", "....t....", "....t....", "....t....", "....t....", "....t...."],
    "manguier": ["...MMMMM...", ".MMMMfMMMM.", "MMMMMMMMMfM", "MMfMMMMMMMM", "MMMMMMfMMMM", ".MMMMMMMMM.",
                 "...MMMMM...", ".....t.....", ".....t.....", ".....t....."],
    "pirogue": [".....n.......", "....nnn..n...", ".....n..n....", "bbbbbbbbbbbbb", ".bbbbbbbbbbb."],
    "tente": ["....x....", "...xxx...", "..xxxxx..", ".xxxdxxx.", "xxxxdxxxx"],
    "oiseau": ["z.z", ".z."],
}
PCOUL = dict(K="#3b3735", k="#57504b", R="#a8642c", Q="#c27a3a", O=ORANGE, o=ORANGE_F, S="#b9853f", s="#cfa05a",
             E="#1c8f86", e="#35b3a4", V=VERT_F, v=VERT, c="#e2c193", A="#2f8f5e", t="#6b4a2c", r="#8a6a3a",
             w="#d9b27a", d=ENCRE, P=VERT, M=VERT_F, f=ORANGE, n="#f3e6d2", b="#9a6a3c", x="#e9dcc6", z=GRIS,
             Y=ORANGE, y=ORANGE_F, B=GRIS, g="#8f8a86", j=JAUNE, W=BLANC, q="#2a2726")


def panorama():
    L, H, SOL = 360, 48, 40
    G = [["."] * L for _ in range(H)]

    def pose(sprite, x0, bas, cible=None):
        lignes = SPRITES[sprite]
        y0 = bas - len(lignes)
        for dy, ligne in enumerate(lignes):
            for dx, ch in enumerate(ligne):
                if ch != "." and 0 <= x0 + dx < L and 0 <= y0 + dy < H:
                    (cible if cible is not None else G)[y0 + dy][x0 + dx] = ch

    def sol(x):
        if x < 64:
            return 40
        if x < 124:
            return int(round(38 - 2.6 * math.sin(x / 9.0) - 1.6 * math.sin(x / 4.3 + 1)))
        if x < 190:
            return int(round(40 - 1.2 * math.sin(x / 14.0)))
        if x < 240:
            return 41
        if x < 276:
            return 40
        return int(round(39 - 1.5 * math.sin(x / 11.0)))

    # soleil, vu à travers l'arche de l'Ennedi
    cx, cy = 96, 28
    for y in range(H):
        for x in range(L):
            d = math.hypot(x - cx, (y - cy) * 1.0)
            if d <= 8.2:
                G[y][x] = "Y"
            elif d <= 11 and (x + y) % 2 == 0:
                G[y][x] = "y"

    # Tibesti : deux plans de sommets
    for centres, ch in (([(6, 19), (21, 27), (37, 21), (52, 25), (64, 14)], "K"),
                        ([(13, 13), (29, 16), (45, 12), (58, 11)], "k")):
        for x in range(0, 76):
            h = 0
            for c, haut in centres:
                h = max(h, haut - int(abs(x - c) * 1.25) - (1 if (x * 7 + c) % 5 == 0 else 0))
            for y in range(SOL - h, SOL):
                if 0 <= y < H:
                    G[y][x] = ch

    # Ennedi : tours de grès et arche
    for x0, larg, haut in ((70, 5, 13), (77, 3, 9), (112, 4, 11), (118, 3, 7)):
        for x in range(x0, x0 + larg):
            for y in range(sol(x) - haut + (1 if x in (x0, x0 + larg - 1) else 0), sol(x) + 1):
                G[y][x] = "R" if (x + y) % 7 else "Q"
    for x in range(84, 109):
        for y in range(14, sol(x) + 1):
            dans_trou = 90 <= x <= 102 and y >= 20 and not (y == 20 and x in (90, 102)) and not (y == 21 and x in (90, 102))
            coin = (x in (84, 108) and y < 16) or (x in (85, 107) and y < 15)
            if not dans_trou and not coin:
                G[y][x] = "R" if (x * 3 + y) % 6 else "Q"

    # le sol, zone par zone, avec un tramage aux raccords
    def teinte_sol(x):
        zones = [(64, "g"), (124, "O"), (190, "S"), (240, "E"), (276, "g"), (361, "V")]
        prec = 0
        for i, (fin, ch) in enumerate(zones):
            if x < fin:
                if x >= fin - 4 and i + 1 < len(zones) and (x + (x // 2)) % 2:
                    return zones[i + 1][1]
                return ch
            prec = fin
        return "V"
    for x in range(L):
        ch = teinte_sol(x)
        for y in range(sol(x), H):
            prof = y - sol(x)
            c = ch
            if ch == "O" and (prof >= 4 or (prof >= 2 and (x + y) % 2)):
                c = "o"
            if ch == "S" and (x * 5 + y * 3) % 11 == 0:
                c = "s"
            if ch == "E" and ((y % 2 == 0 and (x // 3 + y) % 3 == 0)):
                c = "e"
            if ch == "V" and prof <= 1 and x % 3 == 0:
                c = "v"
            if ch == "g":
                c = "k" if prof < 2 else "K"
            G[y][x] = c

    # Sahel : acacias et tente
    for x0 in (130, 150, 171):
        pose("acacia", x0, sol(x0 + 6) + 1)
    pose("tente", 160, sol(164) + 1)
    # lac Tchad : roseaux, îlots
    for x in (192, 194, 197, 201, 229, 232, 235, 237):
        for y in range(41 - 2 - (x % 3), 42):
            G[y][x] = "v"
        G[41 - 3 - (x % 3)][x] = "A"
    for x in range(206, 213):
        G[40][x] = "S"
    # N'Djamena : quelques volumes, un minaret
    for x0, larg, haut in ((243, 6, 7), (250, 4, 11), (256, 7, 5), (268, 6, 8)):
        for x in range(x0, x0 + larg):
            for y in range(SOL - haut, SOL):
                G[y][x] = "j" if (x - x0) % 2 == 1 and (y - (SOL - haut)) % 2 == 1 else "B"
    for y in range(SOL - 15, SOL):
        for x in (264, 265):
            G[y][x] = "B"
    G[SOL - 16][264] = G[SOL - 16][265] = "j"
    G[SOL - 17][264] = "B"
    # le Sud : cases, rôniers, manguiers, champ de coton
    pose("manguier", 280, sol(285) + 1)
    pose("case", 294, sol(298) + 1)
    pose("ronier", 305, sol(309) + 1)
    pose("case", 314, sol(318) + 1)
    pose("manguier", 325, sol(330) + 1)
    pose("ronier", 338, sol(342) + 1)
    for x in range(345, 359, 2):
        G[sol(x) - 1][x] = "W"

    corps = svg_cases(["".join(l) for l in G], PCOUL)

    def groupe(sprite, x, bas, classe):
        tmp = [["."] * 16 for _ in range(16)]
        pose(sprite, 0, len(SPRITES[sprite]), tmp)
        r = svg_cases(["".join(l) for l in tmp], PCOUL)
        return f'<g class="{classe}" transform="translate({x} {bas - len(SPRITES[sprite])})">{r}</g>'

    anime = (f'<g class="caravane">{groupe("chameau", 108, sol(113), "")}{groupe("chameau", 120, sol(125) - 1, "")}</g>'
             f'<g class="pirogue">{groupe("pirogue", 214, 43, "")}</g>'
             f'<g class="vol">{groupe("oiseau", 150, 12, "")}{groupe("oiseau", 157, 15, "")}{groupe("oiseau", 300, 9, "")}</g>')

    # Les vingt-trois provinces, sous la zone du paysage qui leur correspond
    # (du nord au sud, de gauche à droite). Un nom par élément <text>, séparés
    # par un blanc : pas de point ni de puce entre les provinces.
    provinces = [
        ((0, 64),    [["TIBESTI", "BORKOU"]]),
        ((64, 124),  [["ENNEDI OUEST", "ENNEDI EST"]]),
        ((124, 190), [["WADI FIRA", "OUADDAÏ", "SILA"], ["BATHA", "GUÉRA", "SALAMAT"]]),
        ((190, 240), [["LAC", "KANEM"], ["BARH EL GAZEL"], ["HADJER-LAMIS"]]),
        ((240, 276), [["N'DJAMENA"], ["CHARI-BAGUIRMI"]]),
        ((276, 360), [["MAYO-KEBBI OUEST", "MAYO-KEBBI EST"], ["LOGONE OCCIDENTAL", "LOGONE ORIENTAL"],
                      ["TANDJILÉ", "MANDOUL", "MOYEN-CHARI"]]),
    ]
    assert len([n for _, rangs in provinces for r in rangs for n in r]) == 23
    TAILLE, ESPACE_LETTRE, BLANC = 2.7, 0.3, 5.0
    car = 0.6 * TAILLE + ESPACE_LETTRE          # chasse d'un caractère à chasse fixe
    Y0, PAS = 52.6, 4.1
    textes = ""
    for (x0, x1), rangs in provinces:
        for i, noms in enumerate(rangs):
            largeurs = [len(n) * car - ESPACE_LETTRE for n in noms]
            total = sum(largeurs) + BLANC * (len(noms) - 1)
            assert total <= x1 - x0 - 2, (noms, total)
            x = (x0 + x1) / 2 - total / 2
            for nom, w in zip(noms, largeurs):
                textes += (f'<text x="{x + w / 2:.1f}" y="{Y0 + i * PAS:.1f}" text-anchor="middle" '
                           f'font-family="ui-monospace, Menlo, Consolas, monospace" font-size="{TAILLE}" '
                           f'letter-spacing="{ESPACE_LETTRE}" fill="{GRIS}">{nom}</text>')
                x += w + BLANC
    HAUT = 63
    style = ("<style>"
             "@keyframes marche{from{transform:translateX(-46px)}to{transform:translateX(4px)}}"
             "@keyframes flotte{0%,100%{transform:translate(0,0)}50%{transform:translate(5px,1px)}}"
             "@keyframes vole{from{transform:translateX(-30px)}to{transform:translateX(70px)}}"
             ".caravane{animation:marche 70s linear infinite alternate}"
             ".pirogue{animation:flotte 9s steps(6) infinite}"
             ".vol{animation:vole 46s linear infinite}"
             "@media (prefers-reduced-motion:reduce){.caravane,.pirogue,.vol{animation:none}}"
             "</style>")
    (ROOT / "assets" / "img" / "panorama-tchad.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {L} {HAUT}" shape-rendering="crispEdges">'
        f'<title>Le Tchad du nord au sud et ses vingt-trois provinces</title>'
        f'{style}{corps}{anime}{textes}</svg>\n', encoding="utf-8")


# =================================================================== VOIX
# Les trois extraits réels du corpus.

VOIX = [
    dict(cle="ngambay", nom="Ngambay", iso="sba", portrait=5, page="langues/ngambay.html", texte="ùnd-á njîd-njîd."),
    dict(cle="sar", nom="Sar", iso="mwm", portrait=3, page="langues/sar.html", texte="à rèē bíᶉí."),
    dict(cle="bebote", nom="Bebote", iso="", portrait=6, page="langues/bebote.html", texte="Kàndɨ̄ kāgɨ̄ kíǹ nə̀l̄ ndḛ́."),
]


def fr_nombre(n):
    return f"{int(n):,}".replace(",", " ")


def fr_duree(minutes):
    h, m = divmod(int(round(float(minutes))), 60)
    return f"{h} h {m:02d} min" if h else f"{m} min"


def voix(grilles, portraits_svg):
    import csv
    lignes = {r["nom"]: r for r in csv.DictReader((ROOT / "data" / "langues_tchad.csv").open(encoding="utf-8"))}
    par_id = {p["id"]: p for p in portraits_svg}
    out = ["```{=html}", "<!-- Généré par scripts/build_mosaique.py — ne pas éditer à la main. -->",
           '<div class="kn-voix" data-voix>']
    for i, v in enumerate(VOIX):
        r, p = lignes[v["nom"]], par_id[v["portrait"]]
        duree = str(grilles[v["cle"]][1]).replace(".", ",")
        nom, cle, bas = v["nom"], v["cle"], v["nom"].lower()
        code = ' <code translate="no">%s</code>' % v["iso"] if v["iso"] else ""
        if v["texte"]:
            texte = '<p class="kn-voix__texte ling" translate="no">%s</p>' % v["texte"]
        else:
            texte = '<p class="kn-voix__texte kn-voix__texte--attente">Transcription à ré-encoder</p>'
        actif = " est-actif" if i == 0 else ""
        ouvert = "true" if i == 0 else "false"
        out += [
            '  <article class="kn-voix__p%s" style="--fond:%s" data-audio="images/%s">' % (actif, p["fond"], ECHANTILLONS[cle]),
            '    <button type="button" class="kn-voix__cible" aria-expanded="%s" aria-controls="voix-%s">'
            '<span class="visually-hidden">Afficher l\'extrait </span><span class="kn-voix__nom" translate="no">%s</span></button>' % (ouvert, cle, nom),
            ('    <img class="kn-voix__photo" src="%s" alt="%s" loading="lazy">' % (v["photo"], v.get("credit", "Portrait"))
             if v.get("photo") else
             '    <svg class="kn-voix__portrait" viewBox="0 0 16 18" shape-rendering="crispEdges" aria-hidden="true" focusable="false">%s</svg>' % p["svg"]),
            '    <div class="kn-voix__cartes" id="voix-%s">' % cle,
            '      <p class="kn-voix__puce"><span aria-hidden="true"></span><span data-voix-etat>Extrait du corpus</span></p>',
            '      <div class="kn-voix__spectro">',
            '        <img src="assets/img/mosaique/spectro-%s.png" width="1200" height="420" loading="lazy" alt="Spectrogramme de l\'extrait %s, de 0 à 8 kHz.">' % (cle, bas),
            '        <span class="kn-voix__tete" aria-hidden="true"></span>',
            '        <span class="kn-voix__hz" aria-hidden="true" translate="no">8 kHz</span>',
            '      </div>',
            '      <div class="kn-voix__lecture">',
            '        <button type="button" class="kn-voix__jouer" aria-label="Écouter l\'extrait %s"><i class="bi bi-play-fill" aria-hidden="true"></i></button>' % bas,
            '        ' + texte,
            '        <span class="kn-voix__duree" translate="no">%s s</span>' % duree,
            '      </div>',
            '      <dl class="kn-voix__dl">',
            '        <div><dt>Langue</dt><dd><span translate="no">%s</span>%s</dd></div>' % (nom, code),
            '        <div><dt>Corpus</dt><dd>%s segments · %s</dd></div>' % (fr_nombre(r["nb_audios"]), fr_duree(r["duree_min"])),
            '      </dl>',
            '      <a class="kn-voix__lien" href="%s">Fiche de la langue <span aria-hidden="true" translate="no">&rarr;</span></a>' % v["page"],
            '    </div>',
            '  </article>',
        ]
    out += ["</div>", "```", ""]
    (ROOT / "_includes" / "_voix.qmd").write_text("\n".join(out), encoding="utf-8")



# ================================================================= DRAPEAU
def drapeau():
    """Le drapeau du Tchad en mosaïque, pour l'ouverture de la page Projet.

    Trois bandes de cases ; chaque colonne monte et descend avec un retard,
    ce qui donne l'ondulation. Le bord flottant s'effiloche en cases isolées.
    Les teintes sont celles du site (bleu éclairci pour rester lisible sur
    fond anthracite) : c'est une évocation, pas une reproduction officielle.
    """
    random.seed(1960)
    COLS, RANGS, C, JEU = 27, 16, 10, 2          # cases de 10, espacées de 2
    PAS = C + JEU
    teintes = [("#3f6ae0", "#5b83f0", "#2f55c8"), ("#f2c230", "#f7d560", "#dba91c"), ("#d8452e", "#e8644e", "#bd3722")]
    marge_x, marge_y = 22, 20
    largeur = marge_x * 2 + (COLS + 5) * PAS
    hauteur = marge_y * 2 + RANGS * PAS
    cols = []
    for x in range(COLS + 5):
        bande = min(2, x // 9)
        cases = []
        for y in range(RANGS):
            if x >= COLS:                                   # la frange : de moins en moins de cases
                if random.random() > 0.42 - (x - COLS) * 0.085:
                    continue
            elif x >= COLS - 3 and random.random() < 0.14 * (x - COLS + 4):
                continue
            base, clair, sombre = teintes[bande]
            r = random.random()
            coul = clair if r < 0.16 else sombre if r < 0.34 else base
            op = "" if x < COLS else f' opacity="{0.9 - (x - COLS) * 0.13:.2f}"'
            cases.append(f'<rect x="{marge_x + x * PAS}" y="{marge_y + y * PAS}" width="{C}" height="{C}" fill="{coul}"{op}/>')
        cols.append(f'<g class="c" style="animation-delay:{-x * 0.13:.2f}s">{"".join(cases)}</g>')
    # la hampe
    hampe = f'<rect x="{marge_x - 9}" y="{marge_y - 12}" width="4" height="{hauteur - marge_y + 6}" fill="#d5d6df"/>'
    style = ("<style>.c{animation:v 3.4s ease-in-out infinite}"
             "@keyframes v{0%,100%{transform:translateY(-4px)}50%{transform:translateY(4px)}}"
             "@media (prefers-reduced-motion:reduce){.c{animation:none}}</style>")
    (OUT / "drapeau.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largeur} {hauteur}" role="img">'
        f'<title>Le drapeau du Tchad, en mosaïque</title>{style}{hampe}{"".join(cols)}</svg>\n', encoding="utf-8")


if __name__ == "__main__":
    lesportraits = portraits()
    pictos()
    grilles = spectrogrammes()
    couvertures(grilles)
    voix(grilles, lesportraits)
    panorama()
    drapeau()
    print("mosaïque : écrite dans", OUT.relative_to(ROOT), ", assets/img/panorama-tchad.svg et _includes/_voix.qmd")
