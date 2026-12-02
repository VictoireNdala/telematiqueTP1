# TASK-002 — `crc.py` : CRC-16/CCITT bit à bit

> **Révisé le 2026-11-25** après réception de l'annexe E : la fonction s'appelle `crc16_ccitt` et prend `init` en paramètre.

## Objectif
Implémenter le CRC-16 imposé par l'énoncé, bit à bit, et le prouver par une batterie de tests — dont la valeur de contrôle `0x29B1` du **jalon J1**.

## Contexte à lire d'abord
- `docs/00-enonce.md` — **annexe E** (signature imposée) et **annexe C** (barème du jalon J1)
- `docs/01-analyse.md` — §5 **A1** (le piège des deux ordres de bits) et **A2** (ordre des octets)
- `docs/02-architecture.md` — §4.1 et §4.3

## Périmètre
**À faire :** `crc.py` et `tests/test_crc.py`.

**À ne pas faire :**
- Pas de table de 256 entrées précalculée, même en complément
- Pas de `binascii.crc_hqx`, `crcmod`, `zlib.crc32` ni aucune bibliothèque de CRC
- Aucun code de tramage : le CRC ne connaît pas les fanions

## Spécification détaillée

### Signature imposée — annexe E
```python
def crc16_ccitt(donnees: bytes, init=0xFFFF) -> int
```
`init` est un **paramètre avec valeur par défaut**, pas une constante cachée. Sa valeur par défaut est lue depuis `config.CRC_INIT`. Le polynôme vient de `config.CRC_POLY`.

### Ajout hors squelette
```python
def crc16_octets(donnees: bytes) -> bytes   # 2 octets, POIDS FORT D'ABORD
```
Docstring commençant par `# AJOUT hors squelette annexe E`.

### Variante exacte — ne pas improviser
| Paramètre | Valeur |
|---|---|
| Polynôme | `0x1021` soit x¹⁶ + x¹² + x⁵ + 1 |
| Valeur initiale | `0xFFFF` |
| Réflexion (entrée et sortie) | **aucune** — parcours bit de poids **fort** d'abord |
| XOR final | `0x0000` |
| Valeur de contrôle | `crc16_ccitt(b"123456789") == 0x29B1` |

> ⚠️ **Le piège central du TP.** L'énoncé dit aussi que les octets sont émis bit de poids **faible** d'abord sur la ligne. Deux ordres différents coexistent : le calcul du CRC va MSB d'abord, l'émission (TASK-004) va LSB d'abord. Un commentaire explicite doit le dire dans `crc.py` — c'est précisément ce que l'enseignant vérifie au jalon J1.

### Algorithme attendu
```
crc ← init
pour chaque octet :
    crc ← crc XOR (octet décalé de 8 bits à gauche)
    répéter 8 fois :
        si le bit 15 de crc vaut 1 : crc ← (crc << 1) XOR CRC_POLY
        sinon                      : crc ←  crc << 1
        garder crc sur 16 bits
renvoyer crc
```

### Docstrings — contenu obligatoire
En français, en phrases courtes. Ce sont les réponses attendues à l'oral, elles doivent être **dans le fichier** :
- Le polynôme `0x1021` et son écriture algébrique x¹⁶ + x¹² + x⁵ + 1
- **Pourquoi l'initialisation à `0xFFFF` et non `0x0000`** : avec une init nulle, un message de zéros donnerait un CRC nul, et des zéros ajoutés ou perdus en tête passeraient inaperçus
- **Pourquoi le poids fort d'abord pour les 2 octets émis** : parce qu'alors `crc16_ccitt(trame + crc16_octets(trame)) == 0x0000`, donc le récepteur recalcule le CRC sur la trame entière, CRC inclus, et teste simplement `== 0`. Vérifié : avec l'ordre inverse on obtient `0xBB6A`.
- **Ce que le CRC-16 détecte** (réponse à l'annexe A1 question 5) : toutes les erreurs simples, toutes les doubles, tous les paquets d'erreurs de 16 bits ou moins ; au-delà, il laisse passer environ 1 trame erronée sur 2¹⁶

### `tests/test_crc.py`
| # | Test | Attendu |
|---|---|---|
| 1 | `crc16_ccitt(b"123456789")` | `0x29B1` — **jalon J1** |
| 2 | `crc16_ccitt(b"")` | `0xFFFF` |
| 3 | `crc16_ccitt(b"123456789", init=0x0000)` | ≠ `0x29B1` — prouve que `init` est bien pris en compte |
| 4 | `crc16_octets(b"123456789")` | `b"\x29\xb1"`, longueur 2 |
| 5 | Auto-vérification : `crc16_ccitt(m + crc16_octets(m)) == 0` | vrai pour ≥ 4 messages, dont un vide et une trame G3 de 67 octets |
| 6 | **Toutes** les erreurs de 1 bit sur une trame G3 (67 octets couverts = 536 positions) | 536 / 536 détectées |
| 7 | **Toutes** les erreurs de 2 bits sur un message de 8 octets (2 016 paires) | 2 016 / 2 016 détectées |
| 8 | Paquets d'erreurs contigus de longueur 1 à 16, à ≥ 5 décalages | toutes détectées |
| 9 | `crc16_ccitt(b"AB") != crc16_ccitt(b"BA")` | vrai — sensibilité à l'ordre |

Test 7 sur 8 octets et non sur la trame complète : le balayage exhaustif des 143 380 paires d'une trame de 568 bits a été fait une fois hors tests (100 % détectées, consigné dans `docs/01-analyse.md`) ; le refaire à chaque exécution rendrait la suite trop lente.

Chaque échec affiche une ligne lisible : valeur attendue, valeur obtenue.

## Fichiers concernés
| Fichier | Action |
|---|---|
| `modem_G3/crc.py` | créer |
| `modem_G3/tests/test_crc.py` | créer |

## Critères d'acceptation
- [ ] La fonction s'appelle **exactement** `crc16_ccitt(donnees, init=0xFFFF)`
- [ ] `crc16_ccitt(b"123456789") == 0x29B1`
- [ ] Les 9 tests passent
- [ ] Aucune bibliothèque de CRC, aucune table précalculée
- [ ] Les quatre explications obligatoires figurent dans les docstrings
- [ ] Chaque fonction tient en 10 à 40 lignes
- [ ] Vektor peut expliquer la boucle sur 8 tours ligne par ligne

## Commande de vérification
```bash
cd modem_G3 && python tests/test_crc.py && python -c "import crc; print(hex(crc.crc16_ccitt(b'123456789')))"
```

---
## Compte rendu (rempli par Claude Code)
**État :** ✅ terminé (2026-11-25)

**Fait :**
- `crc16_ccitt(donnees, init=...)` : boucle bit à bit sur 8 tours, MSB d'abord, polynôme `config.CRC_POLY`, masque 16 bits. Pas de table, aucune bibliothèque de CRC.
- `crc16_octets(donnees)`, marqué `# AJOUT hors squelette annexe E` : renvoie 2 octets, poids fort d'abord.
- Les quatre explications obligatoires sont dans les docstrings : polynôme et écriture algébrique, pourquoi `init = 0xFFFF`, pourquoi le poids fort d'abord, ce que détecte le CRC-16. S'y ajoute l'avertissement sur les deux ordres de bits (calcul MSB d'abord, émission LSB d'abord).
- `tests/test_crc.py` : les 9 tests du brief passent.
  - J1 : `0x29B1`.
  - Message vide : `0xFFFF`.
  - `init=0` : résultat différent de `0x29B1`.
  - `crc16_octets` donne `b")±"`.
  - Auto-vérification sur 5 messages, dont un vide et une trame G3 de 67 octets.
  - Erreurs simples : 536/536 détectées.
  - Erreurs doubles : 2 016/2 016 détectées.
  - Paquets de 1 à 16 bits à 6 décalages : tous détectés.
  - `AB` et `BA` donnent des CRC différents.
- Commande de vérification exécutée : elle affiche `0x29b1`.

**Fichiers créés / modifiés :** `modem_G3/crc.py`, `modem_G3/tests/test_crc.py`.

**Écarts par rapport au brief :**
- **Valeur par défaut de `init`.** Le brief dit d'un côté « valeur par défaut lue depuis `config.CRC_INIT` », de l'autre « s'appelle exactement `crc16_ccitt(donnees, init=0xFFFF)` ». J'ai suivi la consigne explicite : le code est écrit `init=config.CRC_INIT`, qui vaut 0xFFFF. Nom, paramètres et valeur par défaut sont identiques à l'annexe E. Seule l'écriture du défaut dans le source diffère. Si l'enseignant veut lire `0xFFFF` littéralement, il suffit de changer ce mot.
- **Valeur `0xBB6A`.** Elle dépend du message : je trouve `0x1B5F` sur la trame de test et `0x93F3` sur `b"123456789"`. La docstring le dit, pour ne pas laisser croire que c'est une constante.
- **Tests 1 à 4 et 9.** Ils sont regroupés dans une seule fonction de test, `test_valeurs_de_reference`, pour garder le fichier court. Chaque vérification a son propre message d'échec.

**Blocages :** aucun.
