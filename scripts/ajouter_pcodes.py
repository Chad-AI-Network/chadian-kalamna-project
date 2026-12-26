#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ca nous permet de completer data/geo/localites_tchad.csv avec data/geo/localites_pcodes.csv
(16 971 localités, avec code officiel OCHA et noms accentués) :

  * colonne « pcode » : code de la localité de même nom, à moins de 0,06° (environ 6 km) ;
    plusieurs codes, séparés par « | », quand la source a plusieurs fiches pour le même lieu ;
  * accents : « Bebo » devient « Bébo ». Seuls les accents changent, jamais les lettres,
    et jamais pour un chef-lieu.
"""
import csv, pathlib, re, unicodedata
from collections import Counter, defaultdict

GEO = pathlib.Path(__file__).resolve().parent.parent / "data" / "geo"
ABIME = re.compile(r"[^\w\s'’.,/()\-]|[a-zé][À-Þ]|\b[A-Z][ÂÈËÊ]")


def norm(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"\s+", " ", re.sub(r"[-'’ʼ.]", " ", s)).strip()


def accents(s):
    return sum(unicodedata.category(c) == "Mn" for c in unicodedata.normalize("NFD", s))


def main():
    with (GEO / "localites_tchad.csv").open(encoding="utf-8", newline="") as f:
        lieux = list(csv.DictReader(f))
    index = defaultdict(list)
    for l in lieux:
        l["pcode"] = []
        for k in {norm(n) for n in [l["nom"], *l["autres_noms"].split(" | ")] if n}:
            index[k].append(l)
    n = Counter()
    with (GEO / "localites_pcodes.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if ABIME.search(r["nom"]):
                n["nom abîmé"] += 1; continue
            x, y = float(r["longitude"]), float(r["latitude"])
            # la plus proche ; à position égale, celle dont c'est le nom principal et non une variante
            c = [(round(max(abs(x - float(l["longitude"])), abs(y - float(l["latitude"]))), 3), norm(l["nom"]) != norm(r["nom"]), i, l)
                 for i, l in enumerate(index[norm(r["nom"])])]
            if not c or min(c)[0] > 0.0605:
                n["sans correspondance"] += 1; continue
            d, _, _, l = min(c, key=lambda t: t[:3])
            l["pcode"].append((d, r["pcode"])); n["codes posés"] += 1
            if l["type"] == "localité" and norm(l["nom"]) == norm(r["nom"]) and accents(r["nom"]) > accents(l["nom"]):
                l["nom"] = r["nom"]; n["accents rétablis"] += 1
    with (GEO / "localites_tchad.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ["nom", "autres_noms", "latitude", "longitude", "region", "departement", "type", "source", "pcode"])
        w.writeheader()
        for l in lieux:
            w.writerow({**l, "pcode": " | ".join(p for _, p in sorted(l["pcode"]))})
    print(dict(n), "; localités avec code :", sum(bool(l["pcode"]) for l in lieux), "sur", len(lieux))


if __name__ == "__main__":
    main()