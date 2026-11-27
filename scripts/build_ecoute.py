#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Génère le bandeau d'écoute : une langue, un bouton, une onde.

Entrées : data/langues_tchad.csv  (colonnes echantillon_fichier, groupe…)
          assets/img/onde-<slug>.svg pour les ondes réelles
Sortie  : _includes/_ecoute.qmd

Chaque langue de l'inventaire reçoit un bouton. Celles qui ont un
enregistrement le jouent ; les autres portent la mention « enregistrement
attendu » et restent inactives. Aucune onde n'est inventée : à défaut de
fichier, le bouton affiche une ligne de base, pas un faux signal.

Pour ajouter une langue : déposer le WAV dans images/, renseigner
`echantillon_fichier` dans data/langues_tchad.csv, générer l'onde avec
scripts/build_assets.py, puis relancer ce script.

Usage :  python3 scripts/build_ecoute.py
"""
from __future__ import annotations

import csv
import html
import pathlib
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "_includes" / "_ecoute.qmd"
RANGS = 2

# Transcriptions publiées, reproduites telles quelles.
TEXTES = {
    "Bebote": "Kàndɨ̄ kāgɨ̄ kíǹ nə̀l̄ ndḛ́.",   # ré-encodée en Unicode (novembre 2026)
    "Ngambay": "ùnd-á njîd-njîd.",
    "Sar": "à rèē bíᶉí.",
}
DUREES = {"Bebote": "1,52 s", "Ngambay": "0,78 s", "Sar": "1,07 s"}

# Transcriptions dont l'encodage hérité n'est pas lisible en Unicode. La
# chaîne reste publiée sur la fiche de langue, avec sa mise en garde ; sur
# la pastille elle n'apparaît pas, faute de place pour l'expliquer : des
# octets illisibles sans contexte passent pour un bogue d'affichage. Ne
# jamais « réparer » la chaîne en devinant la police d'origine.
ENCODAGE_HERITE: set[str] = set()   # plus aucune depuis novembre 2026


def e(s) -> str:
    return html.escape(str(s or ""), quote=True)


def slug(nom: str) -> str:
    s = unicodedata.normalize("NFKD", nom.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return "".join(c if c.isalnum() else "-" for c in s).strip("-")


def chip(r: dict, racine: str) -> str:
    nom = r["nom"]
    fichier = (r.get("echantillon_fichier") or "").strip()
    onde = ROOT / f"assets/img/onde-{slug(nom)}.svg"
    iso = f'<span class="kn-ecoute__iso">{e(r["iso"])}</span>' if r["iso"] else ""

    if fichier and onde.exists():
        chemin_onde = f"{racine}assets/img/onde-{slug(nom)}.svg"
        vague = (f'<span class="kn-ecoute__onde kn-wave-img" aria-hidden="true" '
                 f'style="-webkit-mask-image:url({chemin_onde});'
                 f'mask-image:url({chemin_onde})"></span>')
        meta = DUREES.get(nom, "")
        texte = "" if nom in ENCODAGE_HERITE else TEXTES.get(nom, "")
        avis = ('<span class="kn-ecoute__avis">transcription à ré-encoder'
                '</span>') if nom in ENCODAGE_HERITE else ""
        return (
            f'<button type="button" class="kn-ecoute__item is-jouable" '
            f'data-src="{racine}images/{e(fichier)}" '
            f'aria-label="Écouter l\'échantillon {e(nom.lower())}">'
            f'<span class="kn-ecoute__play" aria-hidden="true"></span>'
            f'<span class="kn-ecoute__corps">'
            f'<span class="kn-ecoute__nom" translate="no">{e(nom)}{iso}</span>'
            f'{vague}'
            f'<span class="kn-ecoute__meta">{e(meta)}'
            + (f' · <span class="ling">{e(texte)}</span>' if texte else '')
            + (f' · {avis}' if avis else '')
            + '</span></span></button>'
        )

    return (
        f'<span class="kn-ecoute__item is-attente" '
        f'title="disponible bientôt pour cette langue">'
        f'<span class="kn-ecoute__play" aria-hidden="true"></span>'
        f'<span class="kn-ecoute__corps">'
        f'<span class="kn-ecoute__nom" translate="no">{e(nom)}{iso}</span>'
        f'<span class="kn-ecoute__ligne" aria-hidden="true"></span>'
        f'<span class="kn-ecoute__meta">disponible bientôt</span>'
        f'</span></span>'
    )


def main() -> None:
    # L'inventaire Ethnologue, plus toute langue qui porte un enregistrement :
    # le bebote n'a pas de code ISO mais son échantillon existe, et il doit
    # pouvoir s'écouter.
    rows = [r for r in csv.DictReader((ROOT / "data" / "langues_tchad.csv").open(encoding="utf-8"))
            if r.get("nom") and (r.get("ethnologue") == "autochtone"
                                 or (r.get("echantillon_fichier") or "").strip())]

    avec = [r for r in rows if (r.get("echantillon_fichier") or "").strip()]
    sans = [r for r in rows if not (r.get("echantillon_fichier") or "").strip()]
    # Les langues écoutables ouvrent le bandeau : réparties en tête, chaque
    # rang en présente une sans qu'il faille attendre un tour complet.
    ordonne = avec + sans

    rangs: list[list[dict]] = [[] for _ in range(RANGS)]
    for i, r in enumerate(ordonne):
        rangs[i % RANGS].append(r)

    blocs = []
    for i, rang in enumerate(rangs):
        items = "".join(chip(r, "") for r in rang)
        sens = " kn-ecoute__piste--inverse" if i % 2 else ""
        blocs.append(f'  <div class="kn-ecoute__rang" style="--kn-duree:{150 + i * 36}s">\n'
                     f'    <div class="kn-ecoute__piste{sens}">{items}{items}</div>\n'
                     f'  </div>')

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        "```{=html}\n"
        '<div class="kn-ecoute" data-kn-ecoute>\n' + "\n".join(blocs) + "\n"
        '  <audio class="kn-ecoute__audio" preload="none"></audio>\n'
        "</div>\n"
        '<script src="assets/js/ecoute.js" defer></script>\n'
        "```\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)} écrit.")
    print(f"  langues au bandeau : {len(ordonne)} sur {RANGS} rangs")
    print(f"  dont écoutables    : {sum(1 for r in ordonne if (r.get('echantillon_fichier') or '').strip())}")


if __name__ == "__main__":
    main()
