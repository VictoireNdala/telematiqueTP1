/* =====================================================================
   La Ligne 0x13 — moteur sonore du site (Web Audio, intégré au navigateur)

   Deux sortes de sons :
   - des bruitages enregistrés (CC0, Freesound), fournis par js/sons.js
     (train, sifflet, palettes, tampon, cadenas, horloge, plume…) ;
   - des sons fabriqués par le code : notes, cloches, bruit filtré.
     Le « chant » de la station V utilise les vraies fréquences de notre
     modem : 2 900 Hz pour un 0, 3 100 Hz pour un 1.

   Les navigateurs bloquent le son tant que la personne n'a pas interagi
   avec la page : Son.demarrer() est appelé au premier appui sur une touche
   ou au premier clic. Touche M (ou bouton « Son ») : couper / remettre.
   ===================================================================== */
(() => {
  "use strict";

  let ctx = null;          // contexte audio
  let sortie = null;       // volume général (0 quand le son est coupé)
  let actif = true;
  let bruitBlanc = null;   // 2 s de bruit blanc, réutilisées par bruit()
  const tampons = {};      // bruitages décodés, par nom
  const VOLUME = 0.8;

  function demarrer() {
    if (!ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      ctx = new AC();
      // un compresseur évite qu'un empilement de sons ne sature
      const comp = ctx.createDynamicsCompressor();
      comp.threshold.value = -14;
      comp.ratio.value = 4;
      sortie = ctx.createGain();
      sortie.gain.value = actif ? VOLUME : 0;
      sortie.connect(comp).connect(ctx.destination);
      // décodage des bruitages (base64 → octets → son)
      Object.entries(window.SONS || {}).forEach(([nom, b64]) => {
        const bin = atob(b64);
        const octets = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) octets[i] = bin.charCodeAt(i);
        ctx.decodeAudioData(octets.buffer).then((b) => (tampons[nom] = b)).catch(() => {});
      });
    }
    if (ctx.state === "suspended") ctx.resume();
  }

  /* ------------------------------------------------------------ briques de base */
  const quand = (delai = 0) => ctx.currentTime + delai;

  // enveloppe : montée rapide puis extinction exponentielle
  function enveloppe(g, t, attaque, duree, pic) {
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(pic, t + attaque);
    g.gain.exponentialRampToValueAtTime(0.0001, t + duree);
  }
  function panoramique(depuis = 0, vers, t, duree) {
    const p = ctx.createStereoPanner();
    p.pan.setValueAtTime(depuis, t);
    if (vers !== undefined) p.pan.linearRampToValueAtTime(vers, t + duree);
    return p;
  }

  // joue un bruitage enregistré
  function echantillon(nom, { gain = 1, vitesse = 1, debut = 0, duree, delai = 0, pan = 0, panVers } = {}) {
    const b = tampons[nom];
    if (!b) return;
    const t = quand(delai);
    const d = duree ?? (b.duration - debut) / vitesse;
    const src = ctx.createBufferSource();
    src.buffer = b;
    src.playbackRate.value = vitesse;
    const g = ctx.createGain();
    g.gain.setValueAtTime(gain, t);
    if (duree) {                                   // coupé avant la fin : petit fondu
      g.gain.setValueAtTime(gain, t + Math.max(0, d - 0.25));
      g.gain.linearRampToValueAtTime(0, t + d);
    }
    src.connect(g).connect(panoramique(pan, panVers, t, d)).connect(sortie);
    src.start(t, debut);
    src.stop(t + d + 0.05);
  }

  // une note synthétique
  function ton(freq, duree, { type = "sine", gain = 0.1, attaque = 0.01, delai = 0, glisse, pan = 0, filtre, vers, tenue = false } = {}) {
    const t = quand(delai);
    const o = ctx.createOscillator();
    o.type = type;
    o.frequency.setValueAtTime(freq, t);
    if (glisse) o.frequency.exponentialRampToValueAtTime(glisse, t + duree);
    const g = ctx.createGain();
    if (tenue) {                                   // note tenue à niveau constant (pas d'extinction)
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(gain, t + attaque);
      g.gain.setValueAtTime(gain, t + Math.max(attaque, duree - 0.03));
      g.gain.linearRampToValueAtTime(0, t + duree);
    } else {
      enveloppe(g, t, attaque, duree, gain);
    }
    let n = o;
    if (filtre) {
      const f = ctx.createBiquadFilter();
      f.type = "lowpass";
      f.frequency.value = filtre;
      o.connect(f);
      n = f;
    }
    n.connect(g).connect(panoramique(pan, undefined, t, duree)).connect(vers || sortie);
    o.start(t);
    o.stop(t + duree + 0.05);
  }

  // du bruit blanc filtré (souffle, choc, grésillement)
  function bruit(duree, { gain = 0.1, type = "bandpass", f = 2000, fVers, q = 1, delai = 0, attaque = 0.01, tremolo } = {}) {
    if (!bruitBlanc) {
      bruitBlanc = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
      const d = bruitBlanc.getChannelData(0);
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    }
    const t = quand(delai);
    const s = ctx.createBufferSource();
    s.buffer = bruitBlanc;
    s.loop = true;
    const fl = ctx.createBiquadFilter();
    fl.type = type;
    fl.Q.value = q;
    fl.frequency.setValueAtTime(f, t);
    if (fVers) fl.frequency.exponentialRampToValueAtTime(fVers, t + duree);
    const g = ctx.createGain();
    enveloppe(g, t, attaque, duree, gain);
    s.connect(fl).connect(g);
    let fin = g;
    if (tremolo) {                                  // le son tremble (secousse)
      const lfo = ctx.createOscillator();
      lfo.frequency.value = tremolo;
      const profondeur = ctx.createGain();
      profondeur.gain.value = 0.5;
      const trem = ctx.createGain();
      trem.gain.value = 0.5;
      lfo.connect(profondeur).connect(trem.gain);
      g.connect(trem);
      fin = trem;
      lfo.start(t);
      lfo.stop(t + duree + 0.05);
    }
    fin.connect(sortie);
    s.start(t);
    s.stop(t + duree + 0.05);
  }

  // cloche : partiels non harmoniques qui s'éteignent à des vitesses différentes
  function cloche(freq, { gain = 0.12, delai = 0, duree = 2.2 } = {}) {
    [1, 2.76, 5.4, 8.93].forEach((m, i) =>
      ton(freq * m, duree / (i + 1), { gain: gain / (i + 1.5), attaque: 0.003, delai }));
  }

  // une note qui revient en écho (une vraie ligne à retard réinjectée)
  function echo(freq, { gain = 0.14 } = {}) {
    const ligne = ctx.createDelay(1);
    ligne.delayTime.value = 0.32;
    const retour = ctx.createGain();
    retour.gain.value = 0.55;
    const etouffe = ctx.createBiquadFilter();
    etouffe.type = "lowpass";
    etouffe.frequency.value = 1800;
    ligne.connect(etouffe).connect(retour).connect(ligne);
    ligne.connect(sortie);
    ton(freq, 0.45, { gain, attaque: 0.01 });
    ton(freq, 0.45, { gain, attaque: 0.01, vers: ligne });
  }

  /* ------------------------------------------------------------ catalogue : un son par événement */
  const PANS = { volet: [0.8, 0], diagonale: [-0.7, 0.5], cercle: [0, 0], iris: [0, 0], rideau: [0, 0] };
  const GAMME = [523.3, 587.3, 659.3, 784, 880, 987.8, 1046.5];
  const CATALOGUE = {
    // transitions entre pages : un souffle, coloré selon la forme de la découpe
    transition({ forme }) {
      const [a, b] = PANS[forme] || [0, 0];
      const vitesse = forme === "iris" ? 1.15 : forme === "rideau" ? 0.9 : 1;
      echantillon("souffle", { gain: 0.45, vitesse, pan: a, panVers: b });
      bruit(1.7, { gain: 0.03, type: "lowpass", f: 250, fVers: forme === "rideau" ? 3000 : 1400, attaque: 0.7 });
    },
    palettes() { echantillon("palettes", { gain: 0.5, duree: 2.6 }); },
    train() {
      // la locomotive traverse de droite à gauche, puis siffle
      echantillon("train", { gain: 0.6, debut: 2.4, duree: 4.5, pan: 0.7, panVers: -0.7 });
      echantillon("sifflet", { gain: 0.28, delai: 0.5, pan: 0.3 });
    },
    craquement() {
      echantillon("craquement", { gain: 0.35 });
      ton(110, 2.5, { type: "triangle", gain: 0.03, attaque: 0.8, filtre: 400 });
    },
    arret({ i = 0 }) { cloche(GAMME[i % GAMME.length], { gain: 0.07, duree: 1.2 }); },
    air() { bruit(0.9, { gain: 0.12, f: 3000, q: 0.8, tremolo: 14 }); },
    trace({ i = 0 }) {
      const n = [261.6, 329.6, 392][i] || 261.6;
      ton(n, 0.7, { type: "triangle", gain: 0.08, glisse: n * 2, attaque: 0.05 });
    },
    pop({ i = 0 }) { ton(700 + i * 60, 0.09, { type: "triangle", gain: 0.07, attaque: 0.003 }); },
    bit() { bruit(0.03, { gain: 0.08, type: "highpass", f: 3500, attaque: 0.001 }); },
    ok() {
      ton(660, 0.18, { gain: 0.07 });
      ton(990, 0.35, { gain: 0.07, delai: 0.12 });
    },
    retourne() { ton(1400, 0.12, { type: "square", gain: 0.03, glisse: 500, filtre: 2500 }); },
    refus() {
      ton(98, 0.55, { type: "square", gain: 0.05, filtre: 900 });
      ton(104, 0.55, { type: "square", gain: 0.05, filtre: 900 });
    },
    cadenas() { echantillon("cadenas", { gain: 0.7 }); },
    // FSK : les vraies fréquences du modem (volume faible : c'est aigu)
    fsk({ bit, duree = 0.2 }) { ton(bit === "1" ? 3100 : 2900, duree + 0.03, { gain: 0.03, attaque: 0.01, tenue: true }); },
    tic({ fort }) { echantillon("tic", { gain: fort ? 0.9 : 0.6 }); },
    trame() { ton(520, 0.12, { type: "triangle", gain: 0.05, glisse: 780 }); },
    ack() {
      ton(784, 0.1, { gain: 0.05 });
      ton(1047, 0.18, { gain: 0.05, delai: 0.08 });
    },
    perdue() { bruit(0.35, { gain: 0.12, type: "lowpass", f: 900, fVers: 120, attaque: 0.002 }); },
    cloche() { cloche(523.3, { gain: 0.16, duree: 2.6 }); },
    express() {
      echantillon("sifflet", { gain: 0.32 });
      echantillon("train", { gain: 0.45, vitesse: 1.25, debut: 2, duree: 3.2, delai: 0.3, pan: -0.8, panVers: 0.8 });
    },
    montee() {
      ton(180, 1.6, { type: "sawtooth", gain: 0.05, glisse: 720, filtre: 1500, attaque: 0.2 });
      ton(360, 1.6, { gain: 0.03, glisse: 1440, attaque: 0.2 });
    },
    metre() { echantillon("metre", { gain: 0.7 }); },
    point() { ton(1200, 0.08, { gain: 0.06 }); },
    echo() { echo(523.3, { gain: 0.14 }); },
    pilier({ haut }) { ton(haut ? 130 : 90, haut ? 1 : 0.5, { gain: 0.1, glisse: haut ? 260 : 140, attaque: 0.1 }); },
    plume({ duree = 1.3 } = {}) { echantillon("plume", { gain: 0.55, duree }); },
    note() { echantillon("souffle", { gain: 0.2, vitesse: 1.6, duree: 0.6 }); },
    tampon() { echantillon("tampon", { gain: 0.9 }); },
    imprimante() { echantillon("imprimante", { gain: 0.45, duree: 1.1 }); },
    poincon() { echantillon("cadenas", { gain: 0.4, vitesse: 1.5 }); },
    // terminus : cinq notes, une par intervenant, puis l'accord tenu
    terminus() {
      [261.6, 329.6, 392, 493.9, 587.3].forEach((f, i) =>
        ton(f, 3.5 - i * 0.2, { type: "triangle", gain: 0.045, attaque: 0.04, delai: i * 0.12 }));
      ton(130.8, 4, { gain: 0.05, attaque: 0.6 });
    },
  };

  /* ------------------------------------------------------------ interface publique */
  const derniers = {};     // évite de rejouer le même son plusieurs fois d'affilée
  window.Son = {
    demarrer,
    jouer(nom, opts = {}) {
      if (!ctx || !actif || ctx.state !== "running" || !CATALOGUE[nom]) return;
      const maintenant = performance.now();
      if (maintenant - (derniers[nom + (opts.i ?? "")] || 0) < 40) return;
      derniers[nom + (opts.i ?? "")] = maintenant;
      CATALOGUE[nom](opts);
    },
    basculer() {
      actif = !actif;
      if (ctx) sortie.gain.setTargetAtTime(actif ? VOLUME : 0, ctx.currentTime, 0.05);
      return actif;
    },
    get actif() { return actif; },
    get charges() { return Object.keys(tampons).length; },   // bruitages décodés (contrôle)
  };
})();
