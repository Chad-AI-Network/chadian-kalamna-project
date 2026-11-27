/* ==========================================================================
   Kalam-na — les voix du corpus (page Recherche et page d'accueil)
   --------------------------------------------------------------------------
   1. La bande des voix : un panneau par extrait réel du corpus. Le panneau
      actif s'élargit ; son bouton joue l'enregistrement, une tête de lecture
      parcourt le spectrogramme et le portrait illustré « parle ».
      Balisage : scripts/build_mosaique.py (_includes/_voix.qmd).
   2. « D'autres voix du Tchad » (page d'accueil) : un visage par langue ; un
      clic joue l'extrait, la bouche parle, un anneau respire.
      Balisage : scripts/build_voix_regions.py (_includes/_voix_regions.qmd).
   Un seul son à la fois : chaque lecteur annonce qu'il démarre
   (événement « kn-voix-joue »), les autres s'arrêtent.
   Sans ce script : le premier panneau reste ouvert, les visages restent
   visibles, les extraits s'écoutent sur la page de chaque langue.
   ========================================================================== */
(function () {
  "use strict";
  function tous(sel, racine) { return [].slice.call((racine || document).querySelectorAll(sel)); }
  function annoncer(source) {
    var ev;
    try { ev = new CustomEvent("kn-voix-joue", { detail: source }); }
    catch (e) { ev = document.createEvent("CustomEvent"); ev.initCustomEvent("kn-voix-joue", false, false, source); }
    window.dispatchEvent(ev);
  }

  /* --- 1. la bande des voix ------------------------------------------------ */
  (function () {
    var bande = document.querySelector("[data-voix]");
    if (!bande) return;
    var panneaux = tous(".kn-voix__p", bande);
    var audio = null, enLecture = null;

    function activer(p) {
      panneaux.forEach(function (q) {
        var oui = q === p;
        q.classList.toggle("est-actif", oui);
        q.querySelector(".kn-voix__cible").setAttribute("aria-expanded", oui ? "true" : "false");
      });
    }
    function arreter() {
      if (audio) { audio.pause(); audio.currentTime = 0; }
      if (enLecture) {
        enLecture.classList.remove("est-en-lecture");
        var b = enLecture.querySelector(".kn-voix__jouer i"), e = enLecture.querySelector("[data-voix-etat]");
        if (b) b.className = "bi bi-play-fill";
        if (e) e.textContent = "Extrait du corpus";
      }
      enLecture = null;
    }
    function jouer(p) {
      var meme = enLecture === p;
      arreter();
      if (meme) return;
      annoncer(bande);
      audio = new Audio(p.getAttribute("data-audio"));
      audio.addEventListener("loadedmetadata", function () { p.style.setProperty("--duree", audio.duration + "s"); });
      audio.addEventListener("playing", function () {
        p.classList.remove("est-en-lecture");
        void p.offsetWidth;                                   // relance l'animation de la tête de lecture
        p.classList.add("est-en-lecture");
        p.querySelector(".kn-voix__jouer i").className = "bi bi-stop-fill";
        p.querySelector("[data-voix-etat]").textContent = "Lecture…";
      });
      audio.addEventListener("ended", arreter);
      audio.addEventListener("error", arreter);
      enLecture = p;
      var promesse = audio.play();
      if (promesse && promesse.catch) promesse.catch(arreter);
    }
    window.addEventListener("kn-voix-joue", function (e) { if (e.detail !== bande) arreter(); });
    var fin = window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches;
    panneaux.forEach(function (p) {
      var cible = p.querySelector(".kn-voix__cible");
      cible.addEventListener("click", function () { activer(p); });
      cible.addEventListener("focus", function () { activer(p); });
      if (fin) p.addEventListener("pointerenter", function () { activer(p); });
      p.querySelector(".kn-voix__jouer").addEventListener("click", function () { jouer(p); });
    });
  })();

  /* --- 2. d'autres voix du Tchad ------------------------------------------- */
  (function () {
    var rangee = document.querySelector("[data-voix-regions]");
    if (!rangee) return;
    var audio = null, enLecture = null;

    function arreter() {
      if (audio) { audio.pause(); audio.currentTime = 0; audio = null; }
      if (enLecture) {
        enLecture.classList.remove("est-en-lecture");
        var b = enLecture.querySelector(".kn-vregions__btn"), i = enLecture.querySelector(".kn-vregions__jouer i");
        if (b) b.setAttribute("aria-pressed", "false");
        if (i) i.className = "bi bi-play-fill";
      }
      enLecture = null;
    }
    function jouer(item) {
      var meme = enLecture === item;
      arreter();
      if (meme) return;
      annoncer(rangee);
      var btn = item.querySelector(".kn-vregions__btn");
      audio = new Audio(btn.getAttribute("data-audio"));
      var a = audio;
      a.addEventListener("playing", function () {
        if (audio !== a) return;
        item.classList.add("est-en-lecture");
        btn.setAttribute("aria-pressed", "true");
        item.querySelector(".kn-vregions__jouer i").className = "bi bi-stop-fill";
      });
      a.addEventListener("ended", function () { if (audio === a) arreter(); });
      a.addEventListener("error", function () { if (audio === a) arreter(); });
      enLecture = item;
      var promesse = a.play();
      if (promesse && promesse.catch) promesse.catch(function () { if (audio === a) arreter(); });
    }
    window.addEventListener("kn-voix-joue", function (e) { if (e.detail !== rangee) arreter(); });
    tous(".kn-vregions__item", rangee).forEach(function (item) {
      item.querySelector(".kn-vregions__btn").addEventListener("click", function () { jouer(item); });
    });
  })();
})();
