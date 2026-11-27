#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dérive les pieds de page depuis leur gabarit unique, pour chaque langue et
chaque profondeur d'arborescence.

Pourquoi ce script : Quarto injecte `include-after-body` tel quel, sans
réécrire les chemins relatifs, et *concatène* les inclusions du projet et
des sous-dossiers au lieu de les remplacer. Chaque page déclare donc
explicitement son pied de page, et les variantes sont générées ici plutôt
que maintenues à la main.

Gabarit : _includes/_footer.template.html
  @@ROOT@@    chemin vers la racine du site (assets, scripts, pages en français
              seulement : articles, licence, diapositives)
  @@PAGE@@    chemin vers les pages sœurs de la même version linguistique
  @@T:clé@@   chaîne traduite, puisée dans data/i18n.json

Recopie aussi l'adresse publique du site (`site-url` de _quarto.yml) là où
Quarto ne la substitue pas : les données structurées des en-têtes
(_includes/head*.html) et le lien final des diapositives
(langues_tchadiennes.qmd). Changer de nom de domaine = changer `site-url`,
puis relancer ce script.

Usage :  python3 scripts/build_includes.py
"""
from __future__ import annotations

import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
INC = ROOT / "_includes"
TEMPLATE = INC / "_footer.template.html"
# Le gabarit n'a plus de chaînes traduisibles : le fichier de traductions
# devient facultatif. S'il existe, ses clés restent utilisables.
_I18N_PATH = ROOT / "data" / "i18n.json"
I18N = (json.loads(_I18N_PATH.read_text(encoding="utf-8"))
        if _I18N_PATH.exists() else {"pied": {"fr": {}}})

# nom du fichier -> (chemin racine, chemin pages sœurs, code langue)
VARIANTES = {
    "footer.html":     ("",    "",    "fr"),  # pages à la racine du site
    "footer-sub.html": ("../", "../", "fr"),  # posts/ et langues/
}

BANNER = (
    "<!-- Fichier généré par scripts/build_includes.py — ne pas éditer à la main.\n"
    "     Sources : _includes/_footer.template.html et data/i18n.json -->\n"
)


def site_url() -> str:
    m = re.search(r'^\s*site-url:\s*"([^"]+)"', (ROOT / "_quarto.yml").read_text(encoding="utf-8"), re.M)
    if not m:
        raise SystemExit("_quarto.yml : site-url introuvable")
    return m.group(1).rstrip("/") + "/"


def synchroniser_url() -> None:
    url = site_url()
    # 1. données structurées : la première clé "url" après "alternateName"
    for nom in ("head.html", "head-sub.html"):
        f = INC / nom
        if not f.exists():
            continue
        t = f.read_text(encoding="utf-8")
        t2 = re.sub(r'("alternateName":[^\n]*\n\s*"url":\s*")[^"]*(")', lambda m: m.group(1) + url + m.group(2), t)
        if t2 != t:
            f.write_text(t2, encoding="utf-8")
    # 2. lien final des diapositives, repéré par son commentaire
    f = ROOT / "langues_tchadiennes.qmd"
    if f.exists():
        t = f.read_text(encoding="utf-8")
        affiche = re.sub(r"^https?://", "", url).rstrip("/")
        t2 = re.sub(r"(<!-- site-url :[^\n]*-->\n)\[[^\]]*\]\([^)]*\)",
                    lambda m: f"{m.group(1)}[{affiche}]({url})", t)
        if t2 != t:
            f.write_text(t2, encoding="utf-8")
    print(f"  adresse du site : {url}")


def main() -> None:
    synchroniser_url()
    tpl = TEMPLATE.read_text(encoding="utf-8")
    cles = set(re.findall(r"@@T:([a-z_]+)@@", tpl))
    for nom, (racine, page, lang) in VARIANTES.items():
        t = I18N["pied"][lang]
        manquantes = cles - set(t)
        if manquantes:
            raise SystemExit(f"data/i18n.json : clés absentes pour « {lang} » : {sorted(manquantes)}")
        # « Built for people » est un credo, pas une chaîne d'interface :
        # il porte translate="no" et reste en anglais dans toutes les langues.
        out = tpl.replace("@@ROOT@@", racine).replace("@@PAGE@@", page)
        out = re.sub(r"@@T:([a-z_]+)@@", lambda m: t[m.group(1)], out)
        (INC / nom).write_text(BANNER + out, encoding="utf-8")
        print(f"  _includes/{nom}  [{lang}]  racine « {racine or './'} », pages « {page or './'} »")


if __name__ == "__main__":
    print("Génération des pieds de page :")
    main()
