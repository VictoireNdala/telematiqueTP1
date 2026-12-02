# TASK-003 — `source.py` : entropie, compression, en-tête et fichiers de test

> **Révisé le 2026-11-25** après réception de l'annexe E : `compresser()` renvoie `bytes` sans drapeau, et `construire_entete` appartient à `source.py`, pas à `trame.py`.

## Objectif
Implémenter l'intégralité de `source.py` tel que le définit l'annexe E — lecture, entropie de Shannon, compression zlib, trame d'en-tête — et générer de façon **reproductible** les trois fichiers de test de l'énoncé.

## Contexte à lire d'abord
- `docs/00-enonce.md` — §« Étape 2 · Codage source », et **annexe E** (signatures imposées)
- `docs/01-analyse.md` — §5 **A8** et **A9**, puis **§8** (ce que les annexes ont changé)
- `docs/02-architecture.md` — §4.1, §4.3, **§4.4** (où vit la décision de compresser) et **§5** (format de l'en-tête)

## Périmètre
**À faire :** `source.py`, `tests/generer_fichiers.py`, `tests/test_source.py`.

**À ne pas faire :**
- Pas de Huffman ni de LZ77 écrits à la main : l'énoncé dit « compression zlib »
- Pas de tramage, pas de CRC, pas de découpage en trames (TASK-004 à 006)
- **Ne pas décider** s'il faut compresser : cette décision appartient à `boucle.py` (TASK-007)
- Ne pas remplir les tableaux de résultats (TASK-008)

## Spécification détaillée

### Signatures imposées — annexe E
```python
def lire_octets(chemin) -> bytes
def entropie(donnees: bytes) -> float                                    # bits/octet
def compresser(donnees) -> bytes
def decompresser(donnees) -> bytes
def construire_entete(nom, taille_orig, taille_tx, compression) -> bytes
```

### Ajouts hors squelette — docstring préfixée `# AJOUT hors squelette annexe E`
```python
def lire_entete(donnees: bytes) -> dict       # symétrique de construire_entete
def statistiques(chemin: str) -> dict         # alimente le tableau 1
```

### Les quatre formules de l'énoncé
| Grandeur | Formule | Unité |
|---|---|---|
| Entropie | `H = − Σ pi · log2(pi)` | bits/octet |
| Quotient de compression | `Qc = taille avant / taille après` | — |
| Taux de compression | `ζc = 1 / Qc` | — |
| Gain de compression | `Gc = (1 − ζc) × 100` | % |

`pi` = fréquence d'apparition de chaque valeur d'octet (0 à 255). Les valeurs absentes sont **exclues** de la somme (0·log2(0) est indéfini, sa limite vaut 0).

### Comportements attendus

**`entropie`** — `0.0` sur une entrée vide. Résultat en bits/octet, borné par 8.

**`compresser`** — `zlib.compress(donnees, 9)`, **rien d'autre**. Pas de condition, pas de drapeau renvoyé : la signature imposée ne le permet pas, et c'est voulu. Sur des données aléatoires, cette fonction renvoie donc un résultat **plus gros** que l'entrée — c'est normal et c'est l'observation que l'énoncé demande d'expliquer.

**`decompresser`** — `zlib.decompress(donnees)`. L'appelant ne l'invoque que si le champ `compression` de l'en-tête vaut 1.

**`construire_entete`** — produit **exactement 32 octets** :

| Offset | Taille | Champ | Encodage |
|---|---|---|---|
| 0 | 4 | Magie | ASCII `"TLM1"` |
| 4 | 1 | Compression | `0` = brut, `1` = zlib |
| 5 | 4 | Taille originale | uint32 **big-endian** |
| 9 | 4 | Taille transmise | uint32 big-endian |
| 13 | 1 | Longueur du nom | uint8, ≤ `config.NOM_MAX` |
| 14 | 18 | Nom du fichier | ASCII, complété par des `0x00` |

Un nom de plus de 18 caractères lève une **exception explicite** (`ValueError` avec un message en français), jamais une troncature silencieuse : mieux vaut un message clair pendant la démo qu'un fichier reçu mal nommé. L'en-tête fait 32 octets pile, ce qui tient dans une seule trame même pour le plus petit N de la promo — c'est la raison de la limite de 18 caractères.

**`lire_entete`** — vérifie la magie `"TLM1"` et la longueur de 32 octets, renvoie `{"nom", "taille_orig", "taille_tx", "compression"}`. Sur une magie invalide : exception explicite.

**`statistiques`** — renvoie un dictionnaire avec ces clés exactes :
```python
{
  "nom": str, "taille": int, "H": float,
  "taille_zlib": int,       # ce que compresser() produit RÉELLEMENT, même si c'est plus gros
  "taille_transmise": int,  # ce qu'on émettrait vraiment (règle conditionnelle)
  "compresse": bool,
  "Qc": float, "zeta": float, "Gc": float   # calculés sur taille_zlib
}
```

> ⚠️ **Distinction à ne pas rater.** `Qc`, `ζc` et `Gc` se calculent sur `taille_zlib`, **pas** sur `taille_transmise`. Sinon `aleatoire.bin` afficherait `Gc = 0 %` et toute la leçon disparaît : on veut **voir** un gain légèrement négatif, c'est exactement ce que l'énoncé demande d'expliquer dans le journal.

### Explication obligatoire dans la docstring du module
L'énoncé exige d'expliquer **pourquoi le fichier aléatoire et l'image PNG ne se compressent presque pas**. À écrire dans `source.py`, en français :
- Un compresseur sans perte ne retire que de la **redondance**. L'entropie mesure l'information réellement présente : à 8 bits/octet, il n'y a plus rien à retirer.
- Des octets tirés au hasard ont par construction une entropie proche du maximum — il n'existe aucune description plus courte que les données elles-mêmes.
- Un PNG est **déjà** compressé en interne par DEFLATE, donc par zlib. Le recompresser revient à compresser une sortie de zlib, déjà d'entropie quasi maximale : on ne gagne rien et on paie les quelques octets d'en-tête zlib.

### `tests/generer_fichiers.py`
Fonction `generer(dossier: str) -> dict` qui crée les fichiers **seulement s'ils sont absents** et renvoie leurs chemins.

| Fichier | Contenu | Reproductibilité |
|---|---|---|
| `texte.txt` | Texte français sur la transmission de données, ≥ 8 000 octets, UTF-8. Construit depuis une réserve d'au moins 20 phrases **originales** (écrites par toi, pas recopiées), assemblées en paragraphes | `random.Random(20261125)` |
| `image.png` | Figure matplotlib montrant **les deux fréquences FSK du groupe G3** : une période de sinusoïde à `config.F0` (2 900 Hz) et une à `config.F1` (3 100 Hz), axes légendés en français, `dpi=100` | aucun aléa ; `metadata={"Software": None, "Date": None}` dans `savefig` pour que les octets soient reproductibles |
| `aleatoire.bin` | 8 192 octets pseudo-aléatoires | `random.Random(1234).randbytes(8192)` |

Pas de `os.urandom` : il n'est pas reproductible, et les chiffres des tableaux doivent pouvoir être refaits à l'identique.

### Garde-fous attendus
Si les mesures s'écartent beaucoup de ces ordres de grandeur, c'est le code qui a tort :

| Fichier | H attendu | Gc attendu |
|---|---|---|
| `texte.txt` | ≈ 4,2 bits/octet | ≈ +55 à +65 % |
| `image.png` | ≈ 7,9 bits/octet | ≈ 0 à −1 % |
| `aleatoire.bin` | ≈ 7,95 bits/octet | légèrement **négatif** |

### `tests/test_source.py`
| # | Test | Attendu |
|---|---|---|
| 1 | `entropie(b"")` | `0.0` |
| 2 | `entropie(b"\x00" * 1000)` | `0.0` — une seule valeur, aucune incertitude |
| 3 | `entropie(bytes(range(256)))` | `8.0` exactement — distribution uniforme |
| 4 | `entropie(b"\x00\x01")` | `1.0` |
| 5 | Aller-retour sur les 3 fichiers | `decompresser(compresser(d)) == d` |
| 6 | `len(compresser(aleatoire)) > len(aleatoire)` | vrai — zlib grossit les données aléatoires |
| 7 | `len(compresser(texte)) < len(texte)` | vrai |
| 8 | Cohérence des formules | `zeta ≈ 1/Qc` et `Gc ≈ (1 − zeta) × 100` |
| 9 | Bornes | `0 ≤ H ≤ 8` sur les 3 fichiers |
| 10 | Pertinence pédagogique | `H(texte) < 5.0` et `H(aleatoire) > 7.5` |
| 11 | `len(construire_entete("essai.txt", 1234, 800, 1))` | `32` exactement |
| 12 | Aller-retour en-tête | `lire_entete(construire_entete(...))` restitue les 4 champs |
| 13 | Nom de 19 caractères | lève `ValueError` |
| 14 | `lire_entete` sur une magie invalide | lève une exception explicite |

## Fichiers concernés
| Fichier | Action |
|---|---|
| `modem_G3/source.py` | créer |
| `modem_G3/tests/generer_fichiers.py` | créer |
| `modem_G3/tests/test_source.py` | créer |
| `modem_G3/tests/fichiers/{texte.txt,image.png,aleatoire.bin}` | générer |

## Critères d'acceptation
- [ ] Les 5 signatures de l'annexe E sont respectées **au caractère près**
- [ ] `compresser()` ne renvoie **que** des `bytes`, sans drapeau, sans condition
- [ ] `construire_entete` fait exactement 32 octets
- [ ] Les 14 tests passent
- [ ] Les 3 fichiers de test sont régénérés à l'identique si on les supprime
- [ ] `Gc` est négatif sur `aleatoire.bin` — et non ramené à 0
- [ ] L'explication « pourquoi ça ne compresse pas » figure dans la docstring de `source.py`
- [ ] Aucune constante du groupe en dur : tout vient de `config.py`
- [ ] Chaque fonction tient en 10 à 40 lignes

## Commande de vérification
```bash
cd modem_G3 && python tests/generer_fichiers.py && python tests/test_source.py && \
python -c "import source,json;print(json.dumps([source.statistiques('tests/fichiers/'+f) for f in ('texte.txt','image.png','aleatoire.bin')],indent=2,ensure_ascii=False))"
```

---
## Compte rendu (rempli par Claude Code)
**État :** ✅ terminé (2026-11-25). Un point est à trancher côté réflexion (voir Blocages).

**Fait :**
- `source.py` : les 5 fonctions de l'annexe E, avec leurs signatures exactes.
  - `compresser` se limite à `zlib.compress(donnees, 9)` : pas de condition, pas de drapeau.
  - `construire_entete` passe par `struct` au format `>4sBIIB18s`, soit 32 octets pile.
  - Elle lève `ValueError` si le nom dépasse 18 caractères, s'il n'est pas en ASCII, ou si le champ compression n'est ni 0 ni 1.
- Ajouts marqués `# AJOUT hors squelette annexe E` : `lire_entete` et `statistiques`, cette dernière avec les clés exactes du brief.
- La docstring du module contient l'explication « pourquoi l'aléatoire et le PNG ne se compressent pas ».
- `tests/generer_fichiers.py` : fonction `generer(dossier)`. Elle s'appuie sur 24 phrases originales, `random.Random(20261125)`, une figure matplotlib F0/F1 sans métadonnées, et `random.Random(1234).randbytes(8192)`.
- **Reproductibilité vérifiée** : les fichiers régénérés dans un autre dossier ont les mêmes SHA-256.
- `tests/test_source.py` : les 14 tests passent. Ils sont regroupés en 4 fonctions, avec un message par vérification.

**Mesures obtenues (commande de vérification) :**

| Fichier | Taille | H (bits/o) | zlib | Qc | Gc |
|---|---|---|---|---|---|
| texte.txt | 8 422 | 4,400 | 1 257 | 6,70 | **+85,07 %** |
| image.png | 34 921 | 7,970 | 33 931 | 1,029 | **+2,83 %** |
| aleatoire.bin | 8 192 | 7,978 | 8 203 | 0,9987 | **−0,13 %** (transmis brut) |

**Fichiers créés / modifiés :** `modem_G3/source.py`, `modem_G3/tests/generer_fichiers.py`, `modem_G3/tests/test_source.py`, `modem_G3/tests/fichiers/{texte.txt, image.png, aleatoire.bin}`.

**Écarts par rapport au brief :**
- `construire_entete` refuse aussi un nom non ASCII et un drapeau de compression autre que 0 ou 1, avec un `ValueError` explicite. Le brief ne demandait que le contrôle de longueur. J'ai étendu le contrôle pour éviter un plantage d'`encode` peu lisible.
- Deux garde-fous ne sont pas respectés : le texte et l'image. Le code n'est pas en cause, voir ci-dessous.

**Blocages / décision à prendre (agent de réflexion) :**
1. **`texte.txt` : Gc = +85 % au lieu de +55 à +65 %.**
   - Cause vérifiée : le texte compte 102 phrases, dont **24 seulement sont distinctes**. La spécification (réserve d'au moins 20 phrases, tirées au sort) crée des répétitions de phrases entières, et LZ77 les exploite à fond.
   - L'entropie, elle, est dans la cible (4,40 bits/octet, pour ≈ 4,2 attendu). La méthode par fréquence d'octets ne voit pas les répétitions de phrases, zlib si. C'est d'ailleurs une bonne question d'oral : pourquoi Gc dépasse ce que H laisse prévoir.
   - Pour viser 55 à 65 %, il faudrait un texte sans répétition : environ 100 phrases distinctes, ou un vrai texte. Je n'ai pas changé la spécification. **À décider :** garder ainsi et l'expliquer dans le journal, ou réviser la fixture.
2. **`image.png` : Gc = +2,8 % au lieu de 0 à −1 %.**
   - Cause vérifiée : matplotlib écrit l'IDAT au niveau zlib par défaut (en-tête `789c`, FLEVEL = 2, soit le niveau 6). Recompresser au niveau 9 grappille quelques pourcents.
   - La conclusion pédagogique tient (« presque rien »), mais le signe est positif. À mentionner dans le journal.
