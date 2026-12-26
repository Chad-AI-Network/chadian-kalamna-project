#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
 base de données des langues of kalamna
et puis langues.json (est consommé par l'explorateur)

"""
from __future__ import annotations

import csv
import json
import re
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "langues_tchad.csv"
OUT = ROOT / "assets" / "data" / "langues.json"
# Description de chaque langue (peuple, histoire, culture, recherche), affichée
# dans la fiche de la langue. Un seul fichier, édité à la main.
DESC_PATH = ROOT / "data" / "langues_descriptions.md"
DESC_OUT = ROOT / "assets" / "data" / "langues_descriptions.json"

BOOL_COLS = ("corpus_audio", "corpus_texte", "alphabet", "echantillon", "modele")
NUM_COLS = ("nb_audios", "duree_min", "locuteurs", "locuteurs_max", "lignes_traduction")

# Classement EGIDS -> intitulé de vitalité. Les valeurs proviennent du fichier
# atlas fourni ; aucune n'est déduite. Un EGIDS absent reste absent.
EGIDS = {
    "0": "international", "1": "national", "2": "régional",
    "3": "communication élargie", "4": "institutionnelle", "5": "en développement",
    "6a": "vigoureuse", "6b": "menacée", "7": "en déclin",
    "8a": "moribonde", "8b": "presque éteinte", "9": "dormante", "10": "éteinte",
}



# ---------------------------------------------------------------------------
# Descriptions : data/langues_descriptions.md -> assets/data/langues_descriptions.json
# Format : « ## <iso> · <nom> », puis des sections « ### … ». La section
# « ### Références » garde les sources mais n'est pas affichée sur le site,
# pas plus que « ### À vérifier » (notes de travail, gardées dans le fichier).
def _en_ligne(t: str) -> str:
    import html as _h
    t = _h.escape(t, quote=False)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
               lambda m: f'<a href="{_h.escape(m.group(2))}" rel="noopener">{m.group(1)}</a>', t)
    t = re.sub(r"`([^`]+)`", r'<code class="kn-alpha">\1</code>', t)  # alphabets, touches
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    return t


def _bloc_html(lignes: list[str]) -> str:
    out, para, liste = [], [], []

    def vider():
        if para:
            out.append("<p>" + _en_ligne(" ".join(para)) + "</p>"); para.clear()
        if liste:
            out.append("<ul>" + "".join(f"<li>{_en_ligne(x)}</li>" for x in liste) + "</ul>"); liste.clear()

    for ligne in lignes:
        l = ligne.strip()
        if not l:
            vider()
        elif l.startswith("- "):
            if para:
                vider()
            liste.append(l[2:])
        else:
            if liste:
                vider()
            para.append(l)
    vider()
    return "".join(out)


def descriptions() -> dict:
    if not DESC_PATH.exists():
        return {}
    texte = re.sub(r"<!--.*?-->", "", DESC_PATH.read_text(encoding="utf-8"), flags=re.S)
    res = {}
    for bloc in re.split(r"^## ", texte, flags=re.M)[1:]:
        tete, _, corps = bloc.partition("\n")
        iso = tete.split("·")[0].strip()
        if not re.fullmatch(r"[a-z]{3}", iso):
            continue
        html_parts = []
        for sec in re.split(r"^### ", corps, flags=re.M):
            titre, _, contenu = sec.partition("\n")
            titre = titre.strip()
            if not contenu.strip() or titre.lower().startswith(("référence", "à vérifier")):
                continue
            html_parts.append(f"<section><h4>{_en_ligne(titre)}</h4>{_bloc_html(contenu.splitlines())}</section>")
        if html_parts:
            res[iso] = "".join(html_parts)
    return res


# ---------------------------------------------------------------------------
# Régions du Tchad. « region_tchad » est la région donnée pour chaque langue ;
# « localisation » décrit les départements, sous-préfectures et villages. Quand
# la région manque, on reprend celles que la localisation nomme. Le filtre du
# catalogue retient toutes les régions citées, principale ou non.
REGIONS = {
    "Barh El Gazel": r"Barh el Gazel", "Batha": r"Batha", "Borkou": r"Borkou",
    "Chari-Baguirmi": r"Chari-Baguirmi", "Ennedi-Est": r"Ennedi[- ]Est",
    "Ennedi-Ouest": r"Ennedi[- ]Ouest", "Guéra": r"Gu[ée]ra(?! Gula)",
    "Hadjer-Lamis": r"Hadjer-Lamis", "Kanem": r"Kanem(?!bu)", "Lac": r"(?<!du )(?<!d[eu] )\bLac\b(?! (?:Iro|L[ée]r[ée]|Tikem|Tchad))",
    "Logone Occidental": r"Logone Occidental", "Logone Oriental": r"Logone Oriental",
    "Mandoul": r"Mandoul", "Mayo-Kebbi Est": r"Mayo-Kebbi Est", "Mayo-Kebbi Ouest": r"Mayo-Kebbi Ouest",
    "Moyen-Chari": r"Moyen-Chari", "N'Djamena": r"(?<!nord de )(?<!sud de )N'Djamena",
    "Ouaddaï": r"Ouadda[ïi]", "Salamat": r"Salamat", "Sila": r"\bSila\b", "Tandjilé": r"Tandjil[ée]",
    "Tibesti": r"Tibesti", "Wadi Fira": r"Wadi Fira",
}


def regions_citees(texte: str) -> list[str]:
    trouve = []
    for nom, motif in REGIONS.items():
        m = re.search(motif, texte or "")
        if m:
            trouve.append((m.start(), nom))
    return [n for _, n in sorted(trouve)]


def regions(rec: dict) -> tuple[list[str], list[str]]:
    """(régions affichées, régions pour le filtre)."""
    principale = [x.strip() for x in (rec.get("region_tchad") or "").split(" ; ") if x.strip()]
    loc = rec.get("localisation") or ""
    citees = [] if re.search(r"non précisée", loc, re.I) else regions_citees(loc)
    affichees = principale or citees
    return affichees, list(dict.fromkeys(principale + citees))


COMPLEMENTS = ROOT / "data" / "langues_complements.csv"
RESSOURCES = ROOT / "data" / "ressources_kalamna.csv"


def _liste(v: str) -> list[str]:
    return [x.strip() for x in (v or "").split(" ; ") if x.strip()]


def complements() -> tuple[dict, dict]:
    """Compléments sourcés (data/langues_complements.csv) et ressources déclarées
    par l'équipe (data/ressources_kalamna.csv). Les valeurs du tableau d'origine
    ne sont jamais perdues : quand un chiffre est remplacé, l'ancien est gardé
    dans « locuteurs_autres » avec sa provenance."""
    comp, res = {}, {}
    if COMPLEMENTS.exists():
        for r in csv.DictReader(COMPLEMENTS.open(encoding="utf-8")):
            comp[r["iso"]] = r
    if RESSOURCES.exists():
        for r in csv.DictReader(RESSOURCES.open(encoding="utf-8")):
            res[r["iso"]] = r
    return comp, res


def appliquer_complements(rec: dict, c: dict | None, r: dict | None) -> None:
    if c:
        ajout, retrait, vehic = _liste(c["regions_ajout"]), set(_liste(c["regions_retrait"])), _liste(c["regions_vehiculaires"])
        aff = [x for x in rec["regions"] if x not in retrait]
        for x in ajout:
            if x not in aff:
                aff.append(x)
        filtre = [x for x in rec["regions_filtre"] if x not in retrait]
        for x in ajout + vehic:
            if x not in filtre:
                filtre.append(x)
        rec["regions"], rec["regions_filtre"] = aff, filtre
        rec["regions_vehiculaires"] = vehic
        rec["pays_ajout"] = _liste(c["pays_ajout"])
        autres = []
        for x in _liste(c["locuteurs_autres"]):
            p = [y.strip() for y in x.split("|")]
            autres.append({"valeur": p[0], "annee": p[1] if len(p) > 1 and p[1] != "—" else "",
                           "source": p[2] if len(p) > 2 else ""})
        if c["locuteurs"] != "":
            ancien = rec.get("locuteurs")
            rec["locuteurs_catalogue"] = ancien
            rec["locuteurs"] = float(c["locuteurs"])
            rec["locuteurs_max"] = None
            rec["locuteurs_source"] = c["locuteurs_source"]
            rec["locuteurs_annee"] = c["locuteurs_annee"]
        rec["locuteurs_autres"] = autres
        for k in ("total_mondial", "statut"):
            if c[k]:
                rec[k] = c[k]
        if c["note"]:
            rec["note_complement"] = c["note"]
        if c["sources"]:
            rec["sources_complement"] = _liste(c["sources"])
    if r:
        for k in ("corpus_audio", "corpus_texte", "alphabet"):
            if (r.get(k) or "").lower() == "oui":
                rec[k] = True
        if r.get("audio_heures_brutes"):
            rec["audio_heures_brutes"] = float(r["audio_heures_brutes"])
        if r.get("lignes_traduction") and not rec.get("lignes_traduction"):
            rec["lignes_traduction"] = float(r["lignes_traduction"])
            rec["lignes_plus_de"] = (r.get("lignes_plus_de") or "").lower() == "oui"
        if r.get("note"):
            rec["ressources_note"] = r["note"]
            rec["ressources_source"] = r.get("source", "")


AES = {"not endangered": "non menacée", "threatened": "menacée", "shifting": "en recul",
       "moribund": "moribonde", "nearly extinct": "presque éteinte", "extinct": "éteinte"}


def glottolog_aes() -> dict:
    """Échelle AES de Glottolog 5.2 (data/geo/glottolog_tchad.csv), pour les langues que
    l'atlas du projet n'a pas évaluées."""
    f = ROOT / "data" / "geo" / "glottolog_tchad.csv"
    if not f.exists():
        return {}
    return {r["iso"]: AES.get(r["statut_aes"], r["statut_aes"])
            for r in csv.DictReader(f.open(encoding="utf-8")) if r["statut_aes"]}


def noms_francais() -> dict:
    """data/noms_francais.csv : nom d'usage en français de chaque langue."""
    f = ROOT / "data" / "noms_francais.csv"
    return {r["iso"]: r["nom_francais"].strip() for r in csv.DictReader(f.open(encoding="utf-8"))} if f.exists() else {}


def lieux_cites() -> dict:
    """Localités relevées pour chaque langue (data/carte/localites_citees.csv), pour la recherche par lieu."""
    f, out = ROOT / "data" / "carte" / "localites_citees.csv", {}
    if f.exists():
        for r in csv.DictReader(f.open(encoding="utf-8")):
            out.setdefault(r["iso"], []).append(r["localite"])
            out[r["iso"]] += [g for g in r["graphies"].split(" | ") if g]
    return out


def main() -> None:
    LIEUX = lieux_cites()
    FR = noms_francais()
    COMP, RES = complements()
    AES_GL = glottolog_aes()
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
            rec["regions"], rec["regions_filtre"] = regions(rec)
            appliquer_complements(rec, COMP.get(rec.get("iso")), RES.get(rec.get("iso")))
            # Régions affichées : toutes celles où la langue est parlée (principale d'abord),
            # hors régions où elle n'est que véhiculaire.
            _vh = set(rec.get("regions_vehiculaires") or [])
            rec["regions"] = [x for x in rec["regions_filtre"] if x not in _vh or x in rec["regions"]]
            if LIEUX.get(rec.get("iso")):
                rec["lieux_cites"] = LIEUX[rec["iso"]]
            if FR.get(rec.get("iso")):
                rec["nom_fr"] = FR[rec["iso"]]
            if AES_GL.get(rec.get("iso")):
                rec["aes"] = AES_GL[rec["iso"]]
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
        # audio brut non segmenté (zaghawa), compté à part : ce ne sont pas des segments transcrits
        "heures_audio_brut": int(sum(r.get("audio_heures_brutes") or 0 for r in toutes)),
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
        "avec_region": sum(1 for r in rows if r["regions"]),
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
        "regions": sorted({x for r in rows for x in r["regions_filtre"]}),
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
    desc = descriptions()
    if desc:
        DESC_OUT.write_text(json.dumps(desc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"{DESC_OUT.relative_to(ROOT)} écrit ({len(desc)} descriptions).")
    else:   # ne jamais vider les fiches si data/langues_descriptions.md manque
        print("ATTENTION : data/langues_descriptions.md absent ou vide, anciennes descriptions gardées.")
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