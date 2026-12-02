# TASK-004 — `trame.py` : transmission asynchrone 8N1 et 8E2

## Objectif
Coder et décoder les formats asynchrones de l'énoncé, bit par bit, avec recherche du bit de start côté réception.

## Contexte à lire d'abord
- `docs/00-enonce.md` — §« Étape 3b » (le schéma du « A » en 8N1) et **annexe E**
- `docs/02-architecture.md` — §4.1, §4.3

## Périmètre
**À faire :** la partie asynchrone de `trame.py` et `tests/test_trame.py` (partie asynchrone uniquement — TASK-005 complétera le même fichier de tests).

**À ne pas faire :** aucun fanion, aucun CRC, aucun stuffing. Cette tâche ignore complètement TLM-HDLC.

## Spécification détaillée

### Signatures imposées — annexe E
```python
def octet_vers_bits_8N1(o: int) -> list[int]     # LSB d'abord
def octet_vers_bits_8E2(o: int) -> list[int]
def bits_8N1_vers_octets(bits) -> bytes          # avec recherche du start
```

### Ajouts hors squelette — docstring préfixée `# AJOUT hors squelette annexe E`
```python
def octets_vers_bits(donnees: bytes) -> list[int]    # LSB d'abord, sans start/stop
def bits_vers_octets(bits: list[int]) -> bytes
def encoder_8n1(donnees: bytes) -> list[int]         # enveloppe de octet_vers_bits_8N1
def encoder_8e2(donnees: bytes) -> list[int]
def bits_8E2_vers_octets(bits) -> bytes              # pour tester l'aller-retour et la parité
```

### Formats

**8N1 — 10 bits par octet**
```
[0] + 8 bits de données LSB d'abord + [1]
 ↑                                     ↑
start                                 stop
```
Vecteur de test **donné par l'énoncé** — la lettre « A » (`0x41`) :
```
octet_vers_bits_8N1(0x41) == [0, 1,0,0,0,0,0,1,0, 1]
```
Vérification : `0x41` = `0b01000001`, donc en LSB d'abord : 1,0,0,0,0,0,1,0. Encadré du start `0` et du stop `1`, on retrouve exactement le schéma de la diapositive 10.

**8E2 — 12 bits par octet**
```
[0] + 8 bits de données LSB d'abord + [parité paire] + [1, 1]
```
**Parité paire** : le bit de parité vaut 1 si le nombre de bits à 1 dans les 8 bits de données est **impair**, de sorte que le total (données + parité) soit pair. Autrement dit : parité = XOR des 8 bits de données.
- `0x41` a deux bits à 1 → nombre pair → bit de parité = **0**
- `0x01` a un bit à 1 → nombre impair → bit de parité = **1**

**Rendements** (à retrouver par comptage, pas par la formule) : 8N1 = 8/10 = **80 %** · 8E2 = 8/12 = **66,67 %**

### `bits_8N1_vers_octets` — la recherche du start
L'annexe E précise « recherche du start », ce n'est pas optionnel. La ligne au repos est à **1**. Algorithme :

1. Avancer tant qu'on lit des `1` (ligne au repos)
2. Au premier `0` rencontré : c'est un bit de start. Lire les **8 bits suivants** comme données, LSB d'abord
3. Lire le bit suivant : il doit valoir `1` (stop). Sinon → **erreur de format** : ignorer cet octet et reprendre la recherche **au bit suivant le start présumé** (ne pas sauter 10 bits en aveugle, sinon on ne resynchronise jamais)
4. S'il reste moins de 9 bits après un start : arrêter, l'octet est tronqué

La fonction renvoie `bytes` — donc pas de statistiques d'erreur. Les octets mal formés sont ignorés silencieusement ; la docstring doit le dire explicitement.

`bits_8E2_vers_octets` suit la même logique, plus la vérification de parité : si la parité est fausse, l'octet est ignoré. Cela permet un test intéressant — la parité détecte **toutes** les erreurs de 1 bit mais aucune erreur de 2 bits, ce qui contraste avec le CRC-16 et fait un bon point de journal.

### `tests/test_trame.py` — partie asynchrone
| # | Test | Attendu |
|---|---|---|
| 1 | `octet_vers_bits_8N1(0x41)` | `[0,1,0,0,0,0,0,1,0,1]` — vecteur de l'énoncé |
| 2 | `len(octet_vers_bits_8N1(o))` pour les 256 valeurs | toujours `10` |
| 3 | `len(octet_vers_bits_8E2(o))` pour les 256 valeurs | toujours `12` |
| 4 | Parité de `0x41` | bit de parité = `0` |
| 5 | Parité de `0x01` | bit de parité = `1` |
| 6 | Parité paire vérifiée sur les 256 valeurs | somme des 9 bits (données + parité) toujours paire |
| 7 | Aller-retour 8N1 sur les 256 valeurs | `bits_8N1_vers_octets(octet_vers_bits_8N1(o)) == bytes([o])` |
| 8 | Aller-retour 8N1 sur les 3 fichiers de test | identique à l'original |
| 9 | Aller-retour 8E2 sur les 3 fichiers de test | identique à l'original |
| 10 | Bits de repos en tête : `[1,1,1,1] + encoder_8n1(b"OK")` | décodé → `b"OK"` |
| 11 | Rendement par comptage | `len(encoder_8n1(d)) == 10*len(d)` et `len(encoder_8e2(d)) == 12*len(d)` |
| 12 | Aller-retour `octets_vers_bits` / `bits_vers_octets` | identique, sur les 3 fichiers |
| 13 | Parité fautive : inverser 1 bit de données en 8E2 | l'octet est ignoré (parité détectée) |
| 14 | Flot vide | `bits_8N1_vers_octets([]) == b""` |

## Fichiers concernés
| Fichier | Action |
|---|---|
| `modem_G3/trame.py` | créer (partie asynchrone) |
| `modem_G3/tests/test_trame.py` | créer (partie asynchrone) |

## Critères d'acceptation
- [ ] Les 3 signatures de l'annexe E sont respectées au caractère près
- [ ] Le vecteur `0x41` de l'énoncé passe
- [ ] Les 14 tests passent
- [ ] La recherche du start resynchronise bit à bit, pas par sauts de 10
- [ ] Chaque fonction tient en 10 à 40 lignes
- [ ] Vektor peut expliquer pourquoi la ligne au repos est à 1

## Commande de vérification
```bash
cd modem_G3 && python tests/test_trame.py
```

---
## Compte rendu (rempli par Claude Code)
**État :** ✅ terminé (2026-11-25)

**Fait :**
- `trame.py`, partie 1 : les 3 fonctions de l'annexe E, avec leurs signatures exactes : `octet_vers_bits_8N1`, `octet_vers_bits_8E2` (parité = XOR des 8 bits) et `bits_8N1_vers_octets`.
- Ajouts marqués `# AJOUT hors squelette annexe E` : `octets_vers_bits`, `bits_vers_octets`, `encoder_8n1`, `encoder_8e2` et `bits_8E2_vers_octets`.
- La recherche du start se resynchronise **bit à bit** : sur un faux start, ou une parité ou un stop faux en 8E2, on avance de 1 bit, jamais de 10. Les octets mal formés sont ignorés en silence, et la docstring le dit.
- La docstring du module explique pourquoi la ligne au repos est à 1.
- `tests/test_trame.py`, partie asynchrone : les 14 tests passent, y compris le vecteur `0x41` de l'énoncé et le comptage 10/12 bits par octet sur les 3 fichiers.
- Ajout au test 13 : les 256 × 8 erreurs de 1 bit sont toutes détectées par la parité, et une erreur de 2 bits **ne l'est pas** (l'octet faux est accepté). C'est le contraste avec le CRC-16 pour le journal.

**Fichiers créés / modifiés :** `modem_G3/trame.py` (créé), `modem_G3/tests/test_trame.py` (créé).

**Écarts par rapport au brief :** aucun sur le fond. Les 14 tests sont regroupés en 4 fonctions, avec un message d'échec par vérification.

**Blocages :** aucun.
