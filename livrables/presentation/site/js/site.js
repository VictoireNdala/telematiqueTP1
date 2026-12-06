/* =====================================================================
   La Ligne 0x13 — comportement du site de présentation (groupe G3)

   Principe : le site est une suite de « pages » plein écran :
   - 5 interludes (tableau des départs) : un par intervenant ;
   - 11 stations (= les 11 diapositives), chacune avec sa propre scène.
   Chaque page est épinglée (pin) pendant que sa scène se construit au
   rythme du défilement (scrub). La page suivante ne monte pas comme une
   feuille : elle se révèle PAR-DESSUS la page épinglée, avec une découpe
   (cercle, rideau, volet, diagonale, iris), comme une transition de diapo.
   Les flèches du clavier sautent d'une scène terminée à la suivante.

   Bibliothèques (servies en local, dossier vendor/) : GSAP + ScrollTrigger
   (animations liées au défilement), SplitText (découpe du texte en lettres),
   Lenis (défilement adouci).
   ===================================================================== */
(() => {
  "use strict";

  const PAGES = [...document.querySelectorAll("main > .page")];
  const STATIONS = PAGES.filter((p) => p.classList.contains("station"));
  const ROMAINS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"];
  const OPERATEURS = {
    marielle: "TSHISHIJ MWAMBA MARIELLE",
    enock: "MUTOMBO MUSAKA DIKONZO ENOCK",
    harmony: "MASANGU DYANGU HARMONY",
    rebecca: "KATSHAK A KAPEND REBECCA",
    victoire: "NDALA MWENZE VICTOIRE",
  };
  // durée de la scène de chaque page, en hauteurs d'écran de défilement
  const DUREES = {
    t1: 0.8, s1: 0.9, s2: 4.0, s3: 1.3,
    t2: 0.9, s4: 1.5, s5: 2.8,
    t3: 0.9, s6: 4.6, s7: 1.3,
    t4: 0.9, s8: 1.3, s9: 1.3,
    t5: 0.9, s10: 2.6, s11: 1.8,
  };
  // durée réelle (secondes, au clavier) d'une portion u (0 → 1) de la scène d'une page
  const secondes = (id, u) => (u * DUREES[id]) / CROISIERE;
  const T = 0.9;   // durée d'une transition entre deux pages (hauteurs d'écran)
  const M = window.MESURES || {};
  const reduit = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const avecGsap = typeof gsap !== "undefined" && typeof ScrollTrigger !== "undefined";
  const avecSplit = avecGsap && typeof SplitText !== "undefined";
  let lenis = null;          // défilement adouci (absent si mouvement réduit)
  const scenes = [];         // par page : { st (ScrollTrigger), tin, d }
  const montee = () => scenes.length === PAGES.length;   // scènes épinglées en place ?
  let vitesse = 0;           // vitesse du défilement en px/s (inclinaison des titres, garde des sons)
  const vh = (f) => () => f * innerHeight;      // valeur recalculée au redimensionnement

  /* Vitesse de croisière des touches (en hauteurs d'écran par seconde).
     Toutes les durées de scène étant exprimées en hauteurs d'écran, une scène
     de durée d se joue en d / CROISIERE secondes : c'est sur ce tempo que
     les sons sont calés. Ex. : transition 0,9 → 1,8 s ; station IV 1,5 → 3 s. */
  const CROISIERE = 0.5;
  let cibleNav = null;       // arrêt visé par la navigation au clavier en cours
  let saut = false;          // saut rapide (Début, Fin, plan de ligne) : pas de sons de scène

  /* ------------------------------------------------------------ son */
  const S = window.Son || { demarrer() {}, jouer() {}, basculer() { return false; }, actif: false };
  // un son déclenché quand la scène passe à cet instant en avançant (jamais en reculant,
  // ni pendant un saut, ni sur un défilement trop brusque à la molette)
  function son(tl, position, nom, opts) {
    tl.to({}, {
      duration: 0.0001,
      onComplete: () => {
        if (saut || Math.abs(vitesse) > CROISIERE * innerHeight * 3.5) return;
        S.jouer(nom, opts);
      },
    }, position);
  }
  const boutonSon = document.querySelector(".hud__son");
  function basculerSon() {
    S.demarrer();
    const actif = S.basculer();
    boutonSon.setAttribute("aria-pressed", String(actif));
  }
  boutonSon.addEventListener("click", basculerSon);
  // le navigateur n'autorise le son qu'après une première action de la personne
  ["keydown", "pointerdown", "wheel"].forEach((ev) => addEventListener(ev, () => S.demarrer(), { passive: true }));

  /* ------------------------------------------------------------ mesures (window.MESURES) */
  function formater(cle, v) {
    if (cle.startsWith("teb")) {
      if (v === 0) return "0";
      if (v < 0.01) {                             // 0.0012 -> 1,2·10⁻³
        const [m, e] = v.toExponential(1).split("e");
        const exp = String(Number(e)).replace("-", "⁻").replace(/\d/g, (c) => "⁰¹²³⁴⁵⁶⁷⁸⁹"[c]);
        return `${m.replace(".", ",")}·10${exp}`;
      }
    }
    return v.toLocaleString("fr-FR");
  }
  document.querySelectorAll("[data-mesure]").forEach((el) => {
    const cle = el.dataset.mesure;
    if (typeof M[cle] === "number") el.textContent = formater(cle, M[cle]) + (el.dataset.unite || "");
  });
  // hauteur du pilier « débit utile » proportionnelle, si les deux valeurs sont connues
  if (M.shannon > 0 && M.debit_utile > 0) {
    const h = Math.max(2, Math.min(100, (100 * M.debit_utile) / M.shannon));
    document.querySelector(".pilier--utile").style.setProperty("--h", h + "%");
  }
  // ticket : « IDENTIQUES » seulement si les deux empreintes sont connues et égales
  const shaE = M.sha_envoye || "· · · démonstration en direct · · ·";
  const shaR = M.sha_recu || "· · · démonstration en direct · · ·";
  const verdict = document.querySelector(".ticket__verdict");
  if (!M.sha_envoye || !M.sha_recu) verdict.textContent = "En direct";
  else if (M.sha_envoye.toLowerCase() !== M.sha_recu.toLowerCase()) verdict.textContent = "Différentes";
  const elE = document.getElementById("sha-envoye");
  const elR = document.getElementById("sha-recu");
  elE.textContent = shaE;
  elR.textContent = shaR;

  /* ------------------------------------------------------------ ondes FSK (dessinées en SVG)
     Phase continue : la fréquence change à chaque bit sans saut de phase.
     Fréquences stylisées (2 et 4 périodes par bit) pour que la différence se voie. */
  function ondeFSK(path, bits, { largeur = 1000, milieu = 100, amplitude = 70, entree = 0 } = {}) {
    const pts = [];
    const parBit = largeur / bits.length;
    let phase = 0;
    for (let x = 0; x <= largeur; x += 2) {
      const i = Math.min(bits.length - 1, Math.floor(x / parBit));
      const periodes = bits[i] === "1" ? 4 : 2;      // 0 : grave, 1 : aigu
      phase += (2 * Math.PI * periodes * 2) / parBit;
      const env = entree ? Math.min(1, x / entree) : 1;   // l'onde naît progressivement
      pts.push(`${x.toFixed(1)} ${(milieu - amplitude * env * Math.sin(phase)).toFixed(1)}`);
    }
    path.setAttribute("d", "M" + pts.join(" L"));
  }
  ondeFSK(document.getElementById("onde-depart"), "0110100111010", { entree: 160 });
  // l'adresse 0x13 = 0001 0011 ; en 8N1, bit de poids faible en premier, entre start (0) et stop (1)
  const BITS_0x13 = ["0", "1", "1", "0", "0", "1", "0", "0", "0", "1"];
  ondeFSK(document.getElementById("onde-fsk"), BITS_0x13, { milieu: 100, amplitude: 80 });
  const listeChant = document.querySelector(".chant__bits");
  BITS_0x13.forEach((b, i) => {
    const li = document.createElement("li");
    const cadre = i === 0 || i === BITS_0x13.length - 1;
    li.textContent = cadre ? (i === 0 ? "start" : "stop") : b;
    li.className = cadre ? "bit--cadre" : "bit--" + b;
    listeChant.append(li);
  });

  /* ------------------------------------------------------------ station IV : les bits de « G3 »
     G = 0x47 = 0100 0111 ; 3 = 0x33 = 0011 0011. Le bit d'indice 5 sera retourné. */
  const BITS_G3 = "0100011100110011";
  const BIT_RETOURNE = 5;
  const listeVerrou = document.querySelector(".verrou__bits");
  [...BITS_G3].forEach((b) => {
    const li = document.createElement("li");
    li.textContent = b;
    listeVerrou.append(li);
  });

  /* ------------------------------------------------------------ station VI : graduations de l'horloge */
  const grad = document.querySelector(".h__graduations");
  for (let i = 0; i < 60; i++) {
    const a = (i * Math.PI) / 30;
    const forte = i % 5 === 0;
    const r1 = 164, r2 = forte ? 146 : 155;
    const l = document.createElementNS("http://www.w3.org/2000/svg", "line");
    l.setAttribute("x1", (200 + r1 * Math.sin(a)).toFixed(1));
    l.setAttribute("y1", (200 - r1 * Math.cos(a)).toFixed(1));
    l.setAttribute("x2", (200 + r2 * Math.sin(a)).toFixed(1));
    l.setAttribute("y2", (200 - r2 * Math.cos(a)).toFixed(1));
    if (forte) l.setAttribute("class", "forte");
    grad.append(l);
  }

  /* ------------------------------------------------------------ tableaux des départs (palettes)
     Chaque caractère est une palette. À l'arrivée sur l'interlude, les
     palettes battent (caractères au hasard) puis se figent sur le texte. */
  const JEU = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
  const TABLEAUX = [...document.querySelectorAll(".tableau")];
  TABLEAUX.forEach((tab) => {
    const vals = [...tab.querySelectorAll(".tableau__val")];
    const n = Math.max(...vals.map((v) => v.dataset.texte.length));
    vals.forEach((v) => {
      [...v.dataset.texte.padEnd(n, " ")].forEach((ch) => {
        const p = document.createElement("span");
        p.className = "palette";
        p.dataset.c = ch === " " ? " " : ch;
        p.textContent = p.dataset.c;
        v.append(p);
      });
    });
  });
  function battre(tab) {
    (tab._minuteries || []).forEach(clearTimeout);
    tab._minuteries = [];
    if (!saut) S.jouer("palettes");
    tab.querySelectorAll(".tableau__rang").forEach((rang, r) => {
      rang.querySelectorAll(".palette").forEach((p, c) => {
        const n = 3 + r * 2 + Math.floor(Math.random() * 5);    // nombre de battements
        for (let k = 0; k <= n; k++) {
          tab._minuteries.push(setTimeout(() => {
            p.textContent = k === n ? p.dataset.c : JEU[Math.floor(Math.random() * JEU.length)];
            // la palette bascule (animation native du navigateur, sans relayout forcé)
            p.animate(
              [{ transform: "perspective(200px) rotateX(-70deg)", filter: "brightness(1.6)" }, { transform: "none", filter: "none" }],
              { duration: 70, easing: "ease-in" },
            );
          }, r * 90 + c * 26 + k * 70));
        }
      });
    });
  }

  /* ------------------------------------------------------------ rail et bandeau */
  const liens = [...document.querySelectorAll(".rail__stations a")];
  liens.forEach((a, i) => a.parentElement.style.setProperty("--i", i));
  const parcours = document.querySelector(".rail__parcours");
  const hudNum = document.getElementById("hud-num");
  const hudOp = document.getElementById("hud-op");

  /* ------------------------------------------------------------ sans GSAP : un document lisible */
  if (!avecGsap) {
    installerNavigation(() => PAGES.map((p) => p.offsetTop), (y) => scrollTo({ top: y }));
    return;
  }
  gsap.registerPlugin(ScrollTrigger);
  if (avecSplit) gsap.registerPlugin(SplitText);

  if (!reduit && typeof Lenis !== "undefined") {
    lenis = new Lenis({ lerp: 0.085, wheelMultiplier: 0.9 });
    lenis.on("scroll", ScrollTrigger.update);
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
  }

  /* ------------------------------------------------------------ petits outils d'animation */
  // dessine un tracé SVG (trait qui avance)
  function tracer(cible, el, vars = {}, position) {
    const L = el.getTotalLength();
    gsap.set(el, { strokeDasharray: L, strokeDashoffset: L });
    const tw = { strokeDashoffset: 0, ...vars };
    return position === undefined ? cible.to(el, tw) : cible.to(el, tw, position);
  }
  // compteur numérique lié au défilement
  function compter(tl, el, position, duree) {
    const de = +el.dataset.de, a = +el.dataset.a, p = { v: de };
    tl.to(p, { v: a, duration: duree, onUpdate: () => (el.textContent = Math.round(p.v).toLocaleString("fr-FR")) }, position);
  }
  // bascule d'état à un instant de la scène (dans les deux sens du défilement)
  function etat(tl, position, fn) {
    const o = { v: 0 };
    tl.to(o, { v: 1, duration: 0.001, onUpdate: () => fn(o.v >= 1), onComplete: () => fn(true), onReverseComplete: () => fn(false) }, position);
  }
  const dans = (p, sel) => p.querySelector(sel);
  const tous = (p, sel) => [...p.querySelectorAll(sel)];

  /* ------------------------------------------------------------ formes des transitions entre pages */
  const FORMES = {
    cercle: ["circle(0% at 50% 100%)", "circle(115% at 50% 100%)"],        // monte du bas, comme un soleil
    iris: ["circle(0% at 50% 50%)", "circle(75% at 50% 50%)"],             // s'ouvre au centre
    rideau: ["inset(100% 0% 0% 0%)", "inset(0% 0% 0% 0%)"],                // se lève du bas
    volet: ["inset(0% 0% 0% 100%)", "inset(0% 0% 0% 0%)"],                 // glisse depuis la droite
    diagonale: ["polygon(0% 0%, 0% 0%, -30% 100%, 0% 100%)", "polygon(0% 0%, 130% 0%, 100% 100%, 0% 100%)"],
  };

  /* ------------------------------------------------------------ scène commune des interludes */
  function sceneInterlude(c, p) {
    son(c, 0.001, "train");
    c.fromTo(dans(p, ".train"), { x: vh(0.9) }, { x: () => -innerWidth * 1.25, duration: 1, ease: "power1.in" }, 0)
      .fromTo(dans(p, ".troncon-trait"), { scaleX: 0 }, { scaleX: 1, duration: 0.8 }, 0)
      .fromTo(dans(p, ".interlude__chiffre"), { y: vh(0.12), scale: 0.92 }, { y: vh(-0.12), scale: 1.08, duration: 1 }, 0);
    // le journal se lit au rythme du défilement : chaque mot s'allume
    if (avecSplit) {
      const mots = SplitText.create(dans(p, ".journal-lore"), { type: "words" }).words;
      c.fromTo(mots, { opacity: 0.18 }, { opacity: 1, duration: 0.06, stagger: 0.6 / mots.length }, 0.08);
    }
  }

  /* ------------------------------------------------------------ scènes des stations (temps 0 → 1) */
  const CONSTRUIRE = {
    // I · LE DÉPART : les deux mots s'écartent, le gramophone avance vers nous
    s1(c, p) {
      c.to(dans(p, ".depart__mot--haut"), { x: () => -innerWidth * 0.14, duration: 1, ease: "power1.in" }, 0)
        .to(dans(p, ".depart__mot--bas"), { x: () => innerWidth * 0.14, duration: 1, ease: "power1.in" }, 0)
        .to(dans(p, ".depart__gramophone"), { scale: 1.18, transformOrigin: "50% 100%", duration: 1 }, 0)
        .to(dans(p, ".depart__onde"), { x: vh(0.15), opacity: 0.35, duration: 1 }, 0);
    },

    // II · LE DÉFI : la voie défile à l'horizontale sous le paquet 0x13
    s2(c, p) {
      const voie = dans(p, ".defi__piste");
      const paquet = dans(p, ".paquet");
      const distance = () => voie.scrollWidth - innerWidth;
      c.fromTo(voie, { x: 0 }, { x: () => -distance(), duration: 0.9 }, 0.05);
      const xPaquet = innerWidth * 0.24;
      const D0 = Math.max(1, distance());
      tous(p, ".defi__arrets li").forEach((li, i) => {
        // instant où l'arrêt passe sous le paquet
        const t = Math.min(0.93, 0.05 + 0.9 * Math.max(0, (li.offsetLeft - xPaquet) / D0));
        c.fromTo(li, { opacity: 0.22 }, { opacity: 1, duration: 0.04 }, Math.max(0, t - 0.03));
        son(c, Math.max(0.001, t - 0.03), li.classList.contains("defi__air") ? "air" : "arret", { i });
        if (li.classList.contains("defi__air")) {
          // dans l'air, le paquet est secoué par le bruit
          c.to(paquet, { y: -26, rotation: 14, duration: 0.012, repeat: 9, yoyo: true }, t - 0.03)
            .to(paquet, { y: 0, rotation: 0, duration: 0.01 }, t + 0.09);
        }
      });
      c.fromTo(dans(p, ".defi__message"), { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.05 }, 0.93);
    },

    // III · LE PLAN : les trois lignes se tracent, les arrêts s'allument, puis le plan de bande
    s3(c, p) {
      ["m1", "m2", "m3"].forEach((m, i) => {
        tracer(c, dans(p, ".ligne--" + m), { duration: 0.24 }, 0.02 + i * 0.24);
        son(c, 0.02 + i * 0.24, "trace", { i });
      });
      tous(p, ".arret").forEach((g, i) => {
        c.fromTo(g, { scale: 0, opacity: 0, transformOrigin: "50% 50%" }, { scale: 1, opacity: 1, duration: 0.05 }, 0.02 + i * 0.075);
        son(c, 0.03 + i * 0.075, "pop", { i });
      });
      son(c, 0.68, "ok");
      c.fromTo(dans(p, ".plan__bande"), { opacity: 0 }, { opacity: 1, duration: 0.08 }, 0.62)
        .fromTo(tous(p, ".plan__raie"), { scaleY: 0, transformOrigin: "50% 100%" }, { scaleY: 1, duration: 0.08, stagger: 0.05 }, 0.68)
        .fromTo(tous(p, ".plan__params li"), { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.05, stagger: 0.04 }, 0.82);
    },

    // IV · LE VERROU : les bits tombent, la trame est acceptée ; un bit se retourne, elle est refusée
    s4(c, p) {
      const bits = tous(p, ".verrou__bits li");
      const b = bits[BIT_RETOURNE];
      const ok = dans(p, ".verrou__ok"), ko = dans(p, ".verrou__ko"), cadenas = dans(p, ".verrou__cadenas");
      c.fromTo(dans(p, ".verrou__vertical"), { yPercent: 6 }, { yPercent: -6, duration: 1 }, 0)
        .fromTo(bits, { y: -50, opacity: 0 }, { y: 0, opacity: 1, duration: 0.05, stagger: 0.016 }, 0.02)
        .fromTo(ok, { opacity: 0 }, { opacity: 1, duration: 0.05 }, 0.32)
        .fromTo(b, { rotationX: 0 }, { rotationX: 360, duration: 0.08 }, 0.46);
      etat(c, 0.5, (on) => {
        b.textContent = on ? (BITS_G3[BIT_RETOURNE] === "1" ? "0" : "1") : BITS_G3[BIT_RETOURNE];
        b.classList.toggle("retourne", on);
      });
      c.to(ok, { opacity: 0, duration: 0.04 }, 0.55)
        .fromTo(ko, { opacity: 0 }, { opacity: 1, duration: 0.04 }, 0.58)
        .to(cadenas, { opacity: 0.55, duration: 0.04 }, 0.58)
        .to(cadenas, { x: 16, duration: 0.012, repeat: 7, yoyo: true }, 0.6)      // le cadenas refuse
        .fromTo(tous(p, ".verrou__notes li"), { x: 50, opacity: 0 }, { x: 0, opacity: 1, duration: 0.05, stagger: 0.05 }, 0.72);
      // sons : chaque bit tombe, la trame est acceptée ; le bit se retourne, refus, le cadenas claque
      bits.forEach((_, i) => son(c, 0.03 + i * 0.016, "bit"));
      son(c, 0.32, "ok");
      son(c, 0.46, "retourne");
      son(c, 0.58, "refus");
      son(c, 0.6, "cadenas");
    },

    // V · LE CHANT : l'onde se trace sur l'écran, un spot lumineux la suit, les bits s'allument
    s5(c, p) {
      const onde = dans(p, "#onde-fsk");
      const svg = dans(p, ".chant__onde");
      const ecran = dans(p, ".chant__ecran");
      const spot = dans(p, ".chant__spot");
      tracer(c, onde, { duration: 0.72 }, 0.08);
      tous(p, ".chant__bits li").forEach((li, i) => {
        const t = 0.08 + (0.72 * i) / BITS_0x13.length;
        c.fromTo(li, { opacity: 0.12 }, { opacity: 1, duration: 0.03 }, t);
        // la vraie note du bit (2 900 ou 3 100 Hz), tenue pendant toute la durée du bit à l'écran
        son(c, t + 0.001, "fsk", { bit: BITS_0x13[i], i, duree: secondes("s5", 0.72 / BITS_0x13.length) });
      });
      const o = { t: 0 };
      const L = onde.getTotalLength();
      const placer = () => {
        const pt = onde.getPointAtLength(o.t * L);
        const rs = svg.getBoundingClientRect(), re = ecran.getBoundingClientRect();
        gsap.set(spot, { x: rs.left - re.left + (pt.x / 1000) * rs.width, y: rs.top - re.top + (pt.y / 200) * rs.height });
      };
      c.to(spot, { opacity: 1, duration: 0.02 }, 0.08)
        .to(o, { t: 1, duration: 0.72, onUpdate: placer }, 0.08)
        .to(spot, { opacity: 0, duration: 0.03 }, 0.8)
        .fromTo(dans(p, ".chant__oscillo"), { y: vh(0.06) }, { y: vh(-0.06), duration: 1 }, 0)
        .fromTo(tous(p, ".chant__notes li"), { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.05, stagger: 0.03 }, 0.84);
    },

    // VI · LE CHEF DE GARE : le chronogramme se déroule ; pendant le délai, l'horloge compte 3 s
    s6(c, p) {
      const horloge = dans(p, ".gare__horloge");
      const seconde = dans(p, ".h__seconde");
      const compte = dans(p, ".h__compte");
      const DEBUTS = [0.02, 0.14, 0.26, 0.38, 0.74, 0.86];
      tous(p, ".gare__pas").forEach((g, k) => {
        const t0 = DEBUTS[k];
        c.fromTo(g, { opacity: 0 }, { opacity: 1, duration: 0.02 }, t0);
        g.querySelectorAll(".gare__fl, .gare__accolade").forEach((l) => tracer(c, l, { duration: k === 3 ? 0.32 : 0.1 }, t0));
        const croix = g.querySelector(".gare__croix");
        if (croix) c.fromTo(croix, { scale: 0, transformOrigin: "50% 50%" }, { scale: 1, duration: 0.03 }, t0 + 0.08);
      });
      gsap.set(seconde, { svgOrigin: "200 200" });
      const o = { t: 0 };
      c.fromTo(horloge, { scale: 0.55, opacity: 0.85 }, { scale: 1, opacity: 1, duration: 0.05 }, 0.33)
        .fromTo(seconde, { rotation: 0 }, { rotation: 360, duration: 0.32 }, 0.38)
        .to(o, { t: 3, duration: 0.32, onUpdate: () => (compte.textContent = o.t.toFixed(1).replace(".", ",") + " s") }, 0.38)
        .to(horloge, { scale: 0.55, duration: 0.05 }, 0.71);
      // sons : trames et accusés, la trame perdue, 0-1-2-3 s à l'horloge, la cloche du renvoi
      ["trame", "ack", "trame"].forEach((nom, k) => son(c, DEBUTS[k] + 0.001, nom));
      son(c, 0.34, "perdue");
      [0, 1, 2, 3].forEach((j) => son(c, 0.381 + (j * 0.32) / 3, "tic", { fort: j === 3, i: j }));
      son(c, 0.71, "cloche");
      son(c, DEBUTS[4] + 0.001, "trame");
      son(c, DEBUTS[5] + 0.001, "ack");
    },

    // VII · L'EXPRESS : compteurs qui s'emballent, locomotive floue de vitesse
    s7(c, p) {
      const loco = dans(p, ".express__loco");
      loco.style.filter = "url(#flou-vitesse) drop-shadow(0 20px 20px rgb(0 0 0 / 0.5))";
      tous(p, ".compteur__val").forEach((el) => compter(c, el, 0.1, 0.6));
      c.fromTo(dans(p, ".express__barre"), { scaleX: 0.235 }, { scaleX: 1, duration: 0.6 }, 0.1)
        .fromTo(loco, { x: () => -innerWidth * 0.4 }, { x: () => innerWidth * 1.05, duration: 1, ease: "power2.in" }, 0)
        .fromTo(dans(p, ".express__vitesse"), { xPercent: -25, opacity: 0.2 }, { xPercent: 25, opacity: 0.8, duration: 1 }, 0)
        .fromTo(dans(p, ".express__compteur"), { scale: 0.9 }, { scale: 1.04, duration: 0.7 }, 0.1)
        .fromTo(tous(p, ".express__voies li"), { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.05, stagger: 0.05 }, 0.76);
      son(c, 0.001, "express");
      son(c, 0.1, "montee");      // le sifflement monte avec le compteur
    },

    // VIII · L'ARPENTEUR : le ruban s'allonge (0,25 → 0,5 → 1 m) et la courbe monte
    s8(c, p) {
      const metre = dans(p, ".arp__metre");
      const lib = dans(p, ".arp__distance");
      lib.textContent = "0,25 m";
      c.fromTo(tous(p, ".arp__mesures > div"), { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.06, stagger: 0.05 }, 0)
        .fromTo(metre, { width: "3rem" }, { width: "7rem", duration: 0.12 }, 0.1)
        .to(metre, { width: "14rem", duration: 0.12 }, 0.38)
        .to(metre, { width: "28rem", duration: 0.12 }, 0.63);
      etat(c, 0.38, (on) => (lib.textContent = on ? "0,5 m" : "0,25 m"));
      etat(c, 0.63, (on) => (lib.textContent = on ? "1 m" : "0,5 m"));
      tracer(c, dans(p, ".courbe__trace"), { duration: 0.75 }, 0.1);
      tous(p, ".courbe__pt").forEach((g, k) =>
        c.fromTo(g, { opacity: 0, scale: 0.4, transformOrigin: "50% 50%" }, { opacity: 1, scale: 1, duration: 0.04 }, [0.24, 0.5, 0.8][k]));
      [0.1, 0.38, 0.63].forEach((t, i) => son(c, t, "metre", { i }));
      [0.24, 0.5, 0.8].forEach((t, i) => son(c, t, "point", { i }));
    },

    // IX · LA CATHÉDRALE DES ÉCHOS : les anneaux s'ouvrent, la phrase se répète, les piliers montent
    s9(c, p) {
      c.fromTo(tous(p, ".echos__anneaux circle"), { scale: 0.15, opacity: 0, transformOrigin: "50% 50%" },
        { scale: 1, opacity: (i) => 0.5 - i * 0.07, duration: 0.4, stagger: 0.06 }, 0)
        .to(dans(p, ".echos__anneaux"), { rotation: 25, duration: 1 }, 0)
        .fromTo(tous(p, ".echos__copie"), { x: 0, y: 0 }, { x: (i) => (i + 1) * 18, y: (i) => (i + 1) * 13, opacity: (i) => 0.3 - i * 0.08, duration: 0.5 }, 0.05)
        .fromTo(dans(p, ".pilier--shannon .pilier__fut"), { scaleY: 0, transformOrigin: "50% 100%" }, { scaleY: 1, duration: 0.3 }, 0.3)
        .fromTo(dans(p, ".pilier--utile .pilier__fut"), { scaleY: 0, transformOrigin: "50% 100%" }, { scaleY: 1, duration: 0.15 }, 0.62)
        .fromTo(tous(p, ".pilier figcaption"), { opacity: 0 }, { opacity: 1, duration: 0.05, stagger: 0.3 }, 0.45)
        .fromTo(tous(p, ".echos__notes li"), { y: 20, opacity: 0 }, { y: 0, opacity: 1, duration: 0.05, stagger: 0.05 }, 0.8);
      son(c, 0.001, "echo");                         // une note… qui nous revient
      son(c, 0.3, "pilier", { haut: true, i: 0 });
      son(c, 0.62, "pilier", { haut: false, i: 1 });
    },

    // X · LE CARNET DE BORD : les entrées s'écrivent, la note est collée, tampons BUG puis CORRIGÉ
    s10(c, p) {
      c.fromTo(tous(p, ".carnet__entrees li"), { clipPath: "inset(0% 100% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.12, stagger: 0.13 }, 0.02)
        .fromTo(dans(p, ".carnet__note"), { y: vh(0.3), rotation: 10, opacity: 0 }, { y: 0, rotation: 0, opacity: 1, duration: 0.12, ease: "power2.out" }, 0.4)
        .fromTo(dans(p, ".tampon--bug"), { scale: 2.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.04, ease: "power4.in" }, 0.56)
        .fromTo(dans(p, ".carnet__apres"), { opacity: 0, x: 30 }, { opacity: 1, x: 0, duration: 0.08 }, 0.66)
        .fromTo(dans(p, ".tampon--ok"), { scale: 2.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.04, ease: "power4.in" }, 0.82)
        .fromTo(dans(p, ".carnet__objet"), { rotation: 0, y: 0 }, { rotation: -6, y: vh(-0.05), duration: 1 }, 0);
      son(c, 0.02, "plume", { duree: Math.min(3.4, secondes("s10", 0.38)) });   // tant que les entrées s'écrivent
      son(c, 0.4, "note");
      son(c, 0.59, "tampon", { i: 0 });
      son(c, 0.66, "plume", { duree: Math.min(3.4, secondes("s10", 0.08)), i: 1 });
      son(c, 0.85, "tampon", { i: 1 });
    },

    // XI · L'ARRIVÉE : le ticket s'imprime, est poinçonné ; puis le terminus réunit les cinq lignes
    s11(c, p) {
      const o = { t: 0 };
      const imprimer = () => {          // les empreintes s'impriment caractère par caractère
        elE.textContent = shaE.slice(0, Math.ceil(o.t * shaE.length));
        elR.textContent = shaR.slice(0, Math.ceil(o.t * shaR.length));
      };
      imprimer();
      c.fromTo(dans(p, ".ticket"), { y: vh(0.7), rotation: 14 }, { y: 0, rotation: 0, duration: 0.14, ease: "power2.out" }, 0)
        .to(o, { t: 1, duration: 0.27, onUpdate: imprimer }, 0.15)
        .fromTo(dans(p, ".ticket__verdict"), { scale: 1.8, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.05 }, 0.45)
        .fromTo(dans(p, ".ticket__trou"), { scale: 0 }, { scale: 1, duration: 0.03 }, 0.52)
        .fromTo(tous(p, ".arrivee__notes li"), { y: 20, opacity: 0 }, { y: 0, opacity: 1, duration: 0.04, stagger: 0.03 }, 0.55)
        .fromTo(dans(p, ".terminus"), { opacity: 0 }, { opacity: 1, duration: 0.08 }, 0.68);
      tous(p, ".terminus__lignes path").forEach((l, i) => tracer(c, l, { duration: 0.14 }, 0.72 + i * 0.025));
      c.fromTo(dans(p, ".terminus__lignes circle"), { scale: 0, transformOrigin: "50% 50%" }, { scale: 1, duration: 0.03 }, 0.86)
        .fromTo(dans(p, ".terminus__merci"), { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.06 }, 0.88)
        .fromTo(dans(p, ".terminus__equipe"), { opacity: 0 }, { opacity: 1, duration: 0.05 }, 0.94);
      son(c, 0.001, "note");                          // le ticket glisse sur la table
      son(c, 0.15, "imprimante");
      son(c, 0.46, "tampon");
      son(c, 0.52, "poincon");
      son(c, 0.7, "terminus");                        // les cinq lignes se rejoignent
    },
  };

  /* ------------------------------------------------------------ révélations jouées (pas liées au scrub)
     Titres découpés en lettres qui montent d'un masque ; textes voisins ;
     battement des palettes ; ouverture de la station I. */
  function revelations(p, k, epingle) {
    const tw = gsap.timeline({ paused: true });
    if (avecSplit) {
      tous(p, ".titre, .interlude__titre, .carnet__titre").forEach((t) => {
        const s = SplitText.create(t, { type: "words,chars", mask: "words" });
        tw.from(s.chars, { yPercent: 115, rotation: 6, duration: 0.9, ease: "expo.out", stagger: 0.022 }, 0);
      });
    }
    const voisins = tous(p, ".numero, .lore:not(.echos__copie), .carnet__lore, .interlude__chiffre");
    if (voisins.length) tw.from(voisins, { y: 24, opacity: 0, duration: 0.8, ease: "power3.out", stagger: 0.08 }, 0.15);
    const tab = dans(p, ".tableau");
    if (tab) tw.call(() => battre(tab), null, 0.1);
    if (p.id === "s1") {
      tw.from(tous(p, ".depart__mot"), { yPercent: 70, opacity: 0, duration: 1.3, ease: "expo.out", stagger: 0.15 }, 0)
        .from(dans(p, ".depart__gramophone"), { y: 120, opacity: 0, duration: 1.4, ease: "power3.out" }, 0.2)
        .from(tous(p, ".depart__pied > *"), { y: 20, opacity: 0, duration: 0.8, stagger: 0.1 }, 0.7);
      tracer(tw, dans(p, "#onde-depart"), { duration: 2, ease: "power1.inOut" }, 0.5);
      tw.call(() => { if (!saut) S.jouer("craquement"); }, null, 0);    // l'aiguille se pose sur le disque
    }
    if (k === 0) {
      gsap.delayedCall(0.3, () => tw.play(0));      // première page : au chargement
    } else {
      // à mi-chemin de la transition d'entrée ; remise à zéro si l'on remonte.
      // Position calculée depuis l'épinglage de la page (sinon ScrollTrigger
      // ajoute la durée d'épinglage et le titre apparaît bien trop tard).
      ScrollTrigger.create({
        start: () => epingle.start + T * 0.5 * innerHeight,
        end: "max",
        onEnter: () => tw.play(0),
        onLeaveBack: () => tw.pause(0),
      });
    }
  }

  /* ------------------------------------------------------------ montage de toutes les pages
     Géométrie : la page k est épinglée pendant (entrée + scène + sortie).
     La page k+1 commence à la fin de la scène k ; elle se révèle par-dessus
     pendant la sortie de k. Un « écart » (marge) avant chaque page règle cela. */
  function monter() {
    const credits = document.getElementById("credits");
    const ecarts = PAGES.map((p, k) => {
      const e = document.createElement("div");
      e.className = "page-ecart";
      e.setAttribute("aria-hidden", "true");
      (PAGES[k + 1] || credits).before(e);
      return e;
    });
    const poser = () => PAGES.forEach((p, k) => {
      const tin = k ? T : 0;
      const dernier = k === PAGES.length - 1;
      // les crédits montent seulement une fois la dernière scène terminée
      ecarts[k].style.marginBottom = ((tin + DUREES[p.id] - (dernier ? 0 : 1)) * innerHeight).toFixed(0) + "px";
    });
    poser();
    ScrollTrigger.addEventListener("refreshInit", poser);

    PAGES.forEach((p, k) => {
      p.style.zIndex = k + 1;
      const ombre = document.createElement("div");
      ombre.className = "page__ombre";
      ombre.setAttribute("aria-hidden", "true");
      p.append(ombre);
      const tin = k ? T : 0;
      const d = DUREES[p.id];
      const tout = k === PAGES.length - 1 ? 1 : T;
      const tl = gsap.timeline({
        defaults: { ease: "none" },
        scrollTrigger: {
          trigger: p,
          start: "top top",
          end: () => "+=" + (tin + d + tout) * innerHeight,
          pin: true,
          pinSpacing: false,
          scrub: 0.6,
          invalidateOnRefresh: true,
        },
      });
      // entrée : découpe qui s'ouvre par-dessus la page précédente
      const forme = FORMES[p.dataset.entree];
      if (tin && forme) {
        tl.fromTo(p, { clipPath: forme[0] }, { clipPath: forme[1], duration: tin, ease: "power2.inOut" }, 0);
        son(tl, 0.001, "transition", { forme: p.dataset.entree });
      }
      // scène propre à la page, ramenée à la durée d
      const c = gsap.timeline({ defaults: { ease: "none" } });
      (p.classList.contains("interlude") ? sceneInterlude : CONSTRUIRE[p.id] || (() => {}))(c, p);
      c.set({}, {}, 1);
      c.timeScale(c.duration() / d);
      tl.add(c, tin);
      // le fond avance lentement pendant tout l'épinglage
      const fond = dans(p, ".fond");
      if (fond) tl.fromTo(fond, { scale: 1 }, { scale: 1.08, duration: tin + d + tout, immediateRender: false }, 0);
      // sortie : la page s'assombrit pendant que la suivante la recouvre
      tl.fromTo(ombre, { opacity: 0 }, { opacity: 0.7, duration: tout, immediateRender: false }, tin + d);
      scenes[k] = { st: tl.scrollTrigger, tin, d };
      revelations(p, k, tl.scrollTrigger);
    });

    return () => {
      ScrollTrigger.removeEventListener("refreshInit", poser);
      ecarts.forEach((e) => e.remove());
      tous(document, ".page__ombre").forEach((e) => e.remove());
      PAGES.forEach((p) => (p.style.zIndex = ""));
      scenes.length = 0;
    };
  }

  /* ------------------------------------------------------------ mouvement autorisé */
  gsap.matchMedia().add("(prefers-reduced-motion: no-preference)", () => {
    const demonter = monter();

    // vitesse du défilement (px/s), pour l'inclinaison des titres
    ScrollTrigger.create({ start: 0, end: "max", onUpdate: (self) => (vitesse = self.getVelocity()) });
    // inclinaison selon la vitesse (démo « velocity skew » de GSAP)
    const vifs = gsap.utils.toArray(".vif");
    const incliner = gsap.quickSetter(vifs, "skewY", "deg");
    let skew = 0;
    const battement = () => {
      vitesse *= 0.9;                                     // retombe quand on s'arrête
      const cible = gsap.utils.clamp(-9, 9, vitesse / -320);
      skew += (cible - skew) * 0.14;
      incliner(skew);
    };
    gsap.ticker.add(battement);

    return () => {
      gsap.ticker.remove(battement);
      gsap.set(vifs, { skewY: 0 });
      demonter();
    };
  });

  /* ------------------------------------------------------------ navigation et rail */
  // arrêts : la fin de la scène de chaque page ; à défaut, le haut de chaque page
  const arrets = () => (montee()
    ? scenes.map((s) => s.st.start + (s.tin + s.d) * innerHeight)
    : PAGES.map((p) => p.offsetTop));
  /* profil de vitesse « trapèze » : courte accélération, vitesse constante, courte
     décélération. r = part du trajet passée à accélérer (et autant à freiner). */
  const profil = (r) => (t) => {
    if (t < r) return (t * t) / (2 * r * (1 - r));
    if (t > 1 - r) { const u = 1 - t; return 1 - (u * u) / (2 * r * (1 - r)); }
    return (t - r / 2) / (1 - r);
  };
  // croisiere : vitesse constante (touches suivante / précédente) ; sinon saut rapide sans sons
  const allerA = (y, { croisiere = true } = {}) => {
    if (!lenis) { scrollTo({ top: y, behavior: reduit ? "auto" : "smooth" }); return; }
    const distance = Math.abs(y - lenis.scroll);
    let duree, easing;
    if (croisiere) {
      duree = Math.max(0.6, distance / (CROISIERE * innerHeight));
      easing = profil(Math.min(0.3, 0.4 / duree));       // ~0,4 s pour prendre la vitesse
      saut = false;
    } else {
      duree = 1.4;
      easing = (t) => 1 - Math.pow(1 - t, 3);
      saut = true;
    }
    cibleNav = y;
    lenis.scrollTo(y, { duration: duree, easing, force: true, onComplete: () => { cibleNav = null; saut = false; } });
  };
  // la molette reprend la main : on oublie l'arrêt visé
  addEventListener("wheel", () => { cibleNav = null; saut = false; }, { passive: true });
  installerNavigation(arrets, allerA);

  function installerNavigation(arretsFn, aller) {
    const y = () => (lenis ? lenis.scroll : scrollY);
    // pendant un trajet au clavier, on compte à partir de l'arrêt visé (appuis enchaînés)
    const depart = () => cibleNav ?? y();

    addEventListener("keydown", (e) => {
      if (e.altKey || e.ctrlKey || e.metaKey) return;
      if (e.target.closest && e.target.closest("button") && (e.key === " " || e.key === "Enter")) return;
      const a = arretsFn();
      const suivant = ["ArrowDown", "ArrowRight", "PageDown", " "].includes(e.key);
      const precedent = ["ArrowUp", "ArrowLeft", "PageUp"].includes(e.key);
      if ((suivant || precedent) && e.repeat) { e.preventDefault(); return; }   // touche maintenue : ignorée
      if (suivant) {
        e.preventDefault();
        const cible = a.find((v) => v > depart() + 8);
        aller(cible ?? document.documentElement.scrollHeight - innerHeight);   // après XI : les crédits
      } else if (precedent) {
        e.preventDefault();
        const avant = a.filter((v) => v < depart() - 8);
        aller(avant.length ? avant[avant.length - 1] : 0);
      } else if (e.key === "Home") { e.preventDefault(); aller(0, { croisiere: false }); }
      else if (e.key === "End") { e.preventDefault(); aller(a[a.length - 1], { croisiere: false }); }
      else if (e.key === "f" || e.key === "F") {
        if (document.fullscreenElement) document.exitFullscreen();
        else document.documentElement.requestFullscreen?.();
      } else if (e.key === "m" || e.key === "M") {
        basculerSon();
      }
    });

    liens.forEach((lien, j) => lien.addEventListener("click", (e) => {
      e.preventDefault();
      aller(arretsFn()[PAGES.indexOf(STATIONS[j])], { croisiere: false });
    }));

    let active = -1;
    const majRail = () => {
      const a = arretsFn();
      const pos = y();
      // page en cours : la dernière dont la transition d'entrée est à moitié faite
      let k = 0;
      PAGES.forEach((p, i) => {
        const debut = montee() ? scenes[i].st.start + scenes[i].tin * innerHeight * 0.5 : p.offsetTop - innerHeight / 2;
        if (pos >= debut - 1) k = i;
      });
      if (k !== active) {
        active = k;
        const page = PAGES[k];
        const membre = page.dataset.membre;
        const j = STATIONS.indexOf(page);
        document.body.dataset.membre = membre;
        hudNum.textContent = j >= 0 ? `Station ${ROMAINS[j]} / XI` : (k === 0 ? "Prologue" : `Tronçon ${page.dataset.troncon}`);
        hudOp.textContent = OPERATEURS[membre];
        liens.forEach((l, i) => (i === j ? l.setAttribute("aria-current", "step") : l.removeAttribute("aria-current")));
      }
      // remplissage du rail : il atteint la station j quand la scène j est terminée
      const b = STATIONS.map((s) => a[PAGES.indexOf(s)]);
      let f = 0;
      if (pos >= b[b.length - 1]) f = 1;
      else {
        for (let i = 0; i < b.length - 1; i++) {
          if (pos >= b[i] && pos < b[i + 1]) { f = (i + (pos - b[i]) / (b[i + 1] - b[i])) / 10; break; }
        }
      }
      parcours.style.clipPath = `inset(0 0 ${((1 - f) * 100).toFixed(2)}% 0)`;
    };
    if (lenis) lenis.on("scroll", majRail);
    addEventListener("scroll", majRail, { passive: true });
    addEventListener("resize", majRail);
    if (typeof ScrollTrigger !== "undefined") ScrollTrigger.addEventListener("refresh", majRail);
    majRail();
  }
})();
