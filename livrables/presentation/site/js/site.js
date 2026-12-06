/* =====================================================================
   La Ligne 0x13 — comportement du site de présentation (groupe G3)

   Principe : chaque diapositive est une « station ». Quand une station
   arrive en haut de l'écran, elle est épinglée (pin) et sa scène se
   construit au rythme du défilement (scrub). Les flèches du clavier
   sautent d'une scène terminée à la suivante.
   Bibliothèques : GSAP + ScrollTrigger (animations liées au défilement),
   Lenis (défilement adouci). Tout est servi en local (dossier vendor/).
   ===================================================================== */
(() => {
  "use strict";

  const STATIONS = [...document.querySelectorAll(".station")];
  const ROMAINS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"];
  const OPERATEURS = {
    marielle: "TSHISHIJ MWAMBA MARIELLE",
    enock: "MUTOMBO MUSAKA DIKONZO ENOCK",
    harmony: "MASANGU DYANGU HARMONY",
    rebecca: "KATSHAK A KAPEND REBECCA",
    victoire: "NDALA MWENZE VICTOIRE",
  };
  // durée de l'épinglage de chaque scène, en hauteurs d'écran
  const DUREES = [0.6, 1, 1, 1, 1.2, 1.2, 1, 1, 1, 1, 1.4];
  const M = window.MESURES || {};
  const reduit = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let lenis = null;                 // défilement adouci (absent si mouvement réduit)
  const scenes = [];                // un ScrollTrigger épinglé par station (si mouvement autorisé)
  const vh = (f) => () => f * innerHeight;      // valeur recalculée au redimensionnement

  /* ------------------------------------------------------------ mesures */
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
  // hauteur de la colonne « débit utile » proportionnelle, si les deux valeurs sont connues
  if (M.shannon > 0 && M.debit_utile > 0) {
    const h = Math.max(2, Math.min(100, (100 * M.debit_utile) / M.shannon));
    document.querySelector(".colonne--utile").style.setProperty("--h", h + "%");
  }
  // ticket : on n'affiche « IDENTIQUES » que si les deux empreintes sont connues et égales
  const shaE = M.sha_envoye || "· · · démonstration en direct · · ·";
  const shaR = M.sha_recu || "· · · démonstration en direct · · ·";
  const verdict = document.querySelector(".ticket__verdict");
  if (!M.sha_envoye || !M.sha_recu) verdict.textContent = "EN DIRECT";
  else if (M.sha_envoye.toLowerCase() !== M.sha_recu.toLowerCase()) verdict.textContent = "DIFFÉRENTES";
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
  ondeFSK(document.getElementById("onde-fsk"), BITS_0x13, { milieu: 80, amplitude: 60 });
  const listeBits = document.querySelector(".bits");
  BITS_0x13.forEach((b, i) => {
    const li = document.createElement("li");
    li.textContent = b;
    li.className = i === 0 || i === BITS_0x13.length - 1 ? "bit--cadre" : "bit--" + b;
    li.title = i === 0 ? "start" : i === BITS_0x13.length - 1 ? "stop" : "bit " + (i - 1);
    listeBits.append(li);
  });

  /* ------------------------------------------------------------ rail : position des stations */
  const liens = [...document.querySelectorAll(".rail__stations a")];
  liens.forEach((a, i) => a.parentElement.style.setProperty("--i", i));
  const parcours = document.querySelector(".rail__parcours");
  const hudNum = document.getElementById("hud-num");
  const hudOp = document.getElementById("hud-op");

  /* ------------------------------------------------------------ sans GSAP ou mouvement réduit :
     la page reste un document lisible, toutes les scènes dans leur état final */
  if (typeof gsap === "undefined" || typeof ScrollTrigger === "undefined") {
    installerNavigation(() => STATIONS.map((s) => s.offsetTop), (y) => scrollTo({ top: y }));
    return;
  }
  gsap.registerPlugin(ScrollTrigger);

  if (!reduit && typeof Lenis !== "undefined") {
    lenis = new Lenis({ lerp: 0.085, wheelMultiplier: 0.9 });
    lenis.on("scroll", ScrollTrigger.update);
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
  }

  /* arrivée du texte : jouée une fois quand la station entre (pas liée au scrub,
     pour que le texte soit lisible dès que la station apparaît) */
  function reveler(st) {
    const els = st.querySelectorAll(".lieu, .numero, .lore, .titre, .message, .sous, .points li, .puces li, .journal li");
    gsap.from(els, {
      y: 36, opacity: 0, duration: 0.9, ease: "power3.out", stagger: 0.06,
      scrollTrigger: { trigger: st, start: "top 65%", toggleActions: "play none none reverse" },
    });
  }

  /* parallaxe à l'entrée : le fond, le mot géant et les objets montent à des vitesses différentes */
  function entree(st) {
    const st2 = { trigger: st, start: "top bottom", end: "top top", scrub: true, invalidateOnRefresh: true };
    const fond = st.querySelector(".fond");
    if (fond) gsap.fromTo(fond, { y: vh(-0.09) }, { y: 0, ease: "none", scrollTrigger: st2 });
    st.querySelectorAll("[data-vitesse]").forEach((el) => {
      const v = parseFloat(el.dataset.vitesse);
      gsap.fromTo(el, { y: vh((v - 1) * 0.3) }, { y: 0, ease: "none", scrollTrigger: { ...st2 } });
    });
  }

  /* pendant l'épinglage : légère dérive commune (le fond descend, les objets rapides montent) */
  function derive(tl, st) {
    // fromTo + immediateRender:false : ne pas écraser la position posée par entree()
    const fond = st.querySelector(".fond");
    if (fond) tl.fromTo(fond, { y: 0 }, { y: vh(0.07), duration: 1, immediateRender: false }, 0);
    st.querySelectorAll("[data-vitesse]").forEach((el) => {
      const v = parseFloat(el.dataset.vitesse);
      tl.fromTo(el, { y: 0 }, { y: vh(-(v - 1) * 0.12), duration: 1, immediateRender: false }, 0);
    });
  }

  /* ouverture : le titre monte ligne par ligne et l'onde se dessine (au chargement) */
  function intro() {
    gsap.from(".titre--monument .titre__ligne", { yPercent: 60, opacity: 0, duration: 1.3, ease: "expo.out", stagger: 0.18, delay: 0.2 });
    gsap.from("#s1 .lore, #s1 .lieu, #s1 .numero", { opacity: 0, duration: 1.2, delay: 0.1 });
    gsap.from("#s1 .message, #s1 .sous, #s1 .equipe li", { y: 20, opacity: 0, duration: 0.8, stagger: 0.07, delay: 0.7, ease: "power2.out" });
    gsap.from(".objet--gramophone", { x: 80, opacity: 0, duration: 1.6, ease: "power3.out", delay: 0.3 });
    tracer(gsap, document.getElementById("onde-depart"), { duration: 2.4, ease: "power1.inOut", delay: 0.9 });
    gsap.from("#s1 .indice", { opacity: 0, duration: 1, delay: 2.4 });
  }

  /* dessine un tracé SVG (trait qui avance) dans une timeline ou seul */
  function tracer(cible, el, vars = {}, position) {
    const L = el.getTotalLength();
    gsap.set(el, { strokeDasharray: L, strokeDashoffset: L });
    const tw = { strokeDashoffset: 0, ...vars };
    return position === undefined ? cible.to(el, tw) : cible.to(el, tw, position);
  }

  /* compteur numérique lié au scrub */
  function compter(tl, el, position, duree) {
    const de = +el.dataset.de, a = +el.dataset.a, p = { v: de };
    tl.to(p, { v: a, duration: duree, onUpdate: () => (el.textContent = Math.round(p.v).toLocaleString("fr-FR")) }, position);
  }

  /* ------------------------------------------------------------ scènes, station par station */
  const CONSTRUIRE = {
    s1(tl, st) {
      tl.to(st.querySelector(".onde--depart"), { x: 60, duration: 1 }, 0)
        .to(st.querySelector(".objet--gramophone"), { scale: 1.06, duration: 1 }, 0)
        .to(st.querySelector(".indice"), { opacity: 0, duration: 0.3 }, 0);
    },
    s2(tl, st) {
      const blocs = st.querySelectorAll(".chaine li");
      tl.from(blocs, { x: (i) => 140 + i * 40, opacity: 0, duration: 0.35, stagger: 0.07 }, 0)
        .from(st.querySelector(".sceau"), { opacity: 0, y: 20, duration: 0.2 }, 0.75);
    },
    s3(tl, st) {
      tl.from(st.querySelectorAll(".module"), { y: 90, opacity: 0, duration: 0.3, stagger: 0.12 }, 0)
        .from(st.querySelector(".spectre__voix"), { opacity: 0, duration: 0.2 }, 0.45)
        .from(st.querySelectorAll(".spectre__raie"), { scaleY: 0, transformOrigin: "50% 100%", duration: 0.25, stagger: 0.1 }, 0.55)
        .from(st.querySelectorAll(".spectre__val"), { opacity: 0, duration: 0.15 }, 0.8);
    },
    s4(tl, st) {
      const champs = st.querySelectorAll(".trame li");
      tl.from(champs, { y: () => -innerHeight * 0.35, rotation: (i) => (i % 2 ? 9 : -7), opacity: 0, duration: 0.35, stagger: 0.06 }, 0)
        .from(st.querySelector(".objet--cadenas"), { yPercent: -7, duration: 0.3 }, 0.55)  // le « clac » (yPercent : y sert à la parallaxe)
        .fromTo(st.querySelector(".trame__crc"), { scale: 1 }, { scale: 1.18, duration: 0.08, yoyo: true, repeat: 1 }, 0.62)
        .from(st.querySelector(".verdict"), { opacity: 0, duration: 0.15 }, 0.8);
    },
    s5(tl, st) {
      tl.from(st.querySelector(".ecran"), { y: 60, opacity: 0, duration: 0.2 }, 0)
        .from(st.querySelectorAll(".bits li"), { opacity: 0, duration: 0.05, stagger: 0.06 }, 0.2);
      tracer(tl, st.querySelector("#onde-fsk"), { duration: 0.65 }, 0.2);
    },
    s6(tl, st) {
      tl.to(st.querySelector(".objet--horloge"), { rotation: 10, duration: 1 }, 0);
      st.querySelectorAll(".chrono__pas").forEach((g, k) => {
        const t0 = 0.05 + k * 0.15;
        tl.from(g, { opacity: 0, duration: 0.04 }, t0);
        g.querySelectorAll(".chrono__fl, .chrono__accolade").forEach((l) => tracer(tl, l, { duration: 0.12 }, t0));
        const croix = g.querySelector(".chrono__croix");
        if (croix) tl.from(croix, { scale: 0, transformOrigin: "50% 50%", duration: 0.05 }, t0 + 0.12);
      });
    },
    s7(tl, st) {
      st.querySelectorAll(".compteur__val").forEach((el) => compter(tl, el, 0.1, 0.6));
      tl.fromTo(st.querySelector(".bande__barre"), { scaleX: 0.235 }, { scaleX: 1, duration: 0.6 }, 0.1)
        .fromTo(st.querySelector(".objet--loco"), { x: () => -innerWidth * 0.7 }, { x: 0, duration: 0.9 }, 0);
    },
    s8(tl, st) {
      const fil = st.querySelector(".distance__fil");
      const val = st.querySelector(".distance__val");
      const p = { d: 0 };
      const ETAPES = ["0,25 m", "0,5 m", "1 m"];
      tl.to(p, {
        d: 1, duration: 0.8,
        onUpdate: () => {
          fil.style.width = 5 + p.d * 17 + "rem";
          val.textContent = ETAPES[Math.min(2, Math.floor(p.d * 3))];
        },
      }, 0.1);
      tracer(tl, st.querySelector(".courbe__trace"), { duration: 0.8 }, 0.1);
      st.querySelectorAll(".courbe__pt").forEach((g, k) => tl.from(g, { opacity: 0, duration: 0.05 }, 0.2 + k * 0.3));
    },
    s9(tl, st) {
      tl.from(st.querySelectorAll(".echos circle"), { scale: 0.2, opacity: 0, transformOrigin: "50% 50%", duration: 0.5, stagger: 0.07 }, 0)
        .from(st.querySelector(".colonne--shannon .colonne__fut"), { scaleY: 0, duration: 0.35 }, 0.15)
        .from(st.querySelector(".colonne--utile .colonne__fut"), { scaleY: 0, duration: 0.25 }, 0.5)
        .from(st.querySelectorAll(".colonne figcaption"), { opacity: 0, duration: 0.1, stagger: 0.2 }, 0.5);
    },
    s10(tl, st) {
      tl.from(st.querySelector(".code figcaption"), { opacity: 0, duration: 0.1 }, 0.05)
        .from(st.querySelector(".code__avant"), { x: 60, opacity: 0, duration: 0.2 }, 0.1)
        .from(st.querySelector(".code__apres"), { x: 60, opacity: 0, duration: 0.25 }, 0.5)
        .to(st.querySelector(".objet--carnet"), { rotation: -4, duration: 1 }, 0);
    },
    s11(tl, st) {
      const p = { t: 0 };
      tl.from(st.querySelector(".ticket"), { y: 80, rotation: 6, opacity: 0, duration: 0.15 }, 0)
        .to(p, {
          t: 1, duration: 0.4,
          onUpdate: () => {      // les empreintes s'impriment caractère par caractère
            elE.textContent = shaE.slice(0, Math.ceil(p.t * shaE.length));
            elR.textContent = shaR.slice(0, Math.ceil(p.t * shaR.length));
          },
        }, 0.15)
        .from(st.querySelector(".ticket__verdict"), { scale: 1.8, opacity: 0, duration: 0.08 }, 0.58)
        .from(st.querySelector(".ticket__tampon"), { scale: 2.2, opacity: 0, duration: 0.08 }, 0.64)
        .from(st.querySelector(".terminus__ligne"), { scaleX: 0, duration: 0.25 }, 0.7)
        .from(st.querySelectorAll(".terminus__merci, .terminus__equipe"), { opacity: 0, y: 20, duration: 0.1, stagger: 0.05 }, 0.88);
    },
  };

  /* ------------------------------------------------------------ montage des stations */
  gsap.matchMedia().add("(prefers-reduced-motion: no-preference)", () => {
    intro();
    STATIONS.forEach((st, i) => {
      if (i > 0) reveler(st);
      entree(st);
      const tl = gsap.timeline({
        defaults: { ease: "none" },
        scrollTrigger: {
          trigger: st,
          start: "top top",
          end: () => "+=" + DUREES[i] * innerHeight,
          pin: true,
          scrub: 0.6,
          invalidateOnRefresh: true,
        },
      });
      derive(tl, st);
      (CONSTRUIRE[st.id] || (() => {}))(tl, st);
      scenes[i] = tl.scrollTrigger;
    });
    return () => { scenes.length = 0; };
  });

  /* ------------------------------------------------------------ navigation et rail */
  // arrêts : la fin de chaque scène (scène complète) ; à défaut, le haut de chaque station
  const arrets = () => (scenes.length === STATIONS.length ? scenes.map((s) => s.end) : STATIONS.map((s) => s.offsetTop));
  const allerA = (y) => {
    if (lenis) lenis.scrollTo(y, { duration: 1.8, easing: (t) => 1 - Math.pow(1 - t, 3) });
    else scrollTo({ top: y, behavior: reduit ? "auto" : "smooth" });
  };
  installerNavigation(arrets, allerA);

  function installerNavigation(arretsFn, aller) {
    const y = () => (lenis ? lenis.scroll : scrollY);

    addEventListener("keydown", (e) => {
      if (e.altKey || e.ctrlKey || e.metaKey) return;
      const a = arretsFn();
      const suivant = ["ArrowDown", "ArrowRight", "PageDown", " "].includes(e.key);
      const precedent = ["ArrowUp", "ArrowLeft", "PageUp"].includes(e.key);
      if (suivant) {
        e.preventDefault();
        const cible = a.find((v) => v > y() + 8);
        aller(cible ?? document.documentElement.scrollHeight);   // après XI : les crédits
      } else if (precedent) {
        e.preventDefault();
        const avant = a.filter((v) => v < y() - 8);
        aller(avant.length ? avant[avant.length - 1] : 0);
      } else if (e.key === "Home") { e.preventDefault(); aller(0); }
      else if (e.key === "End") { e.preventDefault(); aller(a[a.length - 1]); }
      else if (e.key === "f" || e.key === "F") {
        if (document.fullscreenElement) document.exitFullscreen();
        else document.documentElement.requestFullscreen?.();
      }
    });

    liens.forEach((lien, i) => lien.addEventListener("click", (e) => {
      e.preventDefault();
      aller(arretsFn()[i]);
    }));

    let active = -1;
    const majRail = () => {
      const a = arretsFn();
      const pos = y();
      // station en cours : la dernière dont le haut a passé le milieu de l'écran
      let i = 0;
      STATIONS.forEach((st, k) => {
        const debut = scenes[k] ? scenes[k].start : st.offsetTop;
        if (pos >= debut - innerHeight / 2) i = k;
      });
      if (i !== active) {
        active = i;
        const membre = STATIONS[i].dataset.membre;
        document.body.dataset.membre = membre;
        hudNum.textContent = `STATION ${ROMAINS[i]} / XI`;
        hudOp.textContent = OPERATEURS[membre];
        liens.forEach((l, k) => (k === i ? l.setAttribute("aria-current", "step") : l.removeAttribute("aria-current")));
      }
      // remplissage du rail : il atteint la station k quand la scène k est terminée
      let f = 0;
      if (pos >= a[a.length - 1]) f = 1;
      else {
        for (let k = 0; k < a.length - 1; k++) {
          if (pos >= a[k] && pos < a[k + 1]) { f = (k + (pos - a[k]) / (a[k + 1] - a[k])) / 10; break; }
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
