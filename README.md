# Kalam-na — site du projet

Site du programme **Kalam-na** (Chad AI Network) : documentation des langues du
Tchad, constitution de corpus, développement de technologies de la parole et du
langage.

Dépôt : <https://github.com/Chad-AI-Network/chadian-kalamna-project>
Site publié : <https://chad-ai-network.github.io/chadian-kalamna-project/>, en
attendant le nom de domaine du projet (voir « Déploiement » : l'adresse se
change à un seul endroit, `site-url` dans `_quarto.yml`).

Construit avec **Quarto 1.11.9**. Aucun code R ou Python n'est exécuté au rendu.

---

## Démarrage rapide

``` bash
quarto preview          # aperçu local avec rechargement
quarto render           # rendu complet dans docs/
```

Après toute modification des données ou des chaînes d'interface :

``` bash
python3 scripts/build_merge.py          # atlas + inventaire Ethnologue -> data/langues_tchad.csv
python3 scripts/build_langues.py        # -> assets/data/langues.json
python3 scripts/build_hero.py           # -> carte du Tchad de l'accueil (_includes/_hero_carte.qmd)
python3 scripts/build_chiffres.py       # -> les quatre chiffres de l'accueil (_includes/_chiffres.qmd)
python3 scripts/build_corpus.py         # -> chiffres, tableau audio et lignes de traduction de la page Ressources
python3 scripts/build_equipe.py         # -> la grille de la page Équipe (_includes/_equipe.qmd)
python3 scripts/build_pages_langues.py  # -> une fiche .qmd par langue documentée
python3 scripts/build_nuage.py          # -> nuage des 127 langues de la page Recherche
python3 scripts/build_ecoute.py         # -> bande d'écoute (_includes/_ecoute.qmd)
python3 scripts/build_mosaique.py       # -> portraits, pictogrammes, spectrogrammes, panorama, bande des voix
python3 scripts/build_voix_regions.py   # -> « D'autres voix du Tchad » (_includes/_voix_regions.qmd)
python3 scripts/build_includes.py       # -> pieds de page ; recopie site-url dans les en-têtes
quarto render
```

`build_langues.py`, `build_chiffres.py`, `build_corpus.py`, `build_equipe.py`,
`build_hero.py`, `build_nuage.py`, `build_ecoute.py`, `build_voix_regions.py`,
`build_pages_langues.py` et `build_includes.py` sont relancés automatiquement
par l'action GitHub à chaque publication (`.github/workflows/publish.yml`) :
ils n'utilisent que la bibliothèque standard de Python. Les autres
(`build_mosaique.py`, `build_assets.py`, `build_sons_provisoires.py`,
`build_partage.py`, `build_merge.py`) écrivent des fichiers versionnés : on les
relance à la main quand leur source change.

---

## Principes du site

**1. Répertoriée n'est pas documentée.** Le catalogue distingue quatre niveaux —
répertoriée, documentée, avec corpus, avec modèle publié — qui ne sont jamais
confondus. Un champ que le dossier du projet ne documente pas s'affiche « — »
plutôt que d'être comblé.

**2. Toute donnée porte sa source.** Les colonnes `source` et `arbitrage` du CSV
sont visibles dans l'interface. Les divergences entre sources internes sont
signalées, pas arbitrées en silence.

**3. Presque rien n'est servi par un tiers.** Les polices sont auto-hébergées
et les formules sont en MathML natif : aucun CDN n'est appelé pour le rendu.
Seul le service de traduction est externe, et son absence ne casse rien.

**4. Les données linguistiques sont composées en Charis SIL.** C'est la seule
police embarquée qui couvre ɓ ɗ ɨ ɔ ᶉ ↄ et le diacritique combinant U+0330
(a̰, o̰) indispensable aux alphabets ngambay et sar. Elle sert aussi de police
de repli pour toute l'interface.

---

## Arborescence

```
_quarto.yml              configuration du projet et navigation
index.qmd                accueil (page-layout: custom)
about.qmd                Projet — contexte, objectifs, méthodologie, valeurs
                         (menu À propos → Project ; page-layout: custom)
langues.qmd              catalogue des langues (explorateur)
recherche.qmd            Recherche — page unique : vision, axes, projets,
                         contributions, collaborations
data/recherche.yml       SOURCE de cette page : axes, projets, contributions
_includes/recherche-*.ejs  gabarits qui mettent ces données en page
_includes/_nuage.qmd     GÉNÉRÉ : le nuage des 127 langues (build_nuage.py)
_includes/_voix.qmd      GÉNÉRÉ : la bande des voix (build_mosaique.py)
_includes/_chiffres.qmd  GÉNÉRÉ : les quatre chiffres de l'accueil (build_chiffres.py)
_includes/_equipe.qmd    GÉNÉRÉ : les personnes de la page Équipe (build_equipe.py)
_includes/blog-cartes.ejs  gabarit des cartes d'articles de la page Blog
_includes/lire-aussi.ejs   gabarit de « Lire aussi », au pied des articles
assets/img/mosaique/     GÉNÉRÉ : portraits, pictogrammes, couvertures,
                         spectrogrammes, drapeau (build_mosaique.py)
assets/img/marque.svg    la marque de l'en-tête ; favicon.svg, sa déclinaison
assets/img/panorama-tchad.svg  GÉNÉRÉ : le Tchad du nord au sud
modelisation_language.qmd  note de méthode (ASR, WER, tons, modèles de langue),
                         hors navigation, liée depuis Recherche et le Blog
equipe.qmd               Équipe — menu À propos → Team ; trois vignettes par
                         rangée, fiche <dialog> au clic
corpus.qmd               ressources et corpus (URL historique conservée)
communaute.qmd           contribution, protocole, consentement
                         (hors navigation, atteinte par liens de contexte)
blog.qmd                 Blog — recherche, catégories, pages ; autres documents
posts/                   les articles (un .qmd = une carte) ; _metadata.yml
                         porte l'habillage des pages d'article et « Lire aussi »
langues_tchadiennes.qmd  diapositives revealjs

posts/                   articles de recherche
langues/                 fiches de langues — GÉNÉRÉES, ne pas éditer à la main

data/
  langues_tchad.csv      source de vérité, 138 entrées ; le catalogue
                         publié n'en retient que les 127 d'Ethnologue.
                         Colonnes du corpus : nb_audios, duree_min,
                         lignes_traduction (novembre 2026)
  voix_regions.csv       « D'autres voix du Tchad » : une ligne par visage
                         de l'accueil (langue, province, portrait, son)
  equipe.csv             membres de l'équipe (à compléter par le projet)
  atlas_langues_tchad.csv  atlas reçu en juin 2026, 144 lignes NON corrigées,
                           avec le statut de vérification de chaque code ISO
                           — conservé dans le dépôt, NON mis en ligne
  atlas_source_brut.csv    le fichier reçu, exporté tel quel — NON mis en ligne
  ethnologue_tchad.csv     les 127 langues autochtones de la fiche pays
                           d'Ethnologue — c'est l'inventaire de référence
  glottolog_sous_ensemble.csv  classement généalogique des codes ISO cités

theme/
  kalam-na.scss          thème clair, jetons de couleur
  kalam-na-dark.scss     thème sombre
  slides.scss            déclinaison pour les diapositives

assets/
  css/fonts.css          @font-face des polices auto-hébergées
  css/kalam-na.css       système de composants (partagé clair/sombre)
  js/kalam-na.js         navigation, sélecteur de langue, lien d'évitement
  js/sections.js         toutes les pages : apparition au défilement, trame,
                         cartes défilantes, filtre du blog, compteurs, étapes
  js/recherche.js        page Recherche : nuage des langues, fiches de projets
  js/voix.js             bande des voix (accueil et Recherche)
  js/explorateur-langues.js  catalogue : recherche, filtres, tri,
                         chargement progressif, fiche <dialog>
  js/ecoute.js           bande d'écoute de l'accueil
  fonts/                 woff2 + textes de licence OFL
  img/                   visuels GÉNÉRÉS depuis les enregistrements du corpus
  img/partage/           images d'aperçu PNG pour les réseaux sociaux
  audio/voix/            sons de « D'autres voix du Tchad » (provisoires
                         tant que data/voix_regions.csv le dit)
  data/                  JSON GÉNÉRÉ (langues.json)

_includes/
  _footer.template.html  gabarit unique du pied de page
  footer*.html           GÉNÉRÉS par scripts/build_includes.py
  head.html              métadonnées et données structurées
  partage.qmd            boutons de partage, sans dépendance externe

scripts/                 voir ci-dessous
images/                  images et enregistrements d'origine du projet
docs/                    sortie du rendu — ne pas éditer
```

---

## Scripts

| Script                      | Rôle                                                                                                                                                                    | À relancer quand                                                             |
| --------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| `build_langues.py`          | projette `data/langues_tchad.csv` en JSON et recalcule les totaux                                                                                                       | le CSV change                                                                |
| `build_merge.py`            | fusionne l'atlas reçu et l'inventaire Ethnologue dans `data/langues_tchad.csv`                                                                                          | l'atlas, l'inventaire ou la table d'arbitrage changent                       |
| `arbitrage.py`              | table de décision, code ISO par code ISO, lue par `build_merge.py`                                                                                                      | un arbitrage est revu                                                        |
| `build_hero.py`             | génère la carte du Tchad de l'accueil : contours Natural Earth, graticule, trames aux couleurs du drapeau, liste des 127 langues                                        | le catalogue change, ou les contours                                         |
| `build_ecoute.py`           | génère la bande d'écoute : une pastille par langue, jouable ou en attente                                                                                               | un enregistrement est ajouté                                                 |
| `build_equipe.py`           | génère la grille de la page Équipe depuis `data/equipe.csv` : une vignette par ligne (photo, nom, poste), trois par rangée, fiche au clic                               | un membre est ajouté ou modifié (relancé aussi à chaque publication)         |
| `build_marque.py`           | dessine le logotype en pixels, en deux couleurs (versions pour fond clair et fond sombre), et l'icône d'onglet                                                          | on retouche une lettre ou une couleur                                        |
| `build_chiffres.py`         | écrit les quatre chiffres de l'accueil et leur mosaïque (une case par langue) depuis `assets/data/langues.json`                                                         | le catalogue change                                                          |
| `build_pages_langues.py`    | génère une fiche `.qmd` par langue documentée                                                                                                                           | le CSV change                                                                |
| `build_includes.py`         | génère les pieds de page depuis le gabarit ; recopie `site-url` (`_quarto.yml`) dans les données structurées et le lien final des diapositives                          | le gabarit ou l'adresse du site changent                                     |
| `build_corpus.py`           | écrit les chiffres, le tableau du corpus audio (16 langues) et les barres du corpus de traduction de la page Ressources, depuis `data/langues_tchad.csv`                | le corpus change                                                             |
| `build_voix_regions.py`     | génère « D'autres voix du Tchad » (accueil) depuis `data/voix_regions.csv`                                                                                              | une voix est ajoutée ou un son remplacé                                      |
| `build_sons_provisoires.py` | crée les sons provisoires manquants (motif de trois notes, jamais une fausse parole) ; n'écrase jamais un fichier existant                                              | une voix provisoire est ajoutée (demande ffmpeg pour le MP3)                 |
| `build_partage.py`          | rend en PNG les couvertures d'articles et l'image par défaut, pour les aperçus de partage                                                                               | une couverture change (demande rsvg-convert et Pillow)                       |
| `build_assets.py`           | recalcule ondes et spectrogramme depuis `images/*.wav`                                                                                                                  | les enregistrements changent (demande numpy et Pillow)                       |
| `build_nuage.py`            | génère le nuage des 127 langues (un point par langue, par famille et par branche) de la page Recherche                                                                  | le catalogue change                                                          |
| `build_mosaique.py`         | dessine la mosaïque : portraits illustrés, pictogrammes, couvertures, panorama du Tchad ; calcule les spectrogrammes réels des trois extraits ; écrit la bande des voix | un extrait, un portrait ou le panorama change (demande numpy, scipy, Pillow) |

---

## Les trois étiquettes de famille

Une langue porte jusqu'à trois rattachements, dans trois colonnes distinctes,
chacune avec sa source. **Aucune n'écrase les autres.**

| Colonne                                    | Contenu                                                      | Source                                  |
| :----------------------------------------- | :----------------------------------------------------------- | :-------------------------------------- |
| `famille` + `classification`               | unité de premier niveau et chemin généalogique complet       | Glottolog 5.2, par le code ISO 639-3    |
| `famille_auteur` + `famille_auteur_source` | phylum tel que le donnent les sources internes du projet     | Harane (2025) ; Ethnologue, fiche Tchad |
| `famille_fichier`                          | étiquette portée par l'atlas reçu (« Tchadique », « Sara »…) | Atlas linguistique du Tchad, juin 2026  |

La page pays d'Ethnologue est derrière un abonnement : son contenu n'a pas pu
être relevé langue par langue. Glottolog indexe les mêmes codes ISO 639-3 et
publie sa classification en accès libre, donc vérifiable. Les deux classements
diffèrent : Glottolog ne reconnaît pas le **nilo-saharien** comme unité et le
découpe en soudanique central, saharien, maban, tama, daju et fur.

`scripts/build_merge.py` — conservé hors du dépôt, dans le dossier de travail
`atlas/` — est **idempotent** : relancé sur son propre résultat, il repart de
`famille_auteur` et non de `famille`, qu'il réécrit. Une relance ne perd donc
jamais l'étiquette d'origine.

## L'atlas reçu : ce qui a été vérifié

Les 144 lignes de `data/atlas_langues_tchad.csv` ont été confrontées au
registre **ISO 639-3** de SIL International et à **Glottolog 5.2**. Sur
131 couples nom–code distincts, 71 se vérifient, 60 posent un problème :
31 conflits de code, 13 présences au Tchad non attestées, 6 codes inexistants,
6 doublons, 4 variétés sans code propre.

Trente et un codes désignent des langues sans rapport avec le Tchad — `biy`
est le birhor d'Inde, `grn` le guarani, `djr` le djambarrpuyngu d'Australie.
Un fichier réellement extrait d'Ethnologue ne pourrait pas présenter ces
écarts : **la provenance annoncée est à reprendre auprès de son auteur.**

Aucun code n'a été remplacé dans le fichier : la valeur reçue reste en
`iso_fichier`, la proposition en `iso_retenu`, le motif en `motif`. Les
tableaux publiés sur `langues.html#audit` sont générés depuis ces colonnes.

## Le catalogue suit Ethnologue

`data/ethnologue_tchad.csv` porte les **127 langues autochtones** relevées sur
la fiche pays. C'est cet inventaire qui décide : une entrée de l'atlas reçu
ne rejoint le catalogue que si son code résolu y figure. Les 12 autres
entrées du jeu de données — langue officielle, langues de commerce,
variétés sara sans code ISO — restent dans le CSV, comptent dans les volumes
de corpus publiés, mais ne s'affichent pas au catalogue.

La colonne « Famille » donne le **phylum tel qu'Ethnologue le publie** :
afro-asiatique 55, nilo-saharienne 46, niger-congo 23, isolat 1, langue des
signes 1, non classée 1 — soit 127, décompte vérifié à la construction. Deux
rattachements sont forcés dans `scripts/build_merge.py` (table
`PHYLUM_FORCE`) parce que Glottolog et Ethnologue divergent : `bso` (buso) et
`vkj` (kujarge). Le classement généalogique fin de Glottolog reste affiché au
survol.

## Les composants de mise en page

| Classe                   | Usage                                                                      |
| ------------------------ | -------------------------------------------------------------------------- |
| `.kn-programme`          | rangs éditoriaux numérotés — remplacent les anciennes cartes               |
| `.kn-niveaux`            | bande de décomptes séparés par des filets                                  |
| `.kn-etages`             | colonnes bordées comparables (défis, impacts)                              |
| `.kn-accordeon`          | `<details>` repliables, pour une liste longue                              |
| `.panel-tabset`          | onglets Quarto, restylés                                                   |
| `.kn-manifeste`          | grille typographique du manifeste                                          |
| `.kn-valeurs`            | étiquettes de valeurs et deux colonnes de texte                            |
| `.kn-team` / `.kn-fiche` | portraits et fiches `<dialog>` de l'équipe                                 |
| `.kn-hero`, `.kn-carte`  | hero de l'accueil et carte du Tchad animée                                 |
| `.kn-etat`               | les quatre indicateurs « répertoriée / documentée / corpus / modèle »      |
| `.kn-compo`              | composition par famille, barre proportionnelle et légende qui filtre       |
| `.kn-table`              | le catalogue : en-têtes triables, rangées empilées sur mobile              |
| `.kn-lfiche`             | fiche d'une langue — en fenêtre dans le catalogue, en page sous `langues/` |
| `.kn-ecoute`             | bande d'écoute : pastilles de langues, deux rangs                          |
| `.kn-detail`             | fiche `<dialog>` d'une langue du catalogue                                 |
| `.kn-valeurs`            | les quatre valeurs — tabset, onglets à gauche, panneau à droite            |
| `.kn-horizon`            | les trois perspectives à long terme                                        |
| `.kn-questions`          | questions directrices, en gros corps sérif                                 |
| `.kn-axes` / `.kn-axe`   | portefeuille d'axes de recherche, filtrable par état                       |
| `.kn-parcours`           | le programme en quatre temps, accueil                                      |
| `.kn-ressources`         | ressources disponibles, le volume en tête                                  |
| `.kn-domaines`           | les cinq domaines de recherche et leur état                                |
| `.kn-contrib`            | appel à contribution et profils attendus                                   |

**Blocs interactifs.** Trois composants ont un comportement, pas seulement
une mise en forme : les onglets de valeurs (`about.qmd`), les filtres et les
fiches dépliables de la page Recherche (`assets/js/recherche.js`) et la fiche
de langue du catalogue. Les deux autres sont câblés dans
`assets/js/kalam-na.js` et chacun porte un bloc `<noscript>` qui rétablit la
lecture complète quand JavaScript est absent — les onglets masqués
réapparaissent, la barre de filtre disparaît. Un onglet qui ne commute rien
est pire qu'un titre : vérifier le câblage après toute modification du
balisage, les identifiants `aria-controls` étant la seule liaison entre
l'onglet et son panneau.

**Piège récurrent.** Plusieurs de ces blocs stylent leurs paragraphes
(`.kn-manifeste p`, `.kn-etage p`). Une classe posée sur un `<p>` y est donc
*moins* spécifique que la règle du bloc : il faut écrire
`.kn-manifeste p.kn-manifeste__mot`, sans quoi la taille, la couleur ou le
`margin:auto` sont écrasés sans erreur visible.

## Pas de cartes, des rangs

Le site n'emploie aucune carte à bord et à fond. L'information qui s'y
prêtait est rendue par des **rangs éditoriaux** (`.kn-programme`) : un
numéro, un filet, un titre, un paragraphe, parfois un lien. Les décomptes
passent par une **bande de niveaux** (`.kn-niveaux`), séparée par des
filets verticaux. `scripts`… il n'y a rien à relancer : ce sont des
structures écrites directement dans les `.qmd`.

## La carte de l'accueil — ce qu'elle affirme, et ce qu'elle n'affirme pas

Le hero montre le Tchad dans une projection orthographique centrée sur le
pays, avec un graticule tous les 2°, sans globe de situation ni pays voisins. C'est
une vraie carte : le contour vient de **Natural Earth** (1:50m ; domaine public), extraits une fois
pour toutes dans `data/geo/` pour que le visuel se régénère sans réseau.

Les trois couleurs du drapeau sont posées en bandes verticales sur le
territoire, en trame de points, comme sur le drapeau lui-même. **Elles ne
représentent aucune donnée.**

Les **noms de langues** apparaissent à l'intérieur du contour, tour à tour,
à des emplacements libres tirés au hasard. **Leur position n'est pas
géographique** — le dossier du projet ne contient toujours aucune coordonnée
— et la légende sous la carte le dit en toutes lettres. Ne jamais remplacer
ce tirage par un placement « approximatif » au centre des provinces : ce
serait inventer une localisation. Une carte de répartition ne deviendra
possible qu'avec un jeu de points géoréférencés attribué, ou les polygones
d'enquête d'un atlas publié.

Coût : la carte pèse 51 Ko non compressés (environ 17 Ko servis), dessinée
une fois ; l'animation ne manipule que sept éléments à la fois, en opacité et
en translation, et s'arrête quand la carte sort de l'écran, quand l'onglet
est masqué, ou d'emblée si le système demande moins de mouvement.

Le tableau « Répartition par province » et la section « Pourquoi il n'y a pas
de carte » ont été retirés de la page Langues à la demande du projet : le
filtre par province du catalogue couvre le même besoin. Le script qui les
générait (`build_atlas.py`) et le bandeau défilant de l'accueil
(`build_defile.py`), remplacé par la carte, ont été retirés avec eux ; ils
restent dans l'archive v8.

## La bande d'écoute

Sur la page **Corpus**, sous « Échantillons sonores »,
`{{< include _includes/_ecoute.qmd >}}` pose deux rangs de pastilles qui
défilent lentement en sens inverse — une pastille par langue de
l'inventaire, les jouables en premier. Elle a d'abord figuré sur l'accueil ;
elle en a été retirée, l'accueil n'étant pas le bon endroit pour un
inventaire dont 125 entrées sur 128 sont vides. Les trois enregistrements
restent accessibles ici et sur leurs fiches de langue.

Deux états, et **aucun faux signal** :

- une langue dont un enregistrement existe (`echantillon_fichier` dans le
  CSV **et** `assets/img/onde-<slug>.svg` présent) donne un
  `<button class="is-jouable">` portant sa véritable forme d'onde ;
- toutes les autres donnent un `<span class="is-attente">` avec un simple
  filet pointillé. Pas d'onde dessinée pour une langue sans son.

**Le défilement s'arrête à la première approche et ne repart pas**
(`arrime()` dans `assets/js/ecoute.js`, classe `est-arrimee` sur la bande).
C'est voulu : une cible qui bouge est impossible à cliquer — Playwright
n'y arrivait pas non plus, ce qui a confirmé le défaut. L'animation est
figée en relevant le `transform` courant de chaque piste, pour que rien ne
saute. Un seul `<audio>` sert toute la bande ; un second clic arrête la
lecture ; les copies de piste dupliquées pour la boucle sont
`aria-hidden` et retirées du parcours clavier.

Le projet complète ensuite langue par langue : déposer le `.wav` dans
`images/`, le déclarer dans le CSV, relancer `build_assets.py` puis
`build_ecoute.py`. La pastille passe d'elle-même en jouable.

## Système éditorial (novembre 2026)

L'accueil, « À propos », les pages du menu Recherche et la page Ressources
partagent un même vocabulaire (section 38 de la feuille de style) :

| Classe                                      | Rôle                                                                                                     |
| ------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| `.kn-bande`, `.kn-panneau`, `.kn-encart`    | fonds anthracite : indicateurs, appel à contribution, encart de fin de page                              |
| `.kn-chiffres` (remplace `.kn-indicateurs`) | un titre, puis quatre cartes : grand chiffre, mosaïque, intitulé court                                   |
| `.kn-etapes` (`--detail`, `--six`)          | progression horizontale à repères ronds : démarche, méthodologie, chaîne de traitement                   |
| `.kn-fonds`                                 | ressources : une pièce maîtresse et trois lignes                                                         |
| `.kn-champs`, `.kn-statut`                  | domaines de recherche ; statut = un mot et une pastille (pleine : acquis, à demi : engagé, vide : prévu) |
| `.kn-icones`, `.kn-suite`                   | liste Markdown à icônes ; liens « pour aller plus loin » en lignes à flèche                              |

La palette est décrite plus bas (« Identité visuelle »). Les icônes sont les **Bootstrap Icons** livrées avec Quarto : rien
à installer. Dans le Markdown, une icône s'écrit `[]{.bi .bi-mic}` ; en tête
d'un titre (`## []{.bi .bi-mic} Titre`), elle est masquée dans le sommaire.

La section « Travaux publiés » a été retirée de l'accueil à la demande du
projet ; les travaux restent accessibles par l'onglet Blog.

### La carte, version de novembre 2026

À la demande du projet, la carte ne montre plus que le Tchad : ni globe de
situation, ni pays voisins, ni visages, ni étiquettes de graticule, ni légende.
Restent le contour, les trois couleurs du drapeau en trames de points et de
graines, et les noms de langues animés par `hero.js`. `build_hero.py` ne
traite plus aucune illustration ; `images/visages/` a été supprimé.

**À savoir :** la légende qui précisait que la position des noms est
décorative a été retirée avec le reste. Les noms ne localisent pas les
langues ; le catalogue ne contient aucune coordonnée.

### Ce qui a été retiré de l'affichage (et où cela reste)

| Retiré                                                                                                                      | Les données restent dans                                                        |
| --------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| bloc « Sources » des fiches de langue (Ethnologue, Atlas, Glottolog) et mention « selon l'atlas »                           | `data/langues_tchad.csv`, colonnes `*_source` — rien n'est supprimé des données |
| section « Sources et données » de la page Langues                                                                           | la liste des fichiers CSV est sur `corpus.html#catalogue`                       |
| bandeau d'indicateurs de la page Langues, manifeste et perspectives d'« À propos », surtitres et accès rapides de l'accueil | — (texte d'habillage)                                                           |

## La page Recherche — une seule page, pilotée par des données

« Recherche » est un **lien simple** dans le menu, sans sous-menu. La page
(`recherche.qmd`) se déroule en huit temps :

| Temps                  | Ce qu'on y voit                                                                            | D'où il vient                                       |
| ---------------------- | ------------------------------------------------------------------------------------------ | --------------------------------------------------- |
| 1. Notre science       | titre, mission, et le **nuage des 127 langues** sur une trame qui réagit au pointeur       | `scripts/build_nuage.py` → `_includes/_nuage.qmd`   |
| 2. Les voix            | trois extraits **réels** du corpus : spectrogramme, lecture audio, transcription, chiffres | `scripts/build_mosaique.py` → `_includes/_voix.qmd` |
| 3. La démarche         | deux panneaux, « Aujourd'hui » et « Avec Kalam-na »                                        | écrit dans `recherche.qmd`                          |
| 4. Axes de recherche   | une grille de quatre cellules, chacune avec ses projets                                    | `data/recherche.yml`                                |
| 5. Projets et travaux  | une ligne par projet : l'essentiel, un encadré de données, le détail à déplier             | `data/recherche.yml`                                |
| 6. Au cœur des travaux | les documents réellement publiés, en cartes                                                | `data/recherche.yml`                                |
| 7. Données ouvertes    | deux liens : dépôt GitHub, catalogue CSV                                                   | écrit dans `recherche.qmd`                          |
| 8. Rejoignez-nous      | l'appel aux linguistes, chercheurs, ingénieurs                                             | écrit dans `recherche.qmd`                          |

L'organisation s'inspire des pages de recherche de laboratoires d'IA (grand
titre et visualisation en ouverture, grille de domaines, cartes d'articles,
bande d'appel). Les textes, les données et les dessins sont ceux du projet.

### Le nuage des 127 langues

Un point par langue du catalogue, groupé par famille puis par branche
(classification Glottolog du catalogue). Les neuf langues documentées par le
projet présentes dans l'inventaire sont plus grosses et cerclées. Au survol :
nom, code ISO, branche ; au clic : la fiche de la langue.

**Ce que le nuage affirme** : l'appartenance de chaque langue à sa famille et
à sa branche. **Ce qu'il n'affirme pas** : la position d'un point dans son
groupe ne signifie rien — c'est une spirale, choisie pour la lisibilité. La
légende le dit. À régénérer quand le catalogue change.

### L'encadré de données d'un projet

Champ `widget` du projet, dans `data/recherche.yml`. Il accepte, au choix :
`titre`, `chiffre` + `unite`, `barres` (nom, valeur), `parts` (nom, valeur),
`etapes`, `lignes` (label, puces). **N'y mettre que des valeurs réelles** :
les barres du corpus sont les 16 comptes de segments du CSV (leur somme fait
bien 58 647), celles du corpus de traduction les 16 comptes de lignes (72 314) ; l'ASR affiche « WER non mesuré », pas une barre vide.

### Ajouter un projet

Ouvrir `data/recherche.yml`, copier un bloc `type: projet`, le remplir, puis
`quarto render`. **Rien d'autre à modifier** : la fiche apparaît, le compteur
de son axe et les filtres se mettent à jour. Aucun script Python n'intervient
— ce sont des *listings* Quarto avec trois gabarits
(`_includes/recherche-axes.ejs`, `-projets.ejs`, `-contributions.ejs`).

Champs d'un projet : `id` (sert d'ancre : `recherche.html#id`), `title`,
`axes` (un ou plusieurs parmi `parole`, `traduction`, `nlp`, `ressources`),
`etat`, `question`, `objectif`, `approche`, `avancement`, `resultats`, et
`liens` (chacun avec `genre`, `texte`, `url`). Un champ absent n'est pas
affiché. Les valeurs sont du **texte brut** : Quarto les échappe, le HTML et
le Markdown n'y sont pas interprétés.

### Les états, et la règle qui va avec

| `etat`            | Affiché              | Sens                                                         |
| ----------------- | -------------------- | ------------------------------------------------------------ |
| `en-cours`        | En cours             | travail engagé, aucun résultat mesuré                        |
| `experimentation` | Expérimentation      | essai mené et décrit par le projet, non évalué par des tiers |
| `realise`         | Ressource constituée | corpus ou jeu de données existant et documenté               |
| `valide`          | Résultat validé      | évalué par des tiers — **aucun à ce jour**                   |

**Un projet n'est jamais présenté comme un résultat publié.** `resultats` ne
contient que ce qui existe ; quand rien n'est mesuré, la fiche le dit
(« Aucun à ce jour »). `valide` ne s'emploie qu'avec une évaluation externe.

### Les contributions

Un bloc `type: contribution` par document **réellement publié** : pas de
titre annoncé, pas de DOI ni de lien provisoire. Champs : `title`, `genre`,
`auteurs`, `jour` (AAAA-MM-JJ), `resume`, `url`, et au besoin `pdf`, `code`,
`donnees`, `mention`, `projets`. Si le fichier ne contient aucune
contribution, **la section D disparaît d'elle-même**. Le chapô de la section
(« Aucun n'a encore de DOI… ») est le bloc `type: texte` d'identifiant
`contributions-chapo` : à réécrire le jour où un article est accepté.

### Ce que sont devenues les anciennes pages

| Ancienne page                                      | Devenir                                                                                                                                                                             |
| -------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Axes scientifiques (`recherche.html`)              | devient la page Recherche ; les huit anciens « travaux » sont répartis entre les fiches de projet et la ligne « Prévu » de chaque axe                                               |
| Projets de recherche (`projets.html`)              | fondue dans la section C ; l'adresse **redirige** vers `recherche.html`                                                                                                             |
| Résultats scientifiques (`resultats.html`)         | articles → section D ; résultats et constats de terrain → champ `resultats` des fiches ; l'adresse **redirige**                                                                     |
| Méthodes et modèles (`modelisation_language.html`) | conservée telle quelle, à son adresse historique, comme **note de méthode** : hors menu, liée depuis la fiche « Reconnaissance automatique de la parole sara », l'axe 03 et le Blog |

Les redirections sont les `aliases` déclarés en tête de `recherche.qmd`.

### Comportement

`assets/js/recherche.js` ajoute la trame du hero, la formation du nuage et
ses info-bulles, le filtre par axe, le dépliage des fiches, le défilement des
cartes et l'apparition des blocs. `assets/js/voix.js` (partagé avec
l'accueil) gère la bande des voix et la lecture audio. **Sans JavaScript,
tout est lisible** : nuage fixe, fiches dépliées, premier extrait affiché ;
avec « moins de mouvement » demandé au système, rien ne s'anime.
Un lien `recherche.html#asr-sara` ouvre directement la fiche.

Les intitulés des quatre axes sont en anglais, comme le projet les a
formulés ; l'accueil reprend les mêmes.

## La mosaïque — portraits, pictogrammes, panorama

Le site n'a pas encore de photographies de terrain faites avec l'accord des
personnes. Plutôt que d'emprunter des images, il **dessine les siennes**,
case par case, dans un style assumé : des carrés, comme un tissage. Tout sort
de `scripts/build_mosaique.py`.

| Élément              | Où il apparaît                                                                                   | Nature                                                                                                                                                                                                                                        |
| -------------------- | ------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| quatorze portraits   | bande des voix (Recherche, accueil), « D'autres voix du Tchad » (portraits 7 à 14), pied de page | **illustrations** : ils ne représentent aucune personne réelle ; vêtements et coiffures évoquent des régions sans prétendre à l'exactitude ethnographique                                                                                     |
| pictogrammes         | axes de recherche, données ouvertes, pied de page                                                | dessins                                                                                                                                                                                                                                       |
| trois couvertures    | cartes « Au cœur des travaux »                                                                   | la première est le spectrogramme ngambay réduit en mosaïque ; la troisième reprend l'exemple de découpage de l'article sur la tokenisation                                                                                                    |
| trois spectrogrammes | bande des voix                                                                                   | **réels** : calculés depuis `images/*.wav`, de 0 à 8 kHz                                                                                                                                                                                      |
| panorama du Tchad    | pied de toutes les pages                                                                         | illustration : Tibesti, arche de l'Ennedi, Sahel, lac Tchad, N'Djamena, le Sud, avec sous chaque paysage les noms des **23 provinces** (sans séparateur entre les noms). Ce n'est pas une carte : distances et proportions ne signifient rien |

**La légende sous la bande des voix dit que les portraits sont des
illustrations.** Elle doit rester tant que c'est vrai.

### Passer aux photographies

Dans `scripts/build_mosaique.py`, table `VOIX` : ajouter
`photo="images/terrain/fichier.jpg"` à la ligne voulue, relancer le script,
puis corriger la légende dans `recherche.qmd` et `index.qmd`. **Seulement
avec l'accord écrit de la personne photographiée** — c'est le protocole de
`communaute.qmd`. Une photographie prise sur le web n'a pas sa place ici.

### La bande des voix

Trois panneaux, un par extrait. Le panneau actif s'élargit (survol, clic ou
tabulation) ; son bouton joue l'enregistrement, une tête de lecture parcourt
le spectrogramme. Sur téléphone, les panneaux défilent horizontalement. La
transcription du bebote, ré-encodée en Unicode par le projet en novembre
2026, est affichée comme les deux autres.

### Le pied de page

Sur toutes les pages : le panorama, puis le nom du projet en très grand,
entouré de portraits et de pictogrammes qui flottent. Le pied est sombre dans
les deux thèmes (le panorama est une scène de crépuscule aux couleurs fixes).
Gabarit : `_includes/_footer.template.html`, puis `build_includes.py`.

### L'accueil

Cinq temps : le hero et sa carte, les chiffres, les voix (la bande des trois
extraits, puis « D'autres voix du Tchad »), les quatre étapes, l'appel à
contribuer.

**Les chiffres** (« Répertoriée n'est pas documentée ») — un titre, puis
quatre cartes : le chiffre en grand, une mosaïque d'une case par langue,
l'intitulé. Générés par `scripts/build_chiffres.py` ; les chiffres montent
une fois à l'arrivée (`[data-compte]`, `assets/js/sections.js`), sauf en
mouvement réduit. Le troisième bloc affiche **16 langues sara étudiées**
(source : `posts/langues_sara.qmd`), dont 12 cases pleines pour celles qui
ont un corpus audio : les fichiers de données ne contiennent d'enregistrements
que pour ces douze-là, et le texte de la carte le dit.

**Les quatre étapes** — une liste en accordéon à gauche, un schéma à droite :
quatre niveaux empilés, le niveau de l'étape ouverte en vert, ceux du dessous
pleins, ceux du dessus en attente. L'étape avance seule toutes les six
secondes tant qu'on n'y touche pas (un trait de progression le montre), et
s'arrête au premier clic. Balisage : `[data-ordre]`, `[data-ordre-etape]`,
`[data-ordre-niveau]`. Sans JavaScript, les quatre textes sont affichés.

Retirés de l'accueil : la section « Quatre axes de recherche » (elle doublait
la page Recherche) et le bloc des ressources (chiffres du corpus, corpus
textuels, alphabets, fichiers de données) — ces chiffres restent sur
`corpus.html` et, en une ligne, sous chaque étape.

## Corpus sara : seize langues (novembre 2026)

Le décompte du corpus de novembre 2026 couvre les **seize** langues sara de
l'étude, toutes avec un corpus audio et un corpus de traduction. Les chiffres
sont dans `data/langues_tchad.csv` (colonnes `nb_audios`, `duree_min`,
`lignes_traduction`) et nulle part ailleurs à la main : accueil, Ressources,
fiches, nuage, bande d'écoute et couverture du corpus en sont tirés par les
scripts. Seuls les textes rédigés (articles, `data/recherche.yml`, diapositives)
citent les totaux en toutes lettres et sont à reprendre si le corpus change.

| Total                                               | Valeur                              |
| --------------------------------------------------- | ----------------------------------- |
| langues sara au corpus                              | 16                                  |
| segments audio                                      | 58 647                              |
| durée                                               | 2 117,45 min, soit 35 h 17 min 27 s |
| lignes de traduction (français et anglais → langue) | 72 314                              |

Provenance et changements par rapport à l'étude de mars 2025 (12 langues,
37 392 segments, 1 142,4 min) — l'ancien tableau reste lisible, replié, dans
`posts/langues_sara.qmd` :

- **quatre langues ajoutées** au corpus : bagirmi (5 521 segments), kulfa
  (2 395), mbay (11 645), nangnda (1 694) ; fiches créées ;
- **cinq durées différentes** de celles de 2025 (segments inchangés) :
  gulay 117,05 → 120,80 min ; kaba 70,99 → 83,57 ; kabana 146,11 → 239,92 ;
  ngam 24,18 → 103,35 ; sar 109,98 → 233,30. Les valeurs retenues sont celles
  du décompte de 2026 ;
- **« Bebiondo (Nangnda) » = bedjond [bjv]** : la variété que l'article de
  2025 nommait sans code est celle que le projet collecte sous les noms
  Nangnda et Bediondo. Les deux lignes du CSV ont été fusionnées en
  « Nangnda (Bediondo) » [bjv], avec la mention de l'ancien nom dans
  `arbitrage` ; le jeu de travail passe de 139 à 138 entrées. Le sar garde
  [mwm] ; la note qui lui attribuait [bjv] est conservée comme historique ;
- la transcription bebote, ré-encodée en Unicode par le projet, remplace
  partout la forme héritée, citée une fois dans l'article d'étude.

## « D'autres voix du Tchad » (accueil)

Sous la bande des trois extraits, une rangée de huit visages, un par
langue, du nord au sud : tedaga (Tibesti), zaghawa (Wadi Fira), maba
(Ouaddaï), kanembu (Kanem), buduma (Lac), arabe tchadien (N'Djamena),
dangaléat (Guéra), masana (Mayo-Kebbi Est). Un clic joue l'extrait : la
bouche du portrait parle, un anneau respire ; un seul son à la fois sur la
page (la bande et la rangée se coupent l'une l'autre). Le nom mène à la fiche
de la langue dans le catalogue.

**Les sons actuels sont provisoires** : un motif de trois notes, différent
pour chaque visage, qui n'imite aucune langue. Chaque visage porte le badge
« Son provisoire » et une note sous la rangée l'explique.

Remplacer un son par un vrai enregistrement :

1. déposer le fichier dans `assets/audio/voix/` (MP3, M4A, OGG ou WAV ;
   court, 2 à 6 secondes, quelques centaines de Ko au plus) ;
2. dans `data/voix_regions.csv`, sur la ligne de la langue : nom du fichier
   dans `audio`, `non` dans `provisoire`, et si possible `transcription` et
   `traduction` ;
3. `python3 scripts/build_voix_regions.py` (l'Action le relance de toute
   façon), puis envoyer sur `main`.

Ajouter une langue = ajouter une ligne (un des quatorze portraits, ou un
nouveau dans la table `PORTRAITS` de `build_mosaique.py`). Quand plus aucun
son n'est provisoire, la note sous la rangée change d'elle-même.

## Retiré du site à la demande du projet (novembre 2026)

- **L'adresse de courriel** : plus aucune adresse n'est écrite sur le site.
  Les boutons qui ouvraient un courriel mènent à la page Communauté ; celle-ci
  renvoie vers les *issues* du dépôt du corpus.
- **La page de licence** (`license.qmd`) : supprimée, ainsi que tous les liens
  qui y menaient. Les mentions « MIT et Apache 2.0 » restent là où elles
  décrivent l'intention du projet.
- **Sur la page Ressources** : les notes « Provenance » et « État de
  publication » du corpus audio, et l'entrée `atlas_langues_tchad.csv` de la
  liste des fichiers.
- **Les deux fichiers de l'atlas** (`data/atlas_langues_tchad.csv`,
  `data/atlas_source_brut.csv`) ne sont plus mis en ligne : ils sont exclus
  des ressources dans `_quarto.yml`. Ils restent dans `data/`, où les scripts
  de fusion les lisent ; pour les retirer aussi du dépôt, il suffit de les
  supprimer — le site ne les utilise pas.

## Déploiement

Le site est publié par **GitHub Pages**, depuis le dépôt
`Chad-AI-Network/chadian-kalamna-project`, par une **GitHub Action**
(`.github/workflows/publish.yml`). Chaque envoi sur `main` : régénération des
fichiers dérivés, `quarto render`, publication du dossier `docs/` rendu. Le
dossier `docs/` n'est donc **pas** versionné (il est dans `.gitignore`).

Une seule fois, dans le dépôt : *Settings → Pages → Build and deployment →
Source* : **GitHub Actions**.

Publier une modification :

```bash
git add -A
git commit -m "Mise à jour du site"
git push origin main
```

Le suivi se fait dans l'onglet *Actions* ; l'adresse apparaît dans
*Settings → Pages*.

### Nom de domaine

1. Chez le registraire du domaine, créer les enregistrements DNS :
   - domaine nu (`exemple.org`) : quatre enregistrements **A** vers
     `185.199.108.153`, `185.199.109.153`, `185.199.110.153`,
     `185.199.111.153` (et, si possible, quatre **AAAA** vers
     `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`,
     `2606:50c0:8003::153`) ;
   - sous-domaine `www` : un **CNAME** vers `chad-ai-network.github.io`.
2. Dans *Settings → Pages → Custom domain*, saisir le domaine, enregistrer,
   attendre la vérification, puis cocher **Enforce HTTPS** (le certificat
   peut prendre jusqu'à une journée). Avec une publication par Action, aucun
   fichier `CNAME` n'est nécessaire dans le dépôt.
3. Dans `_quarto.yml`, remplacer `site-url` par l'adresse du domaine
   (`https://exemple.org/`), lancer `python3 scripts/build_includes.py`, puis
   envoyer sur `main`. `site-url` sert au plan du site, au flux RSS, aux
   aperçus de partage et aux données structurées.

Conseillé : vérifier le domaine au niveau de l'organisation
(*Organization settings → Pages → Add a domain*), pour qu'aucun autre dépôt
ne puisse le revendiquer.

## Projet, Équipe, Blog (novembre 2026)

Les trois pages partagent l'ouverture de la page Recherche — bandeau
anthracite, trame de cases, grand titre (`.kn-phero`, section 44 de la feuille
de style) — et les pictogrammes de la mosaïque posés sur une tuile sombre
(`.kn-pix`).

**Projet** (`about.qmd`) — tout le texte d'origine est conservé, la mise en
page change :

| Temps                     | Présentation                                                                                                                       |
| ------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| Ouverture                 | titre, première phrase, drapeau du Tchad en mosaïque qui ondule (`build_mosaique.py` → `drapeau.svg`)                              |
| Le constat                | la phrase en grand, les trois chiffres du texte (123, 31, 4), la note Ethnologue ; puis les trois disciplines reliées à Kalam-na   |
| Contexte et justification | quatre cases ; sur grand écran, la case survolée ou atteinte au clavier révèle son texte, ailleurs les quatre textes sont affichés |
| Objectifs                 | neuf cartes sur papier quadrillé ; sur téléphone elles défilent de côté                                                            |
| Méthodologie              | quatre étapes sur bande sombre                                                                                                     |
| Impact                    | trois colonnes à filets                                                                                                            |
| Nos valeurs               | onglets verticaux, inchangés                                                                                                       |
| Perspectives              | conclusion centrée, deux boutons                                                                                                   |

Les ancres d'origine sont conservées (`#valeurs`, `#perspectives`,
`#les-objectifs-du-projet`, `#méthodologie`…).

**Équipe** (`equipe.qmd`) — les personnes viennent de `data/equipe.csv`.
Une ligne = une vignette : photo, nom, poste, alignées par trois. Un clic
ouvre la fiche (biographie, liens). Pour ajouter quelqu'un : une ligne dans le
CSV, sa photo dans `images/equipe/<id>.jpg` (ou un chemin dans la colonne
`photo`), et c'est tout — `build_equipe.py` est relancé à chaque publication.

Deux lignes n'ont pas encore de nom : la vignette affiche alors le **poste**
et « Nom à venir », et la fiche présente la colonne `bio` comme la mission du
poste. Les postes proposés — *Responsable linguistique*, *Ingénieur parole et
TAL* — et leurs missions reprennent les profils de « Rejoindre le programme » ;
ils se changent dans le CSV. Dès que la colonne `nom` est remplie, la vignette
redevient celle d'une personne. La photo du fondateur est
`images/AbdelazizHaraneprofil.png`, déjà publiée comme photo d'auteur.

**Blog** (`blog.qmd`) — une liste Quarto sur `posts/`, rendue par
`_includes/blog-cartes.ejs`. Ajouter un article = ajouter un `.qmd` dans
`posts/` ; le champ facultatif `couverture:` de son en-tête donne l'image de
la carte (chemin depuis la racine ; à défaut, une couverture par défaut).

- **Recherche** : le champ filtre sur le titre, le résumé, les catégories et
  l'auteur, puis sur le texte intégral des articles (lu dans `search.json`,
  que Quarto écrit à chaque rendu). Accents et majuscules sont ignorés.
- **Catégories** : une puce par catégorie ; `blog.html#category=TAL`, émis
  par l'en-tête des articles, applique le filtre.
- **Pages** : quatre cartes par page (`PAR_PAGE` dans le gabarit), plus
  l'article le plus récent mis en avant sur la première. Les flèches et les
  numéros n'apparaissent que s'il y a plus d'une page ; au-delà de sept pages
  les numéros intermédiaires sont remplacés par « … ».
- Sans JavaScript, tous les articles sont affichés à la suite.

Ont été retirés à la demande du projet : la phrase sur la traduction et le
RSS, l'encadré « État de diffusion », les sections « Comment citer » et « Ce
qui manquerait pour une diffusion académique ».

**Quatre articles ajoutés en novembre 2026 sont des brouillons** — catalogue,
état du corpus, ton et reconnaissance vocale, écriture du ngambay et du sar.
Ils ne contiennent que ce que le site publie déjà (pages Ressources et
Recherche, note de méthode, étude de mars 2025, fichiers de données), sont
signés « Équipe Kalam-na » et portent un commentaire `# BROUILLON` en tête :
**à relire, corriger et signer avant publication.**

**Pages d'article** (`posts/_metadata.yml`, section 50 de la feuille de
style) — le bandeau de titre de Quarto (`title-block-banner`) est habillé
comme les autres ouvertures : fond anthracite, trame, lien de retour vers le
Blog, catégories en puces, auteur et date. Un trait vert en haut de l'écran
suit la progression de lecture. « Lire aussi » — trois autres articles — est
une liste Quarto déclarée dans `posts/_metadata.yml` et ajoutée
automatiquement à la fin de chaque article (`_includes/lire-aussi.ejs`).
Un article peut ouvrir sur un encadré « En bref » (`::: {.kn-bref}`) et citer
un extrait sonore (`<figure class="kn-extrait">`). La note de méthode
(`modelisation_language.qmd`) porte le même habillage.

> Ne pas rendre un article seul (`quarto render posts/x.qmd`) : hors rendu
> du projet, Quarto ignore `freeze: true` et tente de ré-exécuter le code de
> l'article. Toujours `quarto render` à la racine.

**Ressources** (`corpus.qmd`) — un inventaire. L'ouverture porte les quatre
chiffres ; six tuiles donnent l'état de chaque famille de ressources
(constitué en orange, publié en vert, pas encore en gris) et mènent à sa
section ; le tableau du corpus audio garde ses chiffres et gagne une barre
par ligne ; les quatre CSV ont chacun un bouton de téléchargement ; « Ce qui
n'est pas encore disponible » est une bande sombre. Tout le texte et toutes
les ancres d'origine sont conservés (`#audio`, `#texte`, `#echantillons`,
`#lexique`, `#catalogue`, `#manquant`).

`assets/js/sections.js`, chargé par le pied de page sur toutes les pages,
porte les comportements communs : apparition au défilement, trame, cartes
défilantes, filtre du blog, compteurs, étapes en accordéon.

## Le menu

« À propos » (Project, Team) est le seul menu déroulant ; toutes les
autres entrées sont des liens simples. Sous 992 px, la barre se
replie en une liste pleine largeur : entrées séparées d'un filet, sous-menu
« À propos » déplié sur place, les trois icônes sur une seule rangée
(section 40 de la feuille de style).

## Les gouttelettes du hero de l'accueil

`assets/js/gouttes.js` dessine, dans un `<canvas>` décoratif, des gouttes qui
descendent, s'estompent et laissent une onde. Celles qui passent au-dessus de
la carte **se posent à l'intérieur du contour du Tchad** : le tracé réel du
pays sert de cible. Couleurs lues dans les variables CSS (vert, orange, gris),
donc justes dans les deux thèmes.

- Ordre des couches : carte, gouttes, puis texte, boutons et noms de langues.
  Les gouttes ne passent jamais devant ce qui se lit ou se clique.
- Atténuées à 30 % derrière le texte (masque CSS, section 42).
- La boucle s'arrête quand le hero sort de l'écran ou que l'onglet est masqué.
- Avec « moins de mouvement », le canvas n'est ni affiché ni dessiné.
- Réglages en tête de `nouvelle()` et `peupler()` : nombre, vitesse, opacité.

## Identité visuelle

La palette retenue par le projet tient en quatre couleurs :

| Couleur              | Variable                  | Emploi                                     |
| -------------------- | ------------------------- | ------------------------------------------ |
| anthracite `#211f1e` | `--kn-ink`, `--kn-marine` | texte, bandes sombres                      |
| vert `#0fb96f`       | `--kn-vert`               | boutons, repères, liens sur fond sombre    |
| orange `#f8a959`     | `--kn-orange`             | signal : statut « engagé », valeurs nulles |
| gris clair `#d5d6df` | `--kn-rule`               | filets, texte secondaire sur fond sombre   |

Le vert `#0fb96f` est trop clair pour du texte sur fond blanc (2,6:1). Les
liens et le texte vert utilisent donc une déclinaison foncée, `#0a7446`
(`--kn-accent`) ; en thème sombre, `#25c781`. Les boutons verts portent un
texte anthracite. Les couleurs du drapeau n'apparaissent plus que dans la
carte de l'accueil ; le filet tricolore de l'en-tête et du pied a été retiré.

Chaque couleur de texte a été vérifiée par le calcul, dans les deux thèmes,
contre chacun des trois fonds : aucune n'est sous 4,5:1.

## Règle typographique

Trois familles, trois emplois, et pas d'exception de confort :

| Famille                | Emploi                                                              |
| ---------------------- | ------------------------------------------------------------------- |
| **Newsreader** (sérif) | titres de section, titres de bloc, chiffres mis en avant, accroches |
| **Inter** (sans-serif) | tout texte courant, libellés d'interface, liens                     |
| **JetBrains Mono**     | numéros d'étape, codes ISO, compteurs, métadonnées — rien d'autre   |

Le monospace n'est pas une texture décorative. Il a été retiré de deux
endroits où il servait de style plutôt que de fonction : les paragraphes du
bloc de valeurs, et le texte d'accompagnement du manifeste, qui était en
outre capitalisé. Sur une page institutionnelle, un paragraphe entier en
chasse fixe se lit mal et donne au propos un air de sortie de terminal.

Les titres des panneaux de valeurs sont en sérif, non capitalisés : un
titre en capitales d'Inter y entrait en concurrence avec le `.kn-h2` de la
section juste au-dessus.

## L'en-tête

La signature : le nom seul, **sans icône**, dessiné en pixels et en deux
couleurs — « Kalam » dans la couleur du texte, « -na » en orange — et dessous,
en petit, « by Chad AI Network ».

Les lettres sont tracées case par case dans `scripts/build_marque.py` (fûts
de deux cases, traverses d'une case), dans l'esprit des pictogrammes en
mosaïque. Le script écrit deux fichiers : `assets/img/logo-kalam-na-encre.svg`
pour fond clair et `logo-kalam-na-clair.svg` pour fond sombre ; l'en-tête
charge l'un ou l'autre selon le thème, le pied de page (toujours sombre)
utilise le second. L'icône d'onglet (`assets/img/favicon.svg`) reprend
l'initiale et le trait d'union.

Le titre du site reste écrit dans la page — c'est lui que lisent les lecteurs
d'écran et les moteurs de recherche ; le dessin le remplace à l'affichage
(section 4 de la feuille de style). Il s'affiche à 27 px de haut, 18 px sur
téléphone : des multiples de 9, pour que chaque case tombe sur des pixels
entiers. Les anciens logotypes en image (`assets/img/logo-kalam-na.png`,
`logo-kalam-na-complet.png`) restent dans le dépôt mais ne sont plus utilisés.

Barre pleine largeur, non arrondie, collée en haut (`position: fixed` posée
par Quarto, compensée par un `padding` sur `<body>` — ne pas la repasser en
`sticky`, le padding deviendrait un vide au-dessus de la barre).

La recherche de site est **désactivée** (`search: false`). Conséquence à
connaître : Quarto n'émet alors plus la balise `<meta name="quarto:offset">`,
dont `quarto.js` se sert pour retrouver `listings.json` depuis une
sous-page. `_includes/head-sub.html` la fournit à la place, et les
`_metadata.yml` de `posts/` et `langues/` l'incluent. Sans elle, les pages
d'articles affichent une 404 en console.

La bascule clair/sombre et le sélecteur de langue sont placés dans
`.quarto-navbar-tools`, hors du menu repliable : ils restent donc visibles
sur téléphone. L'icône de la bascule est redessinée en CSS (lune / soleil
en `mask`), celle de Quarto étant à couleur figée et illisible sur l'un des
deux thèmes.

## Multilingue — traduction automatique

Le site est rédigé en **français** et traduit **à la volée** vers l'anglais,
l'arabe et l'espagnol. Il n'y a aucune version traduite à maintenir : un
article écrit aujourd'hui est traduisible immédiatement, sans intervention.

- **Le service n'est chargé que si une traduction est demandée.** Un visiteur
  qui lit en français ne fait aucune requête vers Google.
- Le sélecteur de la barre de navigation écrit le cookie **`googtrans`**
  puis recharge la page. Le choix est aussi mémorisé en `localStorage`, qui
  sert à l'étiquette du bouton.

  **C'est le point à ne pas « simplifier ».** Le widget Google expose un
  `<select>` que l'on est tenté de piloter directement, et c'est ce que
  faisait la première version. Mais remettre ce `<select>` à vide **ne
  ramène pas** la page au français : la limite est connue, et elle rendait
  le retour à la langue source impossible — on partait en anglais sans
  pouvoir revenir. Le cookie est le seul levier qui fonctionne dans les
  deux sens. Il est effacé sur toutes les portées plausibles (hôte exact et
  domaine racine) avant d'être réécrit, Google le posant tantôt sur l'une,
  tantôt sur l'autre.

  Le rechargement n'est pas un pis-aller : c'est le seul moment où le widget
  relit le cookie. Il a un effet secondaire heureux — la page arrive déjà
  traduite, au lieu de s'afficher en français puis de basculer.

  Le pilotage du `<select>` subsiste en filet de sécurité, pour le cas où le
  cookie est refusé (navigation privée stricte, politique de cookies tierce).
- Le sens d'écriture ne bascule que lorsque Google **a effectivement traduit**
  la page — signalé par la classe `translated-ltr` / `translated-rtl` sur
  `<html>`. Sans ce garde-fou, une page restée en français s'afficherait de
  droite à gauche au seul motif que l'arabe a été demandé.
- L'arabe bascule le document en RTL et en IBM Plex Sans Arabic.
- **Les données linguistiques tchadiennes sont soustraites à la traduction.**
  Transcriptions, alphabets, codes ISO, noms de langues, noms de modèles et
  blocs de code portent `translate="no"` : un traducteur automatique rendrait
  « Sar » par « Sarre » et « ton » par « your ». La liste des sélecteurs
  protégés est en tête de `assets/js/kalam-na.js`.
- Le catalogue des langues est inséré par JavaScript : il émet l'événement
  `kn:contenu-rendu`, qui déclenche la protection des termes et la
  retraduction du contenu nouvellement affiché.

Deux limites à connaître :

1. **Une page traduite à la volée n'est pas indexée** par les moteurs de
   recherche. Un chercheur anglophone trouvera le site par sa version
   française. Si la visibilité internationale devient prioritaire, des pages
   anglaises rédigées à la main restent la seule réponse.
2. **Le script provient d'un service tiers.** C'est la seule dépendance
   externe du site. S'il est inaccessible, le sélecteur le signale et le site
   reste entièrement consultable en français.
3. **Google a mis fin au support de son widget de traduction de sites le
   1er octobre 2026** et oriente vers son API Cloud Translation. Le script
   `translate_a/element.js` peut continuer de répondre, mais sans aucune
   garantie : il peut cesser du jour au lendemain. L'adresse du service est
   une seule constante, `SCRIPT_TRADUCTION`, en tête de
   `assets/js/kalam-na.js` ; le sélecteur, le cookie, la protection des
   données et le sens d'écriture n'en dépendent pas. Trois issues durables :
   - un service tiers qui reprend le même mécanisme (cookie `googtrans`,
     conteneur `#google_translate_element`) — changement d'une ligne, mais
     dépendance à un nouveau fournisseur et à ses conditions ;
   - **des pages traduites à la construction** via l'API Cloud Translation
     (une clé, et un volume qui tient dans la tranche gratuite pour un site de
     cette taille) : pages indexables, RTL et protections maîtrisées, aucune
     requête à la lecture — la plus robuste ;
   - la traduction intégrée des navigateurs, sans rien installer, mais sans
     sélecteur sur la page.

Les noms de langues du catalogue sont ceux de l'inventaire Ethnologue
(quelques-uns sont des noms anglais : *Chadian Arabic*, *Chadian Sign
Language*). Ce sont des données : ils ne sont ni traduits ni remplacés, et
l'autre nom attesté apparaît en « aussi ».

## Contenus récupérés et corrections apportées

La refonte a conservé l'intégralité du fond scientifique de l'ancien site. Deux
contenus ont dû être **récupérés** :

- **`modelisation_language.html`** existait en ligne mais **n'avait plus de
  fichier source** dans le dépôt : la page aurait disparu à la première
  recompilation. Son contenu a été récupéré depuis la page publiée et redoté
  d'une source `.qmd`. L'URL est conservée.
- **`posts/langues_sara.qmd`** n'était pas référencé dans le listing du blog et
  comportait plusieurs chemins d'images rompus ; il est désormais rendu et lié.

Les écarts entre sources et les erreurs de contenu relevées pendant l'audit sont
documentés **dans le site lui-même**, pas effacés :

- l'écart entre les 123 langues annoncées et les 126 entrées de l'inventaire
  (`langues.qmd#provenance`) ;
- les attributions ISO divergentes (Sar, Daba, KabaNa, Laka/Laga) ;
- l'écart entre les 32 caractères annoncés et les 34 listés des alphabets ;
- la transcription bebote en encodage SIL hérité, non convertie en Unicode ;
- la figure `images/ASR - TTS - Kalam-na.jpg` absente du dépôt ;
- les définitions interverties de la suppression et de l'insertion dans la
  formule du WER, rétablies avec mention ;
- le tableau Wav2Vec 2 / Whisper intitulé à tort « différence entre ASR et
  TTS », renommé avec mention ;
- l'ancre `langues.qmd#audit`, devenue morte après le retrait des tableaux
  d'audit : les quatre liens qui la visaient pointent désormais vers
  `#donnees`, où le fichier d'atlas est publié avec son statut par code.
  Les liens générés le sont par `build_pages_langues.py` : une correction
  faite seulement dans les `.qmd` serait écrasée au prochain lancement.

---

## Ce qui attend le projet

Rien de tout ceci n'est un défaut du site : ce sont des données que le
projet seul peut fournir. Le site les affiche comme manquantes plutôt que
de les combler.

| À fournir                                                                                                                    | Où                                                                     | Effet                                                                                                                |
| ---------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| les noms, photos et biographies des deux membres à venir                                                                     | `data/equipe.csv`, `images/equipe/`                                    | les vignettes affichent pour l'instant le poste et « Nom à venir »                                                   |
| la relecture des quatre articles de novembre 2026                                                                            | `posts/*.qmd` marqués `# BROUILLON`                                    | ils sont en ligne sous la signature « Équipe Kalam-na » tant qu'ils ne sont pas repris                               |
| les vrais extraits de « D'autres voix du Tchad » (tedaga, zaghawa, maba, kanembu, buduma, arabe tchadien, dangaléat, masana) | `assets/audio/voix/` + `data/voix_regions.csv`                         | le badge « Son provisoire » disparaît, la transcription s'affiche (voir la section dédiée)                           |
| un extrait audio par nouvelle langue sara (bagirmi, kulfa, mbay, nangnda…)                                                   | `images/*.wav` + table `VOIX` de `scripts/build_mosaique.py`           | ajoute un panneau à la bande des voix                                                                                |
| la vérification du ngam (610 segments pour 103,35 minutes, soit 10 s par segment contre 2 s ailleurs)                        | décompte du corpus                                                     | confirme ou corrige la ligne du CSV                                                                                  |
| le nom de domaine                                                                                                            | `_quarto.yml` (`site-url`) puis `build_includes.py`                    | voir « Déploiement »                                                                                                 |
| les enregistrements langue par langue                                                                                        | `images/*.wav` + le CSV                                                | fait passer les pastilles de la bande d'écoute en jouables                                                           |
| un jeu de points géoréférencés attribué                                                                                      | `data/`                                                                | rend une carte possible et retire la section qui explique son absence                                                |
| le sens de l'acronyme « TTT »                                                                                                | `about.qmd`, objectif 3                                                | lève une mention d'incertitude                                                                                       |
| la valeur « 1600 hz » à confirmer                                                                                            | `corpus.qmd`                                                           | lève une mention d'incertitude                                                                                       |
| la graphie « A-tougoui→Chad » (laboratoire de N'Djamena)                                                                     | `about.qmd`, objectif 7                                                | citée telle quelle                                                                                                   |
| l'écart 123 / 127 langues                                                                                                    | `about.qmd`, note 1                                                    | le texte d'origine dit 123, la fiche pays en énumère 127 ; le catalogue suit 127                                     |
| la figure « Pipeline d'applications d'ASR et TTS » (`images/ASR - TTS - Kalam-na.jpg`)                                       | `modelisation_language.qmd`                                            | absente du dépôt ; le schéma affiché est une reconstitution d'après le texte, à remplacer si l'original est retrouvé |
| des photographies de terrain, avec l'accord écrit des personnes                                                              | `images/terrain/`, puis la table `VOIX` de `scripts/build_mosaique.py` | remplacent les portraits illustrés de la bande des voix                                                              |
| ~~la transcription du bebote en Unicode~~                                                                                    | fait (novembre 2026)                                                   | s'affiche sous le spectrogramme ; l'ancienne forme est citée dans l'article d'étude                                  |

---

## Vérifications avant publication

``` bash
quarto render
```

Le site a été vérifié page par page : aucun lien rompu, aucune ressource
manquante, aucune erreur JavaScript, un seul `<h1>` par page, une
métadonnée de description sur chaque page, aucun débordement horizontal à
360 / 430 / 768 / 1024 / 1440 / 1920 px, et des contrastes conformes
**WCAG 2.1 AA** dans les thèmes clair et sombre.

Une seule erreur de console subsiste, et elle est normale : le script de
Google Translate n'est pas joignable depuis un environnement sans accès
réseau sortant (`ERR_TUNNEL_CONNECTION_FAILED`). Sur un hébergement
ordinaire il se charge et le sélecteur de langue fonctionne. Si cette
erreur apparaît **en production**, c'est que le domaine
`translate.google.com` est bloqué par le réseau du visiteur ou par une
politique de sécurité de contenu : le site reste lisible en français, seul
le sélecteur devient inopérant.

Pour la refonte de novembre 2026, la batterie a été étendue :

- 27 pages à dix largeurs, de 320 px (zoom 400 %) à 1920 px, plus le texte
  agrandi à 200 % : aucun débordement, aucun élément hors écran ;
- 128 mesures de contraste sur les nouveaux composants, clair et sombre ;
- catalogue : 127 lignes conformes à l'inventaire, 127 fiches sur 127 qui
  ouvrent la bonne langue sans rubrique vide ; filtres combinés, tri par
  en-tête, lien profond `langues.html#sba`, parcours complet au clavier ;
- traduction contre un faux service qui reproduit le widget (cookie,
  `translate="no"`, défaut du retour au français) : persistance d'une page à
  l'autre, contenu ajouté retraduit, données protégées, RTL sans débordement
  sur huit pages, retour au français complet, zéro requête en français ;
- carte : aucun chevauchement de noms ni nom hors cadre sur quinze secondes,
  pause hors écran, immobilité en mouvement réduit ;
- fichiers de données comparés à la version précédente : inchangés.

Pour la page Recherche, la mosaïque et le pied de page (novembre 2026) :

- sans JavaScript : 127 points visibles, cinq fiches dépliées, un extrait
  affiché, trois cartes, aucun bloc masqué ;
- nuage : formation puis dérive, info-bulle au survol (« Ngambay sba,
  Sara-Bongo-Baguirmi, 5 628 segments audio »), clic vers la fiche de la
  langue ; trame vivante, figée en mouvement réduit ;
- voix : survol et tabulation activent un panneau, la lecture joue le
  fichier réel (1,07 s pour le sar), l'état revient à la fin ;
- projets : dépliage au clavier, filtre par axe, lien d'un axe vers ses
  projets, ancre directe `recherche.html#catalogue-langues` ;
- cartes : navigation masquée quand tout tient, flèches et points à 820 px ;
- `projets.html` et `resultats.html` redirigent vers `recherche.html` ;
- 27 pages parcourues sans lien rompu ; toutes les ancres résolvent ;
- aucun débordement de page à dix largeurs (le panorama, plus large que
  l'écran sur mobile, est rogné par son cadre et défile) ni en écriture de
  droite à gauche ;
- 244 mesures de contraste, clair et sombre, transparences composées ;
- gouttelettes de l'accueil : boucle arrêtée hors écran, rien en mouvement
  réduit, aucun clic intercepté ;
- catalogue : 127 langues, 127 fiches correctes ; traduction testée contre
  la simulation seulement.

Pour la refonte de l'accueil, de Projet, d'Équipe et du Blog (novembre 2026) :

- sans JavaScript : quatre étapes lisibles, chiffres affichés, trois articles,
  quatre valeurs, neuf objectifs, aucun bloc masqué ;
- en-tête : nom, « by Chad AI Network », marque, icône d'onglet ; menu
  « À propos » → Project (`about.html`), Team (`equipe.html`) ;
- chiffres : 127 / 13 / 16 / 0, avec 127, 13, 16 et 1 cases ; compteurs
  figés en mouvement réduit ;
- étapes : avance automatique, arrêt au premier clic, activation au clavier
  et par le schéma, un seul lien atteignable à la fois ;
- Projet : toutes les ancres d'origine présentes, texte d'origine intégralement
  repris (comparaison mot à mot avec la version précédente), défis révélés au
  survol et au clavier, onglets des valeurs ;
- Équipe : un encadré, photo chargée, aucune personne fictive publiée ;
- Blog : trois cartes, trois couvertures, filtre par catégorie, lien
  `#category=…`, `blog.xml` à trois articles, blocs retirés absents ;
- 27 pages parcourues sans lien rompu ni erreur ; aucun débordement à dix
  largeurs ni en écriture de droite à gauche sur cinq pages ;
- 1 248 mesures de contraste (tout élément portant du texte sur cinq pages,
  clair et sombre) : conformes AA, hormis le grand numéro décoratif des
  valeurs, masqué aux lecteurs d'écran ;
- page Recherche, catalogue, carte, gouttelettes, traduction simulée :
  batteries précédentes rejouées, inchangées.

Pour le logo, Team, le Blog, les pages d'article et Ressources (novembre 2026,
second passage) :

- marque : masque CSS, couleur d'accent du thème, sept barres ; mot du pied
  de page ramené à 9 rem au plus (17,5 auparavant) ;
- Team : trois vignettes sur une rangée, fiche ouverte au clic et au clavier,
  fermée par Échap ou le bouton, foyer rendu à la vignette ;
- Blog : sept articles, cinq sur la première page et deux sur la seconde ;
  flèches, numéros et foyer ; recherche par mot, sans accent, dans le texte
  intégral ; recherche et catégorie combinées ; message quand rien ne
  correspond ; sans JavaScript les sept cartes sont affichées ;
- articles : un seul titre de niveau 1, bandeau, lien de retour, catégories
  menant au Blog filtré, progression de lecture, trois « Lire aussi » sans
  l'article en cours ;
- Ressources : six ancres d'origine, six tuiles valides, douze lignes dont la
  somme fait 37 392, quatre fichiers téléchargeables ;
- 31 pages parcourues sans lien rompu ni erreur ; aucun débordement à dix
  largeurs ni de droite à gauche sur dix pages ; 4 490 mesures de contraste
  conformes AA (même exception décorative que ci-dessus) ;
- batteries précédentes rejouées : Recherche, catalogue, carte, gouttelettes,
  accueil, Projet, traduction simulée — inchangées.

