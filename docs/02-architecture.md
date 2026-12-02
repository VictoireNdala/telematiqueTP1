# 02 — Architecture et choix techniques

> Statut : **proposition** — à valider par Vektor avant lancement de TASK-001.
> Une fois validé, ce document fait loi : Claude Code l'applique sans le rediscuter.

## 1. Principe directeur : trois couches, deux contrats

```
  ┌─────────────────────────────────────────────────────────────┐
  │ COUCHE 1 — CODAGE SOURCE          source.py                 │
  │ octets du fichier  ──────────────────────▶  octets à émettre │
  └─────────────────────────────────────────────────────────────┘
                              │  contrat n°1 : bytes
                              ▼
  ┌─────────────────────────────────────────────────────────────┐
  │ COUCHE 2 — TRAMAGE + CRC          trame.py / crc.py         │
  │ octets  ──▶  trames  ──▶  flot de bits                      │
  └─────────────────────────────────────────────────────────────┘
                              │  contrat n°2 : list[int] de 0/1
                              ▼
  ┌─────────────────────────────────────────────────────────────┐
  │ COUCHE 3 — MODULATION             (MODULE 2, pas encore)    │
  │ flot de bits  ──▶  signal FSK  ──▶  WAV / carte son         │
  └─────────────────────────────────────────────────────────────┘
```

**Le contrat n°2 est le point le plus important de toute l'architecture.** Le module 1 s'arrête au flot de bits ; le module 2 commencera exactement là. Si ce contrat est propre, la séance 2 consiste à écrire un nouveau fichier `fsk.py` **sans toucher une ligne** de `trame.py`. S'il est sale, la séance 2 recommence tout.

Concrètement : un flot de bits est une `list[int]` dont chaque élément vaut 0 ou 1. Pas de `bytes`, pas de chaîne `"0101"`, pas de `numpy` — à ce niveau on privilégie ce qui s'explique en une phrase à l'oral. La conversion vers `numpy` se fera côté module 2, où elle a un sens (traitement du signal).

## 2. Composants

| Fichier | Responsabilité | Entrées | Sorties |
|---|---|---|---|
| `config.py` | Paramètres du groupe, **seul endroit** où ils apparaissent | — | constantes |
| `crc.py` | CRC-16/CCITT-FALSE, calculé bit à bit | `bytes` | `int` sur 16 bits |
| `source.py` | Entropie, compression zlib, indicateurs Qc/ζc/Gc | `bytes`, chemin | `float`, `bytes`, `dict` |
| `trame.py` | 8N1, 8E2, TLM-HDLC, bit stuffing, en-tête, découpage | `bytes` | flots de bits, trames |
| `boucle.py` | Chaîne complète émetteur → récepteur, contrôle SHA-256 | chemin de fichier | fichier reconstitué + verdict |
| `mesures.py` | Produit les 3 tableaux de l'énoncé | fichiers de test | fichiers Markdown dans `resultats/` |
| `env_check.py` | Vérifie les paquets + joue la tonalité 1 kHz | — | rapport console + `tonalite_1khz.wav` |

## 3. Structure de fichiers cible

> Révisée le 2026-11-25 d'après l'**annexe E**. Les noms de fichiers et de fonctions du squelette de l'enseignant sont contraignants.

```
TP1/                                   ← dossier de travail (non remis)
├── docs/                              ← réflexion, non remis
├── instructions-code/                 ← briefs, non remis
└── modem_G3/                          ← ★ LE DOSSIER REMIS ET SAUVEGARDÉ
    ├── README.md
    ├── requirements.txt
    ├── config.py
    ├── source.py          ★ squelette : lire_octets, entropie, compresser,
    │                        decompresser, construire_entete
    ├── crc.py             ★ squelette : crc16_ccitt
    ├── trame.py           ★ squelette : octet_vers_bits_8N1/8E2,
    │                        bits_8N1_vers_octets, construire_trame,
    │                        bit_stuffing, bit_destuffing, extraire_trames
    ├── boucle.py            ajout : chaîne complète émetteur→récepteur + SHA-256
    ├── tableaux.py          ajout : produit les 3 tableaux de l'énoncé
    ├── env_check.py         ajout : vérification d'environnement + tonalité 1 kHz
    ├── fourni/              ⛔ modules de l'enseignant — NE JAMAIS MODIFIER
    │   ├── audio_io.py        jouer, enregistrer, lire_wav, ecrire_wav
    │   ├── mesures.py         bruit_blanc, rapport_sb, teb
    │   └── sequence_test.py   bits(n=10000, graine=2026)
    ├── tests/
    │   ├── lancer_tests.py
    │   ├── generer_fichiers.py
    │   ├── test_crc.py
    │   ├── test_source.py
    │   ├── test_trame.py
    │   ├── test_boucle.py
    │   └── fichiers/{texte.txt, image.png, aleatoire.bin}
    ├── mesures/            ← captures et photos du montage (annexe B)
    ├── resultats/          ← tableau1-entropie.md, tableau2-rendements.md, tableau3-erreurs.md
    └── journal/            ← journal-module1.md (annexe B), erreurs-ia.md (annexe D)
```

**Modules des séances suivantes**, à ne pas créer maintenant : `modem_fsk.py` (module 2), `arq.py` (module 3).

⚠️ **`tableaux.py` et non `mesures.py`** : `fourni/mesures.py` appartient à l'enseignant, et `mesures/` est le dossier de captures exigé par l'annexe B. Trois collisions évitées d'un seul renommage.

## 4. Interfaces figées

### 4.1 Fonctions imposées par l'annexe E — signatures intouchables

Claude Code les implémente **au caractère près**. Un renommage, même pour faire plus propre, est un écart à remonter, pas à décider.

```python
# ── crc.py ───────────────────────────────────────────────────
def crc16_ccitt(donnees: bytes, init=0xFFFF) -> int: ...

# ── source.py ────────────────────────────────────────────────
def lire_octets(chemin) -> bytes: ...
def entropie(donnees: bytes) -> float: ...                 # bits/octet
def compresser(donnees) -> bytes: ...                      # zlib, SANS décision
def decompresser(donnees) -> bytes: ...
def construire_entete(nom, taille_orig, taille_tx, compression) -> bytes: ...

# ── trame.py ─────────────────────────────────────────────────
def octet_vers_bits_8N1(o: int) -> list[int]: ...          # LSB d'abord
def octet_vers_bits_8E2(o: int) -> list[int]: ...          # + parité paire + 2 stop
def bits_8N1_vers_octets(bits) -> bytes: ...               # avec recherche du bit de start
def construire_trame(adr, ctrl, donnees) -> bytes: ...     # Adr|Ctrl|Long|Données|CRC(2), SANS fanions
def bit_stuffing(bits) -> list[int]: ...
def bit_destuffing(bits) -> list[int]: ...
def extraire_trames(bits) -> list[dict]: ...               # fanions + CRC
```

### 4.2 Forme imposée du dictionnaire de `extraire_trames`

L'annexe dit `list[dict]` sans préciser les clés. Clés retenues, à respecter partout :

```python
{
  "adresse":  int,          # octet d'adresse
  "controle": int,          # octet de contrôle
  "longueur": int,          # champ longueur annoncé
  "donnees":  bytes,        # charge utile
  "crc":      int,          # CRC lu dans la trame
  "crc_ok":   bool,         # ★ True si le CRC est correct
  "erreur":   str | None,   # "crc", "destuffing", "longueur", "tronquee" ou None
}
```

**Une trame rejetée reste dans la liste**, avec `crc_ok = False` et un motif dans `erreur`. Conséquence directe : les mesures d'erreurs du tableau 3 comptent les `crc_ok == False` **du vrai récepteur**, celui de la démo. Aucun second parseur, donc aucun chiffre qui ne mesurerait pas le code réellement utilisé.

### 4.3 Ajouts hors squelette — permis, mais clairement marqués

Chacun porte en tête de docstring la mention `# AJOUT hors squelette annexe E`.

```python
# ── crc.py ───────────────────────────────────────────────────
def crc16_octets(donnees: bytes) -> bytes: ...             # 2 octets, POIDS FORT D'ABORD

# ── source.py ────────────────────────────────────────────────
def lire_entete(donnees: bytes) -> dict: ...               # symétrique de construire_entete
def statistiques(chemin: str) -> dict: ...                 # alimente le tableau 1

# ── trame.py ─────────────────────────────────────────────────
def octets_vers_bits(donnees: bytes) -> list[int]: ...     # enveloppe LSB d'abord
def bits_vers_octets(bits: list[int]) -> bytes: ...
def encoder_8n1(donnees: bytes) -> list[int]: ...          # enveloppe de octet_vers_bits_8N1
def encoder_8e2(donnees: bytes) -> list[int]: ...
def emettre_trame(trame: bytes) -> list[int]: ...          # fanion + stuffing + fanion
def octet_controle(sequence: int, derniere: bool, supervision: bool = False) -> int: ...
def decouper(charge: bytes, n: int) -> list[bytes]: ...
```

### 4.4 Où vit la décision de compresser

`compresser()` ne décide rien — sa signature imposée ne renvoie pas de drapeau. La règle conditionnelle vit **une couche au-dessus**, dans `boucle.py` :

```
donnees   = lire_octets(chemin)
comprime  = compresser(donnees)
si len(comprime) < len(donnees) :  charge, compression = comprime, 1
sinon                           :  charge, compression = donnees,  0
entete    = construire_entete(nom, len(donnees), len(charge), compression)
```

C'est exactement pourquoi `construire_entete` reçoit `compression` en paramètre au lieu de le deviner : l'enseignant a prévu que la décision soit prise par l'appelant. Le squelette était cohérent, mon architecture initiale ne l'était pas.

### 4.5 `config.py` — valeurs corrigées

```python
GROUPE      = 3
ADRESSE     = 0x13
F0          = 2900       # Hz — bit « 0 »  (module 2)
F1          = 3100       # Hz — bit « 1 »  (module 2)
N_DONNEES   = 64         # octets de données par trame
FANION      = 0x7E
CRC_POLY    = 0x1021
CRC_INIT    = 0xFFFF
NOM_MAX     = 18         # caractères du nom de fichier dans l'en-tête
FE          = 48000      # Hz — fréquence d'échantillonnage (annexe E)
R           = 300        # bauds — rapidité nominale (annexe A1 q7, Bell 103)
```

### 4.6 Contrainte de longueur

Annexe E : **chaque fonction tient en 10 à 40 lignes** et doit pouvoir être expliquée ligne par ligne. Au-delà de 40 lignes, découper. En dessous de 10, c'est bien aussi — la borne basse décrit l'attendu, pas un minimum à atteindre.

## 5. Format de la trame d'en-tête (32 octets exactement)

| Offset | Taille | Champ | Encodage |
|---|---|---|---|
| 0 | 4 | Magie | ASCII `"TLM1"` |
| 4 | 1 | Compression | `0` = brut, `1` = zlib |
| 5 | 4 | Taille originale | uint32 big-endian |
| 9 | 4 | Taille transmise | uint32 big-endian |
| 13 | 1 | Longueur du nom | uint8, ≤ 18 |
| 14 | 18 | Nom du fichier | ASCII, complété par des `0x00` |
| | **32** | | |

Un nom de plus de 18 caractères déclenche une **erreur explicite**, pas une troncature silencieuse : mieux vaut un message clair pendant la démo qu'un fichier reçu mal nommé.

## 6. Choix techniques et justification

| Choix | Alternative écartée | Pourquoi |
|---|---|---|
| CRC bit à bit, boucle sur 8 tours | Table de 256 entrées précalculée | On doit expliquer le polynôme à l'oral (jalon J1). La boucle *est* la définition mathématique ; la table en est une optimisation opaque. |
| Flot de bits en `list[int]` | `numpy.uint8`, `bytearray`, chaîne `"0101"` | Explicable en une phrase, débogable en l'affichant, suffisant pour la taille des fichiers du TP. |
| Trame construite en `bytes` **séparément** de son émission en bits | Une seule fonction octets → bits avec fanions | Permet de tester le CRC et la structure sans le stuffing, et le stuffing sans le CRC. Deux bugs qui ne se masquent plus. |
| **Un seul** récepteur `extraire_trames`, utilisé par la boucle locale **et** par les mesures d'erreurs | Un parseur « normal » + un parseur « pour les mesures » | Si les mesures passent par un autre code, elles ne mesurent pas le vrai récepteur. Le chiffre perdrait toute valeur. |
| Rendement « mesuré » obtenu en **comptant** les bits réellement produits | Réappliquer la formule théorique | Sinon la colonne « mesuré » est une copie de la colonne « théorique » : mesure circulaire, zéro valeur scientifique. C'est précisément l'écart entre les deux colonnes que l'enseignant veut voir. |
| Injection d'erreurs confinée dans `mesures.py` | Paramètre `p` dans `trame.py` | `trame.py` doit rester un module de protocole propre, sans code de test qui pourrait fausser la démo. |
| Compression conditionnelle | Compression toujours active | Sur `aleatoire.bin`, zlib **grossit** le fichier. Envoyer plus gros que l'original serait absurde — et le drapeau de compression de l'en-tête n'aurait aucune raison d'exister. |
| `zlib` (DEFLATE) | Implémenter Huffman/LZ77 à la main | L'énoncé dit « compression zlib » explicitement. L'interdiction porte sur les bibliothèques de **modem**, pas de compression. |

## 7. Risques techniques

| Risque | Impact | Parade |
|---|---|---|
| `sounddevice` ne s'installe pas sur Windows (PortAudio) | Test audio bloqué | `env_check.py` écrit aussi `tonalite_1khz.wav` : on l'ouvre dans Audacity. L'installation audio n'est pas sur le chemin critique du module 1 — aucune autre étape n'a besoin du son. |
| Destuffing désynchronisé par une erreur injectée | Plantage pendant une mesure | `extraire_trames` ne lève **jamais** d'exception sur un flot corrompu : elle compte et continue. Un flot bruité est une entrée normale, pas un cas d'erreur. |
| Un fanion apparaît dans les données après inversion de bits | Trame coupée en deux, résultats faussés | Comportement attendu et à **documenter** dans le journal : c'est une des limites réelles du tramage par fanion. Compté comme trame rejetée. |
| Confusion entre l'ordre MSB du CRC et l'ordre LSB de la ligne | CRC correct en test unitaire, boucle locale cassée | Nommage explicite (`octets_vers_bits` dit « LSB d'abord » dans sa docstring), plus un test croisé dédié dans `test_trame.py`. |
| Fichier de test `image.png` introuvable | Tableau 1 incomplet | `mesures.py` génère les 3 fichiers de test s'ils sont absents, de façon déterministe (graine fixée) pour que les chiffres soient reproductibles. |
| Code devenu trop malin pour être expliqué | Sanction à l'oral | Critère d'acceptation présent dans **chaque** brief : relecture par Vektor, et réécriture si une partie est opaque. |
