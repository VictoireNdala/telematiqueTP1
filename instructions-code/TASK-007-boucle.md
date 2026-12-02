# TASK-007 — `boucle.py` : chaîne complète et contrôle SHA-256 (jalon J2)

## Objectif
Assembler la chaîne entière du module 1 — fichier → en-tête + trames → bits → trames → fichier — et prouver l'identité par SHA-256. **C'est le jalon J2**, démontré en séance sur un fichier imposé par l'enseignant.

## Contexte à lire d'abord
- `docs/00-enonce.md` — §« Étape 3b », encadré « Test obligatoire (boucle locale) » et **annexe C** (jalon J2)
- `docs/02-architecture.md` — **§4.4** (où vit la décision de compresser)

## Prérequis
TASK-003 à TASK-006 terminées.

## Périmètre
**À faire :** `boucle.py` et `tests/test_boucle.py`.
**À ne pas faire :** aucun son, aucune modulation. Tout se passe en mémoire. Pas de mesures chiffrées (TASK-008).

## Spécification détaillée

Toutes les fonctions sont des **ajouts hors squelette**.

```python
def emettre(chemin: str) -> list[int]
def recevoir(bits: list[int], dossier_sortie: str) -> dict
def verifier(chemin: str, dossier_sortie: str = "sortie") -> dict
```

### `emettre(chemin) -> list[int]`
Enchaînement exact :
```
donnees   = source.lire_octets(chemin)
comprime  = source.compresser(donnees)
si len(comprime) < len(donnees) :  charge, compression = comprime, 1
sinon                           :  charge, compression = donnees,  0
entete    = source.construire_entete(nom_du_fichier, len(donnees), len(charge), compression)
morceaux  = trame.decouper(charge, config.N_DONNEES)
```
Puis la séquence de trames :

| Trame | Données | `sequence` | `derniere` |
|---|---|---|---|
| n° 0 | l'en-tête (32 o) | `0` | `True` **seulement** s'il n'y a aucun morceau de données |
| n° 1 | morceau 1 | `1` | — |
| n° 2 | morceau 2 | `0` | — |
| … | … | alterne | — |
| n° k | dernier morceau | alterne | `True` |

Chaque trame passe par `trame.construire_trame(config.ADRESSE, ctrl, donnees)` puis `trame.emettre_trame(...)`, et tous les flots de bits sont concaténés dans l'ordre.

> Cas limite à traiter : un **fichier vide**. La charge est vide, il n'y a aucun morceau de données, donc la trame d'en-tête porte `derniere = True` et la transmission fait une seule trame.

### `recevoir(bits, dossier_sortie) -> dict`
1. `trames = trame.extraire_trames(bits)`
2. La **première** trame est l'en-tête : `source.lire_entete(trame["donnees"])`
3. Concaténer les `donnees` des trames suivantes dont `crc_ok` est vrai, **dans l'ordre d'arrivée**
4. Contrôler que la taille recollée vaut `taille_tx` de l'en-tête — sinon le signaler dans le rapport
5. Si `compression == 1` : `source.decompresser(...)`
6. Contrôler que la taille finale vaut `taille_orig` de l'en-tête
7. Écrire le fichier dans `dossier_sortie` sous le nom lu dans l'en-tête, en créant le dossier si besoin
8. Renvoyer un rapport :
```python
{
  "nom": str, "chemin_sortie": str,
  "compression": int,
  "trames_total": int, "trames_ok": int, "trames_rejetees": int,
  "taille_attendue": int, "taille_obtenue": int,
  "coherent": bool,
}
```
`recevoir` ne doit pas planter sur un flot incomplet : elle renvoie un rapport avec `coherent = False`.

### `verifier(chemin, dossier_sortie) -> dict`
`emettre` puis `recevoir`, calcule le SHA-256 des deux fichiers avec `hashlib`, et renvoie :
```python
{
  "fichier": str, "sha_emis": str, "sha_recu": str, "identiques": bool,
  "bits_emis": int, "trames": int, "compression": int,
  "taille_originale": int, "taille_transmise": int,
}
```

### Interface en ligne de commande
```bash
python boucle.py <chemin>     # un fichier
python boucle.py --tous       # les 3 fichiers de tests/fichiers/
```
Sortie : les deux empreintes SHA-256 **affichées en entier** (c'est ce que l'enseignant regarde pendant la démo), le verdict `IDENTIQUES` / `DIFFÉRENTS`, et le nombre de trames et de bits émis. Lisible à l'écran, sans défilement inutile : c'est un outil de démonstration.

### `tests/test_boucle.py`
| # | Test | Attendu |
|---|---|---|
| 1 | Aller-retour sur `texte.txt` | SHA-256 identiques |
| 2 | Aller-retour sur `image.png` | SHA-256 identiques |
| 3 | Aller-retour sur `aleatoire.bin` | SHA-256 identiques, `compression == 0` |
| 4 | `texte.txt` | `compression == 1` |
| 5 | Fichier vide | SHA-256 identiques, 1 seule trame |
| 6 | Fichier de 1 octet | SHA-256 identiques |
| 7 | Nom de fichier de 18 caractères exactement | passe |
| 8 | Nom restitué | identique à l'original |
| 9 | Trame d'en-tête | 1ʳᵉ trame = 32 octets, magie `"TLM1"` |
| 10 | Dernière trame | bit 6 de l'octet de contrôle à 1, et sur elle seule |
| 11 | Alternance des séquences | les trames de données alternent 1,0,1,0… |
| 12 | Nombre de trames | `1 + ceil(taille_tx / 64)` |

## Critères d'acceptation
- [ ] Les 3 fichiers de test passent avec des SHA-256 identiques — **jalon J2**
- [ ] Un fichier **quelconque** fourni en argument passe aussi (l'enseignant impose son fichier)
- [ ] Les 12 tests passent
- [ ] La décision de compresser est dans `boucle.py`, pas dans `source.compresser`
- [ ] La sortie console affiche les deux empreintes en entier
- [ ] Chaque fonction tient en 10 à 40 lignes
- [ ] Vektor peut dérouler la chaîne complète au tableau, de mémoire

## Commande de vérification
```bash
cd modem_G3 && python tests/test_boucle.py && python boucle.py --tous
```

---
## Compte rendu (rempli par Claude Code)
**État :** ✅ terminé (2026-11-25). **Jalon J2 validé en local.**

**Fait :**
- `boucle.py` contient `emettre`, `recevoir` et `verifier`, avec les signatures et les clés de rapport du brief.
  - **Décision de compresser** : elle est prise dans `emettre`, sur la condition `len(comprime) < len(donnees)`.
  - **Séquences** : 0 pour l'en-tête, puis 1, 0, 1… Le bit « dernière » est posé sur la dernière trame seulement, ou sur l'en-tête si le fichier est vide.
  - **Robustesse de `recevoir`** : en-tête absent ou illisible, ou décompression impossible, donnent un rapport `coherent=False` sans exception.
- **Ligne de commande** : `python boucle.py <chemin>` et `python boucle.py --tous`. Elle affiche les deux SHA-256 en entier, le verdict, et le nombre de trames et de bits émis. Code de sortie 1 si un fichier diffère.
- `tests/test_boucle.py` : les 12 tests passent. Les fichiers reçus vont dans un dossier temporaire.
- **Résultats de `python boucle.py --tous`** :

| Fichier | Transmis | Trames | Bits émis | SHA-256 |
|---|---|---|---|---|
| texte.txt | 1 257 o (zlib) | 21 | 11 657 | IDENTIQUES |
| image.png | 33 931 o (zlib) | 532 | 306 305 | IDENTIQUES |
| aleatoire.bin | 8 192 o (brut) | 129 | 74 090 | IDENTIQUES |

- **Fichier quelconque** : le PDF du module 1 (807 513 o, copié sous le nom `module1.pdf`) donne des SHA-256 IDENTIQUES, en 11 666 trames, 6,7 Mbit, environ 6 s.

**Fichiers créés / modifiés :** `modem_G3/boucle.py`, `modem_G3/tests/test_boucle.py`.

**Écarts par rapport au brief :**
- Ajouts internes marqués AJOUT : `_rapport_vide`, `sha256_fichier`, `afficher` et `main`. Ils gardent chaque fonction sous 40 lignes.
- La ligne de commande intercepte `OSError` et `ValueError` : fichier introuvable, nom trop long ou non ASCII. Elle affiche alors un message clair au lieu d'une trace d'erreur.
- `verifier` écrit dans `sortie/` par défaut, relatif au dossier courant. Ce dossier a été supprimé après les essais.

**Blocages / risque pour la démo J2 (à décider côté réflexion) :**
- **Un fichier imposé dont le nom dépasse 18 caractères est refusé.** Exemple : `Module1_Preparer_les_donnees.pdf` → « nom de fichier trop long : 32 caractères (maximum 18) ». C'est le comportement voulu par l'architecture (§5 : erreur explicite, pas de troncature).
- Mais si l'enseignant donne un fichier au nom long, la démo s'arrête. Deux parades possibles :
  - prévoir de renommer le fichier avant la démo, en le disant à l'oral ;
  - ajouter une option `--nom` à la ligne de commande.
- Je n'ai rien changé à l'architecture.
