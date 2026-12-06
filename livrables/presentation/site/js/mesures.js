/* =====================================================================
   Mesures affichées dans la présentation (stations VIII, IX et XI).

   À REMPLIR avec NOS mesures réelles (tableau de synthèse du dossier).
   Une valeur laissée à null s'affiche « — » sur la page : rien n'est inventé.
   ===================================================================== */
window.MESURES = {
  // Station VIII : caractérisation du canal (par l'air)
  bande_3dB: null,      // largeur de bande à −3 dB, en Hz (ex. 1800)
  bande_10dB: null,     // largeur de bande à −10 dB, en Hz
  sb_dB: null,          // rapport signal sur bruit, en dB (ex. 24.5)
  teb_025: null,        // taux d'erreur binaire à 0,25 m (ex. 0 ou 0.0004)
  teb_05: null,         // TEB à 0,5 m
  teb_1: null,          // TEB à 1 m

  // Station IX : théorie contre mesure
  shannon: null,        // capacité de Shannon C = B · log2(1 + S/B), en bit/s
  debit_utile: null,    // débit utile mesuré (fichier / durée totale), en bit/s

  // Station XI : empreintes de la démonstration (laisser null pour la démo en direct)
  sha_envoye: null,     // "baed2607…" (64 caractères hexadécimaux)
  sha_recu: null,
};
