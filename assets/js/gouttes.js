/* ==========================================================================
   Kalam-na — gouttelettes du hero de l'accueil
   --------------------------------------------------------------------------
   Des gouttes descendent derrière le texte et la carte, s'estompent, et
   laissent une petite onde là où elles disparaissent. Celles qui passent
   au-dessus de la carte se posent à l'intérieur du contour du Tchad : le
   tracé réel du pays (le <path id="kn-tchad"> de la carte) sert de cible.
   Purement décoratif : le <canvas> est aria-hidden et ne reçoit aucun clic.

   Sobriété :
     - couleurs de la palette (vert, orange, gris), lues dans les variables
       CSS, donc justes en thème clair comme en thème sombre ;
     - une quarantaine de gouttes au plus sur grand écran, une quinzaine sur
       téléphone ; une seule boucle requestAnimationFrame ;
     - la boucle s'arrête dès que le hero sort de l'écran ou que l'onglet est
       masqué, et ne démarre jamais si le système demande moins de mouvement.
   ========================================================================== */
(function () {
  "use strict";

  var hero = document.querySelector(".kn-hero");
  var toile = hero && hero.querySelector(".kn-hero__gouttes");
  if (!toile || !toile.getContext) return;

  var requeteReduit = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : null;
  if (requeteReduit && requeteReduit.matches) return;

  var ctx = toile.getContext("2d");
  var L = 0, H = 0, dpr = 1;
  var gouttes = [], ondes = [];
  var teintes = [];            // [{ r, g, b, poids }]
  var teintesLues = 0;
  var dernier = 0, boucle = null, aLecran = true;

  /* --------------------------------------------------- le Tchad pour cible */
  // Le contour est testé hors écran, dans les unités du viewBox de la carte.
  var svg = hero.querySelector(".kn-carte__svg");
  var trace = svg && svg.querySelector("#kn-tchad");
  var pays = null, sonde = null, carte = null;   // carte : { k, ox, oy, x0, x1 } en px du hero
  try {
    if (trace && window.Path2D) {
      pays = new Path2D(trace.getAttribute("d"));
      sonde = document.createElement("canvas").getContext("2d");
    }
  } catch (e) { pays = null; }

  // Étendue horizontale du pays dans le viewBox, relevée une fois par sondage.
  var paysX0 = 0, paysX1 = 0;
  if (pays) {
    var vb = svg.viewBox.baseVal, gauche = Infinity, droite = -Infinity;
    for (var cx = 0; cx <= 50; cx++) {
      for (var cy = 0; cy <= 50; cy++) {
        var px = vb.width * cx / 50, py = vb.height * cy / 50;
        if (sonde.isPointInPath(pays, px, py)) { if (px < gauche) gauche = px; if (px > droite) droite = px; }
      }
    }
    if (droite > gauche) { paysX0 = gauche; paysX1 = droite; } else { pays = null; }
  }

  function situerCarte() {
    carte = null;
    if (!pays || !svg.getScreenCTM) return;
    var m = svg.getScreenCTM(), h = hero.getBoundingClientRect(), b = svg.viewBox.baseVal;
    if (!m || !m.a) return;
    carte = { k: m.a, ox: m.e - h.left, oy: m.f - h.top };
    carte.x0 = carte.ox + paysX0 * carte.k;
    carte.x1 = carte.ox + paysX1 * carte.k;
    carte.hauteur = b.height;
  }
  // Renvoie une hauteur (px du hero) située dans le pays à l'abscisse x, ou 0.
  function poserSurLeTchad(x) {
    if (!carte) return 0;
    var ux = (x - carte.ox) / carte.k;
    for (var essai = 0; essai < 8; essai++) {
      var uy = carte.hauteur * (0.14 + Math.random() * 0.78);
      if (sonde.isPointInPath(pays, ux, uy)) return carte.oy + uy * carte.k;
    }
    return 0;
  }

  /* ------------------------------------------------------------ couleurs */
  function lire(nom, secours) {
    var v = getComputedStyle(document.body).getPropertyValue(nom).trim() || secours;
    ctx.fillStyle = "#000";
    ctx.fillStyle = v;                       // le canvas normalise la couleur
    var n = ctx.fillStyle, m;
    if (n.charAt(0) === "#") {
      return { r: parseInt(n.slice(1, 3), 16), g: parseInt(n.slice(3, 5), 16), b: parseInt(n.slice(5, 7), 16) };
    }
    m = /rgba?\((\d+),\s*(\d+),\s*(\d+)/.exec(n);
    return m ? { r: +m[1], g: +m[2], b: +m[3] } : { r: 15, g: 185, b: 111 };
  }
  function palette(maintenant) {
    if (teintes.length && maintenant - teintesLues < 1500) return;
    teintesLues = maintenant;
    var vert = lire("--kn-vert", "#0fb96f");
    var orange = lire("--kn-orange", "#f8a959");
    var gris = lire("--kn-ink-3", "#636060");
    vert.poids = 0.52; orange.poids = 0.36; gris.poids = 0.12;
    vert.force = 1; orange.force = 1; gris.force = 0.55;     // le gris reste en retrait
    teintes = [vert, orange, gris];
  }
  function teinte() {
    var t = Math.random(), cumul = 0;
    for (var i = 0; i < teintes.length; i++) {
      cumul += teintes[i].poids;
      if (t <= cumul) return teintes[i];
    }
    return teintes[0];
  }

  /* -------------------------------------------------------------- gouttes */
  function hasard(a, b) { return a + Math.random() * (b - a); }

  // Une goutte « proche » est plus grosse, plus rapide et plus nette ;
  // une goutte « lointaine » est fine, lente et pâle : c'est ce qui donne
  // de la profondeur sans aucun flou.
  function nouvelle(g, initiale) {
    var p = Math.random();                     // 0 = lointaine, 1 = proche
    var cible = 0;
    g.x = hasard(0, L);
    if (carte && Math.random() < 0.42) g.x = hasard(carte.x0, carte.x1);   // le Tchad attire les gouttes
    // toute goutte qui passe au-dessus du pays s'y pose : aucune ne le traverse
    if (carte && g.x >= carte.x0 && g.x <= carte.x1) cible = poserSurLeTchad(g.x);
    g.surCarte = cible > 120;
    g.r = 1 + p * 1.8;
    g.v = 48 + p * 96 + hasard(0, 28);         // px/s au départ
    g.a = 28 + p * 50;                         // accélération, px/s²
    g.alpha = 0.42 + p * 0.53;
    g.fin = g.surCarte ? cible : H * hasard(0.34, 0.97);   // hauteur où elle s'efface
    g.c = teinte();
    g.alpha *= g.c.force;
    g.attente = initiale ? 0 : hasard(0, 2.4); // s avant de repartir
    g.y = initiale ? hasard(-0.25 * H, g.fin * 0.85) : -hasard(20, 90);
    g.y0 = Math.min(g.y, 0);
  }

  function peupler() {
    var voulu = Math.max(16, Math.min(54, Math.round(L * H / 17000)));
    while (gouttes.length < voulu) {
      var g = {};
      nouvelle(g, true);
      gouttes.push(g);
    }
    gouttes.length = voulu;
  }

  /* ----------------------------------------------------------------- taille */
  function mesurer() {
    var r = hero.getBoundingClientRect();
    L = Math.max(1, Math.round(r.width));
    H = Math.max(1, Math.round(r.height));
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    toile.width = Math.round(L * dpr);
    toile.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    palette(performance.now());
    situerCarte();
    peupler();
  }

  /* ----------------------------------------------------------------- dessin */
  function image(maintenant) {
    boucle = null;
    var dt = Math.min((maintenant - dernier) / 1000, 0.05);   // jamais de saut après une pause
    dernier = maintenant;
    palette(maintenant);
    ctx.clearRect(0, 0, L, H);
    ctx.lineCap = "round";

    var i, g, o;
    for (i = 0; i < gouttes.length; i++) {
      g = gouttes[i];
      if (g.attente > 0) { g.attente -= dt; continue; }
      g.v += g.a * dt;
      g.y += g.v * dt;

      // apparition sur les 70 premiers pixels, disparition sur les 110 derniers
      var entree = Math.min(1, Math.max(0, (g.y - g.y0) / 70));
      var sortie = Math.min(1, Math.max(0, (g.fin - g.y) / 110));
      var alpha = g.alpha * entree * sortie;

      if (g.y >= g.fin) {
        ondes.push({ x: g.x, y: g.fin, age: 0, r: g.r, c: g.c, alpha: g.alpha, fort: g.surCarte });
        nouvelle(g, false);
        continue;
      }
      if (alpha <= 0.01) continue;

      var traine = Math.min(78, 12 + g.v * 0.22);
      var couleur = g.c.r + "," + g.c.g + "," + g.c.b;
      var degrade = ctx.createLinearGradient(0, g.y - traine, 0, g.y);
      degrade.addColorStop(0, "rgba(" + couleur + ",0)");
      degrade.addColorStop(1, "rgba(" + couleur + ",0.9)");
      ctx.globalAlpha = alpha;
      ctx.strokeStyle = degrade;
      ctx.lineWidth = g.r * 1.15;
      ctx.beginPath();
      ctx.moveTo(g.x, g.y - traine);
      ctx.lineTo(g.x, g.y);
      ctx.stroke();
      // la tête de la goutte, et un halo très léger autour
      ctx.fillStyle = "rgb(" + couleur + ")";
      ctx.beginPath();
      ctx.arc(g.x, g.y, g.r * 1.25, 0, 6.2832);
      ctx.fill();
      ctx.globalAlpha = alpha * 0.16;
      ctx.beginPath();
      ctx.arc(g.x, g.y, g.r * 3.4, 0, 6.2832);
      ctx.fill();
    }

    // ondes : deux anneaux qui s'élargissent et s'effacent en moins d'une
    // seconde — plus marqués quand la goutte s'est posée sur le Tchad
    for (i = ondes.length - 1; i >= 0; i--) {
      o = ondes[i];
      o.age += dt;
      var duree = o.fort ? 1.05 : 0.8;
      var t = o.age / duree;
      if (t >= 1) { ondes.splice(i, 1); continue; }
      ctx.strokeStyle = "rgb(" + o.c.r + "," + o.c.g + "," + o.c.b + ")";
      ctx.lineWidth = 1;
      for (var anneau = 0; anneau < 2; anneau++) {
        var ta = t - anneau * 0.22;
        if (ta <= 0) continue;
        var e = 1 - Math.pow(1 - ta, 3);       // décélération
        var rx = o.r * (1.4 + e * (o.fort ? 9.5 : 6.5));
        ctx.globalAlpha = o.alpha * (1 - ta) * (o.fort ? 0.7 : 0.45);
        ctx.beginPath();
        ctx.ellipse(o.x, o.y, rx, rx * (o.fort ? 0.62 : 0.36), 0, 0, 6.2832);
        ctx.stroke();
      }
    }
    ctx.globalAlpha = 1;

    if (aLecran && !document.hidden) boucle = requestAnimationFrame(image);
  }

  function demarrer() {
    if (boucle || !aLecran || document.hidden) return;
    dernier = performance.now();
    boucle = requestAnimationFrame(image);
  }
  function suspendre() {
    if (boucle) cancelAnimationFrame(boucle);
    boucle = null;
  }

  /* ---------------------------------------------------------- cycle de vie */
  mesurer();
  demarrer();

  if ("ResizeObserver" in window) {
    new ResizeObserver(mesurer).observe(hero);
  } else {
    window.addEventListener("resize", mesurer);
  }
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (entrees) {
      aLecran = entrees[0].isIntersecting;
      if (aLecran) demarrer(); else suspendre();
    }, { threshold: 0.02 }).observe(hero);
  }
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) suspendre(); else demarrer();
  });
  if (requeteReduit && requeteReduit.addEventListener) {
    requeteReduit.addEventListener("change", function (e) {
      if (e.matches) { suspendre(); ctx.clearRect(0, 0, L, H); aLecran = false; }
    });
  }
})();
