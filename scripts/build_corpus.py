#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Les chiffres du corpus sara, pour la page Ressources.

Source unique : data/langues_tchad.csv (colonnes nb_audios, duree_min,
lignes_traduction). Rien n'est saisi à la main dans la page : quand le
corpus grandit, on corrige le CSV et on relance ce script.

Sorties
  _includes/_corpus_chiffres.qmd     les quatre chiffres de l'ouverture
  _includes/_corpus_audio.qmd        le tableau du corpus audio, langue par langue
  _includes/_corpus_traduction.qmd   les lignes de traduction, langue par langue

Usage :  python3 scripts/build_corpus.py
"""
from __future__ import annotations

import csv
import html
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "langues_tchad.csv"
INC = ROOT / "_includes"
FINE = " "   # espace fine insécable, séparateur des milliers


def e(s) -> str:
    return html.escape(str(s or ""), quote=True)


def fr(n: float, dec: int = 0) -> str:
    s = f"{n:,.{dec}f}".replace(",", FINE)
    return s.replace(".", ",")


def hms(minutes: float) -> str:
    total = round(minutes * 60)
    h, reste = divmod(total, 3600)
    m, s = divmod(reste, 60)
    return f"{h} h {m:02d} min {s:02d} s"


def lire():
    langues = []
    for r in csv.DictReader(CSV_PATH.open(encoding="utf-8", newline="")):
        if (r.get("corpus_audio") or "").lower() != "oui" or not r.get("nb_audios"):
            continue
        langues.append(dict(nom=r["nom"], iso=r["iso"], page=r["page"],
                            n=int(float(r["nb_audios"])), d=float(r["duree_min"]),
                            mt=int(float(r["lignes_traduction"] or 0))))
    return langues


def nom_lien(l: dict) -> str:
    nom = f'<span translate="no">{e(l["nom"])}</span>'
    return f'<a href="{e(l["page"])}">{nom}</a>' if l["page"] else nom


def html_bloc(lignes: list[str]) -> str:
    return "\n".join(["```{=html}", "<!-- Généré par scripts/build_corpus.py — ne pas éditer à la main. -->",
                      *lignes, "```", ""])


def main() -> None:
    langues = lire()
    k = len(langues)
    tot_n = sum(l["n"] for l in langues)
    tot_d = sum(l["d"] for l in langues)
    tot_mt = sum(l["mt"] for l in langues)
    h, m = divmod(int(tot_d), 60)

    # --- 1. les chiffres de l'ouverture --------------------------------------
    INC.joinpath("_corpus_chiffres.qmd").write_text(html_bloc([
        '<ul class="kn-chiffres__cartes kn-inv-hero__chiffres" data-cascade>',
        f'  <li class="kn-chiffre kn-rev"><p class="kn-chiffre__n"><b data-compte="{tot_n}" translate="no">{fr(tot_n)}</b></p>'
        '<h3>Segments audio</h3><p>Transcrits segment par segment.</p></li>',
        f'  <li class="kn-chiffre kn-rev"><p class="kn-chiffre__n"><b translate="no">{h} h {m:02d}</b></p>'
        '<h3>De parole</h3><p>WAV 16 bits mono, converti depuis le MP3.</p></li>',
        f'  <li class="kn-chiffre kn-rev"><p class="kn-chiffre__n"><b data-compte="{tot_mt}" translate="no">{fr(tot_mt)}</b></p>'
        '<h3>Lignes de traduction</h3><p>Français et anglais, traduits dans chaque langue.</p></li>',
        f'  <li class="kn-chiffre kn-rev"><p class="kn-chiffre__n"><b data-compte="{k}" translate="no">{k}</b></p>'
        '<h3>Langues sara</h3><p>Toutes enregistrées et traduites.</p></li>',
        "</ul>",
    ]), encoding="utf-8")

    # --- 2. le tableau du corpus audio (par nombre de segments décroissant) ---
    par_n = sorted(langues, key=lambda l: (-l["n"], l["nom"]))
    plus = par_n[0]["n"]
    rangs = [
        f'          <tr><th scope="row">{nom_lien(l)}</th><td>{fr(l["n"])}</td><td>{fr(l["d"], 2)}</td>'
        f'<td class="kn-inv-table__part"><span class="kn-inv-table__barre" style="--part:{l["n"] / plus * 100:.1f}%" '
        f'aria-hidden="true"></span>{fr(l["n"] / tot_n * 100, 1)}&nbsp;%</td></tr>'
        for l in par_n
    ]
    INC.joinpath("_corpus_audio.qmd").write_text(html_bloc([
        '<div class="kn-inv-table kn-rev">',
        "  <table>",
        f"    <caption>Corpus audio par langue, du plus fourni au moins fourni. La durée totale de {fr(tot_d, 2)} minutes "
        f"équivaut à <strong>{hms(tot_d)}</strong>.</caption>",
        "    <thead>",
        '      <tr><th scope="col">Langue</th><th scope="col">Segments audio</th>'
        '<th scope="col">Durée (minutes)</th><th scope="col">Part du corpus</th></tr>',
        "    </thead>",
        "    <tbody>",
        *rangs,
        "    </tbody>",
        "    <tfoot>",
        f'      <tr><th scope="row">Total — {k} langues</th><td>{fr(tot_n)}</td><td>{fr(tot_d, 2)}</td>'
        '<td class="kn-inv-table__part">100&nbsp;%</td></tr>',
        "    </tfoot>",
        "  </table>",
        "</div>",
    ]), encoding="utf-8")

    # --- 3. les lignes de traduction (barres horizontales) --------------------
    par_mt = sorted([l for l in langues if l["mt"]], key=lambda l: (-l["mt"], l["nom"]))
    plus_mt = par_mt[0]["mt"]
    barres = [
        f'    <li><span class="kn-mt__nom">{nom_lien(l)}</span>'
        f'<span class="kn-mt__barre" style="--part:{l["mt"] / plus_mt * 100:.1f}%" aria-hidden="true"></span>'
        f'<span class="kn-mt__n" translate="no">{fr(l["mt"])}</span></li>'
        for l in par_mt
    ]
    INC.joinpath("_corpus_traduction.qmd").write_text(html_bloc([
        '<figure class="kn-mt kn-rev">',
        f'  <figcaption><b translate="no">{fr(tot_mt)}</b> lignes de texte, en français et en anglais, traduites '
        f"dans chacune des {len(par_mt)} langues sara. Nombre de lignes par langue.</figcaption>",
        '  <ol class="kn-mt__liste">',
        *barres,
        "  </ol>",
        "</figure>",
    ]), encoding="utf-8")

    print(f"corpus : {k} langues, {tot_n} segments, {tot_d:.2f} min ({hms(tot_d)}), "
          f"{tot_mt} lignes de traduction -> _includes/_corpus_{{chiffres,audio,traduction}}.qmd")


if __name__ == "__main__":
    main()
