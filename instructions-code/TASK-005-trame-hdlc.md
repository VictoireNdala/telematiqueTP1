# TASK-005 — `trame.py` : bit stuffing et trames TLM-HDLC

## Objectif
Construire, émettre et extraire les trames TLM-HDLC : transparence par bit stuffing, CRC intégré, et un récepteur qui **ne plante jamais** sur un flot corrompu.

## Contexte à lire d'abord
- `docs/00-enonce.md` — §« Étape 3a » (cahier des charges de la trame), §« Étape 3b » (stuffing)
- `docs/01-analyse.md` — **§10** (le décompte des 7 octets de service) et §5 **A5**
- `docs/02-architecture.md` — §4.1, **§4.2** (forme du dictionnaire) et §4.3

## Prérequis
TASK-002 (`crc.py`) et TASK-004 (conversions de bits) terminées.

## Périmètre
**À faire :** la partie TLM-HDLC de `trame.py`, et compléter `tests/test_trame.py`.

**À ne pas faire :** pas de découpage de fichier ni d'octet de contrôle construit (TASK-006), pas de chaîne complète (TASK-007), aucune injection d'erreurs dans `trame.py` (elle vit dans `tableaux.py`, TASK-008).

## Spécification détaillée

### Signatures imposées — annexe E
```python
def bit_stuffing(bits) -> list[int]
def bit_destuffing(bits) -> list[int]
def construire_trame(adr, ctrl, donnees) -> bytes     # SANS les fanions
def extraire_trames(bits) -> list[dict]
```

### Ajout hors squelette
```python
def emettre_trame(trame: bytes) -> list[int]   # fanion + stuffing + fanion
```

### Structure de la trame (diapositive 9)
```
┌────────┬─────────┬──────────┬──────────┬──────────────┬────────┬────────┐
│ Fanion │ Adresse │ Contrôle │ Longueur │   Données    │ CRC-16 │ Fanion │
│  0x7E  │   1 o   │   1 o    │   1 o    │  N' ≤ 64 o   │  2 o   │  0x7E  │
└────────┴─────────┴──────────┴──────────┴──────────────┴────────┴────────┘
         └──────────── couvert par le CRC ──────────────┘
```
**7 octets de service, fanions compris** — ce décompte vient de l'annexe A1 q4 et il est vérifié : pour G3, 1+1+1+64+2 = 69 octets + 2 fanions = 71 = `N + 7`, soit 568 bits.

### `construire_trame(adr, ctrl, donnees) -> bytes`
Renvoie `adresse | contrôle | longueur | données | CRC(2 octets, poids fort d'abord)`, **sans fanions**. `longueur = len(donnees)`, qui doit être ≤ `config.N_DONNEES` — sinon `ValueError` explicite. Le CRC est calculé par `crc.crc16_ccitt` sur `adresse → données` inclus, jamais sur les fanions.

Longueur du résultat : `5 + len(donnees)` octets.

### `bit_stuffing(bits)`
Après **cinq `1` consécutifs**, insérer un `0`, puis remettre le compteur à zéro. Vecteur de test **donné par l'énoncé** :
```
bit_stuffing([0,1,1,1,1,1,1,0,1]) == [0,1,1,1,1,1,0,1,0,1]
```
Propriété garantie : après stuffing, la séquence `111111` (six `1`) n'apparaît **jamais**. C'est ce qui fait que `01111110` ne peut être qu'un fanion.

### `bit_destuffing(bits)`
Après cinq `1` consécutifs, retirer le bit suivant **s'il vaut 0**. S'il vaut `1`, c'est que le flot contient six `1` d'affilée : impossible à l'intérieur d'une trame correcte. Signaler l'anomalie à l'appelant (valeur de retour partielle + indicateur, ou exception interceptée par `extraire_trames`) — mais **jamais** planter en remontant jusqu'à l'utilisateur.

### `emettre_trame(trame) -> list[int]`
```
fanion + bit_stuffing(octets_vers_bits(trame)) + fanion
```
Les bits du fanion : `0x7E` émis LSB d'abord donne `[0,1,1,1,1,1,1,0]`. Curiosité à noter dans le code : `0x7E` donne la même séquence en LSB ou en MSB d'abord — c'est précisément pour cela que HDLC a choisi cette valeur de fanion, elle supprime toute ambiguïté d'ordre.

Les fanions ne sont **jamais** stuffés : seul le contenu entre eux l'est.

### `extraire_trames(bits) -> list[dict]`
Algorithme :
1. Repérer toutes les occurrences du motif `[0,1,1,1,1,1,1,0]` dans le flot
2. Pour chaque segment entre deux fanions consécutifs : si le segment est **vide**, l'ignorer sans rien signaler (c'est le cas normal entre le fanion fermant d'une trame et le fanion ouvrant de la suivante)
3. Destuffer le segment, le convertir en octets
4. Vérifier : au moins 5 octets, nombre de bits multiple de 8, champ longueur cohérent avec la taille réelle des données
5. Vérifier le CRC. **Utiliser la propriété d'auto-vérification** : `crc.crc16_ccitt(trame_complete) == 0`, où `trame_complete` inclut les 2 octets de CRC. Pas besoin de séparer le CRC du message.
6. Produire un dictionnaire par segment non vide

Forme du dictionnaire, à respecter exactement :
```python
{
  "adresse": int, "controle": int, "longueur": int,
  "donnees": bytes, "crc": int,
  "crc_ok": bool,
  "erreur": None | "crc" | "destuffing" | "longueur" | "tronquee",
}
```

**Contrainte absolue : cette fonction ne lève jamais d'exception.** Un flot bruité est une entrée normale, pas un cas d'erreur — c'est elle qui servira aux mesures du tableau 3. Entrées à encaisser sans broncher : flot vide, aucun fanion, un seul fanion, nombre de bits non multiple de 8, champ longueur absurde, six `1` consécutifs, bits entièrement aléatoires.

**Les trames rejetées restent dans la liste**, avec `crc_ok = False` et un motif dans `erreur`. C'est ce qui permet à `tableaux.py` de compter les rejets du **vrai** récepteur, sans écrire un second parseur.

### `tests/test_trame.py` — partie TLM-HDLC
| # | Test | Attendu |
|---|---|---|
| 15 | `bit_stuffing([0,1,1,1,1,1,1,0,1])` | `[0,1,1,1,1,1,0,1,0,1]` — vecteur de l'énoncé |
| 16 | `bit_stuffing([1]*20)` | aucune suite de six `1`, insertions aux bons endroits |
| 17 | Aller-retour sur 1 000 flots aléatoires (graine fixée) | `bit_destuffing(bit_stuffing(b)) == b` |
| 18 | Après stuffing, sur 1 000 flots | jamais six `1` consécutifs |
| 19 | `len(construire_trame(0x13, 0x00, b"x"*64))` | `69` |
| 20 | Auto-vérification | `crc16_ccitt(construire_trame(...)) == 0` |
| 21 | Données de 65 octets | lève `ValueError` |
| 22 | `extraire_trames(emettre_trame(t))` | 1 dict, `crc_ok=True`, `donnees` et `adresse` conformes |
| 23 | 10 trames émises bout à bout | 10 dicts, tous `crc_ok=True`, aucun segment vide signalé |
| 24 | Taille d'une trame G3 émise | `568` bits si aucun stuffing n'a eu lieu |
| 25 | 1 bit inversé dans le contenu | `crc_ok=False`, `erreur="crc"`, **aucune exception** |
| 26 | 1 bit inversé dans un fanion | la trame disparaît ou est signalée, **aucune exception** |
| 27 | `extraire_trames([])` | `[]` |
| 28 | 10 000 bits aléatoires | **aucune exception**, résultat quelconque accepté |
| 29 | Flot de longueur non multiple de 8 entre fanions | `erreur` renseignée, aucune exception |
| 30 | Données contenant `0xFF` en rafale (force le stuffing) | aller-retour exact, et trame émise **plus longue** que 568 bits |

## Fichiers concernés
| Fichier | Action |
|---|---|
| `modem_G3/trame.py` | compléter |
| `modem_G3/tests/test_trame.py` | compléter |

## Critères d'acceptation
- [ ] Les 4 signatures de l'annexe E sont respectées au caractère près
- [ ] Les deux vecteurs de l'énoncé passent (stuffing, et taille de trame 568 bits)
- [ ] Les tests 15 à 30 passent
- [ ] `extraire_trames` ne lève **jamais** d'exception, y compris sur 10 000 bits aléatoires
- [ ] Le CRC est vérifié par la propriété `== 0`, pas par extraction et comparaison
- [ ] Chaque fonction tient en 10 à 40 lignes
- [ ] Vektor peut expliquer pourquoi le stuffing rend `01111110` non ambigu

## Commande de vérification
```bash
cd modem_G3 && python tests/test_trame.py
```

---
## Compte rendu (rempli par Claude Code)
**État :** ✅ terminé (2026-11-25)

**Fait :**
- `trame.py`, partie 2 : les 4 fonctions de l'annexe E, avec leurs signatures exactes.
  - `construire_trame` : `ValueError` au-delà de N octets ; CRC poids fort d'abord, résultat de `5 + len(donnees)` octets.
  - `bit_stuffing` et `bit_destuffing` : `bit_destuffing` lève `ValueError` s'il trouve six `1` d'affilée.
  - `extraire_trames` ne lève jamais d'exception. Elle découpe aux fanions, ignore les segments vides, et vérifie destuffing, taille, longueur puis CRC. Le CRC est contrôlé par la propriété `crc16_ccitt(trame entière) == 0`.
- Ajouts marqués AJOUT :
  - `emettre_trame`, qui encadre la trame de deux fanions ;
  - la constante `FLAG_BITS`, calculée depuis `config.FANION`, avec un commentaire : 0x7E se lit pareil en LSB et en MSB ;
  - deux outils internes, `_positions_fanions` et `_analyser_segment`.
- `tests/test_trame.py` : les tests 15 à 30 passent, avec ceux de TASK-004. Le lanceur annonce 3/3.
- Les deux vecteurs de l'énoncé sont vérifiés : stuffing `011111101 → 0111110101` et trame G3 pleine sans stuffing = **568 bits**.
- Contrôles supplémentaires faits à la main :
  - **Fanion ouvrant abîmé** : la trame disparaît, la liste est vide.
  - **Fanion fermant abîmé, suivi d'une autre trame** : la trame abîmée est rejetée avec `erreur="longueur"`, et la trame suivante est reçue `crc_ok=True`.

**Fichiers créés / modifiés :** `modem_G3/trame.py` (complété), `modem_G3/tests/test_trame.py` (complété), `docs/04-decisions.md` (4 lignes).

**Écarts par rapport au brief :** aucun. Les détails que le brief laissait ouverts sont tranchés dans `04-decisions.md` :
- comment signaler l'erreur de destuffing ;
- quel motif d'erreur pour un nombre de bits non multiple de 8 (`tronquee`) ;
- la valeur des champs illisibles (`0` ou `b""`) ;
- les outils internes.

En plus du brief, `_analyser_segment` rejette pour `"longueur"` un champ longueur supérieur à N.

**Blocages :** aucun.
