# TASK-006 — `trame.py` : découpage et octet de contrôle

## Objectif
Compléter `trame.py` avec la segmentation de la charge utile et la construction de l'octet de contrôle.

## Contexte à lire d'abord
- `docs/00-enonce.md` — §« Étape 3a », paragraphe « Contrôle »
- `docs/02-architecture.md` — §4.3

## Prérequis
TASK-003 (`source.py`) et TASK-005 (TLM-HDLC) terminées.

## Périmètre
**À faire :** `decouper` et `octet_controle` dans `trame.py`, plus leurs tests.
**À ne pas faire :** l'assemblage de la transmission complète, qui appartient à `boucle.py` (TASK-007).

## Spécification détaillée

Les deux fonctions sont des **ajouts hors squelette** (l'annexe E ne les liste pas), docstring préfixée en conséquence.

### `octet_controle(sequence: int, derniere: bool, supervision: bool = False) -> int`
L'énoncé définit trois bits : « bit 7 : type (I / supervision) · bit 6 : dernière trame · bit 0 : numéro de séquence ».

```
bit 7 : 0 = trame d'information (I) · 1 = trame de supervision
bit 6 : 1 = dernière trame de la transmission
bit 0 : numéro de séquence (0 ou 1, alterné)
bits 1 à 5 : réservés, à 0
```

> 🟡 **Hypothèse à documenter :** l'énoncé ne dit pas laquelle des deux valeurs du bit 7 correspond à « I ». Choix retenu : **0 = information, 1 = supervision**, parce que les trames I sont le cas courant du module 1 et qu'un octet de contrôle nul est alors le cas nominal, plus lisible au débogage. À signaler dans le journal comme convention de groupe.

Le numéro de séquence est sur **1 bit** : c'est un stop-and-wait, qui n'a besoin que d'alterner. L'ARQ du module 3 s'appuiera dessus. `sequence` reçoit n'importe quel entier, seul son bit de poids faible est utilisé (`sequence & 1`).

### `decouper(charge: bytes, n: int) -> list[bytes]`
Découpe en morceaux de `n` octets ; le dernier peut être plus court. Sur une charge vide : renvoie `[]`. Sur un multiple exact de `n` : **pas** de morceau vide en fin de liste.

### Tests — à ajouter à `tests/test_trame.py`
| # | Test | Attendu |
|---|---|---|
| 31 | `octet_controle(0, False)` | `0x00` |
| 32 | `octet_controle(1, False)` | `0x01` |
| 33 | `octet_controle(0, True)` | `0x40` |
| 34 | `octet_controle(1, True, True)` | `0xC1` |
| 35 | `octet_controle(7, False)` | `0x01` — seul le bit de poids faible compte |
| 36 | `decouper(b"x"*200, 64)` | longueurs `[64, 64, 64, 8]` |
| 37 | `decouper(b"x"*128, 64)` | longueurs `[64, 64]`, pas de 3ᵉ morceau vide |
| 38 | `decouper(b"", 64)` | `[]` |
| 39 | `decouper(b"abc", 64)` | `[b"abc"]` |
| 40 | Recollage | `b"".join(decouper(d, 64)) == d` sur les 3 fichiers de test |

## Critères d'acceptation
- [ ] Les tests 31 à 40 passent
- [ ] L'hypothèse sur le bit 7 est écrite dans la docstring
- [ ] Aucun morceau vide en fin de découpage
- [ ] Chaque fonction tient en 10 à 40 lignes

## Commande de vérification
```bash
cd modem_G3 && python tests/test_trame.py
```

---
## Compte rendu (rempli par Claude Code)
**État :** ✅ terminé (2026-11-25)

**Fait :**
- `octet_controle(sequence, derniere, supervision=False)` place le bit 0 (`sequence & 1`), le bit 6 (dernière trame) et le bit 7 (supervision). Les bits 1 à 5 restent à 0.
  - L'hypothèse « bit 7 : 0 = I, 1 = supervision » est écrite dans la docstring, comme convention de groupe.
- `decouper(charge, n)` repose sur `range(0, len, n)` : aucun morceau vide en fin de liste, et `[]` sur une charge vide.
- Les deux fonctions sont marquées `# AJOUT hors squelette annexe E` et forment la partie 3 de `trame.py`.
- Tests 31 à 40 ajoutés à `tests/test_trame.py` : ils passent tous. Le lanceur annonce 3/3.

**Fichiers créés / modifiés :** `modem_G3/trame.py`, `modem_G3/tests/test_trame.py`.

**Écarts par rapport au brief :** aucun.

**Blocages :** aucun. Rappel : la convention du bit 7 doit encore être recopiée dans le journal (TASK-009).
