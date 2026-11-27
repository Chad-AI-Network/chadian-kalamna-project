/* ==========================================================================
   Kalam-na — noms de langues sur la carte de l'accueil
   --------------------------------------------------------------------------
   Les 127 langues du catalogue apparaissent tour à tour à l'intérieur du
   contour du Tchad, à des emplacements libres tirés au hasard. Ces places
   sont DÉCORATIVES : le dossier du projet ne contient aucune coordonnée, et
   la légende sous la carte le dit. Rien ici ne doit suggérer une position.

   Coût : au plus sept éléments HTML à l'écran, animés en opacité et en
   translation (composités par le GPU). Aucune boucle d'animation : un
   minuteur toutes les 1,2 s. L'animation s'arrête quand la carte sort de
   l'écran ou que l'onglet est masqué, et n'a jamais lieu si le système
   demande moins de mouvement.
   ========================================================================== */
(function () {
  "use strict";

  var fig = document.querySelector(".kn-carte");
  if (!fig) return;
  var couche = fig.querySelector(".kn-carte__noms");
  var places, langues;
  try {
    places = JSON.parse(fig.getAttribute("data-places"));
    langues = JSON.parse(fig.getAttribute("data-langues"));
  } catch (e) { return; }
  if (!couche || !places.length || !langues.length) return;

  var MAX = 7;          // noms simultanés
  var VIE = 7600;       // durée d'affichage d'un nom (ms)
  var CADENCE = 1200;   // intervalle entre deux apparitions (ms)
  var SORTIE = 700;     // durée du fondu de sortie (ms), cf. CSS

  // ordre aléatoire, mais complet : chaque langue passe avant qu'une autre revienne
  function melange(t) {
    for (var i = t.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1)), x = t[i]; t[i] = t[j]; t[j] = x;
    }
    return t;
  }
  var file = melange(langues.slice());
  var curseur = 0;
  function suivante() {
    if (curseur >= file.length) { file = melange(langues.slice()); curseur = 0; }
    return file[curseur++];
  }

  var actifs = [];       // { el, place }
  var visible = true;

  function element(l) {
    var el = document.createElement("span");
    el.className = "kn-carte__nom";
    el.setAttribute("translate", "no");
    el.innerHTML = '<i class="kn-carte__repere"></i><b class="ling"></b>' +
      (l[1] ? '<small class="iso"></small>' : "");
    el.querySelector("b").textContent = l[0];
    if (l[1]) el.querySelector("small").textContent = l[1];
    return el;
  }

  function chevauche(r, autres) {
    var m = 6;
    for (var i = 0; i < autres.length; i++) {
      var o = autres[i].el.getBoundingClientRect();
      if (r.left < o.right + m && r.right > o.left - m &&
          r.top < o.bottom + m && r.bottom > o.top - m) return true;
    }
    return false;
  }

  function poser(l) {
    var el = element(l);
    var cadre = couche.getBoundingClientRect();
    var essais = melange(places.slice()).filter(function (p) {
      return !actifs.some(function (a) { return a.place === p; });
    });
    for (var k = 0; k < Math.min(essais.length, 16); k++) {
      var p = essais[k];
      el.style.left = p[0] + "%";
      el.style.top = p[1] + "%";
      couche.appendChild(el);
      var r = el.getBoundingClientRect();
      var dedans = r.left >= cadre.left + 2 && r.right <= cadre.right - 2;
      if (dedans && !chevauche(r, actifs)) return { el: el, place: p };
      couche.removeChild(el);
    }
    return null;
  }

  function apparaitre() {
    if (actifs.length >= MAX) retirer(actifs[0]);
    var a = poser(suivante());
    if (!a) return;
    actifs.forEach(function (x) { x.el.classList.remove("est-recent"); });
    actifs.push(a);
    // deux images : le navigateur doit avoir peint l'état initial
    requestAnimationFrame(function () {
      requestAnimationFrame(function () { a.el.classList.add("est-visible", "est-recent"); });
    });
    a.minuteur = setTimeout(function () { retirer(a); }, VIE);
  }

  function retirer(a) {
    var i = actifs.indexOf(a);
    if (i === -1) return;
    actifs.splice(i, 1);
    clearTimeout(a.minuteur);
    a.el.classList.remove("est-visible", "est-recent");
    a.el.classList.add("est-sortant");
    setTimeout(function () { if (a.el.parentNode) a.el.parentNode.removeChild(a.el); }, SORTIE);
  }

  // ---------------------------------------------------- mouvement réduit
  var reduit = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduit) {
    for (var n = 0; n < MAX + 1; n++) {
      var a = poser(suivante());
      if (a) { a.el.classList.add("est-visible", "est-fixe"); actifs.push(a); }
    }
    return;
  }

  // -------------------------------------------- démarrage, pause, reprise
  var horloge = null;
  function demarrer() {
    if (horloge || !visible || document.hidden) return;
    apparaitre();
    horloge = setInterval(apparaitre, CADENCE);
  }
  function suspendre() {
    clearInterval(horloge); horloge = null;
  }

  // quelques noms d'emblée, pour que la carte ne s'ouvre pas vide
  for (var d = 0; d < 3; d++) {
    (function (k) { setTimeout(apparaitre, 120 + k * 260); })(d);
  }
  setTimeout(demarrer, 900);

  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (entrees) {
      visible = entrees[0].isIntersecting;
      if (visible) demarrer(); else suspendre();
    }, { threshold: 0.15 }).observe(fig);
  }
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) suspendre(); else demarrer();
  });
})();
