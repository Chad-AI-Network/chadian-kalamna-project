#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extrait, une fois, les données géographiques de référence de l'atlas
linguistique (atlas.md) depuis deux sources publiques et les range dans
data/geo/ pour que build_carte.py n'ait besoin que du dépôt.

1. Glottolog 5.2 (CC BY 4.0) ~ dépôt glottolog/glottolog, dossier languoids/ :
   pour chaque langue du catalogue (par glottocode), le point de référence
   (latitude, longitude), les pays, le statut de vitalité et ses dialectes
   (sous-dossiers de niveau « dialect »).
   -> data/geo/glottolog_tchad.csv
2. Natural Earth 1:10m (domaine public) — dépôt nvkelso/natural-earth-vector :
   régions du Tchad (admin 1), lac Tchad, grands cours d'eau, villes.
   -> data/geo/ne_10m_tchad.geojson
3. GeoNames (CC BY 4.0), extrait « cities1000 » tel que le distribue le paquet
   Python reverse_geocoder (rg_cities1000.csv) : localités du Tchad avec
   coordonnées et région.  -> data/geo/geonames_tchad.csv
"""
from __future__ import annotations
import csv, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BBOX = (12.5, 6.5, 25.0, 24.5)   # emprise de la carte (lon min, lat min, lon max, lat max)


def ini(path: pathlib.Path) -> dict:
    t = path.read_text(encoding="utf-8")
    def un(k):
        m = re.search(rf"^{k} = (.*)$", t, re.M)
        return m.group(1).strip() if m else ""
    def liste(k):
        m = re.search(rf"^{k} = \n((?:\t.*\n?)*)", t, re.M)
        return [x.strip() for x in m.group(1).splitlines() if x.strip()] if m else []
    end = re.search(r"^\[endangerment\]\n(.*?)(?=^\[|\Z)", t, re.M | re.S)
    statut = ""
    if end:
        m = re.search(r"^status = (.*)$", end.group(1), re.M)
        statut = m.group(1).strip() if m else ""
    return {"name": un("name"), "level": un("level"), "lat": un("latitude"), "lon": un("longitude"),
            "pays": liste("countries"), "statut": statut}


def glottolog(gl: pathlib.Path) -> None:
    rows = [r for r in csv.DictReader((ROOT / "data/langues_tchad.csv").open(encoding="utf-8"))
            if r["ethnologue"] == "autochtone" and r["glottocode"]]
    voulus = {r["glottocode"]: r["iso"] for r in rows}
    dossiers = {p.name: p for p in (gl / "languoids" / "tree").rglob("*") if p.is_dir() and p.name in voulus}
    out = []
    for gc, iso in sorted(voulus.items(), key=lambda x: x[1]):
        d = dossiers.get(gc)
        if not d:
            continue
        m = ini(d / "md.ini")
        dial = []
        for sub in sorted(d.rglob("md.ini")):
            if sub.parent == d:
                continue
            s = ini(sub)
            if s["level"] == "dialect":
                dial.append(f"{s['name']} [{sub.parent.name}]")
        out.append({"iso": iso, "glottocode": gc, "nom_glottolog": m["name"], "niveau": m["level"],
                    "latitude": m["lat"], "longitude": m["lon"], "pays": " ".join(m["pays"]),
                    "statut_aes": m["statut"], "dialectes": " ; ".join(dial)})
    with (ROOT / "data/geo/glottolog_tchad.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader(); w.writerows(out)
    print(f"glottolog_tchad.csv : {len(out)} langues, {sum(1 for o in out if o['latitude'])} points, "
          f"{sum(1 for o in out if o['dialectes'])} avec dialectes")


def natural_earth(ne: pathlib.Path) -> None:
    from shapely.geometry import shape, mapping, box
    cadre = box(*BBOX)
    feats = []
    adm = json.loads((ne / "geojson/ne_10m_admin_1_states_provinces.geojson").read_text(encoding="utf-8"))
    for f in adm["features"]:
        p = f["properties"]
        if p.get("adm0_a3") != "TCD":
            continue
        g = shape(f["geometry"]).simplify(0.004, preserve_topology=True)
        feats.append({"type": "Feature", "properties": {"couche": "region", "nom": p.get("name_fr") or p["name"],
                      "code": p.get("iso_3166_2"), "lon_etiquette": p.get("longitude"), "lat_etiquette": p.get("latitude")},
                      "geometry": mapping(g)})
    lac = json.loads((ne / "geojson/ne_10m_lakes.geojson").read_text(encoding="utf-8"))
    for f in lac["features"]:
        g = shape(f["geometry"])
        if g.intersects(cadre) and g.area > 0.002:
            feats.append({"type": "Feature", "properties": {"couche": "lac", "nom": {"Lake Chad": "Lac Tchad"}.get(f["properties"].get("name"), f["properties"].get("name") or "")},
                          "geometry": mapping(g.intersection(cadre).simplify(0.003))})
    riv = json.loads((ne / "geojson/ne_10m_rivers_lake_centerlines.geojson").read_text(encoding="utf-8"))
    for f in riv["features"]:
        g = shape(f["geometry"])
        if g.intersects(cadre) and (f["properties"].get("scalerank") or 99) <= 8:
            feats.append({"type": "Feature", "properties": {"couche": "riviere", "nom": f["properties"].get("name") or ""},
                          "geometry": mapping(g.intersection(cadre).simplify(0.004))})
    pp = json.loads((ne / "geojson/ne_10m_populated_places_simple.geojson").read_text(encoding="utf-8"))
    for f in pp["features"]:
        p = f["properties"]
        if p.get("adm0_a3") == "TCD":
            feats.append({"type": "Feature", "properties": {"couche": "ville", "nom": p["name"],
                          "capitale": p.get("featurecla", "").startswith("Admin-0 capital"), "rang": p.get("scalerank")},
                          "geometry": f["geometry"]})
    def arrondi(o):
        if isinstance(o, float): return round(o, 3)
        if isinstance(o, (list, tuple)): return [arrondi(x) for x in o]
        if isinstance(o, dict): return {k: arrondi(v) for k, v in o.items()}
        return o
    fc = {"type": "FeatureCollection",
          "source": "Natural Earth 1:10m — Admin 1, Lakes, Rivers, Populated Places (domaine public), github.com/nvkelso/natural-earth-vector",
          "features": [arrondi(f) for f in feats]}
    (ROOT / "data/geo/ne_10m_tchad.geojson").write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    from collections import Counter
    print("ne_10m_tchad.geojson :", Counter(f["properties"]["couche"] for f in feats))


def geonames(src: pathlib.Path) -> None:
    rows = [r for r in csv.DictReader(src.open(encoding="utf-8")) if r["cc"] == "TD"]
    with (ROOT / "data/geo/geonames_tchad.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["nom", "latitude", "longitude", "region_geonames"])
        w.writeheader()
        for r in rows:
            w.writerow({"nom": r["name"], "latitude": r["lat"], "longitude": r["lon"], "region_geonames": r["admin1"]})
    print(f"geonames_tchad.csv : {len(rows)} localités")


if __name__ == "__main__":
    glottolog(pathlib.Path(sys.argv[1]))
    natural_earth(pathlib.Path(sys.argv[2]))
    if len(sys.argv) > 3:
        geonames(pathlib.Path(sys.argv[3]))
