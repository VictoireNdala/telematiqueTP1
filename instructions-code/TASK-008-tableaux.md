# TASK-008 — `tableaux.py` : les trois tableaux de mesures

## Objectif
Produire les trois tableaux chiffrés que l'énoncé exige, dans `resultats/`, à partir du code réellement utilisé pour la démonstration.

> ⚠️ **Le fichier s'appelle `tableaux.py`, pas `mesures.py`.** `fourni/mesures.py` appartient à l'enseignant (`bruit_blanc`, `rapport_sb`, `teb`) et `mesures/` est le dossier de captures de l'annexe B.

## Contexte à lire d'abord
- `docs/00-enonce.md` — §« Étape 2 » (tableau 1) et §« Étape 4 » (tableaux 2 et 3)
- `docs/01-analyse.md` — **§10** (définition de « trame rejetée ») et §5 **A6**, **A7**
- `docs/02-architecture.md` — §6, lignes « un seul récepteur » et « rendement mesuré par comptage »

## Prérequis
TASK-007 terminée.

## Périmètre
**À faire :** `tableaux.py`, qui écrit trois fichiers Markdown dans `resultats/`.
**À ne pas faire :** ne rien modifier dans `trame.py`, `crc.py`, `source.py` ou `boucle.py`. Ce module **mesure**, il ne change pas ce qu'il mesure.

## Spécification détaillée

### Règle qui gouverne tout ce fichier
Chaque valeur « mesurée » est obtenue en **comptant** ce que le code produit réellement. Jamais en réappliquant la formule théorique. Si la colonne « mesuré » est calculée depuis la formule, la mesure est circulaire et ne vaut rien — et c'est précisément l'écart entre les deux colonnes que l'enseignant veut voir.

De même : toutes les extractions passent par `trame.extraire_trames`, le récepteur de la démonstration. Pas de second parseur « pour les mesures ».

---

### Tableau 1 — `resultats/tableau1-entropie.md`
Format exact de la diapositive 8 :

| Fichier | Taille | H | Compressé | Qc | Gc |
|---|---|---|---|---|---|

Alimenté par `source.statistiques()` sur les trois fichiers. `H` à 4 décimales, `Qc` à 3, `Gc` en pourcentage à 2 décimales. La colonne « Compressé » reçoit `taille_zlib` — la taille réellement produite par zlib, même quand elle dépasse l'original.

Sous le tableau, une section **« Pourquoi l'aléatoire et le PNG ne se compressent pas »** reprenant les trois arguments de la docstring de `source.py` (redondance, entropie maximale, PNG déjà compressé en DEFLATE). C'est une question explicite de l'énoncé.

---

### Tableau 2 — `resultats/tableau2-rendements.md`
Format exact de la diapositive 11 :

| Format | Théorique | Mesuré |
|---|---|---|
| 8N1 | | |
| 8E2 | | |
| TLM-HDLC sans stuffing | | |
| TLM-HDLC avec stuffing | | |

**Colonne théorique** — calculée depuis les formules : `8/10`, `8/12`, `N/(N+7)` avec N = 64. Pour la ligne « avec stuffing », il n'existe pas de forme fermée (le surcoût dépend des données) : inscrire la valeur sans stuffing et la marquer **« borne supérieure »**.

**Colonne mesurée** — par comptage sur les 3 fichiers de test :
- 8N1 : `8 × len(donnees) / len(encoder_8n1(donnees))`
- 8E2 : idem avec `encoder_8e2`
- TLM-HDLC : rapport des bits utiles aux bits émis

> 📌 **À reporter dans deux lignes distinctes, c'est le cœur pédagogique du tableau.**
> - **Rendement de trame** : sur une trame **pleine** de 64 octets → doit retomber sur 90,14 %, ce qui valide la formule.
> - **Rendement de fichier** : `8 × taille_tx` divisé par le **total** des bits émis par `boucle.emettre`, en-tête comprise et tous fanions compris → nécessairement **inférieur** à 90,14 %.
>
> L'écart entre les deux a deux causes, à nommer explicitement sous le tableau : la **trame d'en-tête** (32 octets qui ne sont pas du contenu de fichier) et le **dernier morceau incomplet** (une trame de 71 octets qui transporte parfois quelques octets utiles seulement). Pour 8N1 et 8E2, mesuré et théorique coïncident exactement, parce que le surcoût asynchrone est fixe — à dire aussi, c'est une vérification, pas un hasard.

---

### Tableau 3 — `resultats/tableau3-erreurs.md`
Format exact de la diapositive 11 :

| p | Rejetées (sur 1 000 trames) | 1 − (1 − p)ⁿ |
|---|---|---|
| 10⁻⁴ | | |
| 10⁻³ | | |
| 10⁻² | | |

avec **n = 8 × (N + 7) = 568 bits** pour G3 — fanions compris (voir `docs/01-analyse.md` §10).

**Protocole de mesure, à suivre exactement :**
1. Pour chaque valeur de p, répéter **1 000 essais indépendants**
2. À chaque essai : construire une trame de 64 octets pseudo-aléatoires (graine fixée, reproductible), l'émettre **seule** via `trame.emettre_trame`, fanions compris
3. Inverser **chaque bit** du flot émis avec la probabilité p — fanions inclus, puisque n les compte
4. Repasser le flot dans `trame.extraire_trames`
5. L'essai est **réussi** si et seulement si on obtient exactement une trame avec `crc_ok = True` **et** des données identiques à l'original. Sinon, il est **rejeté**.

Une trame par essai, et non 1 000 trames concaténées : si les trames se suivent, un fanion corrompu les fusionne et le décompte devient ambigu. Un essai = une trame = exactement l'hypothèse de la formule.

**Colonne supplémentaire obligatoire — la ventilation par cause**, sous le tableau :

| p | CRC invalide | Trame introuvable (fanion corrompu) | Longueur incohérente | Destuffing impossible | **Erreur non détectée** |
|---|---|---|---|---|---|

La dernière colonne compte les essais où une trame est ressortie avec `crc_ok = True` mais des **données différentes** de l'original : ce sont les erreurs que le CRC-16 a laissé passer. Théoriquement environ 1 sur 2¹⁶ des trames erronées, soit ~0,015 pour 1 000 : on en attend donc **0 ou 1** sur cette campagne. Trouver 0 ne veut pas dire que le CRC est parfait, seulement que l'échantillon est trop petit — à écrire sous le tableau.

**Analyse à rédiger sous le tableau**, en deux ou trois phrases :
- Les rejets mesurés approchent `1 − (1 − p)ⁿ` parce que presque toute trame erronée est effectivement écartée
- La ventilation montre que « rejeter » recouvre **deux fonctions distinctes** du tramage : le CRC *détecte* les erreurs de contenu, les fanions *délimitent* la trame. Un fanion corrompu fait disparaître la trame sans que le CRC ait eu son mot à dire.
- Valeurs de référence pour contrôler le code : ~55/1000 à p = 10⁻⁴, ~434/1000 à p = 10⁻³, ~997/1000 à p = 10⁻²

---

### Interface
```bash
python tableaux.py          # produit les 3 tableaux
python tableaux.py --t3     # seulement le tableau 3 (le plus lent)
```
Chaque fichier produit porte en en-tête la date de génération et la graine utilisée, pour que les chiffres soient refaisables à l'identique.

Afficher une barre de progression ou un compteur pendant le tableau 3 : 3 000 essais, ce n'est pas instantané.

## Fichiers concernés
| Fichier | Action |
|---|---|
| `modem_G3/tableaux.py` | créer |
| `modem_G3/resultats/tableau1-entropie.md` | générer |
| `modem_G3/resultats/tableau2-rendements.md` | générer |
| `modem_G3/resultats/tableau3-erreurs.md` | générer |

## Critères d'acceptation
- [ ] Le fichier s'appelle `tableaux.py` — aucun `mesures.py` créé
- [ ] Les 3 tableaux existent et sont remplis de vraies valeurs, aucune cellule vide
- [ ] Toute valeur « mesurée » vient d'un **comptage**, aucune de la formule théorique
- [ ] Les extractions passent par `trame.extraire_trames`, sans second parseur
- [ ] Tableau 2 : les deux rendements TLM-HDLC (trame et fichier) sont distingués et l'écart est expliqué
- [ ] Tableau 3 : un essai = une trame seule, et la ventilation par cause est présente
- [ ] Aucune modification de `crc.py`, `source.py`, `trame.py`, `boucle.py`
- [ ] Les chiffres sont reproductibles : graine notée dans chaque fichier

## Commande de vérification
```bash
cd modem_G3 && python tableaux.py && cat resultats/tableau1-entropie.md
```

---
## Compte rendu (rempli par Claude Code)
**État :** ✅ terminé (2026-11-25)

**Fait :**
- `tableaux.py` existe, et aucun fichier `mesures.py` n'a été créé. Il produit `resultats/tableau1-entropie.md`, `tableau2-rendements.md` et `tableau3-erreurs.md`. L'option `--t3` ne produit que le tableau 3.
- Chaque fichier porte en tête la date de génération, la graine et le groupe.
- La sortie console affiche un compteur de progression tous les 100 essais. Tout tourne en environ 1,5 s.
- Aucune modification de `crc.py`, `source.py`, `trame.py` ou `boucle.py`. Toutes les extractions passent par `trame.extraire_trames`.
- **Tableau 1** : alimenté par `source.statistiques`. La colonne « Compressé » contient la taille zlib réelle. La section « Pourquoi ça ne compresse pas » est présente.
- **Tableau 2**, valeurs obtenues par comptage :

| Format | Théorique | Mesuré |
|---|---|---|
| 8N1 | 80,00 % | 80,00 % |
| 8E2 | 66,67 % | 66,67 % |
| TLM-HDLC sans stuffing, trame pleine | 90,14 % | 90,14 % |
| TLM-HDLC avec stuffing, trame pleine | ≤ 90,14 % | 88,75 % |
| TLM-HDLC, fichier entier | < 90,14 % | 88,52 % (texte 86,27 %) |

- **Tableau 3**, sur 1 000 essais, une trame seule par essai, fanions compris :

| p | Rejetées | Formule | Non détectées |
|---|---|---|---|
| 10⁻⁴ | 59 | 55,2 | 0 |
| 10⁻³ | 435 | 433,5 | 0 |
| 10⁻² | 998 | 996,7 | 0 |

  La ventilation par cause et l'analyse sont présentes.
- Le tableau 3 est reproductible : une régénération donne les mêmes valeurs.

**Fichiers créés / modifiés :** `modem_G3/tableaux.py`, `modem_G3/resultats/tableau{1-entropie,2-rendements,3-erreurs}.md`.

**Écarts par rapport au brief (choix d'interprétation) :**
1. **Tableau 2.**
   - La ligne « avec stuffing » est mesurée sur toutes les trames **pleines** des 3 fichiers.
   - La ligne « fichier entier » est ajoutée **dans** le tableau principal, comme 5ᵉ ligne. Un tableau de détail par fichier suit.
   - Les bits par trame sont comptés en relisant les trames de `boucle.emettre` avec `extraire_trames`, puis en les ré-émettant avec `construire_trame` et `emettre_trame` (avec et sans `bit_stuffing`). C'est un comptage, pas une formule.
2. **Tableau 3 — « réussi ».** J'ai appliqué la règle à la lettre : il faut exactement une trame `crc_ok`, avec les données d'origine. Une trame acceptée avec des données fausses compte donc dans « Rejetées » et apparaît à part dans la colonne « Erreur non détectée » (0 sur toute la campagne).
3. **Tableau 3 — colonne « Tronquée » ajoutée** à la ventilation. Le brief listait 5 causes, mais le récepteur en produit une 6ᵉ, et c'est même la plus fréquente à p = 10⁻² (383). Elle s'explique par la désynchronisation du destuffing, et l'analyse le dit.
4. **Tableau 3 — section « Longueur réelle du flot émis ».** Elle compare la formule avec n = 568 et avec le n moyen mesuré (576,6 bits, à cause du stuffing). Cela explique en partie pourquoi les rejets mesurés dépassent légèrement la formule.
5. **Graines.**
   - Les mêmes 1 000 trames (graine 2026) servent pour les 3 valeurs de p.
   - Les inversions utilisent les graines 2027, 2028 et 2029.

**Blocages :** aucun. Rappel : l'énoncé exige que les mesures soient notées dans le journal **au moment où elles sont faites**. Il faudra relancer `python tableaux.py` en séance et y recopier les valeurs avec l'heure.
