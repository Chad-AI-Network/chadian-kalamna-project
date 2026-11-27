#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Génère la grille de la page Équipe depuis data/equipe.csv.

Sortie : _includes/_equipe.qmd

Une ligne du CSV = une vignette (photo, nom, poste), alignées par trois.
Un clic ouvre la fiche : biographie et liens. Aucun HTML à écrire.

Ajouter un membre
  1. une ligne dans data/equipe.csv ;
  2. sa photo dans images/equipe/<id>.jpg (ou un chemin dans la colonne
     « photo ») — format portrait, visage dans le tiers supérieur ;
  3. relancer ce script (l'action GitHub le fait à chaque publication).

Colonnes : id, nom, role, groupe, photo, bio, linkedin, github,
substack, site. Un champ de lien vide ne produit pas de bouton.

Fiche encore incomplète
  - sans photo : les initiales sont composées à la place ;
  - sans nom (colonne « nom » vide) : la vignette affiche le poste et la
    mention « Nom à venir », et la fiche présente le texte de « bio » comme
    la mission du poste. Dès que le nom est renseigné, la vignette et la
    fiche redeviennent celles d'une personne.

Usage :  python3 scripts/build_equipe.py
"""
from __future__ import annotations

import csv
import html
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "equipe.csv"
OUT = ROOT / "_includes" / "_equipe.qmd"

RESEAUX = [("linkedin", "LinkedIn", "linkedin"), ("github", "GitHub", "github"),
           ("substack", "Substack", "substack"), ("site", "Site personnel", "globe2")]
A_VENIR = "Nom à venir"


def e(s) -> str:
    return html.escape(str(s or ""), quote=True)


def initiales(nom: str) -> str:
    """Initiales des deux premiers mots. Les prénoms composés comptent pour
    un seul mot : « Abdel-aziz Harane » donne AH, et non AA."""
    mots = [m for m in nom.split() if m]
    return "".join(m[0] for m in mots[:2]).upper()


def taille(chemin: pathlib.Path):
    """Largeur et hauteur de l'image, pour réserver sa place (pas de saut)."""
    try:
        from PIL import Image
        with Image.open(chemin) as im:
            return im.size
    except Exception:
        return None


def chemin_photo(m: dict) -> str:
    return (m.get("photo") or "").strip() or f"images/equipe/{m['id']}.jpg"


def vignette(m: dict, alt: str = "") -> str:
    # La balise <img> n'est écrite que si le fichier existe : une photo
    # absente ne doit pas produire une requête en échec dans la console.
    photo = chemin_photo(m)
    if (ROOT / photo).exists():
        t = taille(ROOT / photo)
        dims = f' width="{t[0]}" height="{t[1]}"' if t else ""
        return f'<img src="{e(photo)}" alt="{e(alt)}"{dims} loading="lazy">'
    if m["nom"]:
        return f'<span class="kn-member__initiales" aria-hidden="true">{e(initiales(m["nom"]))}</span>'
    return '<span class="kn-member__initiales kn-member__initiales--vide" aria-hidden="true"><i class="bi bi-person"></i></span>'


def liens(m: dict) -> str:
    items = "".join(
        f'<a href="{e(m[cle])}" rel="noopener"><i class="bi bi-{ico}" aria-hidden="true"></i>{lib}</a>'
        for cle, lib, ico in RESEAUX if (m.get(cle) or "").strip()
    )
    return f'<div class="kn-fiche__liens">{items}</div>' if items else ""


def paragraphes(m: dict) -> str:
    return "".join(f"<p>{e(p.strip())}</p>" for p in (m.get("bio") or "").split("\n\n") if p.strip())


def main() -> None:
    membres = []
    # Une ligne vide en tête de fichier (fréquente après une édition à la
    # main) ferait prendre cette ligne pour l'en-tête : on l'écarte.
    texte = CSV_PATH.read_text(encoding="utf-8").lstrip("\ufeff\r\n")
    for r in csv.DictReader(texte.splitlines()):
        r = {k: (v or "").strip() for k, v in r.items()}
        if r.get("id") and (r.get("nom") or r.get("role")):
            membres.append(r)

    cartes, fiches = [], []
    for m in membres:
        mid, nomme = e(m["id"]), bool(m["nom"])
        nom = e(m["nom"]) if nomme else A_VENIR
        intraduit = ' translate="no"' if nomme else ""
        variante = "" if nomme else " kn-member--a-venir"
        cartes.append(
            f'  <li class="kn-rev">\n'
            f'    <button type="button" class="kn-member{variante}" '
            f'data-fiche="fiche-{mid}" aria-haspopup="dialog">\n'
            f'      <span class="kn-member__photo">{vignette(m)}'
            f'<span class="kn-member__plus" aria-hidden="true"><i class="bi bi-plus-lg"></i></span></span>\n'
            f'      <span class="kn-member__nom"{intraduit}>{nom}</span>\n'
            f'      <span class="kn-member__role">{e(m["role"])}</span>\n'
            f'      <span class="visually-hidden">— ouvrir la fiche</span>\n'
            f'    </button>\n'
            f'  </li>'
        )
        if nomme:
            entete = (f'      <p class="kn-fiche__groupe">{e(m.get("groupe"))}</p>\n'
                      f'      <h2 id="titre-{mid}" translate="no">{nom}</h2>\n'
                      f'      <p class="kn-fiche__role">{e(m["role"])}</p>\n')
            corps = f'      <div class="kn-fiche__bio">{paragraphes(m)}</div>\n'
        else:
            entete = (f'      <p class="kn-fiche__groupe">{e(m.get("groupe"))}</p>\n'
                      f'      <h2 id="titre-{mid}">{e(m["role"])}</h2>\n'
                      f'      <p class="kn-fiche__role">{A_VENIR} — présentation en cours de rédaction.</p>\n')
            corps = (f'      <div class="kn-fiche__bio"><p class="kn-fiche__label">Mission du poste</p>'
                     f'{paragraphes(m)}</div>\n') if m.get("bio") else ""
        fiches.append(
            f'<dialog id="fiche-{mid}" class="kn-fiche" aria-labelledby="titre-{mid}">\n'
            f'  <button type="button" class="kn-fiche__fermer" data-fermer '
            f'aria-label="Fermer la fiche">&times;</button>\n'
            f'  <div class="kn-fiche__corps">\n'
            f'    <div class="kn-fiche__photo">{vignette(m, ("Portrait de " + m["nom"]) if nomme else "")}</div>\n'
            f'    <div>\n{entete}      {liens(m)}\n{corps}'
            f'    </div>\n'
            f'  </div>\n'
            f'</dialog>'
        )

    out = ["```{=html}",
           '<ul class="kn-team" data-cascade>\n' + "\n".join(cartes) + "\n</ul>",
           "\n".join(fiches),
           '<script src="assets/js/equipe.js" defer></script>',
           "```", ""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(out), encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)} écrit : {len(membres)} vignette(s).")
    sans_nom = [m["id"] for m in membres if not m["nom"]]
    sans_photo = [m["id"] for m in membres if not (ROOT / chemin_photo(m)).exists()]
    if sans_nom:
        print(f"  nom à renseigner : {', '.join(sans_nom)}")
    if sans_photo:
        print(f"  photo à déposer (images/equipe/<id>.jpg) : {', '.join(sans_photo)}")


if __name__ == "__main__":
    main()
