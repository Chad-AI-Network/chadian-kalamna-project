/* ==========================================================================
   Kalam-na (Atlas linguistique du Tchad (atlas.qmd))

   Je fais ce commentaire dans le but que ce travail soit continuel et qu'il impactera tous mes compatriotes; donc je vous demande de bien veuiller dessus.

   Données : assets/data/carte.json (scripts/build_carte.py) etàla demande,
   assets/data/langues_descriptions.json (scripts/build_langues.py).

   La carte ne dessine que ce qui est documenté :
   - les zones sont les régions administratives où le catalogue situe la langue ;
   - le point d'une langue est le point de référence de Glottolog (indicatif) ;
   - une localité n'est placée que si elle a été retrouvée sans ambiguïté
     (GeoNames, Natural Earth) ou relevée et vérifiée par le projet.
   Aucune bibliothèque : SVG, pointeurs et requestAnimationFrame.
   ========================================================================== */
(function () {
  "use strict";

  var hote = document.getElementById("kn-atlas");
  if (!hote || hote.dataset.demarre) return;
  hote.dataset.demarre = "1"; // une seule fois, même si le script est inclus deux fois

  var ROOT = (function () {
    var l = document.querySelector('link[href$="assets/css/kalam-na.css"]');
    return l
      ? l.getAttribute("href").replace(/assets\/css\/kalam-na\.css.*$/, "")
      : "";
  })();
  var NS = "http://www.w3.org/2000/svg";
  var nf = new Intl.NumberFormat("fr-FR");
  var reduit = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var FAMILLES = [
    ["Afro-asiatique", "aa"],
    ["Nilo-saharienne", "ns"],
    ["Niger-Congo", "nc"],
    ["Isolat", "is"],
    ["Langue des signes", "ls"],
    ["Non classée", "nc2"],
  ];
  var FAM_CLASSE = {};
  FAMILLES.forEach(function (f) {
    FAM_CLASSE[f[0]] = f[1];
  });
  var VITALITE = [
    ["Aucun", "v0", "Aucun risque"],
    ["Faible", "v1", "Risque faible"],
    ["Élevé", "v2", "Risque élevé"],
    ["Très élevé", "v3", "Risque très élevé"],
    ["Critique", "v4", "Risque critique"],
    ["éteinte", "v5", "Éteinte (sources)"],
    ["", "vx", "Non évaluée par l'atlas"],
  ];
  function classeVie(l) {
    if (l.statut === "éteinte") return "v5";
    if (l.statut === "quasi éteinte") return "v4";
    return VIT_CLASSE[l.risque || ""] || "vx";
  }
  function cleVie(l) {
    if (l.statut === "éteinte") return "éteinte";
    if (l.statut === "quasi éteinte") return "Critique";
    return l.risque || "";
  }
  var VIT_CLASSE = {};
  VITALITE.forEach(function (v) {
    VIT_CLASSE[v[0]] = v[1];
  });
  var RISQUE = { Aucun: 0, Faible: 1, Élevé: 2, "Très élevé": 3, Critique: 4 };
  var BRANCHES = { Chadic: "Tchadique", Semitic: "Sémitique" };

  // -------------------------------------- utilitaires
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
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase();
  }
  function el(nom, attrs, parent) {
    var n = document.createElementNS(NS, nom);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  function noTr(h) {
    return '<span translate="no">' + h + "</span>";
  }
  function duree(min) {
    var h = Math.floor(min / 60),
      m = Math.round(min % 60);
    return h ? h + " h " + String(m).padStart(2, "0") : m + " min";
  }
  function degres(lonlat) {
    var lon = lonlat[0],
      lat = lonlat[1];
    return (
      Math.abs(lat).toFixed(2).replace(".", ",") +
      "° " +
      (lat >= 0 ? "N" : "S") +
      ", " +
      Math.abs(lon).toFixed(2).replace(".", ",") +
      "° " +
      (lon >= 0 ? "E" : "O")
    );
  }

  // ------------------------------------- état
  var VILLES_NOMS = {},
    VILLES_G = [];
  var D = null,
    LANGUES = [],
    PAR_ISO = {},
    PAR_REGION = {},
    PAR_VEHIC = {},
    REGIONS = {};
  var DESCRIPTIONS = null,
    attenteDesc = null;
  var etat = {
    vue: "accueil",
    iso: null,
    region: null,
    couleur: "famille",
    filtre: "",
    famille: "",
  };
  var couches = {
    points: true,
    localites: true,
    villes: true,
    eau: true,
    noms: true,
    departements: true,
  };

  var carteEl = hote.querySelector("[data-kn-carte]");
  var svg = carteEl.querySelector("svg");
  var etiq = carteEl.querySelector(".kn-atlas__etiquettes");
  var bulle = carteEl.querySelector(".kn-atlas__bulle");
  var panneau = hote.querySelector("[data-kn-panneau]");
  var legende = carteEl.querySelector("[data-kn-legende]");

  // transformation écran : x_ecran = tx + s * x_carte
  var T = { s: 1, tx: 0, ty: 0 },
    sMin = 0.3,
    sMax = 40,
    sFit = 1;
  var gMonde,
    gEcran,
    gPoints,
    gLoc,
    gVilles,
    gNomsReg,
    regionsEls = {},
    depsEls = {},
    DEPS = {},
    gDeps,
    gTrouve,
    pointsEls = {};

  // -------------------------------------------------------------- chargement
  fetch(ROOT + "assets/data/carte.json")
    .then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    })
    .then(function (d) {
      D = d;
      // Nom d'usage français d'abord (data/noms_francais.csv) ; le nom du catalogue
      // (Ethnologue) suit entre parenthèses quand il est différent.
      d.langues.forEach(function (l) {
        l.nom_int = l.nom;
        if (l.nom_fr) l.nom = l.nom_fr;
        l.nom_par =
          l.nom_int !== l.nom ? l.nom_int.replace(/\s*\((.*)\)/, ", $1") : "";
      });
      LANGUES = d.langues.slice().sort(function (a, b) {
        return a.nom.localeCompare(b.nom, "fr");
      });
      LANGUES.forEach(function (l) {
        PAR_ISO[l.iso] = l;
        l._q = norm(
          [
            l.nom,
            l.nom_int,
            l.iso,
            l.glottocode,
            l.nom_atlas,
            l.nom_ethnologue,
            l.nom_glottolog,
            l.autres_noms,
            (l.dialectes || [])
              .map(function (x) {
                return x.nom;
              })
              .join(" "),
          ].join(" "),
        );
        (l.zones || []).forEach(function (z) {
          (PAR_REGION[z] = PAR_REGION[z] || []).push(l);
        });
        (l.zones_vehiculaires || []).forEach(function (z) {
          (PAR_VEHIC[z] = PAR_VEHIC[z] || []).push(l);
        });
      });
      d.regions.forEach(function (r) {
        REGIONS[r.id] = r;
      });
      construireCarte();
      construireLegende();
      lireAncre(false) || afficherAccueil();
      hote.classList.add("is-pret");
    })
    .catch(function () {
      panneau.innerHTML =
        '<p class="kn-atlas__charge">L\'atlas n\'a pas pu être chargé. Rechargez la page, ou consultez le <a href="' +
        ROOT +
        'langues.html">catalogue des langues</a>.</p>';
    });

  // ------------------------------------------------------------ dessin carte
  function construireCarte() {
    var C = D.cadre;
    svg.setAttribute(
      "viewBox",
      "0 0 " + carteEl.clientWidth + " " + carteEl.clientHeight,
    );
    var defs = el("defs", {}, svg);
    var motif = el(
      "pattern",
      {
        id: "kn-atlas-hachure",
        width: 6,
        height: 6,
        patternUnits: "userSpaceOnUse",
        patternTransform: "rotate(45)",
      },
      defs,
    );
    el(
      "line",
      { x1: 0, y1: 0, x2: 0, y2: 6, class: "kn-atlas__hachure" },
      motif,
    );

    gMonde = el("g", { class: "kn-atlas__monde" }, svg);
    var gV = el("g", { class: "kn-atlas__voisins" }, gMonde);
    D.fond.voisins.forEach(function (v) {
      el("path", { d: v.d, "vector-effect": "non-scaling-stroke" }, gV);
    });
    el(
      "path",
      {
        d: D.fond.tchad,
        class: "kn-atlas__tchad-ombre",
        "vector-effect": "non-scaling-stroke",
      },
      gMonde,
    );
    var gR = el("g", { class: "kn-atlas__regions" }, gMonde);
    D.regions.forEach(function (r) {
      var p = el(
        "path",
        {
          d: r.d,
          class: "kn-atlas__region",
          "data-region": r.id,
          "vector-effect": "non-scaling-stroke",
        },
        gR,
      );
      regionsEls[r.id] = p;
    });
    gDeps = el("g", { class: "kn-atlas__departements" }, gMonde);
    (D.departements || []).forEach(function (x) {
      DEPS[x.id] = x;
      depsEls[x.id] = el(
        "path",
        {
          d: x.d,
          class: "kn-atlas__departement",
          "vector-effect": "non-scaling-stroke",
        },
        gDeps,
      );
    });
    var gE = el("g", { class: "kn-atlas__eau" }, gMonde);
    D.fond.rivieres.forEach(function (r) {
      el(
        "path",
        {
          d: r.d,
          class: "kn-atlas__riviere",
          "vector-effect": "non-scaling-stroke",
        },
        gE,
      );
    });
    D.fond.lacs.forEach(function (l) {
      el(
        "path",
        {
          d: l.d,
          class: "kn-atlas__lac",
          "vector-effect": "non-scaling-stroke",
        },
        gE,
      );
    });
    el(
      "path",
      {
        d: D.fond.tchad,
        class: "kn-atlas__frontiere",
        "vector-effect": "non-scaling-stroke",
      },
      gMonde,
    );

    // couche « écran » : positions recalculées à chaque mouvement, taille constante
    gEcran = el("g", { class: "kn-atlas__ecran" }, svg);
    gNomsReg = el("g", { class: "kn-atlas__noms" }, gEcran);
    D.fond.voisins.forEach(function (v) {
      var t = el("text", { class: "kn-atlas__nom-pays" }, gNomsReg);
      t.textContent = v.nom;
      t._xy = v.etiquette;
    });
    D.regions.forEach(function (r) {
      var t = el("text", { class: "kn-atlas__nom-region" }, gNomsReg);
      t.textContent = r.nom;
      t._xy = r.etiquette;
      t._region = r.id;
    });
    D.fond.lacs.forEach(function (l) {
      if (!l.nom) return;
      var t = el("text", { class: "kn-atlas__nom-lac" }, gNomsReg);
      t.textContent = l.nom;
      t._xy = l.etiquette;
    });
    gVilles = el("g", { class: "kn-atlas__villes" }, gEcran);
    D.fond.villes.forEach(function (v) {
      VILLES_NOMS[norm(v.nom)] = true;
    });
    D.fond.villes.forEach(function (v) {
      var g = el(
        "g",
        { class: "kn-atlas__ville" + (v.capitale ? " is-capitale" : "") },
        gVilles,
      );
      el("rect", { x: -2.5, y: -2.5, width: 5, height: 5 }, g);
      var t = el("text", { x: 6, y: 3.5 }, g);
      t.textContent = v.nom;
      g._xy = v.xy;
      g._rang = v.capitale ? 0 : v.rang || 9;
      g._l = v.nom.length * 5.6;
      VILLES_G.push(g);
    });
    VILLES_G.sort(function (a, b) {
      return a._rang - b._rang;
    });
    gLoc = el("g", { class: "kn-atlas__localites" }, gEcran);
    gPoints = el("g", { class: "kn-atlas__points" }, gEcran);
    gTrouve = el("g", { class: "kn-atlas__trouve" }, svg);
    LANGUES.forEach(function (l) {
      if (!l.point) return;
      var r = l.locuteurs
        ? Math.min(11, 3.2 + 0.0042 * Math.sqrt(l.locuteurs))
        : 3.4;
      if (l.statut === "éteinte") r = 3.4;
      var c = el(
        "circle",
        {
          r: r,
          class: "kn-atlas__point",
          "data-iso": l.iso,
          role: "button",
          "aria-label":
            l.nom +
            (l.point.hors_tchad ? " (point de référence hors du Tchad)" : ""),
        },
        gPoints,
      );
      if (!l.locuteurs) c.classList.add("is-sans-pop");
      if (l.statut === "éteinte") c.classList.add("is-eteinte");
      if (l.point.hors_tchad) c.classList.add("is-hors");
      c._xy = l.point.xy;
      c._r = r;
      c._l = l;
      pointsEls[l.iso] = c;
    });
    // ordre : les grands cercles dessous, les petits dessus (cliquables)
    Array.prototype.slice
      .call(gPoints.childNodes)
      .sort(function (a, b) {
        return b._r - a._r;
      })
      .forEach(function (n) {
        gPoints.appendChild(n);
      });
    colorerPoints();

    var w = carteEl.clientWidth,
      h = carteEl.clientHeight;
    var cad = cadreUtile();
    sFit = Math.min(cad.w / C.largeur, cad.h / C.hauteur) * 0.94;
    T.s = sFit;
    T.tx = cad.x + (cad.w - C.largeur * T.s) / 2;
    T.ty = cad.y + (cad.h - C.hauteur * T.s) / 2;
    sMin = sFit * 0.7;
    sMax = sFit * 28;
    appliquer();
    brancherInteractions();
    window.addEventListener("resize", function () {
      var ow = svg.viewBox.baseVal.width,
        oh = svg.viewBox.baseVal.height;
      var nw = carteEl.clientWidth,
        nh = carteEl.clientHeight;
      svg.setAttribute("viewBox", "0 0 " + nw + " " + nh);
      T.tx += (nw - ow) / 2;
      T.ty += (nh - oh) / 2;
      var c2 = cadreUtile();
      sFit = Math.min(c2.w / C.largeur, c2.h / C.hauteur) * 0.94;
      sMin = sFit * 0.7;
      sMax = sFit * 28;
      appliquer();
    });
  }

  // zone de la carte non couverte par le panneau (bureau : panneau à gauche ;
  // mobile : panneau en bas)
  function cadreUtile() {
    var w = carteEl.clientWidth,
      h = carteEl.clientHeight;
    var mobile = window.matchMedia("(max-width: 820px)").matches;
    if (mobile) {
      var ph = hote.querySelector(".kn-atlas__panneau").offsetHeight;
      return { x: 8, y: 8, w: w - 16, h: Math.max(160, h - ph - 16) };
    }
    var pw = hote.querySelector(".kn-atlas__panneau").offsetWidth + 24;
    return { x: pw, y: 16, w: Math.max(200, w - pw - 72), h: h - 32 };
  }

  var rafPrevu = false;
  function appliquer() {
    if (rafPrevu) return;
    rafPrevu = true;
    requestAnimationFrame(function () {
      rafPrevu = false;
      dessiner();
    });
  }
  function ecran(xy) {
    return [T.tx + T.s * xy[0], T.ty + T.s * xy[1]];
  }

  function dessiner() {
    gMonde.setAttribute(
      "transform",
      "translate(" + T.tx + "," + T.ty + ") scale(" + T.s + ")",
    );
    var z = T.s / sFit;
    hote.style.setProperty("--kn-atlas-zoom", z.toFixed(2));
    // noms des régions et pays
    Array.prototype.forEach.call(gNomsReg.childNodes, function (t) {
      var p = ecran(t._xy);
      t.setAttribute("x", p[0].toFixed(1));
      t.setAttribute("y", p[1].toFixed(1));
    });
    // Noms des chefs-lieux et des régions : posés par ordre d'importance, sans chevauchement.
    var occupe = [];
    function place(x0, y0, x1, y1) {
      for (var i = 0; i < occupe.length; i++) {
        var o = occupe[i];
        if (x0 < o[2] && x1 > o[0] && y0 < o[3] && y1 > o[1]) return false;
      }
      occupe.push([x0, y0, x1, y1]);
      return true;
    }
    if (couches.villes)
      VILLES_G.forEach(function (g) {
        if (g._rang > 2) return;
        var p = ecran(g._xy);
        g._libre = place(p[0] - 5, p[1] - 8, p[0] + 10 + g._l, p[1] + 8);
      });
    Array.prototype.forEach.call(gNomsReg.childNodes, function (t) {
      if (!t._region) return;
      var p = ecran(t._xy),
        d = t.textContent.length * 4.3;
      t.style.display = place(p[0] - d, p[1] - 10, p[0] + d, p[1] + 3)
        ? ""
        : "none";
    });
    if (couches.villes)
      VILLES_G.forEach(function (g) {
        if (g._rang <= 2) return;
        if (!(g._rang <= 4 || (g._rang <= 5 && z > 1.6) || z > 2.6)) {
          g._libre = false;
          return;
        }
        var p = ecran(g._xy);
        g._libre = place(p[0] - 5, p[1] - 8, p[0] + 10 + g._l, p[1] + 8);
      });
    gNomsReg.style.display = couches.noms ? "" : "none";
    gDeps.classList.toggle("is-visible", couches.departements && z > 1.5);
    // villes : les plus importantes d'abord, les autres en zoomant
    Array.prototype.forEach.call(gVilles.childNodes, function (g) {
      var p = ecran(g._xy);
      var vis = couches.villes && g._libre;
      g.style.display = vis ? "" : "none";
      if (vis)
        g.setAttribute(
          "transform",
          "translate(" + p[0].toFixed(1) + "," + p[1].toFixed(1) + ")",
        );
    });
    Array.prototype.forEach.call(gLoc.childNodes, function (g) {
      var p = ecran(g._xy);
      g.setAttribute(
        "transform",
        "translate(" + p[0].toFixed(1) + "," + p[1].toFixed(1) + ")",
      );
    });
    gLoc.style.display = couches.localites ? "" : "none";
    Array.prototype.forEach.call(gTrouve.childNodes, function (g) {
      var p = ecran(g._xy);
      g.setAttribute(
        "transform",
        "translate(" + p[0].toFixed(1) + "," + p[1].toFixed(1) + ")",
      );
    });
    var k = Math.min(1.6, Math.max(0.85, Math.sqrt(z) * 0.85));
    Array.prototype.forEach.call(gPoints.childNodes, function (c) {
      var p = ecran(c._xy);
      c.setAttribute("cx", p[0].toFixed(1));
      c.setAttribute("cy", p[1].toFixed(1));
      c.setAttribute("r", (c._r * k).toFixed(2));
    });
    gPoints.style.display = couches.points ? "" : "none";
    poserEtiquettes(z);
  }

  // étiquettes en pastilles : la langue choisie, celle survolée et, en
  // zoomant, toutes celles qui tiennent sans se chevaucher.
  var survolIso = null;
  function poserEtiquettes(z) {
    var w = carteEl.clientWidth,
      h = carteEl.clientHeight;
    var cad = cadreUtile();
    var prises = [],
      html = [];
    function libre(x, y, lw) {
      var b = [x - lw / 2 - 3, y - 13, x + lw / 2 + 3, y + 13];
      for (var i = 0; i < prises.length; i++) {
        var p = prises[i];
        if (b[0] < p[2] && b[2] > p[0] && b[1] < p[3] && b[3] > p[1])
          return false;
      }
      prises.push(b);
      return true;
    }
    function poser(l, cls) {
      if (!l.point || !couches.points) return;
      var c = pointsEls[l.iso];
      if (!c) return;
      var p = ecran(l.point.xy);
      if (p[0] < -40 || p[1] < -20 || p[0] > w + 40 || p[1] > h + 20) return;
      var lw = l.nom.length * 6.6 + 18;
      var y = p[1] - c._r * 1.2 - 14;
      if (cls === "is-auto" && (p[0] < cad.x - 10 || !libre(p[0], y, lw)))
        return;
      if (cls !== "is-auto") libre(p[0], y, lw);
      html.push(
        '<span class="kn-atlas__etiq ' +
          cls +
          " kn-atlas__etiq--" +
          (FAM_CLASSE[l.phylum] || "nc2") +
          '" style="transform:translate(' +
          p[0].toFixed(1) +
          "px," +
          y.toFixed(1) +
          'px) translate(-50%,-50%)">' +
          e(l.nom) +
          "</span>",
      );
    }
    if (etat.iso && PAR_ISO[etat.iso]) poser(PAR_ISO[etat.iso], "is-choisie");
    if (survolIso && survolIso !== etat.iso && PAR_ISO[survolIso])
      poser(PAR_ISO[survolIso], "is-survol");
    if (z > 2.1 && !etat.iso) {
      var vis = LANGUES.filter(function (l) {
        return (
          visible(l) &&
          (!etat.region || (l.zones || []).indexOf(etat.region) !== -1)
        );
      })
        .slice()
        .sort(function (a, b) {
          return (b.locuteurs || 0) - (a.locuteurs || 0);
        });
      var max = Math.min(80, Math.round(z * 14));
      for (var i = 0; i < vis.length && html.length < max; i++) {
        if (vis[i].iso === etat.iso || vis[i].iso === survolIso) continue;
        poser(vis[i], "is-auto");
      }
    } else if (etat.iso) {
      // langue choisie : ses localités nommées
      var l = PAR_ISO[etat.iso];
      (l.localites_situees || []).forEach(function (x) {
        if (couches.villes && VILLES_NOMS[norm(x.lieu)] && T.s / sFit > 1.6)
          return; // déjà nommée par la couche des villes
        var p = ecran(x.xy);
        var lw = x.nom.length * 6.4 + 14;
        if (libre(p[0], p[1] + 16, lw))
          html.push(
            '<span class="kn-atlas__etiq is-lieu" style="transform:translate(' +
              p[0].toFixed(1) +
              "px," +
              (p[1] + 16).toFixed(1) +
              'px) translate(-50%,-50%)">' +
              e(x.nom) +
              "</span>",
          );
      });
    }
    etiq.innerHTML = html.join("");
  }
  function visible(l) {
    if (etat.famille && l.phylum !== etat.famille) return false;
    if (etat.filtre && l._q.indexOf(etat.filtre) === -1) return false;
    return true;
  }

  function colorerPoints() {
    Object.keys(pointsEls).forEach(function (iso) {
      var c = pointsEls[iso],
        l = c._l;
      var cls =
        etat.couleur === "famille"
          ? "f-" + (FAM_CLASSE[l.phylum] || "nc2")
          : "f-" + classeVie(l);
      c.setAttribute(
        "class",
        "kn-atlas__point " +
          cls +
          (l.locuteurs ? "" : " is-sans-pop") +
          (l.statut === "éteinte" ? " is-eteinte" : "") +
          (l.point.hors_tchad ? " is-hors" : "") +
          (etat.iso === iso ? " is-choisi" : "") +
          (visible(l) ? "" : " is-masque") +
          (etat.iso && etat.iso !== iso ? " is-retrait" : "") +
          (etat.region &&
          (l.zones || []).indexOf(etat.region) === -1 &&
          (l.zones_vehiculaires || []).indexOf(etat.region) === -1
            ? " is-retrait"
            : ""),
      );
    });
  }

  // ------------------------------------------------------------ légende
  function construireLegende() {
    var items =
      etat.couleur === "famille"
        ? FAMILLES.filter(function (f) {
            return LANGUES.some(function (l) {
              return l.phylum === f[0];
            });
          }).map(function (f) {
            var n = LANGUES.filter(function (l) {
              return l.phylum === f[0];
            }).length;
            return (
              '<button type="button" class="kn-atlas__leg' +
              (etat.famille === f[0] ? " is-actif" : "") +
              '" data-kn-famille="' +
              e(f[0]) +
              '" aria-pressed="' +
              (etat.famille === f[0]) +
              '"><i class="f-' +
              f[1] +
              '"></i>' +
              e(f[0]) +
              ' <b class="kn-num">' +
              n +
              "</b></button>"
            );
          })
        : VITALITE.map(function (v) {
            var n = LANGUES.filter(function (l) {
              return cleVie(l) === v[0];
            }).length;
            return n
              ? '<span class="kn-atlas__leg"><i class="f-' +
                  v[1] +
                  '"></i>' +
                  e(v[2]) +
                  ' <b class="kn-num">' +
                  n +
                  "</b></span>"
              : "";
          });
    legende.innerHTML =
      '<p class="kn-atlas__leg-titre">' +
      (etat.couleur === "famille"
        ? "Familles"
        : "Risque de disparition (atlas)") +
      "</p>" +
      items.join("") +
      '<p class="kn-atlas__leg-note"><span class="kn-atlas__leg-taille" aria-hidden="true"><i></i><i></i><i></i></span> taille : population estimée · <span class="kn-atlas__leg-creux" aria-hidden="true"></span> sans estimation</p>';
  }

  // ---------------------------------------------------------- interactions
  function brancherInteractions() {
    var pointeurs = {},
      dep = null,
      pince = null,
      bouge = false;

    carteEl.addEventListener(
      "wheel",
      function (ev) {
        ev.preventDefault();
        var r = carteEl.getBoundingClientRect();
        zoomerAutour(
          ev.clientX - r.left,
          ev.clientY - r.top,
          Math.exp(-ev.deltaY * (ev.deltaMode ? 0.05 : 0.0018)),
        );
      },
      { passive: false },
    );

    carteEl.addEventListener("pointerdown", function (ev) {
      if (
        ev.target.closest(
          ".kn-atlas__outils, .kn-atlas__couches, .kn-atlas__legende",
        )
      )
        return;
      pointeurs[ev.pointerId] = { x: ev.clientX, y: ev.clientY };
      carteEl.setPointerCapture(ev.pointerId);
      var ids = Object.keys(pointeurs);
      if (ids.length === 1) {
        dep = { x: ev.clientX, y: ev.clientY, tx: T.tx, ty: T.ty };
        bouge = false;
      }
      if (ids.length === 2) {
        var a = pointeurs[ids[0]],
          b = pointeurs[ids[1]];
        pince = { d: Math.hypot(a.x - b.x, a.y - b.y), s: T.s };
      }
      arreterAnim();
    });
    carteEl.addEventListener("pointermove", function (ev) {
      if (!pointeurs[ev.pointerId]) {
        survoler(ev);
        return;
      }
      pointeurs[ev.pointerId] = { x: ev.clientX, y: ev.clientY };
      var ids = Object.keys(pointeurs);
      if (ids.length === 2 && pince) {
        var a = pointeurs[ids[0]],
          b = pointeurs[ids[1]];
        var r = carteEl.getBoundingClientRect();
        var d = Math.hypot(a.x - b.x, a.y - b.y);
        zoomerAutour(
          (a.x + b.x) / 2 - r.left,
          (a.y + b.y) / 2 - r.top,
          (pince.s * d) / pince.d / T.s,
        );
        bouge = true;
      } else if (dep) {
        var dx = ev.clientX - dep.x,
          dy = ev.clientY - dep.y;
        if (Math.abs(dx) + Math.abs(dy) > 4) bouge = true;
        if (bouge) {
          T.tx = dep.tx + dx;
          T.ty = dep.ty + dy;
          carteEl.classList.add("is-glisse");
          appliquer();
          masquerBulle();
        }
      }
    });
    function fin(ev) {
      if (!pointeurs[ev.pointerId]) return;
      delete pointeurs[ev.pointerId];
      if (Object.keys(pointeurs).length < 2) pince = null;
      if (!Object.keys(pointeurs).length) {
        carteEl.classList.remove("is-glisse");
        if (!bouge) cliquer(ev);
        dep = null;
      }
    }
    carteEl.addEventListener("pointerup", fin);
    carteEl.addEventListener("pointercancel", function (ev) {
      delete pointeurs[ev.pointerId];
      dep = null;
      pince = null;
    });
    carteEl.addEventListener("pointerleave", function () {
      if (!dep) {
        masquerBulle();
        survolRegion(null);
        survolPoint(null);
      }
    });
    carteEl.addEventListener("dblclick", function (ev) {
      var r = carteEl.getBoundingClientRect();
      animerVers(T.s * 2, ev.clientX - r.left, ev.clientY - r.top);
    });

    hote.querySelectorAll("[data-kn-zoom]").forEach(function (b) {
      b.addEventListener("click", function () {
        var v = +b.getAttribute("data-kn-zoom");
        if (!v) {
          recadrer();
          return;
        }
        var c = cadreUtile();
        animerVers(T.s * (v > 0 ? 1.8 : 1 / 1.8), c.x + c.w / 2, c.y + c.h / 2);
      });
    });
    hote.querySelectorAll('input[name="kn-couleur"]').forEach(function (i) {
      i.addEventListener("change", function () {
        etat.couleur = i.value;
        colorerPoints();
        construireLegende();
      });
    });
    hote.querySelectorAll("[data-kn-couche]").forEach(function (i) {
      i.addEventListener("change", function () {
        couches[i.getAttribute("data-kn-couche")] = i.checked;
        hote.classList.toggle("sans-eau", !couches.eau);
        appliquer();
      });
    });
    legende.addEventListener("click", function (ev) {
      var b = ev.target.closest("[data-kn-famille]");
      if (!b) return;
      var f = b.getAttribute("data-kn-famille");
      etat.famille = etat.famille === f ? "" : f;
      construireLegende();
      colorerPoints();
      appliquer();
      if (etat.vue === "accueil") majListe();
    });

    // clavier : flèches pour se déplacer, + et − pour zoomer, Échap pour revenir
    carteEl.tabIndex = 0;
    carteEl.addEventListener("keydown", function (ev) {
      var pas = 60,
        c = cadreUtile();
      if (ev.key === "ArrowLeft") T.tx += pas;
      else if (ev.key === "ArrowRight") T.tx -= pas;
      else if (ev.key === "ArrowUp") T.ty += pas;
      else if (ev.key === "ArrowDown") T.ty -= pas;
      else if (ev.key === "+" || ev.key === "=") {
        animerVers(T.s * 1.6, c.x + c.w / 2, c.y + c.h / 2);
        return;
      } else if (ev.key === "-") {
        animerVers(T.s / 1.6, c.x + c.w / 2, c.y + c.h / 2);
        return;
      } else return;
      ev.preventDefault();
      appliquer();
    });
    document.addEventListener("keydown", function (ev) {
      if (
        ev.key === "Escape" &&
        etat.vue !== "accueil" &&
        !ev.target.closest("input")
      ) {
        allerAccueil();
      }
    });

    // panneau mobile : poignée
    hote
      .querySelector(".kn-atlas__poignee")
      .addEventListener("click", function () {
        hote.classList.toggle("is-replie");
      });
    window.addEventListener("hashchange", function () {
      lireAncre(true);
    });
  }

  function cible(ev) {
    var n = document.elementFromPoint(ev.clientX, ev.clientY);
    return n;
  }
  function survoler(ev) {
    var n = cible(ev);
    if (!n) return;
    if (n.classList && n.classList.contains("kn-atlas__point")) {
      survolRegion(null);
      survolPoint(n.getAttribute("data-iso"));
      var l = PAR_ISO[n.getAttribute("data-iso")];
      montrerBulle(
        ev,
        "<b>" +
          e(l.nom) +
          (l.nom_par ? " (" + e(l.nom_par) + ")" : "") +
          "</b>" +
          (l.regions && l.regions.length
            ? "<span>" + e(l.regions.join(", ")) + "</span>"
            : ""),
      );
      carteEl.style.cursor = "pointer";
      return;
    }
    survolPoint(null);
    var reg = n.getAttribute && n.getAttribute("data-region");
    if (reg) {
      survolRegion(reg);
      var nb = (PAR_REGION[reg] || []).length,
        nv = (PAR_VEHIC[reg] || []).length;
      montrerBulle(
        ev,
        "<b>" +
          e(REGIONS[reg].nom) +
          "</b><span>" +
          nb +
          " langue" +
          (nb > 1 ? "s" : "") +
          " de la région" +
          (nv ? " + " + nv + " véhiculaire" : "") +
          "</span>",
      );
      carteEl.style.cursor = "pointer";
    } else {
      survolRegion(null);
      masquerBulle();
      carteEl.style.cursor = "";
    }
  }
  var regSurvol = null;
  function survolRegion(id) {
    if (regSurvol === id) return;
    if (regSurvol && regionsEls[regSurvol])
      regionsEls[regSurvol].classList.remove("is-survol");
    regSurvol = id;
    if (id && regionsEls[id]) regionsEls[id].classList.add("is-survol");
  }
  function survolPoint(iso) {
    if (survolIso === iso) return;
    survolIso = iso;
    appliquer();
  }
  function montrerBulle(ev, html) {
    var r = carteEl.getBoundingClientRect();
    bulle.innerHTML = html;
    bulle.hidden = false;
    var x = ev.clientX - r.left + 14,
      y = ev.clientY - r.top + 14;
    var bw = bulle.offsetWidth,
      bh = bulle.offsetHeight;
    if (x + bw > r.width - 8) x = ev.clientX - r.left - bw - 14;
    if (y + bh > r.height - 8) y = ev.clientY - r.top - bh - 14;
    bulle.style.transform = "translate(" + x + "px," + y + "px)";
  }
  function masquerBulle() {
    bulle.hidden = true;
  }

  function cliquer(ev) {
    var n = cible(ev);
    if (!n) return;
    if (n.classList && n.classList.contains("kn-atlas__point")) {
      choisirLangue(n.getAttribute("data-iso"), true);
      return;
    }
    var loc = n.closest && n.closest(".kn-atlas__localite");
    if (loc) {
      ouvrirLieu(loc.getAttribute("data-lieu"));
      return;
    }
    var reg = n.getAttribute && n.getAttribute("data-region");
    if (reg) {
      choisirRegion(reg, true);
      return;
    }
    if (etat.vue !== "accueil" && n.closest && n.closest("svg")) allerAccueil();
  }

  // ------------------------------------------------------------ animation
  var anim = null;
  function arreterAnim() {
    if (anim) {
      cancelAnimationFrame(anim);
      anim = null;
    }
  }
  function borner(s) {
    return Math.max(sMin, Math.min(sMax, s));
  }
  function zoomerAutour(px, py, f) {
    var s2 = borner(T.s * f),
      k = s2 / T.s;
    T.tx = px - (px - T.tx) * k;
    T.ty = py - (py - T.ty) * k;
    T.s = s2;
    appliquer();
    masquerBulle();
  }
  function animerVers(s2, px, py) {
    s2 = borner(s2);
    var k = s2 / T.s;
    allerA({ s: s2, tx: px - (px - T.tx) * k, ty: py - (py - T.ty) * k });
  }
  function allerA(but) {
    arreterAnim();
    if (reduit) {
      T.s = but.s;
      T.tx = but.tx;
      T.ty = but.ty;
      appliquer();
      return;
    }
    var de = { s: T.s, tx: T.tx, ty: T.ty },
      t0 = performance.now(),
      dur = 650;
    // interpolation du centre en coordonnées carte, de l'échelle en logarithme
    var c = cadreUtile(),
      cx = c.x + c.w / 2,
      cy = c.y + c.h / 2;
    var a = [(cx - de.tx) / de.s, (cy - de.ty) / de.s],
      b = [(cx - but.tx) / but.s, (cy - but.ty) / but.s];
    function pas(t) {
      var u = Math.min(1, (t - t0) / dur);
      var q = u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
      var s = Math.exp(Math.log(de.s) + (Math.log(but.s) - Math.log(de.s)) * q);
      var mx = a[0] + (b[0] - a[0]) * q,
        my = a[1] + (b[1] - a[1]) * q;
      T.s = s;
      T.tx = cx - mx * s;
      T.ty = cy - my * s;
      dessiner();
      anim = u < 1 ? requestAnimationFrame(pas) : null;
    }
    anim = requestAnimationFrame(pas);
  }
  function cadrerSur(b, zMax) {
    // b = [x0, y0, x1, y1] en unités carte
    var c = cadreUtile();
    var bw = Math.max(b[2] - b[0], 30),
      bh = Math.max(b[3] - b[1], 30);
    var s = Math.min(c.w / bw, c.h / bh) * 0.82;
    s = Math.min(s, sFit * (zMax || 6));
    s = borner(Math.max(s, sFit));
    var mx = (b[0] + b[2]) / 2,
      my = (b[1] + b[3]) / 2;
    allerA({ s: s, tx: c.x + c.w / 2 - mx * s, ty: c.y + c.h / 2 - my * s });
  }
  function recadrer() {
    var C = D.cadre,
      c = cadreUtile();
    var s = Math.min(c.w / C.largeur, c.h / C.hauteur) * 0.94;
    allerA({
      s: s,
      tx: c.x + (c.w - C.largeur * s) / 2,
      ty: c.y + (c.h - C.hauteur * s) / 2,
    });
  }
  function cadreLangue(l) {
    var b = [Infinity, Infinity, -Infinity, -Infinity];
    function ajoute(x, y) {
      b[0] = Math.min(b[0], x);
      b[1] = Math.min(b[1], y);
      b[2] = Math.max(b[2], x);
      b[3] = Math.max(b[3], y);
    }
    (l.zones || []).concat(l.zones_vehiculaires || []).forEach(function (z) {
      var r = REGIONS[z];
      if (r) {
        ajoute(r.cadre[0], r.cadre[1]);
        ajoute(r.cadre[2], r.cadre[3]);
      }
    });
    (l.localites_situees || []).forEach(function (x) {
      ajoute(x.xy[0], x.xy[1]);
    });
    if (l.point && (!l.point.hors_tchad || b[0] === Infinity))
      ajoute(l.point.xy[0], l.point.xy[1]);
    return b[0] === Infinity ? null : b;
  }

  // ------------------------------------------------------------ sélection
  function marquerZones(ids, cls) {
    Object.keys(regionsEls).forEach(function (id) {
      var p = regionsEls[id];
      p.classList.remove("is-zone", "is-region-choisie", "is-vehic");
      FAMILLES.forEach(function (f) {
        p.classList.remove("z-" + f[1]);
      });
    });
    (ids || []).forEach(function (id) {
      if (!regionsEls[id]) return;
      regionsEls[id].classList.add(cls);
      if (cls === "is-zone" && etat.iso)
        regionsEls[id].classList.add(
          "z-" + (FAM_CLASSE[PAR_ISO[etat.iso].phylum] || "nc2"),
        );
    });
    Object.keys(depsEls).forEach(function (id) {
      depsEls[id].setAttribute("class", "kn-atlas__departement");
    });
    hote.classList.toggle("a-zones", !!(ids && ids.length));
  }
  function marquerDeps(ids, cls) {
    (ids || []).forEach(function (id) {
      if (depsEls[id])
        depsEls[id].setAttribute("class", "kn-atlas__departement " + cls);
    });
  }
  function marquerVehic(ids) {
    (ids || []).forEach(function (id) {
      if (!regionsEls[id]) return;
      regionsEls[id].classList.add("is-vehic");
      if (etat.iso)
        regionsEls[id].classList.add(
          "z-" + (FAM_CLASSE[PAR_ISO[etat.iso].phylum] || "nc2"),
        );
    });
    if (ids && ids.length) hote.classList.add("a-zones");
  }
  function dessinerLocalites(l) {
    while (gLoc.firstChild) gLoc.removeChild(gLoc.firstChild);
    if (!l) return;
    (l.localites_situees || []).forEach(function (x) {
      var g = el(
        "g",
        {
          class:
            "kn-atlas__localite" +
            (x.type === "verifiee"
              ? " is-verifiee"
              : x.type === "repere"
                ? " is-repere"
                : ""),
          "data-lieu": x.lonlat.join(","),
        },
        gLoc,
      );
      if (x.type !== "repere")
        el("circle", { r: 7, class: "kn-atlas__localite-halo" }, g);
      el("circle", { r: x.type === "repere" ? 3 : 3.8 }, g);
      el("title", {}, g).textContent =
        x.nom + (x.precision ? " (" + x.precision + ")" : "");
      g._xy = x.xy;
    });
  }

  function choisirLangue(iso, depuisCarte) {
    var l = PAR_ISO[iso];
    if (!l) return;
    marquerLieu(null);
    etat.vue = "langue";
    etat.iso = iso;
    etat.region = null;
    hote.setAttribute("data-etat", "langue");
    hote.classList.remove("is-replie");
    marquerZones(l.zones, "is-zone");
    marquerVehic(l.zones_vehiculaires);
    marquerDeps(l.departements, "is-dep z-" + (FAM_CLASSE[l.phylum] || "nc2"));
    dessinerLocalites(l);
    colorerPoints();
    afficherLangue(l);
    var b = cadreLangue(l);
    if (b) cadrerSur(b, 5);
    else appliquer();
    ecrireAncre("langue=" + iso);
  }
  function choisirRegion(id) {
    var r = REGIONS[id];
    if (!r) return;
    marquerLieu(null);
    etat.vue = "region";
    etat.region = id;
    etat.iso = null;
    hote.setAttribute("data-etat", "region");
    hote.classList.remove("is-replie");
    marquerZones([id], "is-region-choisie");
    dessinerLocalites(null);
    colorerPoints();
    afficherRegion(r);
    cadrerSur(r.cadre, 4);
    ecrireAncre("region=" + id);
  }
  function allerAccueil() {
    marquerLieu(null);
    etat.vue = "accueil";
    etat.iso = null;
    etat.region = null;
    hote.setAttribute("data-etat", "accueil");
    marquerZones([], "");
    dessinerLocalites(null);
    colorerPoints();
    afficherAccueil();
    recadrer();
    ecrireAncre("");
  }

  // -------------------------------------------------------------- ancre URL
  var ecritureAncre = false;
  function ecrireAncre(v) {
    ecritureAncre = true;
    var url = location.pathname + location.search + (v ? "#" + v : "");
    history.replaceState(null, "", url);
    setTimeout(function () {
      ecritureAncre = false;
    }, 0);
  }
  function lireAncre(anime) {
    if (ecritureAncre) return false;
    var h = decodeURIComponent((location.hash || "").slice(1));
    var m = h.match(/^langue=([a-z]{3})$/) || h.match(/^([a-z]{3})$/);
    if (m && PAR_ISO[m[1]]) {
      choisirLangue(m[1]);
      return true;
    }
    m = h.match(/^region=([\w-]+)$/);
    if (m && REGIONS[m[1]]) {
      choisirRegion(m[1]);
      return true;
    }
    m = h.match(/^lieu=(-?[\d.]+,-?[\d.]+)$/);
    if (m) {
      afficherAccueil();
      ouvrirLieu(m[1]);
      return true;
    }
    m = h.match(/^q=(.+)$/);
    if (m) {
      etat.filtreBrut = m[1];
      etat.filtre = norm(m[1].trim());
      afficherAccueil();
      colorerPoints();
      return true;
    }
    return false;
  }

  // ================================================================ lieux
  // Répertoire national (23 000 localités), chargé à la première recherche.
  var LIEUX = null,
    attenteLieux = null;
  function chargerLieux() {
    if (LIEUX) return Promise.resolve(LIEUX);
    if (!attenteLieux) {
      attenteLieux = fetch(ROOT + "assets/data/lieux.json")
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          return r.json();
        })
        .then(function (d) {
          LIEUX = d.lieux.map(function (a) {
            var dep = d.departements[a[6]];
            return {
              nom: a[0],
              autres: a[1] ? a[1].split("|") : [],
              xy: [a[2], a[3]],
              lonlat: [a[4], a[5]],
              dep: dep[0],
              region: dep[1],
              type: d.types[a[7]],
              rang: a[7],
              source: d.sources[a[8]],
              langues: a[9] || [],
              _k: cleLieu(a[0]),
              _a: a[1] ? a[1].split("|").map(cleLieu) : [],
            };
          });
          return LIEUX;
        })
        .catch(function (x) {
          attenteLieux = null;
          throw x;
        });
    }
    return attenteLieux;
  }
  function cleLieu(s) {
    return norm(s)
      .replace(/[-'’ʼ.\s]+/g, " ")
      .trim();
  }
  function idZone(s) {
    return cleLieu(s).replace(/ /g, "-");
  }
  function km(a, b) {
    var dy = (a[1] - b[1]) * 111.2,
      dx = (a[0] - b[0]) * 111.2 * Math.cos(((a[1] + b[1]) * Math.PI) / 360);
    return Math.sqrt(dx * dx + dy * dy);
  }
  // nom exact, puis début de nom, puis début d'un mot ; à égalité, les lieux où une
  // langue est citée et les chefs-lieux d'abord
  function chercherLieux(q, max) {
    var k = cleLieu(q),
      res = [];
    if (k.length < 2 || !LIEUX) return res;
    LIEUX.forEach(function (l) {
      var n =
        l._k === k
          ? 0
          : l._a.indexOf(k) !== -1
            ? 1
            : l._k.indexOf(k) === 0
              ? 2
              : -1;
      if (n < 0 && k.length > 2) {
        if (l._k.indexOf(" " + k) !== -1) n = 3;
        else if (
          l._a.some(function (a) {
            return a.indexOf(k) === 0;
          })
        )
          n = 4;
      }
      if (n >= 0)
        res.push([n * 10 + l.rang * 2 - (l.langues.length ? 3 : 0), l]);
    });
    res.sort(function (a, b) {
      return (
        a[0] - b[0] ||
        a[1].nom.length - b[1].nom.length ||
        a[1].nom.localeCompare(b[1].nom, "fr")
      );
    });
    var out = res.slice(0, max).map(function (x) {
      return x[1];
    });
    out.total = res.length;
    return out;
  }
  function marquerLieu(l) {
    if (!gTrouve) return;
    while (gTrouve.firstChild) gTrouve.removeChild(gTrouve.firstChild);
    if (l) {
      var g = el("g", {}, gTrouve);
      el(
        "path",
        {
          d: "M0 0C-3-7-10-11-10-19a10 10 0 0 1 20 0C10-11 3-7 0 0z",
          class: "kn-atlas__epingle",
        },
        g,
      );
      el(
        "circle",
        { cx: 0, cy: -19, r: 3.8, class: "kn-atlas__epingle-trou" },
        g,
      );
      g._xy = l.xy;
    }
    appliquer();
  }
  function ouvrirLieu(lonlat) {
    var c = lonlat.split(",").map(Number);
    chargerLieux()
      .then(function (L) {
        var best = null,
          d = Infinity;
        L.forEach(function (l) {
          var x =
            Math.abs(l.lonlat[0] - c[0]) +
            Math.abs(l.lonlat[1] - c[1]) -
            (l.langues.length ? 0.0005 : 0);
          if (x < d) {
            d = x;
            best = l;
          }
        });
        if (best && d < 0.2) choisirLieu(best);
      })
      .catch(erreurLieux);
  }
  function erreurLieux() {
    var z = panneau.querySelector(".kn-atlas__res-lieux");
    if (z)
      z.innerHTML =
        '<p class="kn-atlas__vide">Le répertoire des localités n\'a pas pu être chargé. Vérifiez la connexion, puis réessayez.</p>';
  }
  function choisirLieu(l) {
    etat.vue = "lieu";
    etat.iso = null;
    etat.region = null;
    etat.famille = "";
    etat.filtre = "";
    etat.filtreBrut = "";
    hote.setAttribute("data-etat", "lieu");
    hote.classList.remove("is-replie");
    marquerZones([idZone(l.region)], "is-region-choisie");
    marquerDeps([idZone(l.dep)], "is-dep-choisi");
    dessinerLocalites(null);
    construireLegende();
    colorerPoints();
    marquerLieu(l);
    afficherLieu(l);
    cadrerSur([l.xy[0] - 60, l.xy[1] - 60, l.xy[0] + 60, l.xy[1] + 60], 7);
    ecrireAncre("lieu=" + l.lonlat.join(","));
  }
  function afficherLieu(l) {
    var rid = idZone(l.region),
      did = idZone(l.dep),
      vus = {};
    function lignes(L) {
      return (
        '<ul class="kn-atlas__liste" role="list">' +
        L.map(function (x) {
          return ligneLangue(x);
        }).join("") +
        "</ul>"
      );
    }
    function neuves(L) {
      return L.filter(function (x) {
        if (!x || vus[x.iso]) return false;
        vus[x.iso] = true;
        return true;
      });
    }
    var ici = neuves(
      l.langues
        .filter(function (x) {
          return x[1] !== "repere";
        })
        .map(function (x) {
          return PAR_ISO[x[0]];
        }),
    );
    var reperes = l.langues.filter(function (x) {
      return x[1] === "repere" && !vus[x[0]];
    });
    reperes.forEach(function (x) {
      vus[x[0]] = true;
    });
    // langues dont une localité citée est à moins de 40 km
    var pres = [];
    LANGUES.forEach(function (g) {
      if (vus[g.iso]) return;
      var m = null;
      (g.localites_situees || []).forEach(function (x) {
        if (x.type === "repere") return;
        var d = km(l.lonlat, x.lonlat);
        if (d <= 40 && (!m || d < m[0])) m = [d, x.nom];
      });
      if (m) pres.push([g, m]);
    });
    pres.sort(function (a, b) {
      return a[1][0] - b[1][0];
    });
    pres.forEach(function (x) {
      vus[x[0].iso] = true;
    });
    var dep = neuves(
      LANGUES.filter(function (g) {
        return (g.departements || []).indexOf(did) !== -1;
      }),
    );
    var reg = neuves(
      (PAR_REGION[rid] || []).slice().sort(function (a, b) {
        return a.nom.localeCompare(b.nom, "fr");
      }),
    );
    var veh = neuves(PAR_VEHIC[rid] || []);
    poserPanneau(
      retour() +
        '<header class="kn-atlas__tete">' +
        '<p class="kn-atlas__surtitre">' +
        e(
          l.type === "localité"
            ? "Localité"
            : l.type.charAt(0).toUpperCase() + l.type.slice(1),
        ) +
        "</p>" +
        "<h1>" +
        noTr(e(l.nom)) +
        "</h1>" +
        (l.autres.length
          ? '<p class="kn-atlas__chapo">Aussi écrit : ' +
            noTr(e(l.autres.slice(0, 6).join(", "))) +
            "</p>"
          : "") +
        '<div class="kn-atlas__chips kn-atlas__chips--lieu"><span class="kn-atlas__chip">Département : ' +
        e(l.dep) +
        "</span>" +
        '<button type="button" class="kn-atlas__chip" data-kn-region="' +
        rid +
        '">' +
        e(l.region) +
        "</button></div>" +
        '<p class="kn-atlas__src">' +
        degres(l.lonlat) +
        " · " +
        e(l.source.replace(/ \+ /g, ", ")) +
        "</p>" +
        "</header>" +
        (ici.length
          ? '<p class="kn-atlas__sous">Langue' +
            (ici.length > 1 ? "s citées" : " citée") +
            " dans cette localité</p>" +
            lignes(ici)
          : "") +
        (reperes.length
          ? '<p class="kn-atlas__sous">Parlées à proximité, selon les sources</p><ul class="kn-atlas__liste" role="list">' +
            reperes
              .map(function (x) {
                return ligneLangue(
                  PAR_ISO[x[0]],
                  x[2].charAt(0).toUpperCase() + x[2].slice(1),
                );
              })
              .join("") +
            "</ul>"
          : "") +
        (pres.length
          ? '<p class="kn-atlas__sous">Citées à moins de 40 km</p><ul class="kn-atlas__liste" role="list">' +
            pres
              .map(function (x) {
                return ligneLangue(
                  x[0],
                  x[1][1] + ", à " + Math.max(1, Math.round(x[1][0])) + " km",
                );
              })
              .join("") +
            "</ul>"
          : "") +
        (dep.length
          ? '<p class="kn-atlas__sous">Autres langues du département</p>' +
            lignes(dep)
          : "") +
        (veh.length
          ? '<p class="kn-atlas__sous">Langue véhiculaire</p>' + lignes(veh)
          : "") +
        (reg.length
          ? '<details class="kn-atlas__methode"><summary>Autres langues de la région (' +
            reg.length +
            ")</summary>" +
            lignes(reg) +
            "</details>"
          : "") +
        '<p class="kn-atlas__note">' +
        (ici.length || reperes.length
          ? ""
          : "Aucune source consultée ne cite cette localité pour une langue précise. ") +
        "Ces listes viennent des lieux que citent les sources, pas d'une enquête auprès des habitants : d'autres langues peuvent être parlées ici.</p>",
    );
    brancherLignes(panneau);
    brancherRetour();
    brancherRegions();
  }
  function brancherRegions() {
    panneau.querySelectorAll("[data-kn-region]").forEach(function (b) {
      b.addEventListener("click", function () {
        choisirRegion(b.getAttribute("data-kn-region"));
      });
    });
  }

  // ================================================================ panneau
  function poserPanneau(html) {
    panneau.innerHTML = html;
    panneau.scrollTop = 0;
    document.dispatchEvent(
      new CustomEvent("kn:contenu-rendu", { detail: { racine: panneau } }),
    );
  }

  // ---------------------------------------------------------------- accueil
  function afficherAccueil() {
    var st = D.stats;
    poserPanneau(
      '<header class="kn-atlas__tete">' +
        '<p class="kn-atlas__surtitre">Atlas linguistique</p>' +
        "<h1>Les langues du Tchad, sur la carte</h1>" +
        '<p class="kn-atlas__chapo"><b class="kn-num">' +
        LANGUES.length +
        "</b> langues, situées par région, par point de référence et par localité quand une source le permet. Choisissez une langue, une région sur la carte, ou cherchez une ville ou un village.</p>" +
        "</header>" +
        '<div class="kn-atlas__recherche">' +
        '<label class="visually-hidden" for="kn-atlas-q">Chercher une langue, une ville ou un village</label>' +
        '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.6" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M10.4 10.4 14 14" stroke="currentColor" stroke-width="1.6"/></svg>' +
        '<input id="kn-atlas-q" type="search" autocomplete="off" spellcheck="false" placeholder="Langue, ville ou village" value="' +
        e(etat.filtreBrut || "") +
        '">' +
        "</div>" +
        '<div class="kn-atlas__familles" role="group" aria-label="Filtrer par famille">' +
        '<button type="button" data-kn-f="" aria-pressed="' +
        !etat.famille +
        '">Toutes</button>' +
        FAMILLES.filter(function (f) {
          return LANGUES.some(function (l) {
            return l.phylum === f[0];
          });
        })
          .map(function (f) {
            return (
              '<button type="button" data-kn-f="' +
              e(f[0]) +
              '" aria-pressed="' +
              (etat.famille === f[0]) +
              '"><i class="f-' +
              f[1] +
              '"></i>' +
              e(f[0]) +
              "</button>"
            );
          })
          .join("") +
        "</div>" +
        '<div class="kn-atlas__res-lieux" aria-live="polite"></div>' +
        '<p class="kn-atlas__compte" aria-live="polite"></p>' +
        '<ul class="kn-atlas__liste" data-kn-langues role="list"></ul>' +
        '<details class="kn-atlas__methode">' +
        "<summary>Ce que montre la carte, et ce qu'elle ne montre pas</summary>" +
        "<p><b>Les zones colorées</b> sont les régions administratives où le catalogue, ou un complément sourcé, situe la langue. Elles ne tracent pas l'aire exacte de la langue : aucune aire n'est dessinée à la main. Les <b>zones hachurées</b> sont celles où la langue est véhiculaire (l'arabe tchadien).</p>" +
        "<p><b>Les chiffres</b> sont des estimations, chacune avec sa source : le 3e recensement (RGPH-3), dont la collecte s'est achevée le 6 août 2026, n'a pas encore publié de résultats démographiques.</p>" +
        "<p><b>Le point</b> d'une langue est son point de référence dans Glottolog 5.2 : une position indicative, au centre de son aire générale. Pour " +
        st.hors_tchad +
        " langues transfrontalières, ce point tombe hors du Tchad ; il est alors cerclé de pointillés.</p>" +
        "<p><b>Les départements</b> plus foncés sont ceux que nomment les sources, ou ceux où se trouve une localité citée.</p>" +
        "<p><b>Les localités</b> (" +
        nf.format(st.localites_situees) +
        " mentions, pour " +
        st.langues_avec_localites +
        " langues) sont celles que citent les sources, retrouvées dans le répertoire de l'INSEED et d'OCHA (« Chad - Villages », Humanitarian Data Exchange) et dans GeoNames. Un point creux est un repère (« au sud de Mongo »), pas un lieu où la langue est citée. Quand plusieurs villages portent le même nom et que rien ne permet de trancher, la localité reste « non située » (" +
        st.localites_texte +
        ").</p>" +
        "<p><b>À vérifier</b> : " +
        st.hors_regions +
        " lieux de l'atlas du projet se trouvent hors des régions documentées de la langue. La fiche les signale sans les placer comme lieux de la langue.</p>" +
        "<p><b>Le fond</b> : régions et départements d'OCHA (2016-2017) ; pays voisins, lac et cours d'eau de Natural Earth. Les départements créés depuis n'y figurent pas.</p>" +
        "<p>Pour ajouter une localité vérifiée sur le terrain : <code>data/carte/localites_verifiees.csv</code>, puis <code>python scripts/build_carte.py</code>.</p>" +
        "</details>",
    );
    var q = panneau.querySelector("#kn-atlas-q");
    q.addEventListener("input", function () {
      etat.filtreBrut = q.value;
      etat.filtre = norm(q.value.trim());
      majListe();
      majLieux();
      colorerPoints();
      appliquer();
    });
    q.addEventListener("focus", function () {
      chargerLieux().catch(function () {});
    });
    if (etat.filtre) majLieux();
    q.addEventListener("keydown", function (ev) {
      if (ev.key === "Enter") {
        // un nom de langue exact d'abord, sinon le premier résultat affiché
        var exact = LANGUES.filter(function (l) {
          return (
            norm(l.nom) === etat.filtre ||
            norm(l.nom_int) === etat.filtre ||
            l.iso === etat.filtre
          );
        })[0];
        if (exact) {
          choisirLangue(exact.iso);
          return;
        }
        var lieu = panneau.querySelector(".kn-atlas__res-lieux [data-kn-l]");
        if (lieu) {
          lieu.click();
          return;
        }
        var premier = panneau.querySelector("[data-kn-langues] [data-iso]");
        if (premier) choisirLangue(premier.getAttribute("data-iso"));
      }
    });
    panneau.querySelectorAll("[data-kn-f]").forEach(function (b) {
      b.addEventListener("click", function () {
        etat.famille = b.getAttribute("data-kn-f");
        panneau.querySelectorAll("[data-kn-f]").forEach(function (x) {
          x.setAttribute("aria-pressed", x === b);
        });
        majListe();
        colorerPoints();
        construireLegende();
        appliquer();
      });
    });
    majListe();
  }
  function majLieux(tous) {
    var z = panneau.querySelector(".kn-atlas__res-lieux"),
      q = etat.filtre;
    if (!z) return;
    if (cleLieu(q).length < 2) {
      z.innerHTML = "";
      return;
    }
    if (!LIEUX)
      z.innerHTML = '<p class="kn-atlas__compte">Recherche des lieux…</p>';
    chargerLieux()
      .then(function () {
        if (q !== etat.filtre || !document.body.contains(z)) return;
        var L = chercherLieux(q, tous ? 60 : 5);
        z.innerHTML = L.length
          ? '<p class="kn-atlas__compte">' +
            nf.format(L.total) +
            " lieu" +
            (L.total > 1 ? "x" : "") +
            '</p><ul class="kn-atlas__liste" role="list">' +
            L.map(function (l, i) {
              var n = l.langues.length;
              return (
                '<li><button type="button" class="kn-atlas__ligne kn-atlas__ligne--lieu" data-kn-l="' +
                i +
                '"><span class="kn-atlas__ico-lieu" aria-hidden="true">' +
                ICO.lieu +
                "</span>" +
                '<span class="kn-atlas__ligne-nom">' +
                noTr(e(l.nom)) +
                "</span>" +
                '<span class="kn-atlas__ligne-detail">' +
                e(
                  (l.rang < 4
                    ? l.type.charAt(0).toUpperCase() + l.type.slice(1) + " · "
                    : "") +
                    l.dep +
                    ", " +
                    l.region,
                ) +
                "</span>" +
                (n
                  ? '<span class="kn-atlas__ligne-pop">' +
                    n +
                    " langue" +
                    (n > 1 ? "s" : "") +
                    "</span>"
                  : "") +
                "</button></li>"
              );
            }).join("") +
            "</ul>" +
            (L.total > L.length
              ? '<button type="button" class="kn-atlas__plus">Voir plus de lieux</button>'
              : "")
          : "";
        z.querySelectorAll("[data-kn-l]").forEach(function (b) {
          b.addEventListener("click", function () {
            choisirLieu(L[+b.getAttribute("data-kn-l")]);
          });
        });
        var p = z.querySelector(".kn-atlas__plus");
        if (p)
          p.addEventListener("click", function () {
            majLieux(true);
          });
      })
      .catch(erreurLieux);
  }
  function ligneLangue(l, detail) {
    var reg =
      (l.regions || []).join(", ") ||
      ((l.regions_vehiculaires || []).length >= 23
        ? "Toutes les régions (langue véhiculaire)"
        : "");
    return (
      '<li><button type="button" class="kn-atlas__ligne" data-iso="' +
      e(l.iso) +
      '">' +
      '<i class="kn-atlas__pastille f-' +
      (FAM_CLASSE[l.phylum] || "nc2") +
      '" aria-hidden="true"></i>' +
      '<span class="kn-atlas__ligne-nom">' +
      noTr(e(l.nom)) +
      (l.nom_par
        ? ' <span class="kn-atlas__par" translate="no">(' +
          e(l.nom_par) +
          ")</span>"
        : "") +
      ' <span class="kn-atlas__iso" translate="no">' +
      e(l.iso) +
      "</span></span>" +
      '<span class="kn-atlas__ligne-detail">' +
      e(typeof detail === "string" ? detail : reg || "Région non précisée") +
      "</span>" +
      (l.locuteurs
        ? '<span class="kn-atlas__ligne-pop kn-num">' +
          nf.format(l.locuteurs) +
          "</span>"
        : "") +
      "</button></li>"
    );
  }
  function brancherLignes(racine) {
    racine.querySelectorAll(".kn-atlas__ligne").forEach(function (b) {
      b.addEventListener("click", function () {
        choisirLangue(b.getAttribute("data-iso"));
      });
      b.addEventListener("mouseenter", function () {
        survolPoint(b.getAttribute("data-iso"));
      });
      b.addEventListener("mouseleave", function () {
        survolPoint(null);
      });
      b.addEventListener("focus", function () {
        survolPoint(b.getAttribute("data-iso"));
      });
    });
  }
  function majListe() {
    var ul = panneau.querySelector("[data-kn-langues]");
    if (!ul) return;
    var L = LANGUES.filter(visible);
    ul.innerHTML =
      L.map(function (x) {
        return ligneLangue(x);
      }).join("") ||
      '<li class="kn-atlas__vide">Aucune langue ne correspond.</li>';
    panneau.querySelector(".kn-atlas__compte").textContent =
      L.length === LANGUES.length
        ? LANGUES.length + " langues"
        : L.length +
          " langue" +
          (L.length > 1 ? "s" : "") +
          " sur " +
          LANGUES.length;
    brancherLignes(ul);
  }

  // ----------------------------------------------------------------- région
  function afficherRegion(r) {
    var L = (PAR_REGION[r.id] || []).slice().sort(function (a, b) {
      return a.nom.localeCompare(b.nom, "fr");
    });
    var V = (PAR_VEHIC[r.id] || []).filter(function (l) {
      return L.indexOf(l) === -1;
    });
    var fam = {};
    L.forEach(function (l) {
      fam[l.phylum] = (fam[l.phylum] || 0) + 1;
    });
    var total = L.length + V.length;
    var vivantes = L.filter(function (l) {
      return l.statut !== "éteinte";
    }).length;
    poserPanneau(
      retour() +
        '<header class="kn-atlas__tete">' +
        '<p class="kn-atlas__surtitre">Région</p>' +
        "<h1>" +
        e(r.nom) +
        "</h1>" +
        '<p class="kn-atlas__chapo"><b class="kn-num">' +
        total +
        "</b> langue" +
        (total > 1 ? "s" : "") +
        " parlée" +
        (total > 1 ? "s" : "") +
        " dans la région" +
        (V.length
          ? ", dont l'" +
            V.map(function (l) {
              return e(l.nom.charAt(0).toLowerCase() + l.nom.slice(1));
            }).join(", ") +
            " comme langue véhiculaire"
          : "") +
        ".</p>" +
        "</header>" +
        '<dl class="kn-atlas__chiffres-reg">' +
        '<div><dt>Langues de la région</dt><dd class="kn-num">' +
        L.length +
        "</dd></div>" +
        '<div><dt>Familles</dt><dd class="kn-num">' +
        Object.keys(fam).length +
        "</dd></div>" +
        (L.length - vivantes
          ? '<div><dt>Éteintes</dt><dd class="kn-num">' +
            (L.length - vivantes) +
            "</dd></div>"
          : "") +
        "</dl>" +
        (L.length
          ? '<div class="kn-atlas__repartition" aria-label="Répartition par famille">' +
            FAMILLES.filter(function (f) {
              return fam[f[0]];
            })
              .map(function (f) {
                return (
                  '<span style="flex:' +
                  fam[f[0]] +
                  '" class="f-' +
                  f[1] +
                  '" title="' +
                  e(f[0]) +
                  " : " +
                  fam[f[0]] +
                  '"></span>'
                );
              })
              .join("") +
            "</div>" +
            '<p class="kn-atlas__repartition-leg">' +
            FAMILLES.filter(function (f) {
              return fam[f[0]];
            })
              .map(function (f) {
                return (
                  '<span><i class="f-' +
                  f[1] +
                  '"></i>' +
                  e(f[0]) +
                  " " +
                  fam[f[0]] +
                  "</span>"
                );
              })
              .join("") +
            "</p>"
          : "") +
        (V.length
          ? '<p class="kn-atlas__sous">Langue véhiculaire</p><ul class="kn-atlas__liste" role="list">' +
            V.map(function (x) {
              return ligneLangue(x);
            }).join("") +
            "</ul>"
          : "") +
        '<p class="kn-atlas__sous">Langues de la région</p>' +
        '<ul class="kn-atlas__liste" role="list">' +
        L.map(function (x) {
          return ligneLangue(x);
        }).join("") +
        "</ul>" +
        '<p class="kn-atlas__note">Une langue figure ici quand le catalogue ou une source documentée la situe dans la région (région principale, localisation détaillée ou complément sourcé). L\'arabe tchadien y figure comme langue véhiculaire : selon les régions, tout ou partie de la population le parle couramment.</p>',
    );
    brancherLignes(panneau);
    brancherRetour();
  }

  function retour() {
    return '<button type="button" class="kn-atlas__retour" data-kn-retour><span aria-hidden="true">&larr;</span> Toutes les langues</button>';
  }
  function brancherRetour() {
    var b = panneau.querySelector("[data-kn-retour]");
    if (b) b.addEventListener("click", allerAccueil);
  }

  // ---------------------------------------------------------------- langue
  function autresNoms(l) {
    var vus = {},
      res = [];
    vus[norm(l.nom)] = true;
    [l.nom_int, l.nom_ethnologue, l.nom_glottolog, l.nom_atlas]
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
  function bloc(titre, html, icone) {
    return html
      ? '<section class="kn-atlas__bloc"><h2>' +
          (icone
            ? '<span class="kn-atlas__ico" aria-hidden="true">' +
              icone +
              "</span>"
            : "") +
          e(titre) +
          "</h2>" +
          html +
          "</section>"
      : "";
  }
  function fait(t, v, src) {
    return v
      ? '<div class="kn-atlas__fait"><dt>' +
          e(t) +
          "</dt><dd>" +
          v +
          (src ? '<span class="kn-atlas__src">' + e(src) + "</span>" : "") +
          "</dd></div>"
      : "";
  }
  var ICO = {
    noms: '<svg viewBox="0 0 16 16"><path d="M2 3h8l4 5-4 5H2z" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="5" cy="8" r="1.2" fill="currentColor"/></svg>',
    famille:
      '<svg viewBox="0 0 16 16"><circle cx="8" cy="3" r="1.8" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="3.5" cy="13" r="1.8" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="12.5" cy="13" r="1.8" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M8 5v3M8 8 4 11M8 8l4 3" stroke="currentColor" stroke-width="1.4"/></svg>',
    lieu: '<svg viewBox="0 0 16 16"><path d="M8 15s5-5.2 5-9A5 5 0 0 0 3 6c0 3.8 5 9 5 9z" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="8" cy="6" r="1.8" fill="currentColor"/></svg>',
    gens: '<svg viewBox="0 0 16 16"><circle cx="6" cy="5" r="2.4" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M1.5 14c.5-3 2.3-4.5 4.5-4.5s4 1.5 4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="11.5" cy="5.5" r="1.8" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M11 9.6c2 0 3.2 1.4 3.6 3.6" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>',
    vie: '<svg viewBox="0 0 16 16"><path d="M8 1.5 13.5 4v4c0 3.2-2.4 5.6-5.5 6.5C4.9 13.6 2.5 11.2 2.5 8V4z" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>',
    dial: '<svg viewBox="0 0 16 16"><path d="M2 4h12M2 8h8M2 12h10" stroke="currentColor" stroke-width="1.4"/></svg>',
    res: '<svg viewBox="0 0 16 16"><rect x="2" y="2.5" width="12" height="11" rx="1" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M5 6h6M5 9h4" stroke="currentColor" stroke-width="1.4"/></svg>',
    lien: '<svg viewBox="0 0 16 16"><path d="M6.5 9.5 9.5 6.5M7 4l1-1a3 3 0 0 1 4.2 4.2l-1 1M9 12l-1 1A3 3 0 0 1 3.8 8.8l1-1" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>',
    texte:
      '<svg viewBox="0 0 16 16"><path d="M3 2h7l3 3v9H3z" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M5.5 8h5M5.5 11h5" stroke="currentColor" stroke-width="1.4"/></svg>',
  };

  function afficherLangue(l) {
    var aussi = autresNoms(l);
    var br = branche(l);
    var fc = FAM_CLASSE[l.phylum] || "nc2";

    // ----- noms
    var noms = aussi.length
      ? '<ul class="kn-atlas__puces" translate="no">' +
        aussi
          .map(function (n) {
            return "<li>" + e(n) + "</li>";
          })
          .join("") +
        "</ul>" +
        '<p class="kn-atlas__src">Ethnologue, Glottolog, atlas du projet</p>'
      : "";

    // ----- famille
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
    }
    var famille =
      '<dl class="kn-atlas__faits">' +
      fait(
        "Famille",
        '<i class="kn-atlas__pastille f-' +
          fc +
          '" aria-hidden="true"></i>' +
          e(l.phylum || "—"),
        "",
      ) +
      fait("Branche", br ? e(br) : "", "") +
      "</dl>" +
      (lignee
        ? '<p class="kn-atlas__sous">Classification</p>' +
          lignee +
          '<p class="kn-atlas__src">Glottolog 5.2</p>'
        : "") +
      (l.niveau_glottolog === "dialect"
        ? '<p class="kn-atlas__note">Glottolog la traite comme un dialecte, Ethnologue comme une langue.</p>'
        : "");

    // ----- dialectes
    var dial =
      l.dialectes && l.dialectes.length
        ? '<ul class="kn-atlas__puces kn-atlas__puces--liens" translate="no">' +
          l.dialectes
            .map(function (d) {
              return (
                '<li><a href="https://glottolog.org/resource/languoid/id/' +
                e(d.glottocode) +
                '" target="_blank" rel="noopener">' +
                e(d.nom) +
                "</a></li>"
              );
            })
            .join("") +
          '</ul><p class="kn-atlas__src">Glottolog 5.2, variétés de niveau « dialecte »</p>'
        : '<p class="kn-atlas__vide">Aucun dialecte recensé par Glottolog.</p>';

    // ----- géographie
    var regs = l.regions_toutes || [];
    var geo = "";
    if (regs.length) {
      geo +=
        '<p class="kn-atlas__sous">Régions</p><div class="kn-atlas__chips">' +
        regs
          .map(function (rn) {
            var id = idZone(rn);
            return REGIONS[id]
              ? '<button type="button" class="kn-atlas__chip" data-kn-region="' +
                  id +
                  '">' +
                  e(rn) +
                  "</button>"
              : '<span class="kn-atlas__chip">' + e(rn) + "</span>";
          })
          .join("") +
        "</div>";
    } else {
      geo +=
        '<p class="kn-atlas__vide">Région non précisée dans les sources du catalogue.</p>';
    }
    if (l.localisation)
      geo +=
        '<p class="kn-atlas__sous">Départements, sous-préfectures et villages</p><p class="kn-atlas__texte">' +
        e(l.localisation) +
        "</p>";
    else if (l.departement)
      geo +=
        '<p class="kn-atlas__sous">Départements</p><p class="kn-atlas__texte">' +
        e(l.departement) +
        "</p>";
    if ((l.departements || []).length)
      geo +=
        '<p class="kn-atlas__sous">Départements cités</p><div class="kn-atlas__chips">' +
        l.departements
          .map(function (x) {
            return DEPS[x]
              ? '<span class="kn-atlas__chip">' + e(DEPS[x].nom) + "</span>"
              : "";
          })
          .join("") +
        "</div>";
    var S = (l.localites_situees || []).map(function (x, i) {
      x._i = i;
      return x;
    });
    function lieuLi(x) {
      return (
        '<li class="kn-atlas__lieu"><button type="button" data-kn-lieu="' +
        x._i +
        '"><i class="kn-atlas__lieu-pt' +
        (x.type === "verifiee"
          ? " is-verifiee"
          : x.type === "repere"
            ? " is-repere"
            : "") +
        '" aria-hidden="true"></i><span class="kn-atlas__lieu-nom">' +
        noTr(e(x.nom)) +
        (cleLieu(x.nom) !== cleLieu(x.lieu)
          ? " <small>(" + e(x.lieu) + ")</small>"
          : "") +
        "</span>" +
        '<span class="kn-atlas__lieu-src">' +
        (x.type === "verifiee"
          ? "vérifiée · " + e(x.source)
          : (x.precision ? e(x.precision) + " · " : "") +
            e(x.departement + ", " + x.region)) +
        "</span></button>" +
        '<button type="button" class="kn-atlas__lieu-voir" data-kn-ouvrir="' +
        x.lonlat.join(",") +
        '" aria-label="Langues de ' +
        e(x.lieu) +
        '" title="Quelles langues ici ?">&rarr;</button></li>'
      );
    }
    var cites = S.filter(function (x) {
        return x.type !== "repere";
      }),
      rep = S.filter(function (x) {
        return x.type === "repere";
      });
    if (cites.length)
      geo +=
        '<p class="kn-atlas__sous">Villes et villages cités (' +
        cites.length +
        ')</p><ul class="kn-atlas__lieux">' +
        cites.map(lieuLi).join("") +
        "</ul>";
    if (rep.length)
      geo +=
        '<p class="kn-atlas__sous">Repères donnés par les sources</p><ul class="kn-atlas__lieux">' +
        rep.map(lieuLi).join("") +
        "</ul>";
    if ((l.localites_hors || []).length) {
      geo +=
        '<p class="kn-atlas__sous">À vérifier</p><p class="kn-atlas__texte">L\'atlas du projet cite aussi ' +
        l.localites_hors
          .map(function (x) {
            return "<b>" + e(x.nom) + "</b> (" + e(x.region) + ")";
          })
          .join(", ") +
        ", hors des régions que les autres sources donnent à cette langue.</p>";
    }
    if ((l.localites_texte || []).length) {
      geo +=
        '<p class="kn-atlas__sous">Non situées</p><p class="kn-atlas__texte">' +
        l.localites_texte
          .map(function (x) {
            return e(x.nom) + " (" + e(x.motif) + ")";
          })
          .join(" ; ") +
        ".</p>";
    }
    if (S.length)
      geo +=
        '<p class="kn-atlas__src">Positions : INSEED/OCHA (HDX), GeoNames</p>';
    if (l.point) {
      geo +=
        '<p class="kn-atlas__sous">Point de référence</p><p class="kn-atlas__texte"><span class="kn-num">' +
        degres(l.point.lonlat) +
        "</span>" +
        (l.point.hors_tchad
          ? ", hors du Tchad : centre de l'aire générale d'une langue parlée aussi dans les pays voisins."
          : ", position indicative du centre de l'aire de la langue.") +
        '</p><p class="kn-atlas__src">Glottolog 5.2</p>';
    }
    if (l.pays && l.pays.length) {
      geo +=
        '<p class="kn-atlas__sous">Pays où elle est parlée</p><p class="kn-atlas__texte">' +
        e(l.pays.join(", ")) +
        '</p><p class="kn-atlas__src">Glottolog 5.2, compléments sourcés</p>';
    }
    if ((l.regions_vehiculaires || []).length) {
      geo =
        '<p class="kn-atlas__sous">Langue véhiculaire</p><p class="kn-atlas__texte">' +
        (l.regions_vehiculaires.length >= 23
          ? "Parlée dans les 23 régions du pays (zones hachurées), couramment par tout ou partie de la population selon les régions."
          : e(l.regions_vehiculaires.join(", "))) +
        "</p>" +
        geo;
    }

    // ----- locuteurs
    var pop = "";
    if (l.statut === "éteinte") {
      pop +=
        '<p class="kn-atlas__chiffre">Éteinte</p><p class="kn-atlas__texte">Plus aucun locuteur de langue maternelle selon les sources.</p>';
    } else if (l.locuteurs) {
      pop +=
        '<p class="kn-atlas__chiffre"><span class="kn-num">' +
        nf.format(l.locuteurs) +
        "</span>" +
        (l.locuteurs_max
          ? ' <span class="kn-atlas__chiffre-a">à</span> <span class="kn-num">' +
            nf.format(l.locuteurs_max) +
            "</span>"
          : "") +
        "</p>" +
        (l.locuteurs_source
          ? '<p class="kn-atlas__src">' +
            e(l.locuteurs_source) +
            (l.locuteurs_annee ? ", " + e(l.locuteurs_annee) : "") +
            "</p>"
          : '<p class="kn-atlas__texte">Population estimée du groupe au Tchad, retenue par le catalogue. Ce chiffre compte un groupe, pas uniquement ses locuteurs natifs.</p>');
    }
    if ((l.locuteurs_autres || []).length) {
      pop +=
        '<p class="kn-atlas__sous">Autres estimations</p><ul class="kn-atlas__autres">' +
        l.locuteurs_autres
          .map(function (x) {
            return (
              "<li><b>" +
              e(x.valeur) +
              "</b>" +
              (x.annee ? " (" + e(x.annee) + ")" : "") +
              (x.source ? "<span>" + e(x.source) + "</span>" : "") +
              "</li>"
            );
          })
          .join("") +
        "</ul>";
    }
    if (l.total_mondial)
      pop +=
        '<dl class="kn-atlas__faits">' +
        fait("Total mondial", e(l.total_mondial), "") +
        "</dl>";
    if (l.locuteurs_atlas && l.locuteurs_atlas !== l.locuteurs) {
      pop +=
        '<dl class="kn-atlas__faits">' +
        fait(
          "Selon l'atlas du projet",
          '<span class="kn-num">' + nf.format(l.locuteurs_atlas) + "</span>",
          "provenance non établie, effectif non recoupé",
        ) +
        "</dl>";
    }
    if (!pop)
      pop =
        '<p class="kn-atlas__vide">Aucun effectif publié dans les sources consultées.</p>';
    pop +=
      "<p class=\"kn-atlas__note\">Le Tchad n'a pas encore publié de chiffres par langue : la collecte du 3e recensement (RGPH-3) s'est achevée le 6 août 2026, ses résultats démographiques ne sont pas encore parus. Les chiffres ci-dessus sont des estimations de groupes ou de locuteurs, avec leur source.</p>";

    // ----- vitalité
    var vie = "";
    if (l.egids || l.risque || l.aes || l.statut) {
      var n = RISQUE.hasOwnProperty(l.risque) ? RISQUE[l.risque] : -1,
        seg = "";
      for (var i = 1; i <= 4; i++)
        seg += "<i" + (i <= n ? ' class="on"' : "") + "></i>";
      vie =
        '<dl class="kn-atlas__faits">' +
        fait(
          "EGIDS",
          l.egids
            ? e(l.egids_libelle || "") +
                ' <span class="kn-cat__code" translate="no">' +
                e(l.egids) +
                "</span>"
            : "",
          "atlas du projet",
        ) +
        fait(
          "Risque de disparition",
          l.risque
            ? '<span class="kn-jauge' +
                (n >= 3 ? " kn-jauge--grave" : "") +
                '" aria-hidden="true">' +
                seg +
                "</span> " +
                e(l.risque)
            : "",
          "atlas du projet",
        ) +
        fait(
          "Statut documenté",
          l.statut
            ? e(l.statut.charAt(0).toUpperCase() + l.statut.slice(1))
            : "",
          "compléments sourcés",
        ) +
        fait(
          "Échelle AES",
          l.aes ? e(l.aes.charAt(0).toUpperCase() + l.aes.slice(1)) : "",
          "Glottolog 5.2",
        ) +
        "</dl>";
    }

    // ----- ressources Kalam-na
    var res = "";
    if (l.documentee || l.corpus_audio || l.corpus_texte || l.alphabet) {
      var it = [];
      if (l.corpus_audio)
        it.push(
          "<li><b>Corpus audio</b><span>" +
            (l.audio_heures_brutes
              ? 'plus de <span class="kn-num">' +
                nf.format(l.audio_heures_brutes) +
                "</span> h d'audio brut"
              : l.nb_audios
                ? '<span class="kn-num">' +
                  nf.format(l.nb_audios) +
                  "</span> segments" +
                  (l.duree_min ? ", " + duree(l.duree_min) : "")
                : "constitué") +
            "</span></li>",
        );
      if (l.corpus_texte)
        it.push(
          "<li><b>Corpus de traduction</b><span>" +
            (l.lignes_traduction
              ? (l.lignes_plus_de ? "plus de " : "") +
                '<span class="kn-num">' +
                nf.format(l.lignes_traduction) +
                "</span> lignes"
              : "constitué") +
            "</span></li>",
        );
      if (l.alphabet)
        it.push("<li><b>Alphabet</b><span>relevé et publié</span></li>");
      if (l.echantillon)
        it.push(
          "<li><b>Échantillon sonore</b><span>en écoute sur la page de la langue</span></li>",
        );
      if (l.outils)
        it.push(
          "<li><b>" +
            (l.outils === "tokenizer" ? "Tokeniseur" : e(l.outils)) +
            "</b><span>construit</span></li>",
        );
      res =
        '<ul class="kn-atlas__res">' +
        it.join("") +
        "</ul>" +
        (l.ressources_note
          ? '<p class="kn-atlas__texte kn-atlas__res-note">' +
            e(l.ressources_note) +
            "</p>"
          : "");
    }

    // ----- liens
    var liens = [];
    liens.push(
      '<a href="' +
        ROOT +
        "langues.html#" +
        e(l.iso) +
        '">Fiche du catalogue</a>',
    );
    if (l.page)
      liens.push(
        '<a href="' +
          ROOT +
          e(l.page.replace(/\.qmd$/, ".html")) +
          '">Page de la langue</a>',
      );
    if (l.glottocode)
      liens.push(
        '<a href="https://glottolog.org/resource/languoid/id/' +
          e(l.glottocode) +
          '" target="_blank" rel="noopener">Glottolog</a>',
      );
    if (l.iso && l.iso !== "cds")
      liens.push(
        '<a href="https://www.ethnologue.com/language/' +
          e(l.iso) +
          '/" target="_blank" rel="noopener">Ethnologue</a>',
      );
    if (l.iso)
      liens.push(
        '<a href="http://www.language-archives.org/language/' +
          e(l.iso) +
          '" target="_blank" rel="noopener">OLAC</a>',
      );

    poserPanneau(
      retour() +
        '<header class="kn-atlas__tete kn-atlas__tete--langue">' +
        '<p class="kn-atlas__surtitre"><i class="kn-atlas__pastille f-' +
        fc +
        '" aria-hidden="true"></i>' +
        e(l.phylum || "") +
        (br ? " · " + e(br) : "") +
        "</p>" +
        "<h1>" +
        noTr(e(l.nom)) +
        (l.nom_par
          ? ' <span class="kn-atlas__h1-par" translate="no">(' +
            e(l.nom_par) +
            ")</span>"
          : "") +
        "</h1>" +
        '<p class="kn-atlas__ids"><span><abbr title="Code ISO 639-3">ISO</abbr> ' +
        noTr(e(l.iso)) +
        "</span>" +
        (l.glottocode
          ? "<span>Glottocode " + noTr(e(l.glottocode)) + "</span>"
          : "") +
        "</p>" +
        "</header>" +
        (l.note_complement
          ? '<p class="kn-atlas__asavoir">' + e(l.note_complement) + "</p>"
          : "") +
        bloc("Noms et appellations", noms, ICO.noms) +
        bloc("Famille et classification", famille, ICO.famille) +
        bloc("Dialectes et variétés", dial, ICO.dial) +
        bloc("Où elle est parlée", geo, ICO.lieu) +
        bloc("Population", pop, ICO.gens) +
        bloc("Vitalité", vie, ICO.vie) +
        bloc("Ressources Kalam-na", res, ICO.res) +
        '<section class="kn-atlas__bloc" data-kn-recit hidden><h2><span class="kn-atlas__ico" aria-hidden="true">' +
        ICO.texte +
        "</span>Présentation</h2><div></div></section>" +
        bloc(
          "Pour aller plus loin",
          '<p class="kn-atlas__liens">' + liens.join("") + "</p>",
          ICO.lien,
        ),
    );
    brancherRetour();
    brancherRegions();
    panneau.querySelectorAll("[data-kn-ouvrir]").forEach(function (b) {
      b.addEventListener("click", function () {
        ouvrirLieu(b.getAttribute("data-kn-ouvrir"));
      });
    });
    panneau.querySelectorAll("[data-kn-lieu]").forEach(function (b) {
      b.addEventListener("click", function () {
        var x = l.localites_situees[+b.getAttribute("data-kn-lieu")];
        cadrerSur([x.xy[0] - 20, x.xy[1] - 20, x.xy[0] + 20, x.xy[1] + 20], 9);
      });
    });
    poserDescription(l.iso);
  }

  function chargerDescriptions() {
    if (DESCRIPTIONS) return Promise.resolve(DESCRIPTIONS);
    if (!attenteDesc) {
      attenteDesc = fetch(ROOT + "assets/data/langues_descriptions.json")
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
    return attenteDesc;
  }
  // La description longue (peuple, histoire, culture, écriture…) : chaque
  // partie repliable ; la première ouverte. « Noms et graphies » est déjà
  // couvert plus haut par les noms et appellations.
  function poserDescription(iso) {
    chargerDescriptions().then(function (d) {
      var sec = panneau.querySelector("[data-kn-recit]");
      if (!sec || etat.iso !== iso || !d[iso]) return;
      var tmp = document.createElement("div");
      tmp.innerHTML = d[iso];
      var parts = [];
      tmp.querySelectorAll("section").forEach(function (s, i) {
        var h = s.querySelector("h4");
        var t = h ? h.textContent : "";
        if (h) h.remove();
        parts.push(
          '<details class="kn-atlas__recit"' +
            (parts.length === 0 ? " open" : "") +
            "><summary>" +
            e(t) +
            '</summary><div class="kn-lrecit">' +
            s.innerHTML +
            "</div></details>",
        );
      });
      sec.querySelector("div").innerHTML = parts.join("");
      sec.hidden = false;
    });
  }
})();
