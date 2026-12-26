#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Construit les deux fichiers géographiques de référence du Tchad à partir des
jeux de données publiés sur Humanitarian Data Exchange (HDX) :

  data/geo/admin_tchad.geojson    23 régions et 70 départements
  data/geo/localites_tchad.csv    répertoire des localités (nom, autres graphies,
                                  coordonnées, région, département, type, source)

Sources
  * « Chad - Villages » (INSEED, publié par OCHA Tchad, CC BY)
    https://data.humdata.org/dataset/chad-populated-places-settlements
  * « Chad - Administrative boundaries » (OCHA) : régions (2016), départements (2017),
    chefs-lieux de région, de département et de sous-préfecture
    https://data.humdata.org/dataset/chad-admin-boundaries-admin-1-and-admin-2
  * GeoNames, fichier TD.txt (CC BY 4.0)
"""
from __future__ import annotations
import csv, json, pathlib, re, sys, unicodedata
from collections import Counter, defaultdict
import shapefile
from shapely.geometry import shape, mapping, Point
from shapely.strtree import STRtree

ROOT = pathlib.Path(__file__).resolve().parent.parent
REG = {"Barh el Gazel": "Barh El Gazel", "Barh-El-Gazel": "Barh El Gazel", "Ennedi Est": "Ennedi-Est", "Ennedi Ouest": "Ennedi-Ouest",
       "Hadjer Lamis": "Hadjer-Lamis", "Mayo Kebbi Est": "Mayo-Kebbi Est", "Mayo Kebbi Ouest": "Mayo-Kebbi Ouest",
       "Moyen Chari": "Moyen-Chari", "Ndjamena": "N'Djamena", "N'Djaména": "N'Djamena", "Chari Baguirmi": "Chari-Baguirmi",
       "Ouaddai": "Ouaddaï", "Guera": "Guéra", "Tandjile": "Tandjilé"}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"\s+", " ", re.sub(r"[-'’ʼ.]", " ", s)).strip()


def lire(f: pathlib.Path, enc="utf-8"):
    r = shapefile.Reader(str(f), encoding=enc)
    return [(x.record.as_dict(), x.shape) for x in r.iterShapeRecords()]


def main(src: pathlib.Path) -> None:
    feats, regs, deps = [], [], []
    for p, g in lire(src / "tcd_admbnda_adm1_ocha/tcd_admbnda_adm1_ocha.shp"):
        geom = shape(g.__geo_interface__).buffer(0); n = REG.get(p["admin1Name"], p["admin1Name"])
        regs.append((n, geom)); feats.append(("region", n, p["admin1Pcod"], n, geom))
    for p, g in lire(src / "tcd_admbnda_adm2_ocha_20170615/tcd_admbnda_adm2_ocha_20170615.shp"):
        geom = shape(g.__geo_interface__).buffer(0); r = REG.get(p["admin1Name"], p["admin1Name"])
        deps.append((p["admin2Name"], r, geom)); feats.append(("departement", p["admin2Name"], p["admin2Pcod"], r, geom))
    import shapely
    def f(c, n, code, r, geom):
        s = shapely.set_precision(geom.simplify(0.004, preserve_topology=True), 0.001)
        return {"type": "Feature", "properties": {"couche": c, "nom": n, "code": code, "region": r}, "geometry": mapping(s)}
    (ROOT / "data/geo/admin_tchad.geojson").write_text(json.dumps({"type": "FeatureCollection",
        "source": "OCHA, Chad - Administrative boundaries (régions 2016, départements 2017), Humanitarian Data Exchange",
        "features": [f(*x) for x in feats]}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("admin :", Counter(x[0] for x in feats), sorted(n for n, _ in regs))

    arbre = STRtree([g for _, _, g in deps])
    def ou(lon, lat):
        pt = Point(lon, lat); i = int(arbre.nearest(pt))
        for j in arbre.query(pt):
            if deps[j][2].contains(pt): i = int(j); break
        if deps[i][2].distance(pt) > 0.1: return None        # hors du Tchad
        return deps[i][1], deps[i][0]

    lieux, index = [], defaultdict(list)
    def ajoute(nom, autres, lon, lat, typ, source):
        nom = re.sub(r"\s+", " ", nom or "").strip()
        if not nom or not lon or not lat: return
        o = ou(lon, lat)
        if not o: return
        autres = [a.strip() for a in autres if a and a.strip() and norm(a) != norm(nom) and re.search(r"[A-Za-z]", a)]
        for k in dict.fromkeys([norm(nom), *map(norm, autres)]):   # ordre fixe : résultat reproductible
            for l in index[k]:
                # deux fiches de chef-lieu du même nom dans la même région : le même lieu, à une
                # imprécision de coordonnées près (Baïbokoum, 14 km d'écart entre deux fichiers OCHA)
                chefs = typ != "localité" and l["type"] != "localité" and l["region"] == o[0]
                tol = 0.2 if chefs else 0.06
                if abs(l["lon"] - lon) < tol and abs(l["lat"] - lat) < tol:
                    for a in [nom, *autres]:
                        if norm(a) != norm(l["nom"]) and norm(a) not in map(norm, l["autres"]): l["autres"].append(a); index[norm(a)].append(l)
                    if source not in l["sources"]: l["sources"].append(source)
                    return
        vus, uniq = set(), []
        for a in autres:
            if norm(a) not in vus: vus.add(norm(a)); uniq.append(a)
        l = {"nom": nom, "autres": uniq, "lon": lon, "lat": lat, "type": typ, "region": o[0], "departement": o[1], "sources": [source]}
        lieux.append(l)
        for k in sorted({norm(nom), *vus}): index[k].append(l)

    ajoute("N'Djamena", ["N'Djaména", "Ndjamena", "Fort-Lamy"], 15.0444, 12.1067, "capitale", "GeoNames")
    v = src / "villages"
    for p, g in lire(v / "CHAD_pplp1__1m_gov_2/CHAD_Admin1_Capital_1m_gov.shp", "latin1"):
        ajoute(p["HRName"], [], *g.points[0], "chef-lieu de région", "OCHA")
    for p, g in lire(v / "CHAD_pplp2__1m_gov_2/CHAD_Admin2_Capital_gov.shp", "latin1"):
        ajoute(p["HRname"], [p["NOM"].title()], *g.points[0], "chef-lieu de département", "OCHA")
    for p, g in lire(v / "CHAD_pplp3__1m_gov_2/CHAD_Admin3_Capital_gov.shp"):
        ajoute(p["HRNAME"], [p["NOM_CHEF_L"]], *g.points[0], "chef-lieu de sous-préfecture", "OCHA")
    n0 = len(lieux)
    # Fichier d'origine, et non la version « cleaned » : celle-ci fusionne sous un seul nom
    # les villages qui ont la même position arrondie à la minute (Mogo y devient une
    # « variante » de Bousso). Ici chaque nom garde sa propre fiche.
    for p, g in lire(src / "tcd_p_ppl_settlements_inseed/tcd_p_ppl_Villages_inseed.shp"):
        if g.points: ajoute(p["Nom"], [], *g.points[0], "localité", "INSEED/OCHA")
    n1 = len(lieux)
    for r in csv.reader((src / "TD/TD.txt").open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r[6] == "P" and r[7] in ("PPL", "PPLA", "PPLC") and r[8] == "TD":
            ajoute(r[1], [r[2], *r[3].split(",")], float(r[5]), float(r[4]), "localité", "GeoNames")
    print(f"localités : {n0} chefs-lieux, +{n1 - n0} INSEED/OCHA, +{len(lieux) - n1} GeoNames = {len(lieux)}")
    lieux.sort(key=lambda l: (l["region"], l["departement"], l["nom"]))
    with (ROOT / "data/geo/localites_tchad.csv").open("w", encoding="utf-8", newline="") as fo:
        w = csv.writer(fo); w.writerow(["nom", "autres_noms", "latitude", "longitude", "region", "departement", "type", "source"])
        for l in lieux:
            w.writerow([l["nom"], " | ".join(l["autres"]), round(l["lat"], 5), round(l["lon"], 5), l["region"], l["departement"], l["type"], " + ".join(l["sources"])])


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
    # codes OCHA et accents, si le fichier est là
    if (ROOT / "data/geo/localites_pcodes.csv").exists():
        import ajouter_pcodes
        ajouter_pcodes.main()
