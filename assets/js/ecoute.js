/* ==========================================================================
   Kalam-na — bandeau d'écoute
   --------------------------------------------------------------------------
    cliquer sur une langue y
   charge sa source et la joue. Un deuxième clic arrête. Le défilement se
   met en pause dès que le pointeur entre, pour qu'on ne vise pas une cible
   mobile et se fige tant qu'un extrait joue.
   ========================================================================== */
(function () {
  "use strict";

  document.querySelectorAll("[data-kn-ecoute]").forEach(function (bande) {
    var audio = bande.querySelector(".kn-ecoute__audio");
    if (!audio) return;
    var actif = null;

    function arrete() {
      audio.pause();
      if (actif) actif.classList.remove("est-en-lecture");
      actif = null;
    }

    bande.addEventListener("click", function (ev) {
      var b = ev.target.closest(".kn-ecoute__item.is-jouable");
      if (!b) return;
      if (b === actif) {
        arrete();
        return;
      }
      arrete();
      actif = b;
      b.classList.add("est-en-lecture");
      audio.src = b.getAttribute("data-src");
      audio.currentTime = 0;
      var p = audio.play();
      if (p && typeof p.catch === "function") {
        p.catch(function () {
          arrete();
        }); // lecture refusée par le navigateur
      }
    });

    audio.addEventListener("ended", arrete);
    audio.addEventListener("error", arrete);

    /* Le défilement s'arrête à la PREMIÈRE approche, et ne repart pas :
       viser un bouton qui bouge est impraticable, et plus encore sur
       écran tactile où il n'y a pas de survol. Le mouvement sert à
       l'arrivée sur la page ; dès qu'on tend la main vers la bande, elle
       devient une simple rangée que l'on fait défiler soi-même. */
    function arrime() {
      if (bande.classList.contains("est-arrimee")) return;
      bande.classList.add("est-arrimee");
      bande.querySelectorAll(".kn-ecoute__piste").forEach(function (piste) {
        // on fige la position atteinte avant de couper l'animation
        var t = getComputedStyle(piste).transform;
        piste.style.animation = "none";
        if (t && t !== "none") piste.style.transform = t;
      });
    }
    ["pointerenter", "pointerdown", "focusin"].forEach(function (ev) {
      bande.addEventListener(ev, arrime);
    });
    bande.addEventListener("touchstart", arrime, { passive: true });

    // Les doublons de piste servent à boucler le défilement : ils ne doivent
    // pas être annoncés deux fois aux lecteurs d'écran.
    bande.querySelectorAll(".kn-ecoute__piste").forEach(function (piste) {
      var n = piste.children.length / 2;
      Array.prototype.slice.call(piste.children, n).forEach(function (c) {
        c.setAttribute("aria-hidden", "true");
        if (c.tagName === "BUTTON") c.tabIndex = -1;
      });
    });
  });
})();
