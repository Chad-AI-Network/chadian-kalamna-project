/* ==========================================================================
   Kalam-na — comportements d'interface
   --------------------------------------------------------------------------
   1. Résolution de la racine du site (certaines pages sont un cran plus bas)
   2. Lien d'évitement pour la navigation au clavier
   3. Protection des données linguistiques contre la traduction automatique
   4. Traduction automatique de tout le site, pilotée par un sélecteur maison
   5. Report du schéma clair/sombre de Quarto sur l'attribut data-kn-scheme

   Le site est rédigé en français. Les autres langues sont produites à la
   volée par le service de traduction : aucun article n'a besoin d'être
   traduit à la main, et une page publiée en anglais sera tout autant
   traduisible vers le français.

   Contrepartie assumée : une page traduite à la volée n'est pas indexée par
   les moteurs de recherche, et le script provient d'un service tiers. Les
   données linguistiques tchadiennes, elles, sont explicitement soustraites à
   la traduction (voir plus bas) : un transcript ngambay ou un code ISO ne
   doit jamais être « traduit ».

   Sans JavaScript, ou si le service est inaccessible, le site reste
   entièrement consultable en français.
   ========================================================================== */
(function () {
  "use strict";

  /* --- 1. Racine du site ------------------------------------------------- */
  var ROOT = (function () {
    var link = document.querySelector('link[href$="assets/css/kalam-na.css"]');
    return link
      ? link.getAttribute("href").replace(/assets\/css\/kalam-na\.css.*$/, "")
      : "";
  })();

  var LANGUE_SOURCE = (
    document.documentElement.getAttribute("lang") || "fr"
  ).slice(0, 2);

  /* Service de traduction. Google a cessé de prendre en charge son widget
     de traduction de sites le 1er octobre 2026 : le script peut encore
     répondre, mais sans garantie. Tout le reste de ce fichier — sélecteur,
     cookie « googtrans », protection des données linguistiques, sens
     d'écriture — est indépendant du fournisseur ; changer de service revient
     à changer cette adresse (et, au besoin, la fonction d'initialisation). */
  var SCRIPT_TRADUCTION =
    "https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit";
  var CLE = "kn-langue";

  // Langues proposées. Le code doit être celui attendu par le service.
  var LANGUES = [
    { code: "fr", nom: "Français", dir: "ltr" },
    { code: "en", nom: "English", dir: "ltr" },
    { code: "ar", nom: "العربية", dir: "rtl" },
    { code: "es", nom: "Español", dir: "ltr" },
  ];

  function stockee() {
    try {
      return window.localStorage.getItem(CLE) || LANGUE_SOURCE;
    } catch (e) {
      return LANGUE_SOURCE;
    }
  }
  function stocker(code) {
    try {
      window.localStorage.setItem(CLE, code);
    } catch (e) {
      /* mode privé */
    }
  }

  /* Le cookie `googtrans` est le seul levier fiable du widget : la page arrive déjà traduite, et le retour au
     français se fait en effaçant le cookie.
      */
  function poserCookie(valeur) {
    var hote = location.hostname;
    var portees = ["", "; domain=" + hote];
    var parties = hote.split(".");
    if (parties.length > 1)
      portees.push("; domain=." + parties.slice(-2).join("."));
    portees.forEach(function (d) {
      document.cookie =
        "googtrans=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT" + d;
    });
    if (valeur) document.cookie = "googtrans=" + valeur + "; path=/";
  }

  function cookieActuel() {
    var m = document.cookie.match(/(?:^|;\s*)googtrans=([^;]*)/);
    return m ? decodeURIComponent(m[1]) : "";
  }

  /* sinon une page restée en français s'afficherait de droite
     à gauche parce que l'arabe a été demandé. */

  function estTraduite() {
    var c = document.documentElement.classList;
    return c.contains("translated-ltr") || c.contains("translated-rtl");
  }

  /* --- 2. Lien d'évitement ---------------------------------------------- */
  function lienEvitement() {
    var main =
      document.querySelector("main") ||
      document.getElementById("quarto-content");
    if (!main || document.querySelector(".kn-skip")) return;
    if (!main.id) main.id = "kn-contenu";
    var a = document.createElement("a");
    a.className = "kn-skip";
    a.href = "#" + main.id;
    a.textContent = "Aller au contenu";
    document.body.insertBefore(a, document.body.firstChild);
  }

  /* --- 3. Ce qui ne doit jamais être traduit ---------------------------- */
  // Transcriptions, alphabets, codes ISO, noms de langues tchadiennes, code
  // source et noms propres : les faire passer par un traducteur automatique
  // produirait des contresens (« Sar » rendu par « Sarre », « ton » par
  // « your »). L'attribut translate="no" et la classe notranslate sont les
  // deux signaux reconnus par les moteurs de traduction.
  var INTRADUISIBLE = [
    ".ling",
    ".iso",
    ".kn-specimen__text",
    ".kn-specimen__lang",
    ".kn-alphabet",
    ".navbar-brand",
    ".kn-footer__credo",
    "code",
    "pre",
    ".kn-lang",
    // catalogue, fiches et carte : noms de langues, codes, classifications
    ".kn-table__nom",
    ".kn-table__iso",
    ".kn-lignee",
    ".kn-lfiche__nom",
    ".kn-lfiche__id",
    ".kn-cat__code",
    ".kn-carte__noms",
    ".kn-carte__nom",
    ".kn-page-langue h1.title",
    ".kn-page-langue .quarto-title h1",
    ".kn-btn__arrow",
    ".kn-table__fleche",
    ".kn-lfiche__barre",
    "[data-kn-notranslate]",
  ].join(",");

  function protegerTermes(racine) {
    (racine || document).querySelectorAll(INTRADUISIBLE).forEach(function (el) {
      el.classList.add("notranslate");
      el.setAttribute("translate", "no");
    });
  }

  /* --- 4. Traduction automatique... */
  var pret = false;
  var indisponible = false;

  function combo() {
    return document.querySelector("select.goog-te-combo");
  }

  function appliquer(code) {
    var sel = combo();
    if (!sel) return false;
    var valeur = code === LANGUE_SOURCE ? "" : code;
    if (sel.value === valeur) return true;
    sel.value = valeur;
    sel.dispatchEvent(new Event("change"));
    return true;
  }

  function sensEcriture(code) {
    var l = LANGUES.filter(function (x) {
      return x.code === code;
    })[0];
    var rtl = l && l.dir === "rtl";
    document.documentElement.setAttribute("dir", rtl ? "rtl" : "ltr");
    document.documentElement.setAttribute("lang", code);
  }

  function chargerService() {
    var hote = document.createElement("div");
    hote.id = "google_translate_element";
    hote.setAttribute("aria-hidden", "true");
    document.body.appendChild(hote);

    window.googleTranslateElementInit = function () {
      try {
        /* global google */
        new google.translate.TranslateElement(
          { pageLanguage: LANGUE_SOURCE, autoDisplay: false },
          "google_translate_element",
        );
      } catch (e) {
        indisponible = true;
        return;
      }
      /* On attend
         ici deux choses distinctes : que le <select> existe (le service a
         répondu) et que la page soit effectivement traduite (la classe sur
         <html>). La seconde seule autorise à basculer le sens d'écriture. */
      var voulue = stockee();
      var essais = 0;
      (function attendre() {
        if (!pret && combo()) {
          pret = true;
          majBouton();
          // Filet de sécurité : cookie refusé (mode privé, politique de
          // cookies tierce). On repasse alors par le <select>, qui sait au
          // moins aller vers une langue — à défaut d'en revenir.
          if (voulue !== LANGUE_SOURCE && !estTraduite()) appliquer(voulue);
        }
        if (voulue !== LANGUE_SOURCE && estTraduite()) {
          sensEcriture(voulue);
          majBouton();
          return;
        }
        if (essais++ < 60) {
          setTimeout(attendre, 150);
          return;
        }
        if (voulue !== LANGUE_SOURCE) {
          indisponible = true;
          majBouton();
        }
      })();
    };

    var s = document.createElement("script");
    s.src = SCRIPT_TRADUCTION;
    s.async = true;
    s.onerror = function () {
      indisponible = true;
      majBouton();
    };
    document.body.appendChild(s);
  }

  var btnRef = null,
    menuRef = null;

  function majBouton() {
    if (!btnRef) return;
    var code = stockee();
    btnRef.textContent = code.toUpperCase();
    btnRef.disabled = false;
    if (menuRef) {
      menuRef.querySelectorAll("button[data-code]").forEach(function (b) {
        b.setAttribute(
          "aria-current",
          b.getAttribute("data-code") === code ? "true" : "false",
        );
      });
      var note = menuRef.querySelector(".kn-lang__note");
      if (note) {
        note.textContent = indisponible
          ? "Service de traduction momentanément indisponible — le site reste consultable en français."
          : ".";
      }
    }
  }

  /* Les tableaux rédigés en Markdown n'ont pas de conteneur : sur petit
     écran ils débordent de la page. On les enveloppe dans un bloc défilant,
     une seule fois et on les rend annonçables au clavier. */
  function enveloppeTableaux(racine) {
    (racine || document).querySelectorAll("table").forEach(function (t) {
      var p = t.parentElement;
      // Le catalogue gère lui-même sa mise en page (en-tête collant, rangées
      // empilées sur mobile) : un conteneur défilant piégerait l'en-tête.
      if (
        !p ||
        t.classList.contains("kn-table") ||
        p.classList.contains("kn-tablewrap") ||
        p.classList.contains("kn-scroll")
      )
        return;
      var boite = document.createElement("div");
      boite.className = "kn-tablewrap";
      boite.setAttribute("tabindex", "0");
      boite.setAttribute("role", "region");
      var legende = t.querySelector("caption");
      boite.setAttribute(
        "aria-label",
        legende ? legende.textContent.trim().slice(0, 80) : "Tableau",
      );
      p.insertBefore(boite, t);
      boite.appendChild(t);
    });
  }

  function selecteurLangue() {
    // Le sélecteur va dans le groupe d'outils de la barre, à côté de la
    // bascule clair/sombre : ce groupe reste visible quand le menu se replie
    // sur petit écran, contrairement à #navbarCollapse.
    var outils = document.querySelector(".navbar .quarto-navbar-tools");
    var barre =
      outils ||
      document.querySelector("#navbarCollapse .navbar-nav.ms-auto") ||
      document.querySelector("#navbarCollapse .navbar-nav:last-of-type") ||
      document.querySelector(".navbar-nav");
    if (!barre) return;

    var li = document.createElement(outils ? "div" : "li");
    li.className = outils ? "kn-navtools" : "nav-item kn-navtools";
    var boite = document.createElement("div");
    boite.className = "kn-lang notranslate";
    boite.setAttribute("translate", "no");

    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "kn-lang__btn";
    btn.setAttribute("aria-haspopup", "true");
    btn.setAttribute("aria-expanded", "false");
    btn.setAttribute("aria-label", "Changer la langue du site");
    btn.textContent = stockee().toUpperCase();

    var menu = document.createElement("ul");
    menu.className = "kn-lang__menu";
    menu.setAttribute("role", "menu");

    LANGUES.forEach(function (l) {
      var item = document.createElement("li");
      var b = document.createElement("button");
      b.type = "button";
      b.setAttribute("role", "menuitem");
      b.setAttribute("data-code", l.code);
      b.setAttribute("lang", l.code);
      if (l.dir === "rtl") b.setAttribute("dir", "rtl");

      var nom = document.createElement("span");
      nom.textContent = l.nom;
      var code = document.createElement("span");
      code.className = "kn-lang__code";
      code.textContent = l.code;
      b.appendChild(nom);
      b.appendChild(code);

      b.addEventListener("click", function (e) {
        e.stopPropagation();
        choisir(l.code);
        fermer();
      });
      item.appendChild(b);
      menu.appendChild(item);
    });

    var note = document.createElement("li");
    note.className = "kn-lang__note";
    note.textContent =
      "Traduction automatique. Les transcriptions, alphabets et codes ISO ne sont pas traduits.";
    menu.appendChild(note);

    function fermer() {
      menu.removeAttribute("data-open");
      btn.setAttribute("aria-expanded", "false");
    }
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      if (menu.getAttribute("data-open") === "true") fermer();
      else {
        menu.setAttribute("data-open", "true");
        btn.setAttribute("aria-expanded", "true");
      }
    });
    document.addEventListener("click", fermer);
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") fermer();
    });

    boite.appendChild(btn);
    boite.appendChild(menu);
    li.appendChild(boite);
    if (outils) barre.insertBefore(li, barre.firstChild);
    else barre.appendChild(li);
    btnRef = btn;
    menuRef = menu;
    majBouton();
  }

  function choisir(code) {
    var voulu = code === LANGUE_SOURCE ? "" : "/" + LANGUE_SOURCE + "/" + code;
    if (code === stockee() && cookieActuel() === voulu) return;
    stocker(code);
    poserCookie(voulu || null);
    // Le rechargement n'est pas un pis-aller : c'est le seul moment où le
    // widget relit le cookie. Il vaut aussi pour le retour au français.
    window.location.reload();
  }

  /* --- 6. Onglets de valeurs ---------------------------------------------
     Un vrai tabset : le clic et les flèches du clavier commutent le
     panneau. Les panneaux 2 à 6 portent `hidden` dans le HTML pour éviter
     qu'ils n'apparaissent le temps que le script s'exécute ; un bloc
     <noscript> les réaffiche quand JavaScript est absent, de sorte que
     personne ne perd cinq textes sur six. */
  function ongletsValeurs() {
    document
      .querySelectorAll('[role="tablist"][aria-label="Nos valeurs"]')
      .forEach(function (liste) {
        var onglets = Array.prototype.slice.call(
          liste.querySelectorAll('[role="tab"]'),
        );
        if (!onglets.length) return;
        var panneaux = onglets.map(function (o) {
          return document.getElementById(o.getAttribute("aria-controls"));
        });
        if (
          panneaux.some(function (p) {
            return !p;
          })
        )
          return;

        function montrer(i, deplacerFocus) {
          onglets.forEach(function (o, j) {
            var actif = j === i;
            o.setAttribute("aria-selected", actif ? "true" : "false");
            o.tabIndex = actif ? 0 : -1;
            panneaux[j].hidden = !actif;
          });
          if (deplacerFocus) onglets[i].focus();
        }

        onglets.forEach(function (o, i) {
          o.tabIndex = i === 0 ? 0 : -1;
          o.addEventListener("click", function () {
            montrer(i, false);
          });
          o.addEventListener("keydown", function (e) {
            var d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[
              e.key
            ];
            if (d) {
              e.preventDefault();
              montrer((i + d + onglets.length) % onglets.length, true);
            } else if (e.key === "Home") {
              e.preventDefault();
              montrer(0, true);
            } else if (e.key === "End") {
              e.preventDefault();
              montrer(onglets.length - 1, true);
            }
          });
        });
        montrer(0, false);
      });
  }

  /* --- 5. Schéma de couleurs -------------------------------------------- */
  function schema() {
    var appliquerSchema = function () {
      document.documentElement.setAttribute(
        "data-kn-scheme",
        document.body.classList.contains("quarto-dark") ? "dark" : "light",
      );
    };
    appliquerSchema();
    new MutationObserver(appliquerSchema).observe(document.body, {
      attributes: true,
      attributeFilter: ["class"],
    });
  }

  /* --- 7 Filtre des axes de recherche  ...
     Huit axes, trois états. Le filtre masque, il ne réordonne pas : un
     numéro d'axe reste le même quel que soit le filtre actif. Sans
     JavaScript la barre est masquée par <noscript> et les huit axes
     restent lisibles. */
  function filtreAxes() {
    var bloc = document.querySelector(".kn-axes");
    if (!bloc) return;
    var boutons = Array.prototype.slice.call(
      bloc.querySelectorAll(".kn-axes__f"),
    );
    var axes = Array.prototype.slice.call(bloc.querySelectorAll(".kn-axe"));
    var compte = bloc.querySelector(".kn-axes__compte");
    if (!boutons.length || !axes.length) return;

    function appliquerFiltre(etat) {
      var n = 0;
      axes.forEach(function (a) {
        var garde = etat === "tous" || a.getAttribute("data-etat") === etat;
        a.hidden = !garde;
        if (garde) n++;
      });
      boutons.forEach(function (b) {
        b.setAttribute(
          "aria-pressed",
          b.getAttribute("data-etat") === etat ? "true" : "false",
        );
      });
      if (compte) {
        compte.textContent =
          n === 0
            ? "aucun axe dans cet état"
            : n + (n > 1 ? " axes affichés" : " axe affiché");
      }
    }

    boutons.forEach(function (b) {
      b.addEventListener("click", function () {
        appliquerFiltre(b.getAttribute("data-etat"));
      });
    });
    appliquerFiltre("tous");
  }

  /* --- démarrage ... */
  function demarrer() {
    schema();
    lienEvitement();
    protegerTermes();
    enveloppeTableaux();
    selecteurLangue();
    ongletsValeurs();
    filtreAxes();
    // Le service n'est chargé que si une traduction est demandée : un
    // visiteur qui lit en français ne fait aucune requête vers un tiers.
    if (stockee() !== LANGUE_SOURCE || cookieActuel()) chargerService();

    // Le catalogue des langues est rendu après coup : on protège ses données
    // et on redemande la traduction du contenu nouvellement inséré.
    document.addEventListener("kn:contenu-rendu", function (e) {
      enveloppeTableaux(e && e.detail && e.detail.racine);
      protegerTermes(e.detail && e.detail.racine);
      var code = stockee();
      if (pret && code !== LANGUE_SOURCE) {
        var sel = combo();
        if (sel) {
          sel.value = "";
          sel.dispatchEvent(new Event("change"));
          appliquer(code);
        }
      }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", demarrer);
  } else {
    demarrer();
  }
})();
