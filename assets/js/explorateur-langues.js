/* ==========================================================================
   Kalam-na (catalogue des langues du Tchad)
   --------------------------------------------------------------------------
  qulque fonctionnalites recherche instantanée, composition par
   famille (cliquable), filtres, tri par en-tête, affichage progressif, et une
   fiche par langue avec navigation précédente / suivante.

   Règles :
   * Une rubrique vide n'est pas affichée. Rien n'est comblé.
   * Les sources ne sont pas répétées champ par champ : elles sont regroupées
     en pied de fiche, chaque champ y étant rattaché à son origine
   * Les données linguistiques (noms, codes, classifications) portent
     translate="no" : pour eviter que traduction automatique de l'interface les altere
   * Après chaque rendu, l'événement « kn:contenu-rendu » permet à la couche
     de traduction de traiter le contenu ajouté.
   ========================================================================== */
(function () {
  "use strict";

  var hote = document.getElementById("kn-explorateur");
  if (!hote) return;

  var ROOT = (function () {
    var l = document.querySelector('link[href$="assets/css/kalam-na.css"]');
    return l
      ? l.getAttribute("href").replace(/assets\/css\/kalam-na\.css.*$/, "")
      : "";
  })();
  var PAS = 40;
  var nf = new Intl.NumberFormat("fr-FR");

  var SOURCES = {
    eth: "Ethnologue (SIL), fiche pays Tchad",
    glotto: "Glottolog 5.2",
    atlas: "Atlas linguistique; programme Kalam-na",
  };
  var BRANCHES = { Chadic: "Tchadique", Semitic: "Sémitique" };
  // tableau des six familles
  var FAMILLES = {
    "Afro-asiatique":
      "Les langues tchadiques (kotoko, masa, dangla, sokoro) et les variétés d'arabe.",
    "Nilo-saharienne":
      "Le soudanique central, dont l'ensemble sara-baguirmi, le saharien, le maban, le tama, le daju et le fur.",
    "Niger-Congo":
      "Les langues adamawa (bua, mbum, kim, day) et les variétés peules.",
    Isolat: "Le laal, sans parent établi.",
    "Langue des signes": "La langue des signes tchadienne.",
    "Non classée": "Le kujarge, dont le rattachement reste discuté.",
  };
  var RISQUE = { Aucun: 0, Faible: 1, Élevé: 2, "Très élevé": 3, Critique: 4 };
  var EGIDS_RANG = {
    0: 0,
    1: 1,
    2: 2,
    3: 3,
    4: 4,
    5: 5,
    "6a": 6,
    "6b": 6.5,
    7: 7,
    "8a": 8,
    "8b": 8.5,
    9: 9,
    10: 10,
  };
  var RESSOURCES = [
    ["corpus_audio", "Corpus audio"],
    ["corpus_texte", "Corpus textuel"],
    ["alphabet", "Alphabet"],
    ["echantillon", "Échantillon sonore"],
    ["modele", "Modèle publié"],
  ];

  // ------------------------------------------------------------ utilitaires
  function e(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }
  function norm(s) {
    return (s || "")
      .toString()
      .normalize("NFD")
      .replace(/[̀-ͯ]/g, "")
      .toLowerCase();
  }
  function duree(min) {
    if (!min) return "";
    var h = Math.floor(min / 60),
      m = Math.round(min % 60);
    return h ? h + " h " + String(m).padStart(2, "0") : m + " min";
  }
  // Régions affichées)
  // et régions du filtre (toutes celles citées) : build_langues.py.
  function regionsDe(l) {
    return l.regions || [];
  }
  function regionsFiltre(l) {
    return l.regions_filtre || l.regions || [];
  }
  function graphies(l) {
    return [
      l.nom,
      l.nom_int,
      l.iso,
      l.nom_atlas,
      l.nom_ethnologue,
      l.glottocode,
      l.autres_noms,
    ]
      .filter(Boolean)
      .map(norm)
      .join(" ");
  }
  // Recherche par lieu : villes et villages cités, régions, et texte de localisation ;
  // on ne compare que des débuts de mots, à partir de trois lettres.
  function motsLieu(s) {
    return " " + norm(s).replace(/[^a-z0-9ɓɗŋə]+/g, " ") + " ";
  }
  function lieuTrouve(l, q) {
    q = motsLieu(q).trim();
    if (q.length < 3) return "";
    var c = (l.lieux_cites || []).concat(regionsFiltre(l));
    for (var i = 0; i < c.length; i++)
      if (motsLieu(c[i]).indexOf(" " + q) !== -1) return c[i];
    return l.localisation && motsLieu(l.localisation).indexOf(" " + q) !== -1
      ? "localisation"
      : "";
  }
  function autresNoms(l) {
    var vus = {},
      res = [];
    vus[norm(l.nom)] = true;
    vus[norm(l.nom_int)] = true; // déjà entre parenthèses
    [l.nom_atlas, l.nom_ethnologue]
      .concat((l.autres_noms || "").split(","))
      .forEach(function (x) {
        x = (x || "").trim();
        var k = norm(x);
        if (!x || vus[k] || x === "Chad") return;
        vus[k] = true;
        res.push(x);
      });
    return res;
  }
  function branche(l) {
    var c = (l.classification || "").split(" > ");
    if (l.phylum === "Afro-asiatique" && c[0] === "Afro-Asiatic" && c[1])
      return BRANCHES[c[1]] || c[1];
    if (
      l.famille &&
      l.famille !== l.phylum &&
      !/isolat|non class/i.test(l.famille)
    )
      return l.famille;
    return "";
  }
  function aLocuteurs(l) {
    return (
      l.locuteurs !== null && l.locuteurs !== undefined && l.locuteurs !== ""
    );
  }
  function population(l) {
    if (l.statut === "éteinte")
      return '<span class="kn-cat__eteinte">éteinte</span>';
    if (!aLocuteurs(l)) return "";
    return (
      '<span class="kn-num">' +
      nf.format(l.locuteurs) +
      "</span>" +
      (l.locuteurs_max
        ? ' à <span class="kn-num">' + nf.format(l.locuteurs_max) + "</span>"
        : "")
    );
  }
  function autresChiffres(l) {
    var a = l.locuteurs_autres || [];
    if (!a.length) return "";
    return (
      '<div class="kn-lfiche__fait kn-lfiche__fait--large"><dt>Autres estimations</dt><dd><ul class="kn-lfiche__chiffres">' +
      a
        .map(function (x) {
          return (
            "<li><b>" +
            e(x.valeur) +
            "</b>" +
            (x.annee ? " (" + e(x.annee) + ")" : "") +
            (x.source
              ? ' <span class="kn-lfiche__detail">' + e(x.source) + "</span>"
              : "") +
            "</li>"
          );
        })
        .join("") +
      "</ul></dd></div>"
    );
  }
  function noTr(html) {
    return '<span translate="no">' + html + "</span>";
  }

  /* Jauge de vitalité : quatre segments, remplis selon le risque de
     disparition donné par l'atlas. Le rouge n'apparaît qu'aux deux niveaux
     les plus graves. */
  function jauge(l) {
    if (!l.risque && !l.egids) return "";
    var n = RISQUE.hasOwnProperty(l.risque) ? RISQUE[l.risque] : -1;
    var seg = "";
    for (var i = 1; i <= 4; i++)
      seg += "<i" + (i <= n ? ' class="on"' : "") + "></i>";
    var grave = n >= 3 ? " kn-jauge--grave" : "";
    return (
      '<span class="kn-jauge' +
      grave +
      '" aria-hidden="true">' +
      seg +
      "</span>"
    );
  }
  function vitaliteTexte(l) {
    if (!l.egids)
      return l.aes
        ? e(l.aes.charAt(0).toUpperCase() + l.aes.slice(1)) +
            ' <span class="kn-cat__code">AES · Glottolog</span>'
        : "";
    return (
      e(l.egids_libelle || "") +
      ' <span class="kn-cat__code" translate="no">EGIDS ' +
      e(l.egids) +
      "</span>"
    );
  }
  function etiquettesRessources(l, compact) {
    var t = [];
    if (l.corpus_audio) {
      t.push(
        '<span class="kn-res kn-res--audio">Audio' +
          (l.duree_min
            ? ' <b translate="no">' + duree(l.duree_min) + "</b>"
            : l.audio_heures_brutes
              ? ' <b translate="no">&gt; ' +
                nf.format(l.audio_heures_brutes) +
                " h</b>"
              : "") +
          "</span>",
      );
    }
    if (l.corpus_texte) t.push('<span class="kn-res">Texte</span>');
    if (l.alphabet) t.push('<span class="kn-res">Alphabet</span>');
    if (!compact && l.echantillon)
      t.push('<span class="kn-res">Échantillon</span>');
    if (l.outils)
      t.push(
        '<span class="kn-res">' +
          e(l.outils === "tokenizer" ? "Tokeniseur" : l.outils) +
          "</span>",
      );
    if (l.modele) t.push('<span class="kn-res kn-res--modele">Modèle</span>');
    return t.join("");
  }

  // ------------------------------------------------------------ la fiche
  function fait(titre, valeur, detail) {
    if (!valeur) return "";
    return (
      '<div class="kn-lfiche__fait"><dt>' +
      e(titre) +
      "</dt><dd>" +
      valeur +
      (detail ? '<span class="kn-lfiche__detail">' + detail + "</span>" : "") +
      "</dd></div>"
    );
  }
  function rubrique(titre, contenu, cls) {
    return contenu
      ? '<section class="kn-lfiche__rubrique' +
          (cls ? " " + cls : "") +
          '"><h3>' +
          e(titre) +
          "</h3>" +
          contenu +
          "</section>"
      : "";
  }

  function remplirFiche(l, dlg, rang, total) {
    var sources = []; // [champ, source]
    function src(champ, s) {
      if (s) sources.push([champ, s]);
    }

    // en-tête
    var aussi = autresNoms(l);
    dlg.querySelector(".kn-lfiche__nom").innerHTML =
      noTr(e(l.nom)) +
      (l.nom_par
        ? ' <span class="kn-lfiche__par" translate="no">(' +
          e(l.nom_par) +
          ")</span>"
        : "");
    dlg.querySelector(".kn-lfiche__ids").innerHTML =
      (l.iso
        ? '<span class="kn-lfiche__id"><abbr title="Code ISO 639-3">ISO</abbr> ' +
          noTr(e(l.iso)) +
          "</span>"
        : "") +
      (l.glottocode
        ? '<span class="kn-lfiche__id">Glottocode ' +
          noTr(e(l.glottocode)) +
          "</span>"
        : "") +
      (aussi.length
        ? '<span class="kn-lfiche__aussi">Aussi : ' +
          noTr(aussi.map(e).join(", ")) +
          "</span>"
        : "");
    dlg.querySelector(".kn-lfiche__rang").textContent = rang + " / " + total;
    src("Nom et code ISO", SOURCES.eth);

    // faits essentiels
    var br = branche(l);
    var reg = regionsDe(l);
    var faits =
      fait("Famille", e(l.phylum), br ? e(br) : "") +
      fait(
        "Population",
        population(l),
        aLocuteurs(l) && l.statut !== "éteinte"
          ? l.locuteurs_source
            ? e(l.locuteurs_source) +
              (l.locuteurs_annee ? ", " + e(l.locuteurs_annee) : "")
            : "du groupe au Tchad, tableau du projet"
          : "",
      ) +
      autresChiffres(l) +
      fait("Total mondial", l.total_mondial ? e(l.total_mondial) : "") +
      fait(
        "Statut",
        l.statut ? e(l.statut.charAt(0).toUpperCase() + l.statut.slice(1)) : "",
      ) +
      fait(
        "Vitalité",
        l.egids ? jauge(l) + " " + vitaliteTexte(l) : vitaliteTexte(l),
        l.risque ? "risque " + e(l.risque.toLowerCase()) : "",
      ) +
      fait(
        reg.length > 1 ? "Régions" : "Région",
        reg.length ? e(reg.join(", ")) : "",
      ) +
      fait(
        "Langue véhiculaire",
        (l.regions_vehiculaires || []).length
          ? l.regions_vehiculaires.length >= 23
            ? "dans les 23 régions"
            : e(l.regions_vehiculaires.join(", "))
          : "",
      ) +
      fait(
        "Aussi parlée",
        (l.pays_ajout || []).length ? e(l.pays_ajout.join(", ")) : "",
      ) +
      (l.note_complement
        ? '<div class="kn-lfiche__fait kn-lfiche__fait--large"><dt>À savoir</dt><dd>' +
          e(l.note_complement) +
          "</dd></div>"
        : "") +
      (l.localisation
        ? '<div class="kn-lfiche__fait kn-lfiche__fait--large"><dt>Départements et villages</dt><dd>' +
          e(l.localisation) +
          "</dd></div>"
        : "");
    src("Famille", SOURCES.eth);

    // classification
    var lignee = "";
    if (
      l.classification &&
      !/^isolat/i.test(l.classification) &&
      l.classification !== "Bookkeeping"
    ) {
      lignee =
        '<ol class="kn-lignee" translate="no">' +
        l.classification
          .split(" > ")
          .map(function (n) {
            return "<li>" + e(n) + "</li>";
          })
          .join("") +
        "</ol>";
      src("Classification", SOURCES.glotto);
    } else if (/^isolat/i.test(l.classification || "")) {
      lignee = '<p class="kn-lfiche__texte">Isolat : aucun parent établi.</p>';
      src("Classification", SOURCES.glotto);
    } else if (l.famille && /bookkeeping/i.test(l.famille)) {
      lignee =
        '<p class="kn-lfiche__texte">Glottolog ne classe pas cette langue (entrée « bookkeeping ») ; Ethnologue la range parmi les langues afro-asiatiques.</p>';
      src("Classification", SOURCES.glotto);
    }
    if (l.niveau_glottolog === "dialect") {
      lignee +=
        '<p class="kn-lfiche__texte">Glottolog la traite comme un dialecte, Ethnologue comme une langue.</p>';
    }

    // ressources Kalam-na : seulement s'il y en a
    var res = "";
    if (l.documentee || l.outils || l.modele) {
      var items = [];
      if (l.corpus_audio) {
        items.push(
          "<li><b>Corpus audio</b><span>" +
            (l.audio_heures_brutes
              ? 'plus de <span class="kn-num">' +
                nf.format(l.audio_heures_brutes) +
                "</span> h d'audio brut"
              : l.nb_audios
                ? '<span class="kn-num">' +
                  nf.format(l.nb_audios) +
                  "</span> segments" +
                  (l.duree_min ? ", " + duree(l.duree_min) + " de parole" : "")
                : "constitué") +
            "</span></li>",
        );
        src("Corpus audio", SOURCES.sara);
      }
      if (l.corpus_texte)
        items.push(
          "<li><b>Corpus de traduction</b><span>" +
            (l.lignes_traduction
              ? (l.lignes_plus_de ? "plus de " : "") +
                '<span class="kn-num">' +
                nf.format(l.lignes_traduction) +
                "</span> lignes, français et anglais"
              : "paires langue ↔ français") +
            "</span></li>",
        );
      if (l.alphabet)
        items.push("<li><b>Alphabet</b><span>relevé et publié</span></li>");
      if (l.ressources_note)
        items.push(
          '<li class="kn-lfiche__res-note">' + e(l.ressources_note) + "</li>",
        );
      if (l.echantillon)
        items.push(
          "<li><b>Échantillon sonore</b><span>en écoute sur la page de la langue</span></li>",
        );
      if (l.outils)
        items.push(
          "<li><b>" +
            (l.outils === "tokenizer" ? "Tokeniseur" : e(l.outils)) +
            "</b><span>construit sur le vocabulaire de la langue</span></li>",
        );
      items.push(
        "<li><b>Modèle</b><span>" +
          (l.modele ? "publié" : "aucun publié à ce jour") +
          "</span></li>",
      );
      res =
        '<ul class="kn-lfiche__res">' +
        items.join("") +
        "</ul>" +
        (l.page
          ? '<a class="kn-btn kn-btn--ghost kn-lfiche__page" href="' +
            ROOT +
            l.page +
            '">Page de la langue <span aria-hidden="true">&rarr;</span></a>'
          : "");
    }

    // sources : regroupées, sans doublon
    var vus = {},
      lignesSrc = [];
    sources.forEach(function (s) {
      if (!vus[s[1]]) {
        vus[s[1]] = [];
        lignesSrc.push(s[1]);
      }
      if (vus[s[1]].indexOf(s[0]) === -1) vus[s[1]].push(s[0]);
    });
    var piedSources = ""; //sources

    dlg.querySelector(".kn-lfiche__corps").innerHTML =
      '<dl class="kn-lfiche__faits">' +
      faits +
      "</dl>" +
      rubrique("Classification", lignee) +
      rubrique("Ressources Kalam-na", res, "kn-lfiche__rubrique--res") +
      (l.iso
        ? '<p class="kn-lfiche__atlas"><a class="kn-btn kn-btn--ghost" href="' +
          ROOT +
          "atlas.html#langue=" +
          e(l.iso) +
          '">Voir sur l\'atlas linguistique <span aria-hidden="true">&rarr;</span></a></p>'
        : "") +
      (l.iso ? '<div class="kn-lrecit" data-kn-recit hidden></div>' : "") +
      piedSources;
    dlg.querySelector(".kn-lfiche__corps").scrollTop = 0;
    document.dispatchEvent(
      new CustomEvent("kn:contenu-rendu", { detail: { racine: dlg } }),
    );
    if (l.iso) poserDescription(l.iso, dlg);
  }

  // ------------------------------------------------- description de la langue
  // Texte long (peuple, histoire, culture, recherche) tiré de
  // data/langues_descriptions.md par build_langues.py.
  var DESCRIPTIONS = null,
    attente = null;
  function chargerDescriptions() {
    if (DESCRIPTIONS) return Promise.resolve(DESCRIPTIONS);
    if (!attente) {
      attente = fetch(ROOT + "assets/data/langues_descriptions.json")
        .then(function (r) {
          return r.ok ? r.json() : {};
        })
        .catch(function () {
          return {};
        })
        .then(function (d) {
          DESCRIPTIONS = d;
          return d;
        });
    }
    return attente;
  }
  function poserDescription(iso, dlg) {
    var bloc = dlg.querySelector("[data-kn-recit]");
    if (!bloc) return;
    chargerDescriptions().then(function (d) {
      if (dlg.querySelector("[data-kn-recit]") !== bloc || !d[iso]) return;
      bloc.innerHTML = d[iso];
      bloc.hidden = false;
      document.dispatchEvent(
        new CustomEvent("kn:contenu-rendu", { detail: { racine: bloc } }),
      );
    });
  }

  // ------------------------------------------------------------ chargement
  fetch(ROOT + "assets/data/langues.json")
    .then(function (r) {
      if (!r.ok) throw new Error("langues.json introuvable");
      return r.json();
    })
    .then(function (data) {
      var langues = data.langues;
      // nom français d'abord (data/noms_francais.csv), nom du catalogue entre parenthèses
      langues.forEach(function (l) {
        l.nom_int = l.nom;
        if (l.nom_fr) l.nom = l.nom_fr;
        l.nom_par =
          l.nom_int !== l.nom ? l.nom_int.replace(/\s*\((.*)\)/, ", $1") : "";
      });
      langues.forEach(function (l, i) {
        l.__i = i;
      });
      var f = data.facettes || { familles: [], regions: [], risques: [] };

      // composition par famille, dans l'ordre décroissant
      var compte = {};
      langues.forEach(function (l) {
        compte[l.phylum] = (compte[l.phylum] || 0) + 1;
      });
      var familles = Object.keys(compte).sort(function (a, b) {
        return compte[b] - compte[a];
      });
      var ordreRisque = [
        "Aucun",
        "Faible",
        "Élevé",
        "Très élevé",
        "Critique",
      ].filter(function (r) {
        return f.risques.indexOf(r) !== -1;
      });

      function opt(v, lib) {
        return '<option value="' + e(v) + '">' + e(lib) + "</option>";
      }
      function champ(id, lib, contenu) {
        return (
          '<div class="kn-champ"><label for="' +
          id +
          '">' +
          e(lib) +
          "</label>" +
          contenu +
          "</div>"
        );
      }

      hote.innerHTML =
        '<div class="kn-compo">' +
        '<div class="kn-compo__barre" aria-hidden="true">' +
        familles
          .map(function (fam, i) {
            return (
              '<span class="kn-compo__part" data-rang="' +
              i +
              '" data-famille="' +
              e(fam) +
              '" style="flex-grow:' +
              compte[fam] +
              '"></span>'
            );
          })
          .join("") +
        "</div>" +
        '<div class="kn-compo__legende" role="group" aria-label="Filtrer par famille">' +
        familles
          .map(function (fam, i) {
            return (
              '<button type="button" class="kn-compo__seg" data-rang="' +
              i +
              '" data-famille="' +
              e(fam) +
              '" aria-pressed="false"><i class="kn-compo__pastille" aria-hidden="true"></i>' +
              e(fam) +
              ' <span class="kn-compo__n">' +
              compte[fam] +
              "</span></button>"
            );
          })
          .join("") +
        "</div>" +
        '<p class="kn-compo__desc" id="kn-compo-desc" aria-live="polite"></p>' +
        "</div>" +
        '<div class="kn-outils">' +
        '<div class="kn-recherche"><label class="kn-sr" for="kn-q">Rechercher une langue, une ville ou un village</label>' +
        '<svg aria-hidden="true" viewBox="0 0 20 20" width="18" height="18"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M13 13l4 4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>' +
        '<input type="search" id="kn-q" autocomplete="off" spellcheck="false" placeholder="Langue, code ISO, ville ou village">' +
        "</div>" +
        '<div class="kn-filtres">' +
        champ(
          "kn-famille",
          "Famille",
          '<select id="kn-famille">' +
            opt("", "Toutes") +
            familles
              .map(function (x) {
                return opt(x, x);
              })
              .join("") +
            "</select>",
        ) +
        champ(
          "kn-region",
          "Région",
          '<select id="kn-region">' +
            opt("", "Toutes") +
            f.regions
              .map(function (x) {
                return opt(x, x);
              })
              .join("") +
            "</select>",
        ) +
        champ(
          "kn-risque",
          "Vitalité",
          '<select id="kn-risque">' +
            opt("", "Tous niveaux") +
            ordreRisque
              .map(function (x) {
                return opt(x, "Risque " + x.toLowerCase());
              })
              .join("") +
            "</select>",
        ) +
        champ(
          "kn-statut",
          "Ressources",
          '<select id="kn-statut">' +
            opt("", "Toutes les langues") +
            opt("documentee", "Documentées") +
            opt("corpus_audio", "Avec corpus audio") +
            opt("corpus_texte", "Avec corpus textuel") +
            opt("alphabet", "Avec alphabet") +
            opt("modele", "Avec modèle publié") +
            "</select>",
        ) +
        champ(
          "kn-tri",
          "Trier par",
          '<select id="kn-tri">' +
            opt("nom", "Nom") +
            opt("famille", "Famille") +
            opt("locuteurs", "Population") +
            opt("vitalite", "Vitalité") +
            opt("audio", "Volume audio") +
            "</select>",
        ) +
        "</div>" +
        "</div>" +
        '<div class="kn-etat-filtres"><p id="kn-count" class="kn-compte" role="status" aria-live="polite"></p>' +
        '<div class="kn-actifs" id="kn-actifs"></div>' +
        '<button type="button" class="kn-effacer" id="kn-reset" hidden>Tout effacer</button></div>' +
        '<div class="kn-table-cadre"><table class="kn-table">' +
        "<caption class='kn-sr'>Catalogue des langues du Tchad. Activez une ligne pour ouvrir la fiche de la langue.</caption>" +
        "<thead><tr>" +
        '<th scope="col" data-tri="nom" aria-sort="ascending"><button type="button">Langue</button></th>' +
        '<th scope="col" data-tri="famille"><button type="button">Famille</button></th>' +
        '<th scope="col">Région</th>' +
        '<th scope="col" class="kn-table__num" data-tri="locuteurs"><button type="button">Population</button></th>' +
        '<th scope="col" data-tri="vitalite"><button type="button">Vitalité</button></th>' +
        '<th scope="col" data-tri="audio"><button type="button">Ressources Kalam-na</button></th>' +
        '</tr></thead><tbody id="kn-cat-body"></tbody></table></div>' +
        '<div class="kn-plus" id="kn-plus" hidden><span class="kn-plus__n"></span>' +
        '<button type="button" id="kn-plus-btn" class="kn-btn kn-btn--ghost">Afficher 40 de plus</button>' +
        '<button type="button" id="kn-tout-btn" class="kn-plus__tout">Tout afficher</button></div>' +
        '<dialog class="kn-lfiche" id="kn-detail" aria-labelledby="kn-lfiche-nom">' +
        '<div class="kn-lfiche__barre" translate="no">' +
        '<button type="button" class="kn-lfiche__nav" data-pas="-1" aria-label="Langue précédente">&larr;</button>' +
        '<span class="kn-lfiche__rang" aria-live="polite"></span>' +
        '<button type="button" class="kn-lfiche__nav" data-pas="1" aria-label="Langue suivante">&rarr;</button>' +
        '<button type="button" class="kn-lfiche__fermer" data-fermer autofocus aria-label="Fermer la fiche">&times;</button>' +
        "</div>" +
        '<header class="kn-lfiche__tete"><h2 class="kn-lfiche__nom ling" id="kn-lfiche-nom"></h2>' +
        '<p class="kn-lfiche__ids"></p></header>' +
        '<div class="kn-lfiche__corps"></div>' +
        "</dialog>";

      var els = {
        q: document.getElementById("kn-q"),
        famille: document.getElementById("kn-famille"),
        region: document.getElementById("kn-region"),
        risque: document.getElementById("kn-risque"),
        statut: document.getElementById("kn-statut"),
        tri: document.getElementById("kn-tri"),
        count: document.getElementById("kn-count"),
        actifs: document.getElementById("kn-actifs"),
        reset: document.getElementById("kn-reset"),
        body: document.getElementById("kn-cat-body"),
        plus: document.getElementById("kn-plus"),
        detail: document.getElementById("kn-detail"),
      };
      var CHAMPS = ["q", "famille", "region", "risque", "statut", "tri"];
      var LIBELLES = {
        famille: "Famille",
        region: "Région",
        risque: "Vitalité",
        statut: "Ressources",
      };
      var etat = { limite: PAS };
      var courant = []; // liste filtrée et triée, pour la navigation dans les fiches
      var ouverte = -1; // position de la fiche ouverte dans `courant`

      var tris = {
        nom: function (a, b) {
          return a.nom.localeCompare(b.nom, "fr");
        },
        famille: function (a, b) {
          return (
            (a.phylum || "").localeCompare(b.phylum || "", "fr") ||
            branche(a).localeCompare(branche(b), "fr") ||
            a.nom.localeCompare(b.nom, "fr")
          );
        },
        locuteurs: function (a, b) {
          return (b.locuteurs || -1) - (a.locuteurs || -1);
        },
        vitalite: function (a, b) {
          var ra = a.egids ? EGIDS_RANG[a.egids] : -1,
            rb = b.egids ? EGIDS_RANG[b.egids] : -1;
          return rb - ra || a.nom.localeCompare(b.nom, "fr");
        },
        audio: function (a, b) {
          return (
            (b.nb_audios || 0) - (a.nb_audios || 0) ||
            (b.documentee ? 1 : 0) - (a.documentee ? 1 : 0) ||
            a.nom.localeCompare(b.nom, "fr")
          );
        },
      };

      function filtrer() {
        var q = norm(etat.q);
        return langues
          .filter(function (l) {
            l._lieu = "";
            if (
              q &&
              graphies(l).indexOf(q) === -1 &&
              !(l._lieu = lieuTrouve(l, etat.q))
            )
              return false;
            if (etat.famille && l.phylum !== etat.famille) return false;
            if (etat.region && regionsFiltre(l).indexOf(etat.region) === -1)
              return false;
            if (etat.risque && l.risque !== etat.risque) return false;
            if (etat.statut === "documentee" && !l.documentee) return false;
            if (etat.statut && etat.statut !== "documentee" && !l[etat.statut])
              return false;
            return true;
          })
          .sort(tris[etat.tri] || tris.nom);
      }

      function ligne(l) {
        var prov = regionsDe(l);
        var provHTML = prov.length
          ? (l._lieu &&
            l._lieu !== "localisation" &&
            prov.indexOf(l._lieu) === -1
              ? '<span class="kn-table__lieu">' + e(l._lieu) + "</span>"
              : "") +
            e(prov.slice(0, 2).join(", ")) +
            (prov.length > 2
              ? ' <span class="kn-cat__plus">+' + (prov.length - 2) + "</span>"
              : "")
          : (l.regions_vehiculaires || []).length >= 23
            ? "Toutes (véhiculaire)"
            : "";
        var aussi = autresNoms(l);
        var br = branche(l);
        return (
          '<tr class="kn-table__ligne" data-i="' +
          l.__i +
          '" tabindex="0" ' +
          'aria-label="' +
          e(l.nom + (l.iso ? " (" + l.iso + ")" : "") + " — ouvrir la fiche") +
          '">' +
          '<td class="kn-table__langue" data-th="Langue"><span class="kn-table__nom ling" translate="no">' +
          e(l.nom) +
          "</span>" +
          (l.nom_par
            ? ' <span class="kn-table__par" translate="no">(' +
              e(l.nom_par) +
              ")</span>"
            : "") +
          (l.iso
            ? '<span class="kn-table__iso" translate="no">' +
              e(l.iso) +
              "</span>"
            : "") +
          (aussi.length
            ? '<span class="kn-table__aussi">aussi <span translate="no">' +
              e(aussi.slice(0, 4).join(", ")) +
              (aussi.length > 4 ? "…" : "") +
              "</span></span>"
            : "") +
          "</td>" +
          '<td data-th="Famille"><span class="kn-table__famille">' +
          e(l.phylum) +
          "</span>" +
          (br ? '<span class="kn-table__branche">' + e(br) + "</span>" : "") +
          "</td>" +
          '<td data-th="Région" class="kn-table__prov">' +
          provHTML +
          "</td>" +
          '<td data-th="Population" class="kn-table__num">' +
          population(l) +
          "</td>" +
          '<td data-th="Vitalité" class="kn-table__vit">' +
          (l.egids
            ? jauge(l) +
              '<span class="kn-table__vitlib">' +
              e(l.egids_libelle || "") +
              "</span>"
            : l.statut
              ? '<span class="kn-table__vitlib">' + e(l.statut) + "</span>"
              : l.aes
                ? '<span class="kn-table__vitlib">' + e(l.aes) + " (AES)</span>"
                : "") +
          "</td>" +
          '<td data-th="Ressources" class="kn-table__res">' +
          etiquettesRessources(l, true) +
          '<span class="kn-table__fleche" aria-hidden="true" translate="no">&rarr;</span></td>' +
          "</tr>"
        );
      }

      function rendre(garderLimite) {
        CHAMPS.forEach(function (k) {
          etat[k] = els[k].value;
        });
        if (!garderLimite) etat.limite = PAS;
        courant = filtrer();
        var visibles = courant.slice(0, etat.limite);

        els.count.innerHTML =
          courant.length === langues.length
            ? "<b>" + langues.length + "</b> langues"
            : "<b>" +
              courant.length +
              "</b> sur " +
              langues.length +
              " langues";
        if (etat.q && norm(etat.q).length > 2) {
          els.count.innerHTML +=
            ' <a class="kn-compte__atlas" href="' +
            ROOT +
            "atlas.html#q=" +
            encodeURIComponent(etat.q) +
            '">Chercher ce lieu sur l\'atlas <span aria-hidden="true">&rarr;</span></a>';
        }

        // filtres actifs, retirables un par un
        var puces = [];
        if (etat.q) puces.push(["q", "« " + etat.q + " »"]);
        ["famille", "region", "risque", "statut"].forEach(function (k) {
          if (etat[k])
            puces.push([
              k,
              LIBELLES[k] + " : " + els[k].options[els[k].selectedIndex].text,
            ]);
        });
        els.actifs.innerHTML = puces
          .map(function (p) {
            return (
              '<button type="button" class="kn-puce-filtre" data-champ="' +
              p[0] +
              '">' +
              e(p[1]) +
              ' <span aria-hidden="true">&times;</span><span class="kn-sr"> — retirer ce filtre</span></button>'
            );
          })
          .join("");
        els.reset.hidden = puces.length < 2;

        // composition .. segment actif
        hote.querySelectorAll(".kn-compo__seg").forEach(function (b) {
          b.setAttribute(
            "aria-pressed",
            b.getAttribute("data-famille") === etat.famille ? "true" : "false",
          );
        });
        hote.querySelectorAll(".kn-compo__part").forEach(function (b) {
          b.classList.toggle(
            "est-active",
            b.getAttribute("data-famille") === etat.famille,
          );
        });
        hote
          .querySelector(".kn-compo")
          .classList.toggle("est-filtree", !!etat.famille);
        var desc = document.getElementById("kn-compo-desc");
        desc.innerHTML =
          etat.famille && FAMILLES[etat.famille]
            ? "<b>" + e(etat.famille) + ".</b> " + e(FAMILLES[etat.famille])
            : "";
        desc.hidden = !desc.innerHTML;

        // en-têtes de tri
        hote.querySelectorAll("th[data-tri]").forEach(function (th) {
          if (th.getAttribute("data-tri") === etat.tri) {
            th.setAttribute(
              "aria-sort",
              etat.tri === "nom" || etat.tri === "famille"
                ? "ascending"
                : "descending",
            );
          } else th.removeAttribute("aria-sort");
        });

        els.body.innerHTML = courant.length
          ? visibles.map(ligne).join("")
          : '<tr class="kn-table__vide"><td colspan="6">Aucune langue ne correspond à ces critères. ' +
            '<button type="button" class="kn-lien" data-effacer>Effacer les filtres</button></td></tr>';

        var reste = courant.length - visibles.length;
        els.plus.hidden = reste <= 0;
        if (reste > 0) {
          els.plus.querySelector(".kn-plus__n").textContent =
            visibles.length + " affichées sur " + courant.length;
          document.getElementById("kn-plus-btn").textContent =
            "Afficher " + Math.min(PAS, reste) + " de plus";
        }
        document.dispatchEvent(
          new CustomEvent("kn:contenu-rendu", { detail: { racine: hote } }),
        );
      }

      function effacer() {
        els.q.value = "";
        els.famille.value = "";
        els.region.value = "";
        els.risque.value = "";
        els.statut.value = "";
        rendre(false);
      }

      CHAMPS.forEach(function (k) {
        els[k].addEventListener(k === "q" ? "input" : "change", function () {
          rendre(false);
        });
      });
      els.reset.addEventListener("click", function () {
        effacer();
        els.q.focus();
      });
      els.actifs.addEventListener("click", function (ev) {
        var b = ev.target.closest(".kn-puce-filtre");
        if (!b) return;
        els[b.getAttribute("data-champ")].value = "";
        rendre(false);
        (els.actifs.querySelector(".kn-puce-filtre") || els.q).focus();
      });
      hote.querySelector(".kn-compo").addEventListener("click", function (ev) {
        var b = ev.target.closest(".kn-compo__seg");
        if (!b) return;
        var fam = b.getAttribute("data-famille");
        els.famille.value = etat.famille === fam ? "" : fam;
        rendre(false);
      });
      hote.querySelector("thead").addEventListener("click", function (ev) {
        var th = ev.target.closest("th[data-tri]");
        if (!th) return;
        els.tri.value = th.getAttribute("data-tri");
        rendre(false);
      });
      document
        .getElementById("kn-plus-btn")
        .addEventListener("click", function () {
          etat.limite += PAS;
          rendre(true);
        });
      document
        .getElementById("kn-tout-btn")
        .addEventListener("click", function () {
          etat.limite = langues.length;
          rendre(true);
        });
      els.body.addEventListener("click", function (ev) {
        if (ev.target.closest("[data-effacer]")) {
          effacer();
          return;
        }
        if (ev.target.closest("a")) return;
        var tr = ev.target.closest(".kn-table__ligne");
        if (tr) ouvrir(+tr.getAttribute("data-i"));
      });
      els.body.addEventListener("keydown", function (ev) {
        var tr = ev.target.closest(".kn-table__ligne");
        if (!tr) return;
        if (ev.key === "Enter" || ev.key === " ") {
          ev.preventDefault();
          ouvrir(+tr.getAttribute("data-i"));
        } else if (ev.key === "ArrowDown" && tr.nextElementSibling) {
          ev.preventDefault();
          tr.nextElementSibling.focus();
        } else if (ev.key === "ArrowUp" && tr.previousElementSibling) {
          ev.preventDefault();
          tr.previousElementSibling.focus();
        }
      });

      // ------------------------------------------------------- la fiche
      var declencheur = null;
      function ouvrir(i) {
        var l = langues[i];
        if (!l) return;
        ouverte = courant.indexOf(l);
        if (ouverte === -1) {
          courant = [l];
          ouverte = 0;
        }
        remplirFiche(l, els.detail, ouverte + 1, courant.length);
        majNav();
        if (!els.detail.open) {
          declencheur = document.activeElement;
          if (typeof els.detail.showModal === "function")
            els.detail.showModal();
          else els.detail.setAttribute("open", "");
          document.documentElement.classList.add("kn-modale-ouverte");
        }
        if (l.iso && window.history && history.replaceState) {
          history.replaceState(null, "", "#" + l.iso);
        }
      }
      function majNav() {
        els.detail.querySelector('[data-pas="-1"]').disabled = ouverte <= 0;
        els.detail.querySelector('[data-pas="1"]').disabled =
          ouverte >= courant.length - 1;
      }
      function naviguer(pas) {
        var j = ouverte + pas;
        if (j < 0 || j >= courant.length) return;
        ouvrir(courant[j].__i);
      }
      function fermer() {
        if (els.detail.open) els.detail.close();
      }
      els.detail.addEventListener("close", function () {
        document.documentElement.classList.remove("kn-modale-ouverte");
        if (window.history && history.replaceState)
          history.replaceState(null, "", location.pathname + location.search);
        // le focus revient à la ligne de la langue affichée en dernier
        var l = courant[ouverte];
        var tr = l && els.body.querySelector('[data-i="' + l.__i + '"]');
        (tr || declencheur || els.q).focus();
      });
      els.detail.addEventListener("click", function (ev) {
        if (ev.target === els.detail || ev.target.closest("[data-fermer]")) {
          fermer();
          return;
        }
        var nav = ev.target.closest(".kn-lfiche__nav");
        if (nav && !nav.disabled) naviguer(+nav.getAttribute("data-pas"));
      });
      els.detail.addEventListener("keydown", function (ev) {
        if (ev.target.matches("input, select, textarea")) return;
        if (ev.key === "ArrowRight") {
          ev.preventDefault();
          naviguer(document.dir === "rtl" ? -1 : 1);
        } else if (ev.key === "ArrowLeft") {
          ev.preventDefault();
          naviguer(document.dir === "rtl" ? 1 : -1);
        }
      });

      // ------------------------------------------------ ancres et liens profonds
      /* langues.html#fub ouvre la fiche ; langues.html#corpus_audio,
       #Tandjilé ou #Niger-Congo pré-filtrent le catalogue. */
      function depuisAncre(defiler) {
        var h = "";
        try {
          h = decodeURIComponent((location.hash || "").slice(1));
        } catch (err) {
          h = location.hash.slice(1);
        }
        if (!h) return;
        var l = langues.filter(function (x) {
          return x.iso === h;
        })[0];
        if (l) {
          ouvrir(l.__i);
          return;
        }
        function existe(sel, v) {
          for (var i = 0; i < sel.options.length; i++)
            if (sel.options[i].value === v) return true;
          return false;
        }
        if (existe(els.statut, h)) els.statut.value = h;
        else if (existe(els.region, h)) els.region.value = h;
        else if (existe(els.famille, h)) els.famille.value = h;
        else return;
        rendre(false);
        if (defiler)
          hote.scrollIntoView({ block: "start", behavior: "smooth" });
      }

      rendre(false);
      depuisAncre(false);
      window.addEventListener("hashchange", function () {
        depuisAncre(true);
      });
    })
    .catch(function (err) {
      hote.innerHTML =
        '<p class="kn-empty">Le catalogue n\'a pas pu être chargé (' +
        e(err.message) +
        "). Les données restent disponibles dans <code>data/langues_tchad.csv</code>.</p>";
    });
})();
