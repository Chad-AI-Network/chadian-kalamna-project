#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Génère une fiche makdown par langue effectivement documentée.

Seules les langues portant une valeur dans la colonne `page` reçoivent une
fiche. Les autres restent dans le catalogue, sans page dédiée : une fiche
vide donnerait à croire qu'une documentation existe là où il n'y en a pas.
"""
from __future__ import annotations

import csv
import html
import pathlib
import re

from build_langues import regions as regions_de  # même règle que le catalogue

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "langues_tchad.csv"
OUTDIR = ROOT / "langues"

# Alphabets relevés dans « Étude des langues Sara du Tchad » (mars 2025).
# Reproduits caractère pour caractère, y compris les digrammes.
ALPHABETS = {
    "Ngambay": "a a̰ b ɓ d e ḛ ə g h i ḭ ɨ j k l m mb n nd ng nj o o̰ ↄ p r ɗ s t u ṵ w y",
    "Sar": "a a̰ b ɓ d e ḛ g h i ḭ ɨ j k l m mb n nd ng nj o o̰ ↄ p r ᶉ ɗ s t u ṵ w y",
}
# Transcriptions des échantillons audio, telles que publiées.
TRANSCRIPTIONS = {
    # Bebote : ré-encodée en Unicode par le projet (novembre 2026). La chaîne
    # d'origine, en encodage hérité d'une police SIL, était « Kànd¸ käg¸ k‡µ nÆ£ ndÏ. »
    "Bebote": ("Kàndɨ̄ kāgɨ̄ kíǹ nə̀l̄ ndḛ́.", False),
    "Ngambay": ("ùnd-á njîd-njîd.", False),
    "Sar": ("à rèē bíᶉí.", False),
}
ONDES = {"Bebote": "onde-bebote.svg", "Ngambay": "onde-ngambay.svg", "Sar": "onde-sar.svg"}

# Échelle EGIDS, pour l'intitulé affiché en regard de l'indice. Les indices
# eux-mêmes viennent du fichier atlas ; aucun n'est déduit.
EGIDS = {
    "0": "international", "1": "national", "2": "régional",
    "3": "communication élargie", "4": "institutionnelle", "5": "en développement",
    "6a": "vigoureuse", "6b": "menacée", "7": "en déclin",
    "8a": "moribonde", "8b": "presque éteinte", "9": "dormante", "10": "éteinte",
}

ENTETE = """---
title: "{titre}"
pagetitle: "{titre} — langue documentée par Kalam-na"
description-meta: "{meta}"
toc: true
toc-title: "Sur cette page"
body-classes: kn-page-langue
---

"""

TOTAL_AUDIOS = 0   # total du corpus sara, calculé au lancement depuis le CSV

SOURCES = {
    "eth": "Ethnologue (SIL), fiche pays Tchad",
    "glotto": "Glottolog 5.2",
    "atlas": "Atlas linguistique fourni au projet (juin 2026) — provenance non établie, effectifs non recoupés",
    "corpus": "Kalam-na, décompte du corpus sara (novembre 2026)",
}
BRANCHES = {"Chadic": "Tchadique", "Semitic": "Sémitique"}
RISQUE = {"Aucun": 0, "Faible": 1, "Élevé": 2, "Très élevé": 3, "Critique": 4}


def fr(n: float | int, dec: int = 0) -> str:
    """Formatage français : espace insécable comme séparateur de milliers."""
    return f"{n:,.{dec}f}".replace(",", " ").replace(".", ",")


def h(s) -> str:
    return html.escape(str(s or ""), quote=True)


def oui(v) -> bool:
    return str(v).strip().lower() in ("oui", "1", "true", "x")


def branche(r: dict) -> str:
    c = (r.get("classification") or "").split(" > ")
    if r.get("phylum") == "Afro-asiatique" and c and c[0] == "Afro-Asiatic" and len(c) > 1:
        return BRANCHES.get(c[1], c[1])
    f = r.get("famille") or ""
    if f and f != r.get("phylum") and "isolat" not in f.lower() and "non class" not in f.lower():
        return f
    return ""


def jauge(r: dict) -> str:
    n = RISQUE.get(r.get("risque") or "", -1)
    seg = "".join(f'<i{" class=\"on\"" if i <= n else ""}></i>' for i in range(1, 5))
    grave = " kn-jauge--grave" if n >= 3 else ""
    return f'<span class="kn-jauge{grave}" aria-hidden="true">{seg}</span>'


def fait(titre: str, valeur: str, detail: str = "") -> str:
    if not valeur:
        return ""
    d = f'<span class="kn-lfiche__detail">{detail}</span>' if detail else ""
    return f'<div class="kn-lfiche__fait"><dt>{h(titre)}</dt><dd>{valeur}{d}</dd></div>'


def fiche(r: dict) -> str:
    nom = r["nom"]
    iso = r["iso"]
    meta = (f"{nom} : famille, classification, vitalité, corpus et ressources "
            f"réunis par le programme Kalam-na sur les langues du Tchad.")
    out = [ENTETE.format(titre=nom, meta=meta)]
    sources: list[tuple[str, str]] = []

    def src(champ: str, s: str) -> None:
        if s:
            sources.append((champ, s))

    # --- identifiants -----------------------------------------------------
    aussi, vus = [], {nom.lower()}
    for x in [r.get("nom_atlas"), r.get("nom_ethnologue")] + (r.get("autres_noms") or "").split(","):
        x = (x or "").strip()
        if x and x.lower() not in vus and x != "Chad":
            vus.add(x.lower()); aussi.append(x)
    ids = []
    if iso:
        ids.append(f'<span class="kn-lfiche__id"><abbr title="Code ISO 639-3">ISO</abbr> '
                   f'<span translate="no">{h(iso)}</span></span>')
        src("Nom et code ISO", SOURCES["eth"])
    if r.get("glottocode"):
        ids.append(f'<span class="kn-lfiche__id">Glottocode <span translate="no">{h(r["glottocode"])}</span></span>')
    if aussi:
        ids.append(f'<span class="kn-lfiche__aussi">Aussi : <span translate="no">{h(", ".join(dict.fromkeys(aussi)))}</span></span>')

    # --- faits essentiels -------------------------------------------------
    provs = regions_de(r)[0] if (r.get("region_tchad") or r.get("localisation")) else []
    phylum = r.get("phylum") or r.get("famille_auteur") or ""
    br = branche(r) or (r.get("groupe") if not r.get("phylum") else "")
    faits = (
        fait("Famille", h(phylum), h(br) if br else "")
        + fait("Population", (f'<span class="kn-num">{fr(int(float(r["locuteurs"])))}</span>'
                              + (f' à <span class="kn-num">{fr(int(float(r["locuteurs_max"])))}</span>' if r.get("locuteurs_max") else ""))
               if r.get("locuteurs") and r.get("region_tchad") is not None and r.get("ethnologue") == "autochtone" else "",
               "du groupe au Tchad" if r.get("locuteurs") and r.get("ethnologue") == "autochtone" else "")
        + fait("Vitalité", (jauge(r) + " " + h(EGIDS.get(r["egids"], "")) +
                            f' <span class="kn-cat__code" translate="no">EGIDS {h(r["egids"])}</span>') if r.get("egids") else "",
               f"risque {h((r.get('risque') or '').lower())}" if r.get("risque") else "")
        + fait("Régions" if len(provs) > 1 else "Région", h(", ".join(provs)) if provs else h(r.get("region") or ""))
        + (f'<div class="kn-lfiche__fait kn-lfiche__fait--large"><dt>Départements et villages</dt>'
           f'<dd>{h(r["localisation"])}</dd></div>' if r.get("localisation") else "")
    )
    if r.get("phylum"):
        src("Famille", SOURCES["eth"])
    elif r.get("famille_auteur"):
        src("Famille", r.get("famille_auteur_source") or "")
    if r.get("egids"):
        src("Vitalité", SOURCES["atlas"])
    if not provs and r.get("region"):
        src("Zone citée", r["source"].split(" ; ")[-1])

    # --- classification ----------------------------------------------------
    cls = r.get("classification") or ""
    lignee = ""
    if cls and not cls.lower().startswith("isolat") and cls != "Bookkeeping":
        lignee = ('<ol class="kn-lignee" translate="no">'
                  + "".join(f"<li>{h(n)}</li>" for n in cls.split(" > ")) + "</ol>")
        src("Classification", SOURCES["glotto"])
    elif r.get("groupe"):
        lignee = f'<p class="kn-lfiche__texte">Ensemble <span translate="no">{h(r["groupe"])}</span>, selon l\'étude sara du projet.</p>'

    # --- ressources --------------------------------------------------------
    res = []
    if oui(r["corpus_audio"]) and r.get("nb_audios"):
        d = float(r["duree_min"])
        hh, mm = int(d // 60), int(round(d % 60))
        res.append(f'<li><b>Corpus audio</b><span><span class="kn-num">{fr(int(float(r["nb_audios"])))}</span> segments, '
                   f'{hh} h {mm:02d} de parole</span></li>' if hh else
                   f'<li><b>Corpus audio</b><span><span class="kn-num">{fr(int(float(r["nb_audios"])))}</span> segments, {mm} min de parole</span></li>')
    if oui(r["corpus_texte"]):
        lt = r.get("lignes_traduction")
        res.append(f'<li><b>Corpus de traduction</b><span><span class="kn-num">{fr(int(float(lt)))}</span> lignes, '
                   'français et anglais</span></li>' if lt else
                   "<li><b>Corpus textuel</b><span>paires langue ↔ français</span></li>")
    if oui(r["alphabet"]):
        res.append("<li><b>Alphabet</b><span>relevé, ci-dessous</span></li>")
    if oui(r["echantillon"]):
        res.append("<li><b>Échantillon sonore</b><span>en écoute ci-dessous</span></li>")
    if r.get("outils"):
        res.append("<li><b>Tokeniseur</b><span>construit sur le vocabulaire de la langue</span></li>"
                   if "tokenizer" in r["outils"] else f"<li><b>{h(r['outils'])}</b><span></span></li>")
    res.append("<li><b>Modèle</b><span>" + ("publié" if oui(r["modele"]) else "aucun publié à ce jour") + "</span></li>")

    def rubrique(titre: str, contenu: str) -> str:
        return (f'<section class="kn-lfiche__rubrique"><h3>{h(titre)}</h3>{contenu}</section>'
                if contenu else "")

    out.append(
        "```{=html}\n"
        '<div class="kn-lfiche kn-lfiche--page">\n'
        + (f'  <p class="kn-lfiche__ids">{"".join(ids)}</p>\n' if ids else "")
        + f'  <dl class="kn-lfiche__faits">{faits}</dl>\n'
        + "  " + rubrique("Classification", lignee) + "\n"
        + "  " + rubrique("Ressources Kalam-na", '<ul class="kn-lfiche__res">' + "".join(res) + "</ul>") + "\n"
        + "</div>\n```\n"
    )

    # --- corpus ------------------------------------------------------------
    if oui(r["corpus_audio"]) and r.get("nb_audios"):
        n = int(float(r["nb_audios"]))
        d = float(r["duree_min"])
        part_n = n / TOTAL_AUDIOS * 100
        out.append("\n## Corpus audio\n")
        out.append(
            f"**{fr(n)} segments audio**, soit {fr(d, 2)} minutes de parole — "
            f"{fr(part_n, 1)}&nbsp;% du corpus sara, qui couvre seize langues. Enregistrements "
            f"convertis du MP3 vers le WAV, un seul canal, 16&nbsp;bits. Décompte du corpus "
            f"Kalam-na, novembre 2026 ; détail des seize langues sur la page "
            f"[Ressources](../corpus.qmd#audio).\n"
        )
        src("Corpus audio", SOURCES["corpus"])
    if oui(r["corpus_texte"]):
        lt = r.get("lignes_traduction")
        if lt:
            out.append("\n## Corpus de traduction\n")
            out.append(
                f"**{fr(int(float(lt)))} lignes de texte** en français et en anglais, traduites dans "
                "cette langue : le corpus parallèle qui sert à entraîner et à évaluer la traduction "
                "automatique. Détail des seize langues sur la page [Ressources](../corpus.qmd#texte).\n"
            )
            src("Corpus de traduction", SOURCES["corpus"])
        else:
            out.append("\n## Corpus textuel\n")
            out.append(
                "Un corpus de paires *langue ↔ français* accompagne les enregistrements ; "
                "son volume n'est pas chiffré séparément.\n" if oui(r["corpus_audio"]) else
                "Un corpus textuel a été constitué ; son volume n'est pas chiffré dans le dossier.\n"
            )

    # --- échantillon --------------------------------------------------------
    if oui(r["echantillon"]) and nom in TRANSCRIPTIONS:
        texte, herite = TRANSCRIPTIONS[nom]
        onde = ONDES.get(nom, "")
        out.append("\n## Échantillon sonore\n")
        out.append(
            '```{=html}\n'
            '<div class="kn-specimens" style="border-block-start:0">\n'
            '  <div class="kn-specimen">\n'
            f'    <div><span class="kn-specimen__lang ling" translate="no">{h(nom)}</span>'
            f'<span class="kn-specimen__meta">corpus Kalam-na</span></div>\n'
            "    <div>\n"
            f'      <span class="kn-specimen__wave kn-wave-img" '
            f"style=\"-webkit-mask-image:url(../assets/img/{onde});"
            f'mask-image:url(../assets/img/{onde})" role="img" '
            f'aria-label="Onde de l\'échantillon {h(nom.lower())}"></span>\n'
            f'      <p class="kn-specimen__text ling" translate="no">{h(texte)}</p>\n'
            "    </div>\n"
            f'    <audio controls preload="none" src="../images/'
            f'{r["echantillon_fichier"]}" aria-label="Écouter l\'échantillon '
            f'{h(nom.lower())}"></audio>\n'
            "  </div>\n</div>\n```\n"
        )
        if herite:
            out.append(
                "\nCette transcription provient d'un encodage hérité d'une police SIL, non "
                "converti en Unicode : elle est reproduite telle quelle et doit être "
                "ré-encodée depuis la source originale.\n"
            )

    # --- alphabet -----------------------------------------------------------
    if oui(r["alphabet"]) and nom in ALPHABETS:
        lettres = ALPHABETS[nom].split()
        out.append("\n## Alphabet\n")
        out.append(
            "Relevé dans l'étude de mars 2025. Les digrammes *mb*, *nd*, *ng*, *nj* "
            "sont des unités distinctes du système.\n"
        )
        out.append(
            '\n```{=html}\n<ul class="kn-alphabet" translate="no" aria-label="Alphabet du '
            + h(nom.lower())
            + '">\n'
            + "\n".join(f"  <li>{c}</li>" for c in lettres)
            + "\n</ul>\n```\n"
        )
        out.append(
            f"\n::: {{.kn-note .kn-note--warn}}\n"
            f'<span class="kn-note__label">À vérifier</span>\n'
            f"L'étude annonce **32 caractères**, la liste publiée en compte **{len(lettres)}**. "
            f"Le caractère *ↄ* y est le point de code U+2184, là où la notation "
            f"phonétique emploie *ɔ* (U+0254).\n:::\n"
        )

    # --- outils -------------------------------------------------------------
    if r.get("outils") and "tokenizer" in r["outils"]:
        out.append("\n## Tokeniseur\n")
        out.append(
            "Construit sur le vocabulaire de la langue après comparaison de BPE, "
            "SentencePiece et WordPiece. Démarche détaillée dans "
            "[Tokenization des langues tchadiennes](../posts/tokenization.qmd).\n"
        )
        src("Tokeniseur", "Harane (2024), « Tokenization des langues tchadiennes »")

    # --- sources : regroupées ----------------------------------------------
    regroupe: dict[str, list[str]] = {}
    for champ, s_ in sources:
        regroupe.setdefault(s_, [])
        if champ not in regroupe[s_]:
            regroupe[s_].append(champ)
    # --- description (data/langues_descriptions.md, la même que dans le catalogue)
    desc = ROOT / "data" / "langues_descriptions.md"
    if iso and desc.exists():
        texte = re.sub(r"<!--.*?-->", "", desc.read_text(encoding="utf-8"), flags=re.S)
        m = re.search(rf"^## {iso} ·[^\n]*\n(.*?)(?=^## |\Z)", texte, flags=re.M | re.S)
        if m:
            corps = re.split(r"^### Références", m.group(1), flags=re.M)[0]
            # « À vérifier » : notes de travail, gardées dans le fichier, pas publiées
            corps = re.sub(r"^### À vérifier\n.*?(?=^### |\Z)", "", corps, flags=re.M | re.S).strip()
            out.append("\n## Présentation\n\n" + corps + "\n")

    out.append(f"\n[← Revenir au catalogue des langues](../langues.qmd{'#' + iso if iso else ''})\n")
    return "\n".join(out) + "\n"


def main() -> None:
    global TOTAL_AUDIOS
    with CSV_PATH.open(encoding="utf-8", newline="") as fh:
        TOTAL_AUDIOS = sum(int(float(r["nb_audios"])) for r in csv.DictReader(fh)
                           if oui(r.get("corpus_audio")) and r.get("nb_audios"))
    OUTDIR.mkdir(exist_ok=True)
    (OUTDIR / "_metadata.yml").write_text(
        "# Les fiches de langues sont un niveau sous la racine : elles utilisent\n"
        "# la variante du pied de page dont les liens sont préfixés par « ../ ».\n"
        "include-after-body: ../_includes/footer-sub.html\n"
        "page-layout: article\n",
        encoding="utf-8",
    )
    n = 0
    with CSV_PATH.open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            if not r.get("page"):
                continue
            nom_fichier = r["page"].split("/")[-1].replace(".html", ".qmd")
            (OUTDIR / nom_fichier).write_text(fiche(r), encoding="utf-8")
            n += 1
            print(f"  langues/{nom_fichier}")
    print(f"{n} fiches générées.")


if __name__ == "__main__":
    print("Génération des fiches de langues :")
    main()
