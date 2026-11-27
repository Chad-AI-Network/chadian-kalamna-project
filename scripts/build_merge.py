# -*- coding: utf-8 -*-
"""Fusionne l'atlas fourni avec le jeu de donnees du site.

Principes :
  * aucune valeur d'origine n'est ecrasee ni supprimee ;
  * trois etiquettes de famille coexistent, chacune avec sa source :
      famille          - unite de premier niveau selon Glottolog 5.2
      famille_auteur   - phylum tel que donne par les sources du site
      famille_fichier  - etiquette portee par le fichier atlas fourni
  * le code ISO du fichier atlas est conserve tel quel ; la resolution
    proposee est publiee a part, avec son motif.
"""
import csv, json, pathlib, sys, unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from arbitrage import ARBITRAGE

SITE = str(pathlib.Path(__file__).resolve().parent.parent)
TRAVAIL = pathlib.Path(__file__).resolve().parent.parent / 'data'
ORIG = ['nom','iso','famille','famille_source','groupe','region','corpus_audio',
        'nb_audios','duree_min','corpus_texte','alphabet','echantillon',
        'echantillon_fichier','modele','outils','page','arbitrage','source']

# ---------- 0. reconstruction du jeu d'origine ----------
# Le script est idempotent : relance sur son propre resultat, il retrouve
# l'etat d'origine. L'etiquette de famille portee par les sources du projet
# est conservee dans famille_auteur / famille_auteur_source ; c'est d'elle
# qu'on repart, et non de la colonne famille, que cette passe reecrit.
cur = list(csv.DictReader(open(f'{SITE}/data/langues_tchad.csv', encoding='utf-8')))
base = []
for r in cur:
    if 'Atlas linguistique du Tchad' in r.get('source', ''):
        continue                                  # ligne ajoutee par une passe precedente
    o = {c: r.get(c, '') for c in ORIG}
    if 'famille_auteur' in r:                     # deja passe par ce script
        o['famille'] = r.get('famille_auteur', '')
        o['famille_source'] = r.get('famille_auteur_source', '')
    elif o['famille_source'].startswith('Glottolog 5.2'):
        o['famille'], o['famille_source'] = '', ''
    base.append(o)
print('jeu d origine reconstruit :', len(base), 'lignes ;',
      sum(1 for r in base if r['famille'].strip()), 'familles d origine')

# ---------- 1. Inventaire Ethnologue ----------
# Liste des langues autochtones du Tchad relevée sur la fiche pays
# d'Ethnologue. C'est elle qui dit si une entrée appartient ou non à
# l'inventaire : une entrée de l'atlas n'est réintégrée au catalogue que
# si son code résolu y figure.
ETHNO = {r['iso']: r['nom']
         for r in csv.DictReader(open(TRAVAIL / 'ethnologue_tchad.csv', encoding='utf-8'))}


# ---- phylum tel qu'Ethnologue le publie -------------------------------
# Glottolog éclate le nilo-saharien en familles indépendantes ; la fiche
# pays d'Ethnologue le tient pour une unité et annonce 55 afro-asiatiques,
# 46 nilo-sahariennes, 23 niger-congo, 1 isolat, 1 langue des signes et
# 1 langue non classée. La table ci-dessous reconstitue ce découpage ; les
# deux exceptions sont explicites et les décomptes se vérifient.
PHYLUM = {
    "Afro-Asiatic": "Afro-asiatique",
    "Central Sudanic": "Nilo-saharienne", "Saharan": "Nilo-saharienne",
    "Maban": "Nilo-saharienne", "Tamaic": "Nilo-saharienne",
    "Dajuic": "Nilo-saharienne", "Furan": "Nilo-saharienne",
    "Atlantic-Congo": "Niger-Congo",
    "Sign Language": "Langue des signes",
}
# Deux entrées que Glottolog ne range pas comme Ethnologue :
#   bso  Glottolog le classe « bookkeeping » (statut indécis) ; Ethnologue
#        le compte parmi les afro-asiatiques — sans lui, le total tombe à 54.
#   vkj  Glottolog le donne isolat ; Ethnologue le range en « non classée »,
#        et ne compte qu'un seul isolat, le laal.
PHYLUM_FORCE = {"bso": "Afro-asiatique", "vkj": "Non classée"}


def phylum(iso, classification, isolat):
    if iso in PHYLUM_FORCE:
        return PHYLUM_FORCE[iso]
    if isolat == "true":
        return "Isolat"
    tete = classification.split(" > ")[0] if classification else ""
    return PHYLUM.get(tete, "")


def inventaire(iso):
    if not iso:
        return ('', '')
    if iso in ETHNO:
        return ('autochtone', ETHNO[iso])
    return ('non autochtone', '')


# ---------- 2. Glottolog ----------
# Sous-ensemble extrait de Glottolog 5.2 (CC BY 4.0) : les langues que
# Glottolog situe au Tchad, plus tout code ISO 639-3 cité dans le projet.
# Pour le régénérer depuis le jeu complet :
#   curl -sSLO https://raw.githubusercontent.com/glottolog/glottolog-cldf/master/cldf/languages.csv
#   curl -sSLO https://raw.githubusercontent.com/glottolog/glottolog-cldf/master/cldf/values.csv
#   puis filtrer sur Level == "language" et Parameter_ID == "classification".
GLOT = {}
with open(TRAVAIL / 'glottolog_sous_ensemble.csv', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        if r['iso']:
            GLOT[r['iso']] = r

# Nom français de l'unité de premier niveau. Traduction seulement : aucun
# regroupement n'est modifié. Les noms que Glottolog laisse en anglais faute
# d'usage français établi sont conservés tels quels, entre parenthèses.
FAM_FR = {
 'Afro-Asiatic': 'Afro-asiatique', 'Central Sudanic': 'Soudanique central',
 'Saharan': 'Saharien', 'Maban': 'Maban', 'Tamaic': 'Tama (Tamaic)',
 'Dajuic': 'Daju (Dajuic)', 'Furan': 'Fur (Furan)',
 'Atlantic-Congo': 'Atlantique-Congo', 'Indo-European': 'Indo-européen',
 'Sign Language': 'Langue des signes', 'Pidgin': 'Pidgin',
 'Bookkeeping': 'non classée (Glottolog : « bookkeeping »)',
 'Unattested': 'non attestée', 'Nubian': 'Nubien', 'Khoe-Kwadi': 'Khoe-Kwadi',
 'Dravidian': 'Dravidien', 'Austroasiatic': 'Austroasiatique',
 'Austronesian': 'Austronésien', 'Pama-Nyungan': 'Pama-Nyungan',
 'Sino-Tibetan': 'Sino-tibétain', 'Cariban': 'Caribe', 'Chibchan': 'Chibcha',
 'Angan': 'Angan', 'Naduhup': 'Naduhup', 'Senagi': 'Senagi', 'Sepik': 'Sepik',
 'East Strickland': 'East Strickland',
 'Nuclear Trans New Guinea': 'Trans-Nouvelle-Guinée',
}

VIDE = {'famille': '', 'classification': '', 'glottocode': '',
        'nom_glottolog': '', 'pays_glottolog': '', 'niveau_glottolog': '',
        'phylum': ''}


def classif(iso):
    g = GLOT.get(iso)
    if not g:
        return dict(VIDE)
    noms = [x for x in g['classification'].split(' > ') if x]
    if noms:
        fam, ch = FAM_FR.get(noms[0], noms[0]), g['classification']
    elif g['isolat'] == 'true':
        fam, ch = 'isolat', 'isolat — aucun parent établi'
    else:
        fam, ch = g['nom'], g['nom'] + ' (unité de premier niveau)'
    return {'famille': fam, 'classification': ch, 'glottocode': g['glottocode'],
            'nom_glottolog': g['nom'], 'pays_glottolog': g['pays'],
            'niveau_glottolog': g.get('niveau', ''),
            'phylum': phylum(iso, g['classification'], g['isolat'])}

# ---------- 3. atlas resolu ----------
# Les 23 provinces du Tchad. Le fichier fourni agrege parfois deux provinces
# sur une meme ligne (« Guera / Moyen-Chari ») : on conserve l'intitule
# d'origine dans `region` et on le decompose dans `provinces`.
PROVINCES = ["Barh El Gazel","Batha","Borkou","Chari-Baguirmi","Ennedi Est",
 "Ennedi Ouest","Guera","Hadjer-Lamis","Kanem","Lac","Logone Occidental",
 "Logone Oriental","Mandoul","Mayo-Kebbi Est","Mayo-Kebbi Ouest","Moyen-Chari",
 "N'Djamena","Ouaddai","Salamat","Sila","Tandjile","Tibesti","Wadi Fira"]

# Restitution des accents : le fichier fourni est saisi sans diacritiques.
# Deux ensembles fermes et verifiables seulement — les 23 provinces et les
# cinq intitules de risque. Departements et localites restent tels quels.
ACCENTS = {
 "Guera": "Guéra", "Ouaddai": "Ouaddaï", "Tandjile": "Tandjilé",
 "Ennedi Est": "Ennedi-Est", "Ennedi Ouest": "Ennedi-Ouest",
}
RISQUE = {
 "Aucun": "Aucun", "Faible": "Faible", "Eleve": "Élevé",
 "Tres eleve": "Très élevé", "CRITIQUE": "Critique",
}

def decoupe(reg):
    out = []
    for part in reg.split('/'):
        part = part.strip()
        part = ACCENTS.get(part, part)
        if part and part not in out:
            out.append(part)
    return out
src = list(csv.reader(open(TRAVAIL / 'atlas_source_brut.csv', encoding='utf-8')))
atlas, region = [], ''
for r in src[3:]:
    if r[0].strip() and not r[1].strip():
        region = r[0].strip().title(); continue
    if not r[1].strip():
        continue
    nom, iso = r[0].strip(), r[1].strip()
    statut, cand, motif = ARBITRAGE.get((nom, iso), ('verifie', '', ''))
    retenu = cand or (iso if statut in ('verifie', 'non_autochtone') else '')
    c = classif(retenu) if retenu else classif('')
    reg = r[2].strip() or region
    atlas.append({'nom':nom,'iso_fichier':iso,'iso_retenu':retenu,'statut':statut,
        'motif':motif,'region':reg,'provinces':' ; '.join(decoupe(reg)),
        'departement':r[3].strip(),
        'localite':r[4].strip(),'famille_fichier':r[5].strip(),
        'locuteurs':r[6].strip(),'egids':str(r[7]).strip(),'risque':r[8].strip(),
        'notes':r[9].strip(),
        'ethnologue':inventaire(retenu)[0], 'nom_ethnologue':inventaire(retenu)[1], **c})

AC = ['nom','iso_fichier','iso_retenu','statut','motif','region','departement',
      'provinces','localite','locuteurs','egids','risque','notes','ethnologue',
      'nom_ethnologue','phylum','famille','classification',
      'famille_fichier','glottocode','nom_glottolog','niveau_glottolog',
      'pays_glottolog']
with open(f'{SITE}/data/atlas_langues_tchad.csv','w',newline='',encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=AC); w.writeheader(); w.writerows(atlas)
from collections import Counter
print('atlas resolu :', len(atlas), Counter(a['statut'] for a in atlas))

# ---------- 4. fusion ----------
par_iso, regions, etiq = {}, {}, {}
def pop(x):
    try: return int(x['locuteurs'])
    except Exception: return -1
for a in atlas:
    k = a['iso_retenu']
    if not k: continue
    if k not in par_iso or pop(a) > pop(par_iso[k]): par_iso[k] = a
    regions.setdefault(k, []).extend(decoupe(a['region']))
    if a['famille_fichier']: etiq.setdefault(k, set()).add(a['famille_fichier'])

NOUV = ['phylum','ethnologue','nom_ethnologue','classification','niveau_glottolog',
        'famille_auteur','famille_auteur_source',
        'famille_fichier','nom_atlas','region_atlas',
        'departement','localite','locuteurs','egids','risque','notes_atlas',
        'atlas_statut','atlas_iso_fichier','atlas_motif','glottocode']
for r in base:
    iso = r['iso'].strip()
    c = classif(iso)
    # l'etiquette d'origine devient famille_auteur ; famille passe a Glottolog
    r['famille_auteur'] = r['famille'].strip()
    r['famille_auteur_source'] = r['famille_source'].strip()
    r['famille'] = c['famille']
    r['famille_source'] = ('Glottolog 5.2 (classement généalogique, via code ISO 639-3)'
                           if c['famille'] else r['famille_source'])
    r['classification'] = c['classification']; r['glottocode'] = c['glottocode']
    r['niveau_glottolog'] = c['niveau_glottolog']
    r['ethnologue'], r['nom_ethnologue'] = inventaire(iso)
    r['phylum'] = c['phylum']
    a = par_iso.get(iso)
    regs = sorted({x for x in regions.get(iso, []) if x})
    r['region_atlas'] = ' ; '.join(regs)
    r['famille_fichier'] = ' / '.join(sorted(etiq.get(iso, ())))
    # nom francais porte par le fichier fourni, quand il differe du nom retenu
    if a and a['nom'].strip().lower() != r['nom'].strip().lower():
        r['nom_atlas'] = a['nom'].strip()
    if a:
        if not r['region'].strip(): r['region'] = ' ; '.join(regs)
        r.update({'departement':a['departement'],'localite':a['localite'],
            'locuteurs':a['locuteurs'],'egids':a['egids'],
            'risque':RISQUE.get(a['risque'], a['risque']),
            'notes_atlas':a['notes'],'atlas_statut':a['statut'],
            'atlas_iso_fichier':a['iso_fichier'],'atlas_motif':a['motif']})
    for k in NOUV: r.setdefault(k, '')

iso_base = {r['iso'].strip() for r in base}
ajouts = 0
for iso, a in sorted(par_iso.items()):
    if iso in iso_base: continue
    c = classif(iso); regs = sorted({x for x in regions.get(iso, []) if x})
    n = {k: '' for k in ORIG + NOUV}
    n.update({'nom':c['nom_glottolog'] or a['nom'],'iso':iso,
      'famille':c['famille'],
      'famille_source':'Glottolog 5.2 (classement généalogique, via code ISO 639-3)',
      'classification':c['classification'],'glottocode':c['glottocode'],
      'niveau_glottolog':c['niveau_glottolog'],
      'ethnologue':inventaire(iso)[0],'nom_ethnologue':inventaire(iso)[1],
      'phylum':c['phylum'],
      'famille_fichier':' / '.join(sorted(etiq.get(iso, ()))),
      'region':' ; '.join(regs),'region_atlas':' ; '.join(regs),
      'departement':a['departement'],'localite':a['localite'],
      'locuteurs':a['locuteurs'],'egids':a['egids'],
      'risque':RISQUE.get(a['risque'], a['risque']),
      'notes_atlas':a['notes'],'atlas_statut':a['statut'],
      'atlas_iso_fichier':a['iso_fichier'],'atlas_motif':a['motif'],
      'source':"Atlas linguistique du Tchad (fichier fourni, juin 2026) ; "
               "famille : Glottolog 5.2"})
    base.append(n); ajouts += 1

# Toute langue de l'inventaire Ethnologue absente du catalogue y est ajoutee :
# l'inventaire fait foi, meme sans donnee de l'atlas.
iso_base = {r['iso'].strip() for r in base}
for iso, nom in sorted(ETHNO.items(), key=lambda kv: kv[1]):
    if iso in iso_base:
        continue
    c = classif(iso)
    n = {k: '' for k in ORIG + NOUV}
    n.update({'nom': nom, 'iso': iso, 'famille': c['famille'],
              'famille_source': 'Glottolog 5.2 (classement généalogique, via code ISO 639-3)',
              'classification': c['classification'], 'glottocode': c['glottocode'],
              'niveau_glottolog': c['niveau_glottolog'],
              'ethnologue': 'autochtone', 'nom_ethnologue': nom,
              'phylum': c['phylum'],
              'source': 'Ethnologue (SIL), fiche Tchad ; famille : Glottolog 5.2'})
    base.append(n); ajouts += 1

base.sort(key=lambda r: unicodedata.normalize('NFKD', r['nom'].lower()))
with open(f'{SITE}/data/langues_tchad.csv','w',newline='',encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=ORIG + NOUV); w.writeheader(); w.writerows(base)
print('fusion :', len(base), 'lignes (+%d)' % ajouts,
      '| familles Glottolog :', sum(1 for r in base if r['famille'].strip()),
      '| sans famille :', [r['nom'] for r in base if not r['famille'].strip()])
