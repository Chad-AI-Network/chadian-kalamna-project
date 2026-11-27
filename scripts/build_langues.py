#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Construit la base de données des langues du site.

Source unique de vérité : data/langues_tchad.csv
Sortie               : assets/data/langues.json (consommé par l'explorateur)

Règle : aucune valeur n'est inventée. Un champ non documenté dans le dossier
reste vide et s'affiche « — » dans l'interface. Les divergences entre sources
sont portées dans la colonne `arbitrage` et affichées telles quelles.

Usage :  python3 scripts/build_langues.py
"""
from __future__ import annotations

import csv
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "langues_tchad.csv"
OUT = ROOT / "assets" / "data" / "langues.json"

BOOL_COLS = ("corpus_audio", "corpus_texte", "alphabet", "echantillon", "modele")
NUM_COLS = ("nb_audios", "duree_min", "locuteurs", "lignes_traduction")

# Classement EGIDS -> intitulé de vitalité. Les valeurs proviennent du fichier
# atlas fourni ; aucune n'est déduite. Un EGIDS absent reste absent.
EGIDS = {
    "0": "international", "1": "national", "2": "régional",
    "3": "communication élargie", "4": "institutionnelle", "5": "en développement",
    "6a": "vigoureuse", "6b": "menacée", "7": "en déclin",
    "8a": "moribonde", "8b": "presque éteinte", "9": "dormante", "10": "éteinte",
}


def main() -> None:
    rows = []
    with CSV_PATH.open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            if not r.get("nom"):
                continue
            rec = {k: (v or "").strip() for k, v in r.items()}
            for c in BOOL_COLS:
                rec[c] = rec.get(c, "").lower() in ("1", "oui", "true", "x")
            for c in NUM_COLS:
                v = rec.get(c, "")
                rec[c] = float(v) if v not in ("", "-") else None
            rec["statuts"] = [
                s for s, on in (
                    ("corpus_audio", rec["corpus_audio"]),
                    ("corpus_texte", rec["corpus_texte"]),
                    ("alphabet", rec["alphabet"]),
                    ("echantillon", rec["echantillon"]),
                    ("modele", rec["modele"]),
                ) if on
            ]
            rec["documentee"] = bool(rec["statuts"])
            rec["egids_libelle"] = EGIDS.get(rec.get("egids", ""), "")
            rows.append(rec)

    rows.sort(key=lambda r: r["nom"].lower())

    # Le catalogue ne montre que l'inventaire d'Ethnologue. Les autres entrées
    # du fichier de données — langue officielle, langues de commerce, variétés
    # sara sans code ISO — restent dans le CSV et sont nommées à part, pour
    # qu'aucune ne disparaisse sans qu'on sache laquelle.
    hors = [{"nom": r["nom"], "iso": r["iso"], "motif":
             "variété sans code ISO 639-3" if not r["iso"] else
             "parlée au Tchad, hors inventaire des langues autochtones"}
            for r in rows if r.get("ethnologue") != "autochtone"]
    # Les totaux de corpus portent sur TOUT ce que le projet a collecté, y
    # compris les variétés sara hors inventaire : quatre d'entre elles ont un
    # corpus audio réel, et les écarter fausserait les volumes publiés.
    toutes = rows
    rows = [r for r in rows if r.get("ethnologue") == "autochtone"]

    audio = [r for r in toutes if r["corpus_audio"]]
    resume = {
        "repertoriees": len(rows),
        "documentees": sum(1 for r in toutes if r["documentee"]),
        "corpus_audio": len(audio),
        "corpus_texte": sum(1 for r in toutes if r["corpus_texte"]),
        "modeles": sum(1 for r in toutes if r["modele"]),
        "total_audios": int(sum(r["nb_audios"] or 0 for r in audio)),
        "total_minutes": round(sum(r["duree_min"] or 0 for r in audio), 2),
        # lignes de texte en français et en anglais, traduites dans la langue
        # (corpus parallèle pour la traduction automatique)
        "total_lignes_traduction": int(sum(r["lignes_traduction"] or 0 for r in toutes)),
        "a_arbitrer": sum(1 for r in toutes if r.get("arbitrage")),
        "hors_inventaire": len(hors),
        "familles": sum(1 for r in rows if r.get("famille")),
        # un effectif de 0 est une valeur, pas une absence : le fichier porte
        # « 0 locuteur L1 » pour le français, ce qui est signalé et non corrigé.
        "avec_locuteurs": sum(1 for r in rows if r.get("locuteurs") is not None),
        "avec_egids": sum(1 for r in rows if r.get("egids")),
        "avec_region": sum(1 for r in rows if r.get("region")),
    }

    def facette(col, eclate=False):
        vals = set()
        for r in rows:
            v = r.get(col) or ""
            if not v:
                continue
            for x in (v.split(" ; ") if eclate else [v]):
                if x.strip():
                    vals.add(x.strip())
        return sorted(vals)

    facettes = {
        "familles": facette("phylum"),
        "regions": facette("region_atlas", eclate=True),
        "risques": facette("risque"),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps({"resume": resume, "facettes": facettes,
                    "hors_inventaire": hors, "langues": rows},
                   ensure_ascii=False, indent=1),
        encoding="utf-8",
    )

    h = int(resume["total_minutes"] // 60)
    m = int(resume["total_minutes"] % 60)
    s = round((resume["total_minutes"] % 1) * 60)
    print(f"{OUT.relative_to(ROOT)} écrit.")
    print(f"  langues répertoriées     : {resume['repertoriees']}")
    print(f"  langues documentées      : {resume['documentees']}")
    print(f"  langues à corpus audio   : {resume['corpus_audio']}")
    print(f"  total segments audio     : {resume['total_audios']}")
    print(f"  durée cumulée            : {resume['total_minutes']} min = {h} h {m} min {s} s")
    print(f"  lignes de traduction     : {resume['total_lignes_traduction']} ({resume['corpus_texte']} langues)")
    print(f"  entrées à arbitrer       : {resume['a_arbitrer']}")
    print(f"  familles renseignées     : {resume['familles']}")
    print(f"  avec nombre de locuteurs : {resume['avec_locuteurs']}")
    print(f"  avec statut EGIDS        : {resume['avec_egids']}")
    print(f"  avec région              : {resume['avec_region']}")
    print(f"  familles distinctes      : {len(facettes['familles'])}")
    print(f"  régions distinctes       : {len(facettes['regions'])}")
    print(f"  hors inventaire (à part) : {len(hors)}")


if __name__ == "__main__":
    main()
