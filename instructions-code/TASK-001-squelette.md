# TASK-001 — Squelette du projet, configuration et vérification d'environnement

## Objectif
Créer l'arborescence `modem_G3/` conforme à `docs/02-architecture.md`, avec `config.py`, `requirements.txt`, `env_check.py` et le `README.md` du projet. À la fin, `python env_check.py` doit produire un rapport d'environnement lisible et un fichier `tonalite_1khz.wav`.

## Contexte à lire d'abord
- `docs/02-architecture.md` — §3 (structure de fichiers, **révisée**) et §4.5 (`config.py`)
- `docs/00-enonce.md` — §« Objectifs du module 1 » et **toute la section ANNEXES, en particulier l'annexe E**

> ⚠️ **L'annexe E impose un squelette de code.** Les noms de fichiers et de fonctions ne sont pas négociables. Ce brief crée l'ossature ; les fonctions viennent dans TASK-002 et suivants.

## Périmètre
**À faire :**
- Créer l'arborescence complète de `modem_G3/` (dossiers vides inclus : `tests/fichiers/`, `resultats/`, `journal/`, `mesures/`, `fourni/`)
- `config.py` — paramètres du groupe G3
- `requirements.txt`
- `env_check.py` — vérification des paquets + génération et lecture de la tonalité 1 kHz
- `modem_G3/README.md` — comment exécuter, 15 lignes maximum
- `tests/lancer_tests.py` — lanceur qui exécute tous les `test_*.py` du dossier et affiche un bilan

**À ne pas faire :**
- Aucun code de CRC, de codage source ou de tramage (TASK-002, 003, 004)
- Ne pas créer les fichiers de test `texte.txt` / `image.png` / `aleatoire.bin` (TASK-003)
- Ne pas installer de paquets : `env_check.py` **constate**, il n'installe pas

## Spécification détaillée

### `config.py`
Constantes exactement comme suit, chacune avec un commentaire d'une ligne en français :
```python
GROUPE      = 3
ADRESSE     = 0x13
F0          = 2900       # Hz — fréquence du bit « 0 » (module 2)
F1          = 3100       # Hz — fréquence du bit « 1 » (module 2)
N_DONNEES   = 64         # octets de données par trame
FANION      = 0x7E
CRC_POLY    = 0x1021
CRC_INIT    = 0xFFFF
NOM_MAX     = 18         # caractères du nom de fichier dans l'en-tête
FE          = 48000      # Hz — fréquence d'échantillonnage (annexe E)
R           = 300        # bauds — rapidité nominale (annexe A1 q7, Bell 103)
```
Un en-tête de module rappelle que ces valeurs viennent du tableau de l'énoncé et que **c'est le seul endroit** où elles sont écrites. Aucun autre fichier ne doit contenir `0x13`, `64` ou `0x7E` en dur.

### `requirements.txt`
`numpy`, `scipy`, `sounddevice`, `matplotlib` — un par ligne, sans version figée.

### `env_check.py`
Au lancement, dans cet ordre :
1. Afficher la version de Python et signaler si elle est antérieure à 3.9 (on utilise `random.randbytes`)
2. Pour chacun des 4 paquets : tenter l'import, afficher `nom : version` ou `nom : MANQUANT`. **Ne jamais planter** si un paquet manque.
3. Générer `tonalite_1khz.wav` : sinusoïde 1 000 Hz, 2 secondes, à `config.FE` (48 000 Hz), mono, 16 bits signés, amplitude 0,3 de la pleine échelle. **Utiliser uniquement `math` et le module `wave` de la bibliothèque standard** — pas numpy : ce fichier doit fonctionner même si l'installation des paquets a échoué.
4. Si `sounddevice` est disponible : jouer le fichier et afficher « lecture en cours ». Sinon : afficher « sounddevice absent — ouvrez tonalite_1khz.wav dans Audacity pour vérifier la carte son ».
5. Terminer par un bilan en une ligne : `ENVIRONNEMENT OK` ou `ENVIRONNEMENT INCOMPLET : <liste>`.

### `tests/lancer_tests.py`
Découvre tous les fichiers `test_*.py` du dossier, les exécute, affiche une ligne par fichier (`OK` / `ÉCHEC` + message) et un bilan final. Code de sortie non nul si un test échoue. **Sans pytest** — uniquement la bibliothèque standard.

### Import des modules depuis `tests/`
Chaque futur fichier de test commencera par ces deux lignes, à prévoir dans le lanceur aussi :
```python
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
```

## Fichiers concernés
| Fichier | Action |
|---|---|
| `modem_G3/config.py` | créer |
| `modem_G3/requirements.txt` | créer |
| `modem_G3/env_check.py` | créer |
| `modem_G3/README.md` | créer |
| `modem_G3/tests/lancer_tests.py` | créer |
| `modem_G3/{tests/fichiers,resultats,journal,mesures,fourni}/` | créer (dossiers) |
| `modem_G3/fourni/README.md` | créer : une ligne rappelant que ce dossier accueille les modules de l'enseignant (`audio_io.py`, `mesures.py`, `sequence_test.py`) et **ne doit jamais être modifié** |

## Critères d'acceptation
- [ ] `python env_check.py` s'exécute sans exception, même avec les 4 paquets absents
- [ ] `tonalite_1khz.wav` existe, pèse ≈ 192 ko, et s'ouvre dans Audacity comme un son continu de 2 s
- [ ] `python tests/lancer_tests.py` s'exécute et annonce « aucun test trouvé » proprement
- [ ] Aucune valeur de `config.py` n'est dupliquée ailleurs
- [ ] Le dossier `mesures/` existe (captures et photos, annexe B) et n'est **pas** un fichier `mesures.py`
- [ ] Chaque fonction tient en 10 à 40 lignes (contrainte annexe E)
- [ ] Commentaires en français, noms de variables en anglais

## Commande de vérification
```bash
cd modem_G3 && python env_check.py && python tests/lancer_tests.py
```

---
## Compte rendu (rempli par Claude Code)
**État :** ✅ terminé (2026-11-25)

**Fait :**
- Arborescence `modem_G3/` créée : `tests/fichiers/`, `resultats/`, `journal/`, `mesures/` (dossier, pas de `mesures.py`), `fourni/`.
- `config.py` : les 11 constantes du brief, chacune commentée ; en-tête rappelant que c'est le seul endroit où elles sont écrites (vérifié par grep : `0x13`, `0x7E`, `64` n'apparaissent dans aucun autre `.py`).
- `env_check.py` : version de Python (alerte si < 3.9), import des 4 paquets sans jamais planter, génération de `tonalite_1khz.wav` avec `math` + `wave` + `struct` seulement (1 000 Hz, 2 s, 48 000 Hz, mono, 16 bits, amplitude 0,3), lecture via sounddevice si présent sinon message Audacity, bilan en une ligne.
- `tests/lancer_tests.py` : découvre `test_*.py`, exécute chacun dans un processus séparé, affiche `OK` / `ÉCHEC : <dernière ligne d'erreur>`, bilan, code de sortie 1 si échec ; « aucun test trouvé » s'il n'y en a pas.
- Vérification exécutée : `env_check.py` → `ENVIRONNEMENT INCOMPLET : sounddevice` (attendu, voir ci-dessous) ; `tonalite_1khz.wav` = 192 044 octets (44 d'en-tête + 96 000 échantillons × 2) ; `lancer_tests.py` → « aucun test trouvé ».

**Fichiers créés / modifiés :** `modem_G3/config.py`, `modem_G3/requirements.txt`, `modem_G3/env_check.py`, `modem_G3/README.md`, `modem_G3/fourni/README.md`, `modem_G3/tests/lancer_tests.py`, dossiers vides ; `modem_G3/tonalite_1khz.wav` (généré).

**Écarts par rapport au brief :**
- `lancer_tests.py` lance les sous-processus avec `PYTHONIOENCODING=utf-8`, pour que les messages d'échec accentués arrivent intacts sur la console Windows. Ce n'est pas demandé, mais ça ne change rien au comportement.
- `env_check.py` renvoie toujours le code 0, même si l'environnement est incomplet. C'est ce qu'il faut pour que la commande de vérification enchaînée par `&&` aille jusqu'au lanceur de tests.

**Blocages / à savoir sur ce poste :**
- La commande `python` n'existe pas sur ce PC : c'est l'alias Microsoft Store qui répond. Le vrai interpréteur est **`py`** (Python 3.12.8, avec numpy 2.5.4, scipy 1.18.1 et matplotlib 3.11.2). Toutes les vérifications ont été faites avec `py`.
- **`sounddevice` n'est pas installé.** Je ne l'ai pas installé, comme le brief le demande. Pour l'installer : `py -m pip install sounddevice`. Ce n'est pas bloquant pour le module 1, car le WAV peut être ouvert dans Audacity.
- La tonalité n'a pas été écoutée. Vérifier dans Audacity que c'est bien un son continu de 2 s (étape manuelle).
