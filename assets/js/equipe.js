/* ==========================================================================
   Kalam-na — fiches d'équipe
   --------------------------------------------------------------------------
   Chaque portrait ouvre la fiche <dialog> correspondante. On s'appuie sur
   l'élément natif : le piège au clavier, la touche Échap et le retour du
   focus sont alors pris en charge par le navigateur.
   ========================================================================== */
(function () {
  "use strict";

  var equipe = document.querySelector(".kn-team");
  if (!equipe) return;

  function ouvre(id, declencheur) {
    var d = document.getElementById(id);
    if (!d) return;
    if (typeof d.showModal === "function") d.showModal();
    else d.setAttribute("open", "");          // navigateurs sans <dialog> modal
    d.__declencheur = declencheur;
  }

  equipe.addEventListener("click", function (ev) {
    var b = ev.target.closest(".kn-member");
    if (b) ouvre(b.getAttribute("data-fiche"), b);
  });

  document.querySelectorAll("dialog.kn-fiche").forEach(function (d) {
    d.addEventListener("click", function (ev) {
      // clic sur le fond : la zone du <dialog> hors de son contenu
      if (ev.target === d || ev.target.hasAttribute("data-fermer")) d.close();
    });
    d.addEventListener("close", function () {
      if (d.__declencheur) d.__declencheur.focus();
    });
  });
})();
