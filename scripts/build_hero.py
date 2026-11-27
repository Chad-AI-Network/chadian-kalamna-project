#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Génère la carte du Tchad de la page d'accueil.

Entrées : data/geo/ne_50m_tchad_voisins.geojson   (Natural Earth 1:50m)
          data/geo/ne_110m_monde.geojson           (Natural Earth 1:110m)
          assets/data/langues.json                 (catalogue des 127 langues)
Sortie  : _includes/_hero_carte.qmd

Ce que la carte affirme, et ce qu'elle n'affirme pas
-----------------------------------------------------
* Le contour du Tchad et ceux des pays voisins sont réels : Natural Earth,
  domaine public, projection orthographique centrée sur le Tchad. Le
  quadrillage est un vrai graticule (méridiens et parallèles tous les 2°).
* Les trois couleurs du drapeau sont posées en bandes verticales sur le
  territoire, comme sur le drapeau lui-même. Elles ne représentent aucune
  donnée.
* Les noms de langues apparaissent à l'intérieur du contour à des places
  tirées au hasard parmi des emplacements libres. Leur position N'INDIQUE PAS
  où la langue est parlée : le dossier du projet ne contient aucune
  coordonnée, et la page le dit sous la carte.

Usage :  python3 scripts/build_hero.py
"""
from __future__ import annotations

import html
import json
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO50 = ROOT / "data" / "geo" / "ne_50m_tchad_voisins.geojson"
GEO110 = ROOT / "data" / "geo" / "ne_110m_monde.geojson"
LANGUES = ROOT / "assets" / "data" / "langues.json"
OUT = ROOT / "_includes" / "_hero_carte.qmd"

# --- cadre ------------------------------------------------------------------
W, H = 1000, 1060                  # viewBox de la carte principale
LON0, LAT0 = 18.716, 15.46         # centre de l'emprise du Tchad (Natural Earth)
PART_HAUTEUR = 0.80                # part de la hauteur occupée par le Tchad
GLOBE_R = 78                       # rayon du globe de situation
GLOBE_CX, GLOBE_CY = W - 112, 116  # position du globe de situation

# Noms français des voisins affichés (Natural Earth donne NAME_FR, mais
# « République centrafricaine » ne tient pas : abrégé comme dans les atlas).
NOMS_VOISINS = {
    "NER": "Niger", "NGA": "Nigeria", "CMR": "Cameroun", "CAF": "Centrafrique",
    "SDN": "Soudan", "LBY": "Libye", "SSD": "Soudan du Sud",
}


def ortho(lon: float, lat: float, lon0: float, lat0: float):
    """Projection orthographique ; renvoie (x, y, visible) sur la sphère unité."""
    l, p = math.radians(lon), math.radians(lat)
    l0, p0 = math.radians(lon0), math.radians(lat0)
    cosc = math.sin(p0) * math.sin(p) + math.cos(p0) * math.cos(p) * math.cos(l - l0)
    x = math.cos(p) * math.sin(l - l0)
    y = math.cos(p0) * math.sin(p) - math.sin(p0) * math.cos(p) * math.cos(l - l0)
    return x, y, cosc >= 0


def anneaux(geom):
    """Tous les anneaux (extérieurs et intérieurs) d'un Polygon/MultiPolygon."""
    if geom["type"] == "Polygon":
        return list(geom["coordinates"])
    if geom["type"] == "MultiPolygon":
        return [r for poly in geom["coordinates"] for r in poly]
    return []


def main() -> None:
    g50 = json.loads(GEO50.read_text(encoding="utf-8"))
    g110 = json.loads(GEO110.read_text(encoding="utf-8"))
    tchad = next(f for f in g50["features"] if f["properties"]["iso_a3"] == "TCD")

    # échelle : le Tchad occupe PART_HAUTEUR de la hauteur
    ys = [ortho(lo, la, LON0, LAT0)[1] for r in anneaux(tchad["geometry"]) for lo, la in r]
    xs = [ortho(lo, la, LON0, LAT0)[0] for r in anneaux(tchad["geometry"]) for lo, la in r]
    R = PART_HAUTEUR * H / (max(ys) - min(ys))
    cx = W / 2 - R * (max(xs) + min(xs)) / 2
    cy = H / 2 + R * (max(ys) + min(ys)) / 2 + 10

    def proj(lon, lat):
        x, y, vis = ortho(lon, lat, LON0, LAT0)
        return cx + R * x, cy - R * y, vis

    MARGE = 24

    def chemin(r, pas=1.5, borne=True):
        """Anneau projeté, en coordonnées entières. Hors cadre, les sommets
        sont ramenés sur une bordure de MARGE unités : ce qui est invisible
        n'est pas transmis, et le remplissage à l'intérieur du cadre reste
        exact puisque les arêtes réelles y sont courtes (échelle 1:50m)."""
        pts, der = [], None
        for lo, la in r:
            x, y, vis = proj(lo, la)
            if not vis:
                return ""
            if borne:
                x = min(max(x, -MARGE), W + MARGE)
                y = min(max(y, -MARGE), H + MARGE)
            x, y = round(x), round(y)
            if der and abs(x - der[0]) < pas and abs(y - der[1]) < pas:
                continue
            pts.append((x, y)); der = (x, y)
        if len(pts) < 3:
            return ""
        # sommets alignés sur la bordure : un seul suffit
        net = [pts[0]]
        for i in range(1, len(pts) - 1):
            a, b, c = net[-1], pts[i], pts[i + 1]
            if (a[0] == b[0] == c[0] and abs(b[0]) >= W // 2 + 0 and (b[0] <= -MARGE or b[0] >= W + MARGE)) or \
               (a[1] == b[1] == c[1] and (b[1] <= -MARGE or b[1] >= H + MARGE)):
                continue
            net.append(b)
        net.append(pts[-1])
        if len(net) < 3:
            return ""
        return "M" + "L".join(f"{x} {y}" for x, y in net) + "Z"

    def dans_cadre(geom, marge=60):
        for r in anneaux(geom):
            for lo, la in r:
                x, y, vis = proj(lo, la)
                if vis and -marge <= x <= W + marge and -marge <= y <= H + marge:
                    return True
        return False

    def dans_poly(px, py, anneau):
        c, j = False, len(anneau) - 1
        for i in range(len(anneau)):
            xi, yi = anneau[i]; xj, yj = anneau[j]
            if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi:
                c = not c
            j = i
        return c

    def nom_etiquette(f):
        return NOMS_VOISINS.get(f["properties"]["iso_a3"], "")

    def point_etiquette(f):
        """Point d'étiquette situé dans le pays et dans le cadre. Le point
        officiel de Natural Earth est retenu s'il est visible ; sinon, le
        point de grille intérieur au pays le plus proche de lui. Jamais un
        point ramené de force dans le cadre : il pourrait tomber chez le
        voisin."""
        lx, ly = f["properties"].get("label_x"), f["properties"].get("label_y")
        ox, oy = W / 2, H / 2
        px_, py_ = proj(lx, ly)[:2] if lx is not None else (ox, oy)
        n = math.hypot(px_ - ox, py_ - oy) or 1
        # la cible est à ~400 unités du centre, dans la direction du pays :
        # juste au-delà de la frontière tchadienne, hors de la zone fondue
        cible = (ox + 400 * (px_ - ox) / n, oy + 430 * (py_ - oy) / n)
        anneaux_p = [[proj(lo, la)[:2] for lo, la in r] for r in anneaux(f["geometry"])]
        candidats = []
        demi = 6.5 * len(nom_etiquette(f)) + 10   # demi-largeur estimée (16 px, capitales espacées)
        for gx in range(int(demi) + 10, W - int(demi) - 9, 20):
            for gy in range(40, H - 29, 20):
                # pas sous le globe de situation
                if (gx - GLOBE_CX) ** 2 + (gy - GLOBE_CY) ** 2 < (GLOBE_R + 90) ** 2:
                    continue
                if any(dans_poly(gx, gy, a) for a in anneaux_p):
                    # l'étiquette doit tenir : marge de 60 unités de part et d'autre
                    # le texte ne doit jamais mordre sur le Tchad, et doit
                    # tomber pour l'essentiel dans le pays qu'il nomme
                    xs_ = [gx + dx for dx in range(-int(demi), int(demi) + 1, 16)]
                    if any(dans_poly(x_, gy + dy, tchad_p) for x_ in xs_ for dy in (-12, 0, 6)):
                        continue
                    part = sum(any(dans_poly(x_, gy, a) for a in anneaux_p) for x_ in xs_) / len(xs_)
                    if part >= 0.7:
                        candidats.append((gx, gy))
        if not candidats:
            return None
        return min(candidats, key=lambda c: (c[0] - cible[0]) ** 2 + (c[1] - cible[1]) ** 2)

    tchad_p = [proj(lo, la)[:2] for lo, la in anneaux(tchad["geometry"])[0]]

    # --- pays voisins ------------------------------------------------------
    voisins, etiquettes = [], []
    for f in g50["features"]:
        iso = f["properties"]["iso_a3"]
        if iso == "TCD" or not dans_cadre(f["geometry"]):
            continue
        d = "".join(chemin(r) for r in anneaux(f["geometry"]))
        if d:
            voisins.append(d)
        nom = NOMS_VOISINS.get(iso)
        if nom:
            pos = point_etiquette(f)
            if pos:
                etiquettes.append((pos[0], pos[1], nom))

    tchad_d = "".join(chemin(r, 0.9, borne=False) for r in anneaux(tchad["geometry"]))

    # --- graticule (vrai : méridiens et parallèles tous les 2°) -------------
    def ligne(points):
        seg, out = [], []
        for lo, la in points:
            x, y, vis = proj(lo, la)
            if vis and -40 <= x <= W + 40 and -40 <= y <= H + 40:
                seg.append(f"{x:.0f} {y:.0f}")
            elif seg:
                out.append("M" + "L".join(seg)); seg = []
        if seg:
            out.append("M" + "L".join(seg))
        return "".join(p for p in out if p.count("L") >= 1)

    fin, fort = [], []
    for lon in range(0, 42, 2):
        d = ligne([(lon, la / 2) for la in range(-20, 80)])
        (fort if lon % 10 == 0 else fin).append(d)
    for lat in range(-6, 38, 2):
        d = ligne([(lo / 2, lat) for lo in range(-10, 90)])
        (fort if lat % 10 == 0 else fin).append(d)

    # étiquettes de graticule sur le bord gauche / bas, tous les 10°
    grad = []
    for lat in (10, 20):
        x, y, _ = proj(LON0 - 20, lat)
        # point d'intersection du parallèle avec le bord gauche
        best = min(((abs(proj(lo / 8, lat)[0] - 18), proj(lo / 8, lat)) for lo in range(0, 320)),
                   key=lambda t: t[0])[1]
        grad.append((18, best[1] - 6, f"{lat}°N", "start"))
    for lon in (10, 20):
        best = min(((abs(proj(lon, la / 8)[1] - (H - 14)), proj(lon, la / 8)) for la in range(-80, 240)),
                   key=lambda t: t[0])[1]
        grad.append((best[0] + 6, H - 14, f"{lon}°E", "start"))

    # --- bandes du drapeau (bleu, or, rouge), en x projeté -----------------
    tx = [proj(lo, la)[0] for r in anneaux(tchad["geometry"]) for lo, la in r]
    ty = [proj(lo, la)[1] for r in anneaux(tchad["geometry"]) for lo, la in r]
    x0, x1, y0, y1 = min(tx), max(tx), min(ty), max(ty)
    tiers = (x1 - x0) / 3

    # --- emplacements des noms : points intérieurs, loin du bord ----------
    poly = [proj(lo, la)[:2] for lo, la in anneaux(tchad["geometry"])[0]]

    def dedans(px, py):
        c = False
        j = len(poly) - 1
        for i in range(len(poly)):
            xi, yi = poly[i]; xj, yj = poly[j]
            if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi:
                c = not c
            j = i
        return c

    places = []
    pas_x, pas_y = 74, 46
    y = y0 + 34
    rang = 0
    while y < y1 - 20:
        decal = (pas_x / 2) if rang % 2 else 0
        x = x0 + 40 + decal
        while x < x1 - 30:
            # marge : le nom (≈ 150 × 34 unités) doit tenir dans le contour
            if all(dedans(x + dx, y + dy) for dx, dy in
                   ((0, 0), (-70, 0), (70, 0), (0, -16), (0, 16), (-55, 12), (55, -12))):
                places.append((round(100 * x / W, 2), round(100 * y / H, 2)))
            x += pas_x
        y += pas_y
        rang += 1

    # --- globe de situation (Natural Earth 1:110m) -------------------------
    def proj_g(lon, lat):
        x, y, vis = ortho(lon, lat, LON0, LAT0)
        if not vis:
            n = math.hypot(x, y) or 1
            x, y = x / n, y / n           # point caché ramené sur le limbe
        return GLOBE_CX + GLOBE_R * x, GLOBE_CY - GLOBE_R * y, vis

    terres, tchad_g = [], ""
    for f in g110["features"]:
        rs = anneaux(f["geometry"])
        if not any(proj_g(lo, la)[2] for r in rs for lo, la in r):
            continue
        d = ""
        for r in rs:
            pts = [proj_g(lo, la) for lo, la in r]
            if not any(p[2] for p in pts):
                continue
            # au rayon du globe de situation (78 unités), un sommet tous les
            # 2,5 unités suffit ; les îlots de moins de quatre sommets
            # disparaissent sans perte visible.
            q, der = [], None
            for px, py, _ in pts:
                c = (round(px), round(py))
                if der is None or abs(c[0] - der[0]) + abs(c[1] - der[1]) >= 2.5:
                    q.append(c); der = c
            if len(q) >= 4:
                d += "M" + "L".join(f"{x} {y}" for x, y in q) + "Z"
        if f["properties"]["iso_a3"] == "TCD":
            tchad_g = d
        else:
            terres.append(d)
    grat_g = []
    for lon in range(-180, 180, 30):
        pts = [ortho(lon, la, LON0, LAT0) for la in range(-90, 91, 3)]
        seg = [f"{GLOBE_CX + GLOBE_R * x:.0f} {GLOBE_CY - GLOBE_R * y:.0f}" for x, y, v in pts if v]
        if len(seg) > 1:
            grat_g.append("M" + "L".join(seg))
    for lat in range(-60, 90, 30):
        pts = [ortho(lo, lat, LON0, LAT0) for lo in range(-180, 181, 3)]
        segs, cur = [], []
        for x, y, v in pts:
            if v:
                cur.append(f"{GLOBE_CX + GLOBE_R * x:.0f} {GLOBE_CY - GLOBE_R * y:.0f}")
            elif cur:
                segs.append(cur); cur = []
        if cur:
            segs.append(cur)
        grat_g += ["M" + "L".join(s) for s in segs if len(s) > 1]

    # --- langues ------------------------------------------------------------
    data = json.loads(LANGUES.read_text(encoding="utf-8"))
    noms = [[l["nom"], l.get("iso") or "", l.get("phylum") or ""]
            for l in data["langues"]]

    e = lambda s: html.escape(str(s), quote=True)

    svg = f'''<svg class="kn-carte__svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" aria-hidden="true" focusable="false">
  <defs>
    <pattern id="kn-pt-bleu" width="11" height="11" patternUnits="userSpaceOnUse"><circle cx="5.5" cy="5.5" r="2.35" class="kn-carte__pt--bleu"/></pattern>
    <pattern id="kn-pt-or" width="11" height="11" patternUnits="userSpaceOnUse"><circle cx="5.5" cy="5.5" r="2.35" class="kn-carte__pt--or"/></pattern>
    <pattern id="kn-pt-rouge" width="11" height="11" patternUnits="userSpaceOnUse"><circle cx="5.5" cy="5.5" r="2.35" class="kn-carte__pt--rouge"/></pattern>
    <path id="kn-tchad" d="{tchad_d}"/>
    <clipPath id="kn-clip-tchad"><use href="#kn-tchad"/></clipPath>
    <radialGradient id="kn-voile" cx="50%" cy="52%" r="54%">
      <stop offset="55%" class="kn-carte__voile-0"/>
      <stop offset="88%" class="kn-carte__voile-1"/>
    </radialGradient>
  </defs>
  <g class="kn-carte__grat"><path class="kn-carte__grat-fin" d="{''.join(fin)}"/><path class="kn-carte__grat-fort" d="{''.join(fort)}"/></g>
  <rect width="{W}" height="{H}" fill="url(#kn-voile)" class="kn-carte__voile"/>
  <g clip-path="url(#kn-clip-tchad)">
    <rect class="kn-carte__fond-tchad" x="{x0 - 5:.0f}" y="{y0 - 5:.0f}" width="{x1 - x0 + 10:.0f}" height="{y1 - y0 + 10:.0f}"/>
    <rect x="{x0 - 5:.0f}" y="{y0 - 5:.0f}" width="{tiers + 5:.0f}" height="{y1 - y0 + 10:.0f}" fill="url(#kn-pt-bleu)"/>
    <rect x="{x0 + tiers:.0f}" y="{y0 - 5:.0f}" width="{tiers:.0f}" height="{y1 - y0 + 10:.0f}" fill="url(#kn-pt-or)"/>
    <rect x="{x0 + 2 * tiers:.0f}" y="{y0 - 5:.0f}" width="{tiers + 5:.0f}" height="{y1 - y0 + 10:.0f}" fill="url(#kn-pt-rouge)"/>
  </g>
  <use href="#kn-tchad" class="kn-carte__tchad"/>
</svg>'''

    bloc = f'''```{{=html}}
<!-- Généré par scripts/build_hero.py — ne pas modifier à la main.
     Contours : Natural Earth (domaine public). Les noms de langues sont placés
     à des emplacements libres tirés au hasard : leur position n'est pas
     géographique. -->
<figure class="kn-carte" data-places='{json.dumps(places)}' data-langues="{e(json.dumps(noms, ensure_ascii=False))}">
  <div class="kn-carte__cadre">
    {svg}
    <div class="kn-carte__noms" aria-hidden="true" translate="no"></div>
  </div>
</figure>
```
'''
    OUT.write_text(bloc, encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)} : {len(bloc) // 1024} Ko, R={R:.0f}, "
          f"{len(voisins)} pays voisins, {len(places)} emplacements, {len(noms)} langues, "
          f"étiquettes : {[n for _, _, n in etiquettes]}")


if __name__ == "__main__":
    main()
