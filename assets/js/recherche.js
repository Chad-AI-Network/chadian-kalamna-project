/* ==========================================================================
   Kalam-na — page Recherche
   --------------------------------------------------------------------------
   Deux comportements propres à cette page, tous deux facultatifs : sans ce
   script elle reste entièrement lisible (nuage fixe, fiches dépliées).

   - Nuage des langues : formation, info-bulle, mise en avant au survol.
   - Projets : fiches dépliables, filtre par axe, ouverture par ancre.

   Le reste est partagé : apparition des blocs, trame du hero et cartes
   défilantes dans assets/js/sections.js ; voix dans assets/js/voix.js.

   Le contenu vient des données (data/recherche.yml, catalogue) : ce script
   ne connaît ni les projets ni les langues, il lit des attributs data-*.
   ========================================================================== */
(function () {
  "use strict";

  var reduit = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function tous(sel, racine) { return [].slice.call((racine || document).querySelectorAll(sel)); }

  /* 1. apparition et 2. trame : voir assets/js/sections.js (toutes les pages) */

  /* ------------------------------------------------------- 3. le nuage */
  (function () {
    var nuage = document.querySelector("[data-nuage]");
    if (!nuage) return;
    var bulle = nuage.querySelector("[data-nuage-bulle]");
    var points = tous(".kn-nuage__pt", nuage);

    if (!reduit) {
      nuage.classList.add("est-arme");
      var former = function () {
        nuage.classList.add("est-forme");
        setTimeout(function () { nuage.classList.remove("est-arme", "est-forme"); nuage.classList.add("est-vivant"); },
          1500 + points.length * 7 + 300);
      };
      // deux images d'attente : l'état « dispersé » doit être peint avant de se rassembler
      requestAnimationFrame(function () { requestAnimationFrame(former); });
    }

    function montrer(pt) {
      points.forEach(function (p) { p.classList.toggle("est-pointe", p === pt); });
      nuage.classList.add("a-un-pointe");
      var cercle = pt.querySelector("circle").getBoundingClientRect(), cadre = nuage.getBoundingClientRect();
      var info = pt.getAttribute("data-info");
      bulle.innerHTML = "";
      var nom = document.createElement("b"); nom.setAttribute("translate", "no");
      nom.textContent = pt.getAttribute("data-nom") + " ";
      var code = document.createElement("code"); code.textContent = pt.getAttribute("data-iso"); nom.appendChild(code);
      var br = document.createElement("span"); br.textContent = pt.getAttribute("data-branche");
      bulle.appendChild(nom); bulle.appendChild(br);
      if (info) { var em = document.createElement("em"); em.textContent = info; bulle.appendChild(em); }
      bulle.hidden = false;
      var x = cercle.left + cercle.width / 2 - cadre.left, y = cercle.top - cadre.top;
      x = Math.max(80, Math.min(cadre.width - 80, x));
      bulle.style.left = x + "px";
      bulle.style.top = y + "px";
    }
    function cacher() {
      points.forEach(function (p) { p.classList.remove("est-pointe"); });
      nuage.classList.remove("a-un-pointe");
      bulle.hidden = true;
    }
    points.forEach(function (pt) {
      pt.addEventListener("pointerenter", function () { montrer(pt); });
      pt.addEventListener("pointerleave", cacher);
      pt.addEventListener("click", function () {
        var cible = pt.getAttribute("data-href");
        if (cible) window.location.href = cible;
      });
    });
  })();

  /* 4. les voix : voir assets/js/voix.js (partagé avec l'accueil) */

  /* 6. les cartes : voir assets/js/sections.js */

  /* ----------------------------------------------------- 5. les projets */
  var liste = document.querySelector("[data-rprojets]");
  if (!liste) return;

  var fiches = tous(".kn-rprojet", liste);
  var barre = document.querySelector("[data-rfiltres]");
  var compte = document.querySelector("[data-rcompte]");
  var vide = liste.querySelector("[data-rvide]");
  var choix = { axe: "" };

  function pluriel(n) { return n + (n > 1 ? " projets" : " projet"); }

  function deplier(fiche, ouvert) {
    var bouton = fiche.querySelector(".kn-rprojet__bascule");
    fiche.classList.toggle("est-ouvert", ouvert);
    if (!bouton) return;
    bouton.setAttribute("aria-expanded", ouvert ? "true" : "false");
    bouton.querySelector("[data-ouvrir]").hidden = ouvert;
    bouton.querySelector("[data-fermer]").hidden = !ouvert;
  }
  fiches.forEach(function (fiche) {
    var bouton = fiche.querySelector(".kn-rprojet__bascule");
    if (!bouton) return;
    bouton.hidden = false;
    bouton.addEventListener("click", function () { deplier(fiche, !fiche.classList.contains("est-ouvert")); });
  });

  function appliquer() {
    var n = 0;
    fiches.forEach(function (fiche) {
      var axes = " " + (fiche.getAttribute("data-axes") || "") + " ";
      var garde = !choix.axe || axes.indexOf(" " + choix.axe + " ") > -1;
      fiche.hidden = !garde;
      if (garde) { n++; fiche.classList.add("est-vu"); }      // une fiche filtrée ne reste jamais masquée
    });
    if (vide) vide.hidden = n !== 0;
    if (compte) compte.textContent = n === fiches.length ? pluriel(n) : n + " sur " + pluriel(fiches.length);
    if (barre) {
      tous("[data-axe]", barre).forEach(function (b) {
        b.setAttribute("aria-pressed", b.getAttribute("data-axe") === choix.axe ? "true" : "false");
      });
    }
  }
  if (barre) {
    barre.hidden = false;
    barre.addEventListener("click", function (e) {
      var b = e.target.closest ? e.target.closest("button[data-axe]") : null;
      if (!b) return;
      choix.axe = b.getAttribute("data-axe");
      appliquer();
    });
  }
  var reinit = liste.querySelector("[data-rreinit]");
  if (reinit) {
    reinit.addEventListener("click", function () {
      choix.axe = "";
      appliquer();
      var premier = barre && barre.querySelector("button");
      if (premier) premier.focus();
    });
  }

  /* un axe mène à ses projets */
  var section = document.getElementById("travaux");
  var titre = document.getElementById("travaux-titre");
  tous("a[data-axe]").forEach(function (lien) {
    lien.addEventListener("click", function (e) {
      if (!section) return;
      e.preventDefault();
      choix.axe = lien.getAttribute("data-axe");
      appliquer();
      section.scrollIntoView({ behavior: reduit ? "auto" : "smooth", block: "start" });
      if (titre) { titre.setAttribute("tabindex", "-1"); titre.focus({ preventScroll: true }); }
      if (window.history && history.replaceState) history.replaceState(null, "", "#travaux");
    });
  });

  /* un lien vers un projet l'affiche et le déplie */
  function montrerProjet(id) {
    var fiche = id && document.getElementById(id);
    if (!fiche || fiches.indexOf(fiche) === -1) return false;
    if (fiche.hidden) { choix.axe = ""; appliquer(); }
    fiche.classList.add("est-vu");
    deplier(fiche, true);
    return true;
  }
  tous("a[data-projet]").forEach(function (lien) {
    lien.addEventListener("click", function () { montrerProjet(lien.getAttribute("data-projet")); });
  });
  function depuisAncre() { montrerProjet(decodeURIComponent(location.hash.slice(1))); }
  window.addEventListener("hashchange", depuisAncre);
  depuisAncre();
})();
