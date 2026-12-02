# 00 — Énoncé du TP (source de vérité)

## Documents sources
| Fichier | Type | Reçu le | Remarque |
|---|---|---|---|
| `Module1_Preparer_les_donnees.pdf` (racine du dossier) | Diaporama PowerPoint, 13 slides | 2026-11-25 | Module 1 uniquement |
| Fiche de prédiction A1 | ? | ⬜ manquant | Citée slide 7 et 12 |
| Annexe D — déclaration d'usage de l'IA | ? | ⬜ manquant | Citée slide 13 |
| Énoncé général du TD (modules 2-4, annexes) | ? | ⬜ manquant | Probablement un document séparé |

## Identification
- **Cours :** Télématique L3 — TD pratique « Modem acoustique »
- **Enseignant :** Ass. Nathan MBAYO
- **Établissement :** Université Nouveaux Horizons, Lubumbashi — 2026–2027
- **Séance :** Module 1, séance 1 sur 4, durée 4 heures
- **Titre :** Préparer les données — codage source, tramage et contrôle d'erreurs

## Le projet global (4 séances)
Transmettre un fichier entre deux PC **sans aucun réseau** : uniquement la carte son. Le haut-parleur joue les octets, le micro les écoute. Le fichier reçu doit être identique bit pour bit, vérifié par comparaison des empreintes SHA-256.

Chaîne complète :
```
Fichier → Codage source → Tramage + CRC → Modulateur FSK → Canal sonore → Démodulateur → Fichier reçu
         └──────────── MODULE 1 (aujourd'hui) ───────────┘  └────────── MODULE 2 ──────────┘
```

| Séance | Module | Contenu |
|---|---|---|
| 1 | Module 1 | Codage source, trames, CRC. Test en boucle locale, **sans son**. |
| 2 | Module 2 | Modulation FSK et transmission par le son. Compatibilité Bell 103, mesures de TEB. |
| 3 | Module 3 | Fiabilisation (ARQ), accélération, mesure du canal, validation entre groupes. |
| 4 | — | Exposé, démonstration avec un fichier mystère, questions individuelles. |

Chaque module **réutilise et complète obligatoirement** le travail du précédent.

## Organisation du groupe — cinq rôles
| Rôle | Responsabilité |
|---|---|
| R1 — Chef de projet | Planning, intégration, tests de bout en bout, démonstration |
| R2 — Codage et tramage | Fichiers, compression, trames, CRC, bit stuffing, ARQ |
| R3 — Modulation | Signal FSK, fréquences, rapidité de modulation, fichiers WAV |
| R4 — Démodulation | Porteuse, synchronisation, décision bit par bit |
| R5 — Mesures et rapport | TEB, S/B, courbes, théorie/mesure, journal |

> L'enseignant interroge n'importe qui sur n'importe quelle partie.

## Paramètres par groupe
| Groupe | Adresse | f0 (« 0 ») | f1 (« 1 ») | Données/trame (N) |
|---|---|---|---|---|
| G1 | 0x11 | 1 070 Hz | 1 270 Hz | 32 octets |
| G2 | 0x12 | 2 025 Hz | 2 225 Hz | 48 octets |
| G3 | 0x13 | 2 900 Hz | 3 100 Hz | 64 octets |
| G4 | 0x14 | 3 800 Hz | 4 000 Hz | 32 octets |
| G5 | 0x15 | 4 700 Hz | 4 900 Hz | 48 octets |
| G6 | 0x16 | 5 600 Hz | 5 800 Hz | 64 octets |
| G7 | 0x17 | 6 500 Hz | 6 700 Hz | 32 octets |
| G8 | 0x18 | 7 400 Hz | 7 600 Hz | 48 octets |

Justification donnée par l'enseignant : plusieurs groupes émettent dans la même salle, chacun sa bande → **multiplexage fréquentiel (FDMA)**. Dans chaque paire : fréquence basse = « 0 », fréquence haute = « 1 » (la norme Bell 202 du module 3 fait l'inverse). Pour le test Bell 103 et l'échange entre groupes : tous en 1 070 / 1 270 Hz, sur câble ou fichier WAV.

## Objectifs du module 1
1. **Environnement** — installer et vérifier Python, numpy, scipy, sounddevice, matplotlib, Audacity.
2. **Codage source** — mesurer l'entropie d'un fichier et le gain apporté par la compression.
3. **Tramage** — coder les trames 8N1, 8E2 et TLM-HDLC avec bit stuffing.
4. **Contrôle d'erreurs** — implémenter le CRC-16 et vérifier expérimentalement ce qu'il détecte.

## Déroulement imposé des 4 heures
| Horaire | Durée | Étape |
|---|---|---|
| 0:00 | 30 min | **Prédiction** — fiche A1 individuelle, sans ordinateur ni téléphone |
| 0:30 | 40 min | **Installer** — installation, test audio (tonalité 1 kHz), dossier `modem_G3/` |
| 1:10 | 50 min | **Codage source** — entropie, compression zlib, Qc, ζc, Gc, trame d'en-tête |
| 2:00 | 60 min | **Tramage + CRC** — 8N1, 8E2, TLM-HDLC, bit stuffing, boucle locale |
| 3:00 | 40 min | **Mesures** — rendements, injection d'erreurs, détection par le CRC |
| 3:40 | 20 min | **Bilan** — journal visé, sauvegarde, jalons J1 et J2 |

## Étape 2 — Codage source (formules du chapitre 3 du cours)
- Entropie : `H = − Σ pi · log2(pi)` en **bits/octet**, où `pi` = fréquence d'apparition de chaque valeur d'octet (0 à 255) dans le fichier
- Quotient de compression : `Qc = taille avant / taille après`
- Taux de compression : `ζc = 1 / Qc`
- Gain de compression : `Gc = (1 − ζc) × 100 %`

Tableau à remplir : pour `texte.txt`, `image.png`, `aleatoire.bin` → Taille, H, Compressé, Qc, Gc.

À expliquer dans le journal : **pourquoi le fichier aléatoire (et l'image PNG) ne se compressent presque pas ?**

## Étape 3a — Cahier des charges de la trame TLM-HDLC
```
┌────────┬─────────┬──────────┬──────────┬──────────────┬────────┬────────┐
│ Fanion │ Adresse │ Contrôle │ Longueur │   Données    │ CRC-16 │ Fanion │
│  0x7E  │   1 o   │   1 o    │   1 o    │ N' ≤ N octets│  2 o   │  0x7E  │
└────────┴─────────┴──────────┴──────────┴──────────────┴────────┴────────┘
```
- **Ordre des bits :** chaque octet est émis **bit de poids faible en premier (LSB first)**
- **CRC-16/CCITT :** polynôme `0x1021`, init `0xFFFF`, calculé sur **Adresse → Données**. Test de conformité : `CRC("123456789") = 0x29B1`
- **Octet de contrôle :** bit 7 = type (I / supervision) · bit 6 = dernière trame · bit 0 = numéro de séquence
- **Trame d'en-tête :** première trame, contient « TLM1 », la compression, les tailles, le nom du fichier (≤ 18 caractères)

## Étape 3b — Trames asynchrones et bit stuffing
**Format 8N1**, exemple de la lettre « A » (0x41) :
```
0   1 0 0 0 0 0 1 0   1
↑   └── 8 bits LSB ──┘  ↑
start                  stop
```
**Variante 8E2** du cours : + 1 bit de parité paire et 2 bits de stop. Calculer **et** mesurer le rendement des deux.

**Bit stuffing (transparence) :** après cinq « 1 » consécutifs, l'émetteur insère un « 0 ».
```
Avant : 0 1 1 1 1 1 1 0 1
Après : 0 1 1 1 1 1 0 1 0 1
```
Le récepteur retire ce « 0 ». Ainsi `01111110` n'apparaît que dans un fanion.

**Test obligatoire (boucle locale) :** fichier → en-tête + trames → bits → trames → fichier, sur les 3 fichiers de test. Les SHA-256 doivent être identiques.

## Étape 4 — Mesurer le rendement et le CRC
`Rendement = bits utiles / bits réellement émis`

Tableau 1 — à remplir en théorique **et** mesuré :
| Format | Théorique | Mesuré |
|---|---|---|
| 8N1 | | |
| 8E2 | | |
| TLM-HDLC sans stuffing | | |
| TLM-HDLC avec stuffing | | |

Tableau 2 — probabilité qu'une trame de n bits soit erronée :
| p (inversion d'un bit) | Rejetées (sur 1 000 trames) | 1 − (1 − p)ⁿ |
|---|---|---|
| 10⁻⁴ | | |
| 10⁻³ | | |
| 10⁻² | | |

**Méthode imposée :** dans le flot de bits, inverser chaque bit avec la probabilité p, puis compter les trames rejetées par le CRC. Noter chaque mesure dans le journal **au moment où elle est faite**, et expliquer les écarts avec la fiche de prédiction.

## Validation — jalons
| Jalon | Condition |
|---|---|
| **J1 — CRC** | Le CRC donne `0x29B1`. Un étudiant tiré au sort explique le polynôme et la valeur initiale. |
| **J2 — Boucle locale** | Démonstration sur un fichier imposé par l'enseignant, SHA-256 identiques. Explication du bit stuffing. |
| **A1 — Fiche de prédiction** | Ramassée en début de séance, rendue à la fin pour comparaison avec les mesures. |

## À remettre en fin de séance
- `source.py`, `crc.py`, `trame.py` et le dossier `tests/`
- Tableaux : entropie / compression, rendements, erreurs détectées
- Page du journal de laboratoire, visée par l'enseignant
- Sauvegarde du dossier `modem_G3/` sur **deux supports**

## Règles sur l'IA et les bibliothèques
**L'IA est autorisée si elle est déclarée :**
- Remplir la déclaration d'usage de l'IA (annexe D)
- Présenter **au moins une erreur de l'IA**, détectée par un test ou une mesure, et corrigée
- Pouvoir expliquer **chaque ligne** du code devant l'enseignant

**Interdit dans le code :**
- Toute bibliothèque de modem audio déjà faite : `amodem`, `ggwave`, `pyaudible`…
- Appeler `minimodem` depuis le programme (il sert seulement d'instrument de référence)
- **Sanction : 0 à la partie concernée**

## Contraintes administratives
- Date de rendu : fin de séance (module 1) — ⬜ date de la séance à confirmer
- Format de rendu : code + tableaux + page de journal visée + sauvegarde double
- Travail : **en groupe de 5 rôles**, mais interrogation individuelle sur toute partie
- Barème : ⬜ non précisé dans ce document

---

# ANNEXES (document `Annexes_TD_Modem_Acoustique (1).pdf`, pages 17 à 21)

> ⚠️ Ce document est un **extrait** : il porte l'en-tête « Partie I — Énoncé étudiants » et commence page 17. **Les pages 1 à 16 de l'énoncé général manquent.**

## Annexe A1 — Fiche de prédiction du module 1 (individuelle, sans appareil)
En-tête : Nom / Groupe / Date. Sept questions :
1. Taille en bits d'un fichier de 2 000 caractères ASCII étendu
2. Entropie maximale d'une source d'octets (bits/octet). Entropie attendue pour un fichier aléatoire ? pour un texte français ?
3. Rendement d'une transmission asynchrone 8N1 ; puis 8E2
4. Rendement d'une trame TLM-HDLC avec **votre N**, sans bit stuffing (compter tous les octets de service)
5. Le CRC-16 détecte-t-il toutes les erreurs simples ? doubles ? les paquets d'erreurs de 16 bits ou moins ?
6. Probabilité qu'une trame de **n = 8 × (N + 7) bits** soit erronée si p = 10⁻³
7. Durée de transmission de `texte.txt` (taille donnée en séance) à **300 bit/s** en 8N1

> 📌 La question 6 **confirme** l'hypothèse A7 : `n = 8 × (N + 7)`. Pour G3 : n = 8 × 71 = **568 bits**.
> 📌 La question 7 fixe la rapidité nominale : **300 bit/s** (Bell 103).

## Annexes A2 et A3 — Fiches de prédiction des modules 2 et 3
Hors périmètre du module 1, mais informatives sur la suite : durée d'un bit à 300 bauds et échantillons par bit **à 48 kHz**, bande occupée `B ≈ |f1 − f0| + 2R`, voie téléphonique 300–3 400 Hz, S/B en dB, propagation du son à 340 m/s, cycle ARQ (trame + ACK + basculement ≈ 0,5 s), capacité de Shannon, FSK à 4 fréquences.

## Annexe B — Journal de laboratoire (une page par séance)
Structure imposée : Séance n° / Date / Heure début-fin · Membres présents et rôle du jour · Objectifs · **Tableau de mesures** (Heure | Mesure | Conditions | **Valeur obtenue** | **Valeur prédite**) · Problèmes rencontrés (Problème | Cause identifiée | Solution apportée) · Captures et photos du montage (liste des fichiers dans `mesures/`) · Jalons validés + **visa de l'enseignant**.

> 📌 La colonne « Valeur prédite » à côté de « Valeur obtenue » confirme que la comparaison prédiction/mesure est notée.
> 📌 `mesures/` est un **dossier** de captures et de photos — d'où un conflit de nom à éviter (voir annexe E).

## Annexe C — Fiche de suivi des jalons
Reste dans le dossier du groupe, complétée par l'enseignant. **L'étudiant interrogé est désigné par l'enseignant.**

| Jalon | Contenu à démontrer |
|---|---|
| J1 | `CRC("123456789") = 0x29B1`, explication |
| J2 | Boucle locale sur fichier imposé, SHA-256 |
| J3 | Spectre FSK conforme, bande occupée |
| J4 | Compatibilité Bell 103 (référence + minimodem) |
| J5 | Message transmis par l'air |
| J6 | Retransmission ARQ provoquée |
| J7 | Transfert inter-groupes, SHA-256 |

**Barème par jalon :** A = réussi **et bien expliqué** · B = réussi, explication partielle · C = non réussi ou non expliqué.

> 📌 L'explication est notée au même rang que le résultat. Un code qui marche sans être compris plafonne à B.

## Annexe D — Déclaration d'usage de l'IA
En-tête : Groupe / Outils d'IA utilisés. Tableau à 4 colonnes : **Partie du projet | Question posée à l'IA (résumé) | Ce qui a été repris | Ce qui a été modifié ou vérifié, et comment**.

Puis, section **obligatoire** « Erreur de l'IA repérée et corrigée » : Description de l'erreur | Comment elle a été détectée (test, mesure, Audacity…) | Correction apportée.

Clôture : « Nous certifions l'exactitude de cette déclaration » + signatures des membres.

## Annexe E — Squelette de code : fonctions à compléter ★
> **Un squelette est fourni par l'enseignant.** Les étudiants écrivent le corps des fonctions marquées `# À COMPLÉTER`. Chacune **tient en 10 à 40 lignes** et doit pouvoir être expliquée ligne par ligne.

```python
# source.py ------------------------------------------------ Module 1
def lire_octets(chemin) -> bytes
def entropie(donnees: bytes) -> float              # À COMPLÉTER (bits/octet)
def compresser(donnees) -> bytes ; def decompresser(donnees) -> bytes
def construire_entete(nom, taille_orig, taille_tx, compression) -> bytes   # À COMPLÉTER

# crc.py
def crc16_ccitt(donnees: bytes, init=0xFFFF) -> int      # À COMPLÉTER, test : 0x29B1

# trame.py
def octet_vers_bits_8N1(o: int) -> list[int]        # À COMPLÉTER (LSB first)
def octet_vers_bits_8E2(o: int) -> list[int]        # À COMPLÉTER
def bits_8N1_vers_octets(bits) -> bytes             # À COMPLÉTER (recherche du start)
def construire_trame(adr, ctrl, donnees) -> bytes   # À COMPLÉTER
def bit_stuffing(bits) -> list[int] ; def bit_destuffing(bits) -> list[int]
def extraire_trames(bits) -> list[dict]             # À COMPLÉTER (fanions + CRC)

# modem_fsk.py --------------------------------------------- Module 2
def moduler(bits, f0, f1, R, fe=48000) -> np.ndarray     # À COMPLÉTER (phase continue)
def energie(fenetre, f, fe) -> float                     # À COMPLÉTER (corrélation)
def demoduler(signal, f0, f1, R, fe=48000) -> list[int]  # À COMPLÉTER (synchro + décision)
def ajouter_bruit(signal, sb_db) -> np.ndarray           # À COMPLÉTER

# arq.py --------------------------------------------------- Module 3
def envoyer_fichier(chemin, params) -> dict    # À COMPLÉTER (stop-and-wait, 3 s, 5 essais)
def recevoir_fichier(dossier, params) -> str   # À COMPLÉTER (ACK/NAK, doublons)

# fourni/ (déjà écrit par l'enseignant)
audio_io.jouer(signal), audio_io.enregistrer(duree), audio_io.lire_wav / ecrire_wav
mesures.bruit_blanc(duree), mesures.rapport_sb(bruit, signal), mesures.teb(emis, recus)
sequence_test.bits(n=10000, graine=2026)
```

> 📌 `fe = 48000` Hz, pas 44 100.
> 📌 `fourni/mesures.py` est un module **de l'enseignant** : interdiction d'appeler notre script de mesures `mesures.py`.
