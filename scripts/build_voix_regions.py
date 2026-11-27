#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
« D'autres voix du Tchad » : la rangée de visages sous la bande des voix,
sur la page d'accueil. Un visage par langue ; un clic joue son extrait.

Source  : data/voix_regions.csv
          cle            identifiant court, sans espace (sert aux noms de fichiers)
          langue         nom affiché
          iso            code ISO 639-3 (lien vers la fiche du catalogue)
          province       province affichée sous le nom
          region         Nord, Est, Ouest, Centre, Sud-Ouest… (pour mémoire)
          portrait       numéro du portrait illustré (scripts/build_mosaique.py, 7 à 14)
          audio          chemin du fichier son, depuis la racine du site
          provisoire     « oui » tant que le son est un motif provisoire
          transcription  facultatif : ce qui est dit dans l'extrait
          traduction     facultatif : sa traduction en français
Sortie  : _includes/_voix_regions.qmd

REMPLACER UN SON PROVISOIRE PAR UN VRAI ENREGISTREMENT
  1. déposer le fichier dans assets/audio/voix/ (MP3, M4A, OGG ou WAV) ;
  2. dans data/voix_regions.csv, sur la ligne de la langue : mettre son nom
     dans la colonne « audio », « non » dans « provisoire », et si possible
     remplir « transcription » et « traduction » ;
  3. relancer :  python3 scripts/build_voix_regions.py
     (le déploiement GitHub le relance aussi de lui-même).
  Ajouter une langue = ajouter une ligne ; le portrait peut être l'un des
  quatorze portraits existants.

Usage :  python3 scripts/build_voix_regions.py
"""
from __future__ import annotations

import csv
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "voix_regions.csv"
PORTRAITS = ROOT / "_includes" / "_portraits.json"
CATALOGUE = ROOT / "data" / "langues_tchad.csv"
OUT = ROOT / "_includes" / "_voix_regions.qmd"


def e(s) -> str:
    return html.escape(str(s or ""), quote=True)


def main() -> None:
    portraits = {p["id"]: p for p in json.loads(PORTRAITS.read_text(encoding="utf-8"))}
    pages = {r["iso"]: r["page"] for r in csv.DictReader(CATALOGUE.open(encoding="utf-8")) if r.get("iso")}
    voix = [r for r in csv.DictReader(SRC.open(encoding="utf-8", newline="")) if (r.get("cle") or "").strip()]

    lignes = ["```{=html}", "<!-- Généré par scripts/build_voix_regions.py depuis data/voix_regions.csv — ne pas éditer à la main. -->",
              '<div class="kn-vregions" data-voix-regions>',
              '  <h3 class="kn-vregions__titre">D\'autres voix tchadiennes</h3>',
              '  <ul class="kn-vregions__liste">']
    provisoires = 0
    manquants = []
    for v in voix:
        p = portraits[int(v["portrait"])]
        provisoire = (v.get("provisoire") or "").strip().lower() in ("oui", "1", "true", "x")
        provisoires += provisoire
        audio = v["audio"].strip()
        if not (ROOT / audio).exists():
            manquants.append(audio)
        page = pages.get(v["iso"]) or (f"langues.html#{v['iso']}" if v["iso"] else "langues.html")
        etiquette = f"Écouter : {v['langue']}, {v['province']}" + (" (son provisoire)" if provisoire else "")
        texte = ""
        if v.get("transcription"):
            texte = f'<span class="kn-vregions__texte ling" translate="no">{e(v["transcription"])}</span>'
            if v.get("traduction"):
                texte += f'<span class="kn-vregions__trad">« {e(v["traduction"])} »</span>'
        lignes += [
            f'    <li class="kn-vregions__item{" est-provisoire" if provisoire else ""}" style="--fond:{p["fond"]}">',
            f'      <button type="button" class="kn-vregions__btn" data-audio="{e(audio)}" aria-pressed="false" aria-label="{e(etiquette)}">',
            '        <span class="kn-vregions__visage">'
            f'<svg viewBox="0 0 16 18" shape-rendering="crispEdges" aria-hidden="true" focusable="false">{p["svg"]}</svg>'
            '<span class="kn-vregions__onde" aria-hidden="true"><i></i><i></i><i></i><i></i></span></span>'
            '<span class="kn-vregions__jouer" aria-hidden="true"><i class="bi bi-play-fill"></i></span>',
            '      </button>',
            f'      <a class="kn-vregions__nom" href="{e(page)}" translate="no">{e(v["langue"])}</a>',
            f'      <span class="kn-vregions__lieu">{e(v["province"])}</span>',
            ('      ' if provisoire else
             f"      {texte}" if texte else ""),
            "    </li>",
        ]
    lignes += ["  </ul>"]
    if provisoires:
        lignes.append('  <p class="kn-vregions__note">Sons provisoires&nbsp;: un court motif musical tient la place '
                      "de chaque enregistrement, en attendant les voix enregistrées dans chacune de ces langues. "
                      "Les visages sont des illustrations.</p>")
    else:
        lignes.append('  <p class="kn-vregions__note">Les visages sont des illustrations&nbsp;: ils ne représentent pas '
                      "les personnes enregistrées.</p>")
    lignes += ["</div>", "```", ""]
    OUT.write_text("\n".join(l for l in lignes if l != ""), encoding="utf-8")
    print(f"_includes/_voix_regions.qmd : {len(voix)} voix, dont {provisoires} au son provisoire")
    if manquants:
        print("  ATTENTION, fichiers son introuvables :", ", ".join(manquants))


if __name__ == "__main__":
    main()
