#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Construit les données de l'atlas linguistique interactif (atlas.qmd).
  assets/data/carte.json

Ce que la carte affirme, et ce qu'elle n'affirme pas
-----------------------------------------------------
* Les zones colorées sont les RÉGIONS administratives où le catalogue situe la
  langue (champs « region_tchad » et « localisation »). Elles ne dessinent pas
  l'aire exacte de la langue : aucune aire linguistique n'est tracée à la main.
* Le point d'une langue est le point de référence de Glottolog : une position
  indicative, parfois hors du Tchad pour les langues transfrontalières. Il est
  signalé comme tel.
* Les localités ne sont placées que si leur nom, cité par l'atlas du projet,
  correspond sans ambiguïté à une localité GeoNames ou Natural Earth située dans
  une région où la langue est parlée ; sinon elles restent en texte, « non
  situées ». Les localités vérifiées sur le terrain s'ajoutent dans
  data/carte/localites_verifiees.csv (colonne « verifie » = oui).

"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import unicodedata

from shapely.geometry import shape, Point, box
from shapely.ops import unary_union

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "data" / "geo"
OUT = ROOT / "assets" / "data" / "carte.json"
VERIFIEES = ROOT / "data" / "carte" / "localites_verifiees.csv"

# --- projection : équirectangulaire centrée sur le Tchad -------------------
LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = 12.6, 24.8, 6.6, 24.0
LAT0 = 15.3
K = math.cos(math.radians(LAT0))
W = 1000.0
S = W / ((LON_MAX - LON_MIN) * K)
H = round((LAT_MAX - LAT_MIN) * S, 1)


def xy(lon: float, lat: float) -> tuple[float, float]:
    return round((lon - LON_MIN) * K * S, 1), round((LAT_MAX - lat) * S, 1)


def chemin(geom) -> str:
    """Géométrie shapely -> attribut « d » d'un chemin SVG."""
    parts = []
    def anneau(coords, ferme=True):
        pts = [xy(x, y) for x, y in coords]
        out, prev = [], None
        for p in pts:
            if p != prev:
                out.append(p); prev = p
        if len(out) < 2:
            return ""
        return "M" + "L".join(f"{x:g},{y:g}" for x, y in out) + ("Z" if ferme else "")
    t = geom.geom_type
    if t == "Polygon":
        geoms = [geom]
    elif t == "MultiPolygon":
        geoms = list(geom.geoms)
    elif t == "LineString":
        return anneau(geom.coords, False)
    elif t == "MultiLineString":
        return "".join(anneau(g.coords, False) for g in geom.geoms)
    else:
        geoms = [g for g in getattr(geom, "geoms", []) if g.geom_type in ("Polygon", "LineString")]
        return "".join(chemin(g) for g in geoms)
    for g in geoms:
        parts.append(anneau(g.exterior.coords))
        parts.extend(anneau(i.coords) for i in g.interiors)
    return "".join(parts)


def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    s = re.sub(r"[-'’]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


# Écritures des départements dans le catalogue -> nom OCHA
DEPARTEMENTS = {"bahr signaka": "Barh-Signaka", "barh signaka": "Barh-Signaka", "barh koh": "Bahr-Köh", "barh azoum": "Bahr-Azoum",
                "aboudeia": "Aboudéia", "mayo lemie": "Mayo-Lemié", "mont d illi": "Mont Illi", "tandjile ouest": "Tandjile Ouest",
                "ouara": "Ouara", "la nya pende": "La Nya Pendé"}


# Colonne « localité » de l'atlas du projet : graphies à essayer, et noms qui ne sont pas des localités
GRAPHIES_ATLAS = {"nw adre": ["Adré"], "lere": ["Léré"], "bebedja": ["Bébédjia"], "koukou": ["Koukou Angarana"], "kouba olanga": ["Kouba Oulanga", "Kouba Olanga"],
                  "goulfei": ["Goulfey"], "moussoro": ["Moussoro", "Moussoro"], "bediondo": ["Bédiondo", "Bedjondo"], "damtar": ["Damtar"]}
GEO_NOTES = {"fitri": "lac et département, pas une localité", "archipel du lac": "archipel, pas une localité", "iles": "îles du lac, pas une localité", "logone birni": "ville du Cameroun", "goulfei": "ville du Cameroun"}
PAYS = {"TD": "Tchad", "CM": "Cameroun", "NG": "Nigeria", "NE": "Niger", "CF": "Centrafrique",
        "SD": "Soudan", "SS": "Soudan du Sud", "LY": "Libye", "ER": "Érythrée", "ET": "Éthiopie",
        "SN": "Sénégal", "ML": "Mali", "BF": "Burkina Faso", "GH": "Ghana", "BJ": "Bénin",
        "TG": "Togo", "MR": "Mauritanie", "GM": "Gambie", "GN": "Guinée", "GW": "Guinée-Bissau",
        "SA": "Arabie saoudite", "EG": "Égypte", "CD": "RD Congo", "CG": "Congo", "GA": "Gabon",
        "EH": "Sahara occidental", "SL": "Sierra Leone", "CI": "Côte d'Ivoire", "LR": "Liberia"}
AES = {"not endangered": "non menacée", "threatened": "menacée", "shifting": "en recul",
       "moribund": "moribonde", "nearly extinct": "presque éteinte", "extinct": "éteinte"}


def ident(s: str) -> str:
    return norm(s).replace(" ", "-")


def main() -> None:
    ne = json.loads((GEO / "ne_10m_tchad.geojson").read_text(encoding="utf-8"))
    voisins = json.loads((GEO / "ne_50m_tchad_voisins.geojson").read_text(encoding="utf-8"))
    cadre = box(LON_MIN, LAT_MIN, LON_MAX, LAT_MAX)
    large = box(LON_MIN - 8, LAT_MIN - 6, LON_MAX + 8, LAT_MAX + 6)   # voisins : au-delà du cadre, pour le déplacement

    # ---------------------------------------------------------------- fond
    admin = json.loads((GEO / "admin_tchad.geojson").read_text(encoding="utf-8"))
    regions, formes, departements, dep_region = [], {}, [], {}
    for f in admin["features"]:
        p = f["properties"]
        g = shape(f["geometry"]).buffer(0)
        c = g.representative_point()
        if p["couche"] == "departement":
            departements.append({"id": ident(p["nom"]), "nom": p["nom"], "region": ident(p["region"]), "d": chemin(g), "etiquette": xy(c.x, c.y)})
            dep_region[p["nom"]] = p["region"]
            continue
        formes[p["nom"]] = g
        lx, ly = (g.centroid.x, g.centroid.y) if g.contains(g.centroid) else (c.x, c.y)
        b = g.bounds
        regions.append({"id": ident(p["nom"]), "nom": p["nom"], "code": p["code"],
                        "d": chemin(g), "etiquette": xy(lx, ly),
                        "cadre": [*xy(b[0], b[3]), *xy(b[2], b[1])]})
    tchad = unary_union(list(formes.values())).buffer(0.02).buffer(-0.02)   # referme les interstices entre régions simplifiées

    fond = {"voisins": [], "lacs": [], "rivieres": [], "villes": [],
            "tchad": chemin(tchad.simplify(0.003))}
    for f in voisins["features"]:
        p = f["properties"]
        if p.get("iso_a3") == "TCD":
            continue
        g = shape(f["geometry"]).intersection(large)
        if g.is_empty:
            continue
        lx, ly = p.get("label_x"), p.get("label_y")
        if not (lx and LON_MIN + 0.6 < lx < LON_MAX - 0.6 and LAT_MIN + 0.4 < ly < LAT_MAX - 0.4):
            c = g.representative_point(); lx, ly = c.x, c.y
        fond["voisins"].append({"nom": p.get("nom_fr") or p.get("name"), "d": chemin(g.simplify(0.01)),
                                "etiquette": xy(lx, ly)})
    for f in ne["features"]:
        p = f["properties"]; g = shape(f["geometry"])
        if p["couche"] == "lac":
            c = g.representative_point()
            fond["lacs"].append({"nom": p["nom"] if p["nom"] == "Lac Tchad" else "", "d": chemin(g), "etiquette": xy(c.x, c.y)})
        elif p["couche"] == "riviere":
            fond["rivieres"].append({"nom": p["nom"], "d": chemin(g)})

    # ---------------------------------------------------- localités connues
    # Répertoire national : INSEED/OCHA (« Chad - Villages », HDX), chefs-lieux OCHA, GeoNames
    lieux, index = [], {}
    for r in csv.DictReader((GEO / "localites_tchad.csv").open(encoding="utf-8")):
        l = {"nom": r["nom"], "lon": float(r["longitude"]), "lat": float(r["latitude"]), "region": r["region"],
             "departement": r["departement"], "type": r["type"], "source": r["source"],
             "autres": [a for a in r["autres_noms"].split(" | ") if a], "langues": []}
        l["n"] = len(lieux)
        lieux.append(l)
        for k in {norm(l["nom"]), *map(norm, l["autres"])}:
            index.setdefault(k, []).append(l)
    RANG = {"capitale": 0, "chef-lieu de région": 2, "chef-lieu de département": 5, "chef-lieu de sous-préfecture": 9}
    vues = []
    for l in lieux:
        rang = RANG.get(l["type"])
        if rang is None or any(norm(v["nom"]) == norm(l["nom"]) and abs(v["lon"] - l["lon"]) < .2 and abs(v["lat"] - l["lat"]) < .2 for v in vues):
            continue
        vues.append(l)
        fond["villes"].append({"nom": l["nom"], "xy": xy(l["lon"], l["lat"]), "lonlat": [round(l["lon"], 4), round(l["lat"], 4)],
                               "capitale": rang == 0, "rang": rang, "source": l["source"]})

    def km(a_lon, a_lat, l):
        return math.hypot((a_lat - l["lat"]) * 111, (a_lon - l["lon"]) * 109)

    def situer(noms, regs, dep, point):
        """Trouve une localité par son nom. Rend (lieu, motif) ; lieu vaut None si rien ne
        correspond, ou si plusieurs homonymes restent possibles (on ne devine pas)."""
        cand = []
        for n in noms:
            for l in index.get(norm(n), []):
                if l not in cand:
                    cand.append(l)
        if dep:
            cand = [l for l in cand if l["departement"] == dep]
        dedans = [l for l in cand if l["region"] in regs]
        cand = dedans or cand
        if not cand:
            return None, "absente du répertoire"
        cles = {norm(n) for n in noms}
        # 1. un chef-lieu l'emporte sur un hameau homonyme ; 2. le nom principal sur une variante
        for test in (lambda l: l["type"] != "localité", lambda l: norm(l["nom"]) in cles):
            t = [l for l in cand if test(l)]
            if t:
                cand = t
        if point:
            cand.sort(key=lambda l: km(*point, l))
        # 3. mêmes coordonnées à 6 km près : même lieu ; 4. sinon, le plus proche du point de
        # référence, mais seulement s'il est au moins deux fois plus proche que le suivant
        loin = [l for l in cand[1:] if km(cand[0]["lon"], cand[0]["lat"], l) > 6]
        if loin and not (point and km(*point, cand[0]) <= 80 and km(*point, loin[0]) >= 2 * km(*point, cand[0])):
            return None, f"{len(cand)} localités portent ce nom"
        return cand[0], ""

    citees = {}
    for r in csv.DictReader((ROOT / "data" / "carte" / "localites_citees.csv").open(encoding="utf-8")):
        citees.setdefault(r["iso"], []).append(r)
    motifs_dep = sorted([(k, v) for k, v in DEPARTEMENTS.items()] + [(norm(n), n) for n in dep_region], key=lambda x: -len(x[0]))

    def deps_cites(texte):
        out = []
        for m in re.finditer(r"d[ée]partements? ([^:;]*)", texte or "", re.I):
            t = " " + norm(re.sub(r"\([^)]*\)", " ", re.split(r"sous-pr[ée]fecture|, (?:au|à|près|autour|zone|entre|centré|en) ", m.group(1))[0]).replace(",", " ").replace("/", " ")) + " "
            for k, nom in motifs_dep:
                if f" {k} " in t:
                    t = t.replace(f" {k} ", " # ")
                    if nom not in out:
                        out.append(nom)
        return out

    # --------------------------------------------------------------- langues
    cat = json.loads((ROOT / "assets" / "data" / "langues.json").read_text(encoding="utf-8"))["langues"]
    gl = {r["iso"]: r for r in csv.DictReader((GEO / "glottolog_tchad.csv").open(encoding="utf-8"))}
    verif = {}
    if VERIFIEES.exists():
        for r in csv.DictReader(VERIFIEES.open(encoding="utf-8")):
            if (r.get("verifie") or "").strip().lower() == "oui" and r.get("latitude") and r.get("longitude"):
                verif.setdefault(r["iso"], []).append(r)

    langues, stats = [], {"points": 0, "hors_tchad": 0, "localites_situees": 0, "localites_texte": 0,
                          "hors_regions": 0, "verifiees": 0, "langues_avec_localites": 0}
    for l in cat:
        l0 = l
        iso = l.get("iso")
        g = gl.get(iso, {})
        vehic = set(l.get("regions_vehiculaires") or [])
        regs_tous = l.get("regions_filtre") or l.get("regions") or []
        regs = [r for r in regs_tous if r not in vehic or r in (l.get("regions") or [])]
        inconnues = [r for r in regs if r not in formes]
        assert not inconnues, f"{iso} : région inconnue {inconnues}"
        regs_ne = sorted(set(regs))
        vehic_ne = sorted({r for r in vehic if r in formes} - set(regs_ne))
        o = {k: l.get(k) for k in ("nom", "nom_fr", "iso", "glottocode", "phylum", "famille", "classification",
                                   "nom_atlas", "nom_ethnologue", "autres_noms", "departement", "localite",
                                   "localisation", "locuteurs", "locuteurs_max", "locuteurs_atlas", "egids",
                                   "egids_libelle", "risque", "page", "corpus_audio", "nb_audios", "duree_min",
                                   "corpus_texte", "lignes_traduction", "alphabet", "echantillon", "modele",
                                   "outils", "documentee", "niveau_glottolog", "notes_atlas",
                                   "locuteurs_source", "locuteurs_annee", "locuteurs_autres", "locuteurs_catalogue",
                                   "total_mondial", "statut", "note_complement", "audio_heures_brutes",
                                   "lignes_plus_de", "ressources_note", "aes", "regions_vehiculaires")
             if l.get(k) not in (None, "", [], False)}
        o["regions"] = l.get("regions") or []
        o["regions_toutes"] = regs
        o["zones"] = [norm(r).replace(" ", "-") for r in regs_ne]
        if vehic_ne:
            o["zones_vehiculaires"] = [norm(r).replace(" ", "-") for r in vehic_ne]
        if g.get("latitude"):
            lon, lat = float(g["longitude"]), float(g["latitude"])
            o["point"] = {"xy": xy(lon, lat), "lonlat": [lon, lat], "source": "Glottolog 5.2",
                          "hors_tchad": not tchad.contains(Point(lon, lat))}
            stats["points"] += 1; stats["hors_tchad"] += o["point"]["hors_tchad"]
        pays = [PAYS.get(c, c) for c in (g.get("pays") or "").split()]
        for p in l.get("pays_ajout") or []:
            if p not in pays:
                pays.append(p)
        if pays:
            o["pays"] = (["Tchad"] if "Tchad" in pays else []) + [p for p in pays if p != "Tchad"]
        if g.get("statut_aes") and not o.get("aes"):
            o["aes"] = AES.get(g["statut_aes"], g["statut_aes"])
        if g.get("dialectes"):
            o["dialectes"] = [{"nom": m.group(1).strip(), "glottocode": m.group(2)}
                              for m in re.finditer(r"([^;\[]+)\[(\w+)\]", g["dialectes"])]
        if g.get("nom_glottolog") and norm(g["nom_glottolog"]) != norm(l["nom"]):
            o["nom_glottolog"] = g["nom_glottolog"]

        # localités : 1. relevées dans le catalogue et les présentations (localites_citees.csv),
        # 2. colonne « localité » de l'atlas du projet, 3. vérifiées par l'équipe
        point = (float(g["longitude"]), float(g["latitude"])) if g.get("latitude") else None
        situees, hors, texte = [], [], []
        def place(nom, l, **plus):
            return {"nom": nom, "lieu": l["nom"], "xy": xy(l["lon"], l["lat"]), "lonlat": [round(l["lon"], 4), round(l["lat"], 4)],
                    "region": l["region"], "departement": l["departement"], "source": l["source"], "n": l["n"], **plus}
        for r in citees.get(iso, []):
            l, motif = situer([r["localite"], *filter(None, r["graphies"].split(" | "))], regs_ne, r["departement"], point)
            # hors des régions de la langue : gardé si c'est tout près de la limite ou un simple repère
            if l and l["region"] not in regs_ne and not r["precision"] and not (point and km(*point, l) < 40):
                hors.append(place(r["localite"], l)); continue
            if not l:
                texte.append({"nom": r["localite"], "motif": motif}); continue
            if any(x["n"] == l["n"] or km(*x["lonlat"], l) < 1 for x in situees):
                continue
            situees.append(place(r["localite"], l, type="repere" if r["precision"] else "citee", precision=r["precision"],
                                 provenance=r["provenance"]))
        for brut in re.split(r"[,;/]| et ", l0.get("localite") or ""):
            nom = re.sub(r"\s*\(.*?\)", "", re.sub(r"^(NW|Zone)\s+", "", brut.strip())).strip()
            if not nom:
                continue
            if any(norm(nom) in (norm(x["nom"]), norm(x["lieu"])) for x in situees) or any(norm(nom) == norm(x["nom"]) for x in hors + texte):
                continue
            noms = [nom, *GRAPHIES_ATLAS.get(norm(nom), [])]
            # une ville connue (chef-lieu) l'emporte sur un hameau homonyme : c'est elle que l'atlas cite
            chefs = [x for n in noms for x in index.get(norm(n), []) if x["type"] != "localité" and norm(x["nom"]) == norm(n)]
            l, motif = (chefs[0], "") if len({x["n"] for x in chefs}) == 1 else situer(noms, regs_ne, "", point)
            if not l:
                texte.append({"nom": brut.strip(), "motif": GEO_NOTES.get(norm(nom), motif)})
            elif l["region"] in regs_ne or l["region"] in vehic_ne:
                if not any(x["n"] == l["n"] for x in situees):
                    situees.append(place(brut.strip(), l, type="citee", precision="", provenance="atlas du projet"))
            else:
                hors.append(place(brut.strip(), l))
        deps = [d for d in deps_cites(l0.get("localisation")) if dep_region[d] in regs_ne]
        dep_lieux = [x["departement"] for x in situees if x["type"] == "citee" and x["region"] in regs_ne and x["provenance"] != "atlas du projet"]
        # le département du Guéra a été divisé : si les lieux cités tombent tous dans l'Abtouyour
        # ou le Mangalmé, c'est ce découpage actuel que l'on retient
        if "Guéra" in deps and {"Abtouyour", "Mangalmé"} & set(dep_lieux) and "Guéra" not in dep_lieux:
            deps.remove("Guéra")
        for d in dep_lieux:
            if d not in deps:
                deps.append(d)
        if deps:
            o["departements"] = [ident(d) for d in deps]
            stats["langues_avec_departements"] = stats.get("langues_avec_departements", 0) + 1
        for x in situees:
            lieux[x["n"]]["langues"].append([iso, x["type"], x["precision"]])
        for r in verif.get(iso, []):
            lon, lat = float(r["longitude"]), float(r["latitude"])
            situees.append({"nom": r["localite"], "lieu": r["localite"], "xy": xy(lon, lat), "lonlat": [lon, lat],
                            "source": r.get("source", ""), "url": r.get("url", ""), "type": "verifiee",
                            "date": r.get("date", "")})
            stats["verifiees"] += 1
        if situees:
            o["localites_situees"] = situees
            stats["langues_avec_localites"] += 1
        if hors:
            o["localites_hors"] = hors
        if texte:
            o["localites_texte"] = texte
        stats["localites_situees"] += len(situees); stats["localites_texte"] += len(texte); stats["hors_regions"] += len(hors)
        langues.append(o)

    data = {
        "cadre": {"largeur": W, "hauteur": H, "lon": [LON_MIN, LON_MAX], "lat": [LAT_MIN, LAT_MAX],
                  "projection": f"équirectangulaire, parallèle de référence {LAT0}° N"},
        "sources": {
            "fond": "Natural Earth 1:10m et 1:50m (domaine public)",
            "points": "Glottolog 5.2 (CC BY 4.0), point de référence indicatif de chaque langue",
            "localites": "INSEED/OCHA, « Chad - Villages » (Humanitarian Data Exchange, CC BY), chefs-lieux OCHA et GeoNames (CC BY 4.0)",
            "limites": "OCHA, régions (2016) et départements (2017) du Tchad, Humanitarian Data Exchange",
            "catalogue": "Catalogue Kalam-na (data/langues_tchad.csv) : Ethnologue, Glottolog, atlas du projet",
        },
        "fond": fond, "regions": regions, "departements": departements, "langues": langues, "stats": stats,
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)} : {len(langues)} langues, {len(regions)} régions, "
          f"{len(fond['villes'])} localités de référence, {OUT.stat().st_size // 1024} Ko")
    print("  ", stats)
    # Répertoire pour la recherche par lieu, chargé seulement quand on l'utilise :
    # [nom, autres graphies, x, y, lon, lat, n° de département, type, source, langues]
    noms_dep = [d["nom"] for d in departements]
    TYPES = ["capitale", "chef-lieu de région", "chef-lieu de département", "chef-lieu de sous-préfecture", "localité"]
    srcs = sorted({l["source"] for l in lieux})
    rep = {"departements": [[d["nom"], dep_region[d["nom"]]] for d in departements], "types": TYPES, "sources": srcs,
           "lieux": [[l["nom"], "|".join(l["autres"]), *xy(l["lon"], l["lat"]), round(l["lon"], 3), round(l["lat"], 3),
                      noms_dep.index(l["departement"]), TYPES.index(l["type"]), srcs.index(l["source"]), l["langues"] or 0] for l in lieux]}
    f = ROOT / "assets" / "data" / "lieux.json"
    f.write_text(json.dumps(rep, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{f.relative_to(ROOT)} : {len(lieux)} lieux, {f.stat().st_size // 1024} Ko")


if __name__ == "__main__":
    main()
