/* ==========================================================================
   Kalam-na — comportements de section, partagés par toutes les pages
   --------------------------------------------------------------------------
   Chargé par le pied de page. Chaque bloc ne s'active que si son balisage
   est présent, et chacun est facultatif : sans ce script, rien n'est masqué.

   0. Pages d'article (body.kn-article) : trame du bandeau, lien de retour,
      barre de progression de lecture, liens de catégories, « Lire aussi ».
   1. Apparition au défilement des blocs .kn-rev.
   2. Trame : la grille de cases des bandeaux sombres ([data-trame]), qui
      s'allume sous le pointeur et sous une tache qui se promène seule.
   3. Cartes défilantes ([data-rcartes]) : flèches et points, seulement s'il
      y a quelque chose à faire défiler. Et, sur la page Blog
      ([data-bcartes]) : recherche, filtre par catégorie, pagination.
   4. Compteurs ([data-compte]) : les chiffres montent une fois, à l'arrivée.
   5. Étapes en accordéon ([data-ordre]) : une étape ouverte à la fois, qui
      avance seule tant qu'on n'y touche pas, et un schéma qui la suit.

   « Moins de mouvement » (réglage du système) : aucune animation, les
   chiffres sont affichés d'emblée, les étapes n'avancent pas seules.
   ========================================================================== */
(function () {
  "use strict";

  var reduit = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function tous(sel, racine) { return [].slice.call((racine || document).querySelectorAll(sel)); }

  /* ------------------------------------------------- 0. page d'article */
  // Les articles (posts/) et la note de méthode portent la classe kn-article.
  // Le bandeau de titre est celui de Quarto ; on y ajoute la trame, un lien
  // de retour, une barre de progression de lecture, et on borne « Lire aussi ».
  if (document.body.classList.contains("kn-article")) {
    var entete = document.getElementById("title-block-header");
    var bandeau = entete && entete.querySelector(".quarto-title-banner");
    var marque = document.querySelector(".navbar-brand");
    var racine = marque ? (marque.getAttribute("href") || "").replace(/index\.html$/, "") : "../";
    var blog = racine + "blog.html";

    if (bandeau) {
      var toile = document.createElement("canvas");
      toile.className = "kn-phero__trame";
      toile.setAttribute("aria-hidden", "true");
      toile.setAttribute("data-trame", "");
      bandeau.insertBefore(toile, bandeau.firstChild);
      var titre = bandeau.querySelector("h1.title");
      if (titre && !bandeau.querySelector(".kn-article__retour")) {
        var retour = document.createElement("a");
        retour.className = "kn-article__retour";
        retour.href = blog;
        retour.textContent = document.body.classList.contains("kn-article--note") ? "Blog · note de méthode" : "Blog";
        titre.parentNode.insertBefore(retour, titre);
      }
    }

    // Catégories : Quarto les transforme en liens après avoir lu
    // listings.json, mais vers la première liste qui contient l'article —
    // or chaque article porte désormais sa propre liste « Lire aussi ».
    // On ramène donc ces liens vers la page Blog, où le filtre s'applique.
    tous(".quarto-title-block .quarto-category").forEach(function (cat) {
      var nom = cat.textContent.trim();
      var viser = function () {
        var lien = cat.querySelector("a");
        var cible = blog + "#category=" + encodeURIComponent(nom);
        if (lien && lien.getAttribute("href") !== cible) lien.setAttribute("href", cible);
        return !!lien;
      };
      if ("MutationObserver" in window) new MutationObserver(viser).observe(cat, { childList: true, subtree: true, attributes: true, attributeFilter: ["href"] });
      setTimeout(function () {                              // listings.json injoignable : on pose le lien nous-mêmes
        if (viser()) return;
        var lien = document.createElement("a");
        lien.href = blog + "#category=" + encodeURIComponent(nom);
        while (cat.firstChild) lien.appendChild(cat.firstChild);
        cat.appendChild(lien);
      }, 2500);
    });

    // Progression de lecture : un trait en haut de l'écran.
    var corps = document.getElementById("quarto-document-content");
    if (corps) {
      var jauge = document.createElement("div");
      jauge.className = "kn-lecture";
      jauge.setAttribute("aria-hidden", "true");
      jauge.appendChild(document.createElement("i"));
      document.body.appendChild(jauge);
      var trait = jauge.firstChild, attente = false;
      var mesurer = function () {
        attente = false;
        var r = corps.getBoundingClientRect(), course = r.height - window.innerHeight * 0.6;
        var k = course > 0 ? Math.min(1, Math.max(0, (window.innerHeight * 0.25 - r.top) / course)) : 0;
        trait.style.transform = "scaleX(" + k.toFixed(4) + ")";
      };
      window.addEventListener("scroll", function () { if (!attente) { attente = true; requestAnimationFrame(mesurer); } }, { passive: true });
      window.addEventListener("resize", mesurer);
      mesurer();
    }

    // « Lire aussi » : trois articles au plus (Quarto a déjà retiré celui qu'on lit).
    tous("[data-lire-aussi] li").forEach(function (li, i) { if (i > 2) li.hidden = true; });
  }

  /* ------------------------------------------------ 1. apparition douce */
  var blocs = tous(".kn-rev");
  if (!reduit && "IntersectionObserver" in window && blocs.length) {
    var vu = new IntersectionObserver(function (entrees) {
      entrees.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.add("est-vu");
        vu.unobserve(e.target);
        // le retard de cascade ne doit pas ralentir ensuite les effets de survol
        (function (el) { setTimeout(function () { el.style.transitionDelay = ""; }, 1400); })(e.target);
      });
    }, { rootMargin: "0px 0px -6% 0px", threshold: 0.06 });
    var seuil = window.innerHeight * 0.94;
    blocs.forEach(function (el) {
      if (el.getBoundingClientRect().top < seuil) return;   // déjà à l'écran : on n'y touche pas
      var rang = [].indexOf.call(el.parentNode.children, el);
      if (el.parentNode.hasAttribute("data-cascade")) el.style.transitionDelay = Math.min(rang, 5) * 80 + "ms";
      el.classList.add("est-arme");
      vu.observe(el);
    });
  }

  /* ------------------------------------------------------ 2. la trame */
  tous("[data-trame]").forEach(function (toile) {
    var hote = toile.parentNode;
    if (!toile.getContext) return;
    var ctx = toile.getContext("2d");
    var PAS = 18, COTE = 13, L = 0, H = 0, cols = 0, rangs = 0, dpr = 1;
    var energie = new Float32Array(0), teinte = new Uint8Array(0);
    var COULEURS = ["248,169,89", "15,185,111", "213,214,223"];
    var souris = null, boucle = null, visible = true, t0 = 0;

    function exciter(x, y, rayon, force) {
      var c0 = Math.floor(x / PAS), r0 = Math.floor(y / PAS), n = Math.ceil(rayon / PAS);
      for (var dr = -n; dr <= n; dr++) {
        for (var dc = -n; dc <= n; dc++) {
          var c = c0 + dc, r = r0 + dr;
          if (c < 0 || r < 0 || c >= cols || r >= rangs) continue;
          var d = Math.sqrt(dc * dc + dr * dr) * PAS;
          if (d > rayon) continue;
          var i = r * cols + c, e = force * (1 - d / rayon);
          if (e > energie[i]) energie[i] = e;
        }
      }
    }
    function dessiner(dt) {
      ctx.clearRect(0, 0, L, H);
      for (var r = 0; r < rangs; r++) {
        for (var c = 0; c < cols; c++) {
          var i = r * cols + c, e = energie[i];
          // au repos : une case sur sept un peu plus visible, pour que la grille existe
          var repos = ((c * 5 + r * 3) % 7 === 0) ? 0.04 : 0.014;
          if (e > 0.012) {
            ctx.fillStyle = "rgba(" + COULEURS[teinte[i]] + "," + (0.06 + e * 0.5).toFixed(3) + ")";
            energie[i] = e * Math.pow(0.12, dt);        // retombe en une seconde environ
          } else {
            ctx.fillStyle = "rgba(255,255,255," + repos + ")";
          }
          ctx.fillRect(c * PAS, r * PAS, COTE, COTE);
        }
      }
    }
    function mesurer() {
      var r = hote.getBoundingClientRect();
      L = Math.round(r.width); H = Math.round(r.height);
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      toile.width = L * dpr; toile.height = H * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      cols = Math.ceil(L / PAS); rangs = Math.ceil(H / PAS);
      energie = new Float32Array(cols * rangs);
      teinte = new Uint8Array(cols * rangs);
      for (var i = 0; i < teinte.length; i++) teinte[i] = (i * 7 + ((i / cols) | 0) * 3) % 11 < 6 ? 2 : (i % 2);
      dessiner(0);
    }
    function image(t) {
      boucle = null;
      var dt = Math.min((t - t0) / 1000, 0.05); t0 = t;
      var s = t / 1000;                                   // une tache qui se promène seule
      exciter(L * (0.5 + 0.42 * Math.sin(s * 0.21)), H * (0.42 + 0.34 * Math.sin(s * 0.33 + 1.3)), 74, 0.5);
      if (souris) exciter(souris.x, souris.y, 96, 1);
      dessiner(dt);
      if (visible && !document.hidden) boucle = requestAnimationFrame(image);
    }
    function demarrer() { if (!boucle && visible && !document.hidden && !reduit) { t0 = performance.now(); boucle = requestAnimationFrame(image); } }
    function arreter() { if (boucle) cancelAnimationFrame(boucle); boucle = null; }

    mesurer();
    if ("ResizeObserver" in window) new ResizeObserver(mesurer).observe(hote);
    if (reduit) return;                                   // grille fixe, sans animation
    hote.addEventListener("pointermove", function (e) {
      var r = hote.getBoundingClientRect();
      souris = { x: e.clientX - r.left, y: e.clientY - r.top };
    });
    hote.addEventListener("pointerleave", function () { souris = null; });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) demarrer(); else arreter(); }, { threshold: 0.02 }).observe(hote);
    }
    document.addEventListener("visibilitychange", function () { if (document.hidden) arreter(); else demarrer(); });
    demarrer();
  });

  /* ------------------------------------------------ 3. cartes défilantes */
  tous("[data-rcartes]").forEach(function (piste) {
    var cadre = piste.closest ? piste.closest("section") : null;
    var nav = cadre && cadre.querySelector("[data-rnav]");
    if (!nav) return;
    var points = nav.querySelector("[data-rpoints]"), prec = nav.querySelector("[data-rprec]"), suiv = nav.querySelector("[data-rsuiv]");
    function pages() { return Math.max(1, Math.round(piste.scrollWidth / piste.clientWidth)); }
    function page() { return Math.round(Math.abs(piste.scrollLeft) / piste.clientWidth); }
    function maj() {
      var deborde = piste.scrollWidth > piste.clientWidth + 4;
      nav.hidden = !deborde;
      if (!deborde) return;
      var n = pages(), p = Math.min(page(), n - 1);
      if (points.children.length !== n) {
        points.innerHTML = "";
        for (var i = 0; i < n; i++) points.appendChild(document.createElement("i"));
      }
      [].forEach.call(points.children, function (pt, i) { pt.classList.toggle("est-actif", i === p); });
      prec.disabled = p === 0;
      suiv.disabled = p >= n - 1;
    }
    function aller(sens) {
      var rtl = getComputedStyle(piste).direction === "rtl";
      piste.scrollBy({ left: (rtl ? -sens : sens) * piste.clientWidth, behavior: reduit ? "auto" : "smooth" });
    }
    prec.addEventListener("click", function () { aller(-1); });
    suiv.addEventListener("click", function () { aller(1); });
    piste.addEventListener("scroll", function () { window.requestAnimationFrame(maj); }, { passive: true });
    window.addEventListener("resize", maj);
    maj();
  });

  /* ------------------------- 3 bis. blog : recherche, filtre, pagination */
  // Sans ce script, tous les articles sont affichés à la suite.
  // Avec lui : la recherche (titre, résumé, catégories, auteur, puis le texte
  // intégral des articles lu dans search.json), le filtre par catégorie, et
  // des pages de [data-par-page] cartes dès qu'il y en a davantage. Sur la
  // première page, sans recherche ni filtre, l'article le plus récent est
  // mis en avant et s'ajoute aux cartes de la page.
  tous("[data-bcartes]").forEach(function (liste) {
    var cadre = liste.parentNode;
    var cartes = [].slice.call(liste.children);
    var puces = tous("[data-bfiltres] button[data-cat]", cadre);
    var champ = cadre.querySelector("[data-brecherche]");
    var vide = cadre.querySelector("[data-bvide]"), compte = cadre.querySelector("[data-bcompte]");
    var nav = cadre.querySelector("[data-bpages]");
    var parPage = parseInt(liste.getAttribute("data-par-page"), 10) || 4;
    var etat = { cat: "", q: "", page: 1 };

    function plier(t) {                                    // minuscules, sans accents
      t = String(t || "").toLowerCase();
      return t.normalize ? t.normalize("NFD").replace(/[̀-ͯ]/g, "") : t;
    }
    var fiches = cartes.map(function (c) {
      var lien = c.querySelector("a[href]");
      return { cats: (c.getAttribute("data-cats") || "").split("|"), texte: plier(c.textContent), corps: "",
               chemin: lien ? lien.getAttribute("href").replace(/^\.\//, "") : "" };
    });

    // Texte intégral : chargé à la première frappe, une seule fois.
    var integral = null;
    function chargerIntegral() {
      if (integral || !window.fetch) return;
      integral = fetch("search.json").then(function (r) { return r.ok ? r.json() : []; }).then(function (entrees) {
        entrees.forEach(function (e) {
          var chemin = String(e.href || "").split("#")[0];
          fiches.forEach(function (f) { if (f.chemin === chemin) f.corps += " " + plier(e.title + " " + e.section + " " + e.text); });
        });
        if (etat.q) rendre();
      }).catch(function () {});
    }

    function retenus() {
      var mots = plier(etat.q).split(/\s+/).filter(Boolean), out = [];
      fiches.forEach(function (f, i) {
        if (etat.cat && f.cats.indexOf(etat.cat) < 0) return;
        if (!mots.every(function (m) { return f.texte.indexOf(m) >= 0 || f.corps.indexOf(m) >= 0; })) return;
        out.push(i);
      });
      return out;
    }

    function bouton(texte, page, opts) {
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = texte;
      if (opts.libelle) b.setAttribute("aria-label", opts.libelle);
      if (opts.courant) b.setAttribute("aria-current", "page");
      if (opts.inactif) b.disabled = true;
      if (opts.classe) b.className = opts.classe;
      b.addEventListener("click", function () { aller(page, true); });
      return b;
    }
    function paginer(pages) {
      if (!nav) return;
      nav.hidden = pages < 2;
      nav.innerHTML = "";
      if (pages < 2) return;
      var p = etat.page, rtl = getComputedStyle(nav).direction === "rtl";
      nav.appendChild(bouton(rtl ? "→" : "←", p - 1, { libelle: "Page précédente", inactif: p === 1, classe: "kn-bpages__fleche" }));
      var vues = [];
      for (var i = 1; i <= pages; i++) if (i === 1 || i === pages || Math.abs(i - p) <= 1) vues.push(i);
      vues.forEach(function (n, k) {
        if (k && n - vues[k - 1] > 1) {
          var trou = document.createElement("span");
          trou.textContent = "…";
          trou.setAttribute("aria-hidden", "true");
          nav.appendChild(trou);
        }
        nav.appendChild(bouton(String(n), n, { libelle: "Page " + n + " sur " + pages, courant: n === p }));
      });
      nav.appendChild(bouton(rtl ? "←" : "→", p + 1, { libelle: "Page suivante", inactif: p === pages, classe: "kn-bpages__fleche" }));
    }

    function rendre(focusPage) {
      var r = retenus(), enAvant = !etat.cat && !etat.q;
      var premiere = enAvant ? parPage + 1 : parPage;      // l'article en avant s'ajoute à la première page
      var pages = r.length <= premiere ? 1 : 1 + Math.ceil((r.length - premiere) / parPage);
      etat.page = Math.min(Math.max(1, etat.page), pages);
      var debut = etat.page === 1 ? 0 : premiere + (etat.page - 2) * parPage;
      var fin = etat.page === 1 ? premiere : debut + parPage;
      cartes.forEach(function (c) { c.hidden = true; c.classList.remove("kn-bcarte--une"); });
      r.slice(debut, fin).forEach(function (i) { cartes[i].hidden = false; cartes[i].classList.remove("est-arme"); });
      if (enAvant && etat.page === 1 && r.length) cartes[r[0]].classList.add("kn-bcarte--une");
      if (vide) vide.hidden = r.length > 0;
      if (compte) {
        compte.textContent = (r.length > 1 ? r.length + " articles" : r.length + " article") +
          (etat.q ? " pour « " + etat.q.trim() + " »" : "") + (etat.cat ? " · " + etat.cat : "") +
          (pages > 1 ? " — page " + etat.page + " sur " + pages : "");
      }
      paginer(pages);
      if (focusPage && nav) { var courant = nav.querySelector("[aria-current]"); if (courant) courant.focus(); }
    }
    function aller(page, defiler) {
      etat.page = page;
      rendre(true);
      if (defiler) {
        var haut = cadre.getBoundingClientRect().top + window.pageYOffset - 96;
        window.scrollTo({ top: haut, behavior: reduit ? "auto" : "smooth" });
      }
    }

    puces.forEach(function (puce) {
      puce.addEventListener("click", function () {
        etat.cat = puce.getAttribute("data-cat");
        etat.page = 1;
        puces.forEach(function (p) {
          var oui = p === puce;
          p.setAttribute("aria-pressed", oui ? "true" : "false");
          p.classList.toggle("est-actif", oui);
        });
        rendre();
      });
    });
    if (champ) {
      champ.addEventListener("focus", chargerIntegral);
      champ.addEventListener("input", function () { chargerIntegral(); etat.q = champ.value; etat.page = 1; rendre(); });
      if (champ.form) champ.form.addEventListener("submit", function (e) { e.preventDefault(); });
    }

    // Les articles renvoient ici avec « #category=… » (lien des catégories
    // dans l'en-tête de chaque article) : on applique le filtre demandé.
    function depuisAdresse() {
      var m = /^#category=(.+)$/.exec(window.location.hash);
      if (!m) return false;
      var voulue;
      try { voulue = decodeURIComponent(m[1]); } catch (e) { return false; }
      var trouvee = false;
      puces.forEach(function (p) { if (p.getAttribute("data-cat") === voulue) { p.click(); trouvee = true; } });
      return trouvee;
    }
    cadre.classList.add("est-pret");
    if (!depuisAdresse()) rendre();
    window.addEventListener("hashchange", depuisAdresse);
  });

  /* ------------------------------------------------------- 4. compteurs */
  // Le chiffre final est écrit dans la page : le script ne fait que le rejouer.
  var compteurs = tous("[data-compte]");
  if (compteurs.length && !reduit && "IntersectionObserver" in window) {
    var fr = function (n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, " "); };
    var monter = function (el) {
      var cible = parseFloat(el.getAttribute("data-compte")), debut = null, duree = 900 + Math.min(cible, 4000) / 5;
      if (!(cible > 0)) return;                            // un zéro reste un zéro, sans effet
      var pas = function (t) {
        if (debut === null) debut = t;
        var k = Math.min(1, (t - debut) / duree), e = 1 - Math.pow(1 - k, 3);
        el.textContent = fr(cible * e);
        if (k < 1) requestAnimationFrame(pas); else el.textContent = fr(cible);
      };
      el.textContent = "0";
      requestAnimationFrame(pas);
    };
    var obs = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { obs.unobserve(e.target); monter(e.target); } });
    }, { threshold: 0.6 });
    compteurs.forEach(function (el) { obs.observe(el); });
  }

  /* ------------------------------------------------ 5. étapes en accordéon */
  tous("[data-ordre]").forEach(function (bloc) {
    var onglets = tous("[data-ordre-etape]", bloc);
    var niveaux = tous("[data-ordre-niveau]", bloc);
    if (!onglets.length) return;
    var actif = 0, minuterie = null, DUREE = 6000, manuel = false, aLecran = false;

    function choisir(i, parUtilisateur) {
      actif = (i + onglets.length) % onglets.length;
      onglets.forEach(function (o, k) {
        var oui = k === actif, bouton = o.querySelector("button"), corps = o.querySelector("[data-ordre-corps]");
        o.classList.toggle("est-actif", oui);
        o.classList.remove("est-chrono");
        if (bouton) bouton.setAttribute("aria-expanded", oui ? "true" : "false");
        if (corps) corps.hidden = false;                   // la hauteur est animée en CSS, pas par « hidden »
      });
      niveaux.forEach(function (n) {
        var rang = +n.getAttribute("data-ordre-niveau");
        n.classList.toggle("est-actif", rang === actif);
        n.classList.toggle("est-fait", rang < actif);
      });
      if (parUtilisateur) manuel = true;
      relancer();
    }
    function relancer() {
      clearTimeout(minuterie);
      if (reduit || manuel || !aLecran) return;
      var o = onglets[actif];
      void o.offsetWidth;
      o.classList.add("est-chrono");                       // la barre de progression
      minuterie = setTimeout(function () { choisir(actif + 1, false); }, DUREE);
    }

    bloc.classList.add("est-pret");                        // dès lors, une seule étape est dépliée
    onglets.forEach(function (o, k) {
      var bouton = o.querySelector("button");
      if (bouton) bouton.addEventListener("click", function () { choisir(k, true); });
    });
    niveaux.forEach(function (n) {
      n.addEventListener("click", function () { choisir(+n.getAttribute("data-ordre-niveau"), true); });
    });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) { aLecran = es[0].isIntersecting; if (aLecran) relancer(); else clearTimeout(minuterie); }, { threshold: 0.35 }).observe(bloc);
    }
    choisir(0, false);
  });
})();
