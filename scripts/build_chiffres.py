
"""
Chaque chiffre est accompagné d'une petite mosaïque qui le représente, une
case par langue : 127 cases grises pour les langues répertoriées, une case
verte par langue documentée, une case orange par langue sara enregistrée
(une case en contour signalerait une langue de l'étude encore sans audio),
une case vide en pointillé pour le modèle qui n'est pas encore publié.

"""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "data" / "langues.json"
OUT = ROOT / "_includes" / "_chiffres.qmd"

# Étude des langues sara (posts/langues_sara.qmd)
SARA_ETUDIEES = 16


def fr(n: int) -> str:
    """37392 -> « 37 392 » (espace fine insécable)."""
    return f"{n:,}".replace(",", " ")


def duree(minutes: float) -> str:
    h, m = divmod(int(minutes), 60)
    return f"{h} h {m:02d} min"


def cases(classes) -> str:
    return "".join(f'<i class="{c}"></i>' if c else "<i></i>" for c in classes)


def main() -> None:
    d = json.loads(SRC.read_text(encoding="utf-8"))
    r, langues = d["resume"], d["langues"]
    total, doc, audio, modeles = r["repertoriees"], r["documentees"], r["corpus_audio"], r["modeles"]
    assert total == len(langues), "le résumé et la liste des langues ne concordent pas"
    # Depuis décembre 2026, d'autres langues ont un corpus (audio brut zaghawa,
    # textes de l'arabe tchadien, du dazaga…) : ce bloc ne compte que le corpus sara.
    hors_sara = [l for l in langues if l.get("audio_heures_brutes") or l.get("lignes_plus_de")]
    audio -= sum(1 for l in hors_sara if l.get("audio_heures_brutes"))
    lignes_sara = r["total_lignes_traduction"] - int(sum(l.get("lignes_traduction") or 0 for l in hors_sara if l.get("lignes_plus_de")))
    assert audio <= SARA_ETUDIEES

    # Une case par langue. Gris : répertoriée. Vert : documentée.
    # Orange : corpus audio. Contour : étudiée, sans enregistrements.
    blocs = [
        dict(n=total, titre="Langues répertoriées",
             texte="Nom et code ISO 639-3, inventaire Ethnologue.",
             cases=cases([""] * total), mod="fin"),
        dict(n=doc, titre="Documentées",
             texte="Corpus, alphabet, échantillon ou outil publié.",
             cases=cases(["doc"] * doc), mod=""),
        dict(n=SARA_ETUDIEES, titre="Langues sara au corpus",
             texte=(f"{fr(r['total_audios'])} segments, {duree(r['total_minutes'])} de parole ; "
                    f"{fr(lignes_sara)} lignes pour la traduction."
                    if audio == SARA_ETUDIEES else
                    f"{audio} ont un corpus audio\u00a0: {fr(r['total_audios'])} segments, {duree(r['total_minutes'])}."),
             cases=cases(["audio"] * audio + ["vide"] * (SARA_ETUDIEES - audio)), mod=""),
        dict(n=modeles, titre="Modèle publié",
             texte="Affinage engagé, rien publié avant évaluation.",
             cases=cases(["attente"]), mod="", nul=(modeles == 0)),
    ]

    out = ["```{=html}", '<ul class="kn-chiffres__cartes" data-cascade>']
    for b in blocs:
        nul = " est-nul" if b.get("nul") else ""
        mod = f' kn-chiffre__cases--{b["mod"]}' if b["mod"] else ""
        out += [
            f'  <li class="kn-chiffre kn-rev{nul}">',
            f'    <p class="kn-chiffre__n"><b data-compte="{b["n"]}" translate="no">{fr(b["n"])}</b></p>',
            f'    <div class="kn-chiffre__cases{mod}" aria-hidden="true">{b["cases"]}</div>',
            f'    <h3>{b["titre"]}</h3>',
            f'    <p>{b["texte"]}</p>',
            "  </li>",
        ]
    out += ["</ul>", "```", ""]
    OUT.write_text("\n".join(out), encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)} écrit : {total} répertoriées, {doc} documentées, "
          f"{SARA_ETUDIEES} sara étudiées dont {audio} avec audio, {modeles} modèle publié.")


if __name__ == "__main__":
    main()
