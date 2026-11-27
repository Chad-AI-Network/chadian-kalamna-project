# -*- coding: utf-8 -*-
"""Table d'arbitrage des 144 lignes du fichier atlas.

Chaque entree porte : statut, code retenu (ou vide), motif.
Le code du fichier n'est JAMAIS remplace en silence : la colonne
iso_fichier conserve la valeur d'origine, iso_candidat porte la
proposition, et le motif est publie dans le site.

Statuts :
  verifie    le nom de reference ISO 639-3 désigne bien cette langue,
             et Glottolog la situé au Tchad
  hors_pays  code valide, nom concordant, mais Glottolog ne liste pas
             le Tchad parmi les pays (langue transfrontaliere ou
             présence au Tchad a confirmer)
  conflit    le code désigne une autre langue ; candidat propose
  inexistant le code n'existe pas dans ISO 639-3
  variete    l'entree est un dialecte ou une variete sans code propre
  doublon    l'entree reprend une langue déjà listee sous un autre code
"""

ARBITRAGE = {
 # --- conflits avec candidat solide (nom de reference identique au Tchad) ---
 ('Bidiyo','biy'):       ('conflit','bid',"biy = Birhor (Inde). Bidiyo a pour code bid, déjà présent dans le fichier à la ligne « Bidiya »."),
 ('Beria','byr'):        ('doublon','zag',"byr = Baruya (Papouasie). Beria est le glossonyme du zaghawa, code zag, déjà présent dans le fichier."),
 ('Bideyat','biy'):      ('conflit','zag',"biy = Birhor (Inde). Le bideyat est un parler beria/zaghawa ; Glottolog ne lui donne pas de code distinct."),
 ('Barma (Bagirmi)','bou'):('conflit','bmi',"bou = Bondei (Tanzanie). Le bagirmi a pour code bmi."),
 ('Dangaleat','dgl'):    ('conflit','daa',"dgl = dongola, parler nubien du Soudan (andaandi). Le dangaleat a pour code daa."),
 ('Naba','nhr'):         ('conflit','mne',"nhr = Naro (Botswana). Le naba a pour code mne."),
 ('Kendeje','ldb'):      ('conflit','klf',"ldb = Dũya (Nigeria). Le kendeje a pour code klf."),
 ('Jonkor Bourmataguil','jnc'):('inexistant','jeu',"jnc n'existe pas dans le registre ISO 639-3. Le jonkor bourmataguil a pour code jeu."),
 ('Laka','lak'):         ('inexistant','lap',"lak n'existe pas dans le registre ISO 639-3 ; Glottolog le rattache au laka de Lau, au Nigeria. Le laka du Tchad a pour code lap."),
 ('Ndam','nqq'):         ('conflit','ndm',"nqq = kyan-karyaw naga (Birmanie). Le ndam a pour code ndm."),
 ('Peve','pev'):         ('conflit','lme',"pev = Pémono (Venezuela). Le peve a pour code lme — que le fichier attribue par ailleurs à « Lame »."),
 ('Horo','hrz'):         ('conflit','hor',"hrz = Harzani (Iran). Le horo a pour code hor."),
 ('Sarua','srv'):        ('conflit','swy',"srv = southern sorsoganon (Philippines). Le sarua a pour code swy."),
 ('Sara Kaba','sab'):    ('conflit','sbz',"sab = Buglere (Panama). Le sara kaba a pour code sbz."),
 ('Kaba Deme','kwa'):    ('conflit','kwg',"kwa = Dâw (Brésil). Le sara kaba deme a pour code kwg."),
 ('Kaba Na','kkc'):      ('conflit','kwv',"kkc = Odoodee (Papouasie). Le sara kaba naa a pour code kwv — que le fichier attribue par ailleurs à « Kaba »."),
 ('Mokilko','mkj'):      ('conflit','moz',"mkj = Mokilese (Micronésie). Le mokilko (mukulu) a pour code moz."),
 ('Disa','diy'):         ('conflit','dsi',"diy = Diuwe (Indonésie). Glottolog recense un dissa-canton mufa (Dissa-Canton Mufa), code dsi."),
 ('Kulaal','kff'):       ('conflit','fni',"kff = Koya (Inde). Le kulaal est un autre nom du fania, code fni."),
 ('Massa','wma'):        ('doublon','mcn',"wma = Mawa (Nigeria). Le massa est le masana, code mcn, déjà présent dans le fichier."),
 ('Munjuk','mnj'):       ('doublon','mug',"mnj = Munji (Afghanistan). Le munjuk est l'autonyme du musgum, code mug, déjà présent dans le fichier."),
 ('Yedina','bmd'):       ('doublon','bdm',"bmd = Baga Manduri (Guinee). Yedina est l'autonyme du buduma, code bdm, déjà présent dans le fichier."),
 ('Kotoko (Logone-Birni)','kkj'):('doublon','kot',"kkj = Kako (Cameroun). Le kotoko de Logone-Birni est le lagwan, code kot, déjà présent dans le fichier."),
 ('Kotoko (Malgbe)','mpi'):('conflit','mxf',"mpi est le code du mpade, déjà utilisé dans le fichier. Le malgbe a pour code mxf."),
 ('Goran','grn'):        ('doublon','dzg',"grn = guarani. Le gorane désigne les Daza, code dzg, déjà présent dans le fichier."),

 # --- codes valides mais entree douteuse, aucun candidat établi ---
 ('Djourab','djr'):      ('conflit','',"djr = Djambarrpuyngu (Australie). Le Djourab est un erg, non une langue : aucune langue de ce nom dans ISO 639-3 ni dans Glottolog."),
 ('Toundjour','tdj'):    ('conflit','',"tdj = Tajio (Indonésie). Les Tounjour sont arabophones ; aucun code ISO ne leur correspond."),
 ('Mber','mss'):         ('conflit','',"mss = west masela (Indonésie). Aucune langue nommée « Mber » au Tchad dans ISO 639-3 ni Glottolog."),
 ('Kuka','kko'):         ('conflit','',"kko = Karko (Soudan). Aucune langue « Kuka » recensée au Tchad ; le nom désigne un groupe du Bahr Erguig."),
 ('Mimi de Biltine','mmj'):('conflit','',"mmj = Majhwar (Inde). Glottolog recense un mimi-nachtigal, sans code ISO : il n'est connu que par des listes de mots du XIXᵉ siècle."),
 ('Mimi de Bandai','mmi'):('conflit','',"mmi = hember avu (Papouasie). Glottolog recense un mimi-gaudefroy, sans code ISO, également connu par listes de mots seulement."),
 ('Bakha','bkv'):        ('conflit','sbj',"bkv = bekwarra (Nigeria). Rattaché au surbakhal (sbj), langue maban du Ouaddaï recensée par Ethnologue, dont « Bakha » est une forme abrégée du nom. Rapprochement à confirmer."),
 ('Dag','dac'):          ('conflit','',"dac = Dambi (Papouasie). Nom trop court pour être identifié ; à rapprocher éventuellement du dagba (dgk)."),
 ('Lisi','liy'):         ('conflit','',"liy = Banda-Bambari (Centrafrique). Aucune langue « Lisi » recensée au Tchad."),
 ('Songo','sng'):        ('conflit','',"sng = Sanga (RDC). Aucune langue « Songo » recensée au Tchad."),
 ('Zime','zie'):         ('inexistant','zim',"zie n'existe pas dans le registre ISO 639-3. « Zime » est un autre nom du mesme (zim), recensé par Ethnologue."),
 ('Goulfei','glf'):      ('inexistant','',"glf n'existe pas dans le registre ISO 639-3. Le parler de Goulfey appartient au groupe kotoko septentrional, sans code propre établi."),
 ('Ouldeme','oul'):      ('inexistant','',"oul n'existe pas dans le registre ISO 639-3. L'ouldémé (wuzlam, udl) est une langue du Cameroun."),
 ('Gula Am Timan','glt'): ('inexistant','glu',"glt n'existe pas dans le registre ISO 639-3. Rattaché au gula (glu), recensé par Ethnologue ; le gula iro (glj) figure par ailleurs dans le fichier."),

 # --- varietes sans code propre ---
 ('Gambaye','gbp'):      ('variete','sba',"gbp = Gbaya-Bossangoa (Centrafrique). Le gambaye est le parler de Moundou du ngambay, de code sba."),
 ('Ngama','nmg'):        ('variete','',"nmg = Kwasio (Cameroun). Le ngama est un parler sara sans code ISO distinct ; ne pas confondre avec le ngam (nmc)."),
 ('Kaba So','ksb'):      ('variete','',"ksb = Shambala (Tanzanie). Glottolog ne donne pas de code propre à un « kaba so »."),
 ('Kaba Baro','kbv'):    ('variete','',"kbv = Dera (Indonésie). Glottolog ne donne pas de code propre à un « kaba baro »."),

 # --- codes valides, nom concordant, mais Glottolog ne situé pas la langue au Tchad ---
 ('Mono','mnh'):         ('hors_pays','',"mnh = mono de RDC et de Centrafrique. Présence au Tchad non attestée par Glottolog."),
 ('Vute','vut'):         ('hors_pays','',"Langue du Cameroun et du Nigeria. Présence au Tchad non attestée par Glottolog."),
 ('Kupto','kgt'):        ('conflit','',"kgt = Somyev (Cameroun/Nigeria). Le kupto (kpa) est une langue du Nigeria."),
 ('Gavar','gvr'):        ('conflit','',"gvr = Gurung (Népal). Le gavar (gou) est une langue du Cameroun."),
 ('Mbum','mdd'):         ('hors_pays','',"Langue du Cameroun et de Centrafrique. Au Tchad, Glottolog recense le karang (kzr), le kuo (xuo) et le nzakambay (nzy)."),
 ('Mafa','maf'):         ('hors_pays','',"Langue du Cameroun et du Nigeria. Présence au Tchad non attestée par Glottolog."),
 ('Daba','dbq'):         ('hors_pays','',"Langue du Cameroun et du Nigeria. Présence au Tchad non attestée par Glottolog."),
 ('Bana','bcw'):         ('hors_pays','',"Langue du Cameroun. Présence au Tchad non attestée par Glottolog."),
 ('Baldemu','bdn'):      ('hors_pays','',"Langue du Cameroun. Présence au Tchad non attestée par Glottolog."),
 ('Wandala (Muktele)','mfi'):('hors_pays','',"Le wandala est une langue du Cameroun et du Nigeria ; le muktele (mlm) en est distinct. Présence au Tchad non attestée par Glottolog."),
 ('Kanuri','kby'):       ('conflit','knc',"kby = kanuri manga, situé au Niger et au Nigeria. Ethnologue recense au Tchad le kanuri yerwa (knc), auquel l'entrée est rattachée."),
 ('Arabe hassaniya','mey'):('non_autochtone','mey',"Code correct. L'arabe hassaniya est une langue du Maghreb et du Sahel occidental ; sa présence au Tchad n'est pas attestée par Glottolog et il ne figure pas dans l'inventaire d'Ethnologue pour le pays."),
 ('Peul du Kanem','fuh'): ('hors_inventaire','',"fuh = fulfulde du Niger occidental. Ethnologue recense au Tchad le fulfulde adamawa (fub) et le fulfulde bagirmi (fui) ; le rattachement de cette entrée à l'un ou l'autre n'est pas déterminable."),
 ('Francais','fra'):     ('non_autochtone','fra',"Langue officielle du Tchad. Elle ne figure pas dans l'inventaire des langues autochtones d'Ethnologue, qui ne recense que les langues premières."),
 ('Furu','fuu'):         ('hors_pays','',"Langue de RDC et de Centrafrique. Présence au Tchad non attestée par Glottolog."),
 ('Modgel','mdg'):       ('conflit','mdg',"mdg est le code du massalat, langue maban du Tchad, et non d'un parler nommé « Modgel »."),
 ('Kwang','kwj'):        ('conflit','kvi',"kwj = Kwanga (Papouasie). Le kwang du Tchad a pour code kvi."),
}
