# TASK-009 — Journal de laboratoire, README et déclaration d'IA

> ⚠️ **Cette tâche n'est pas pour Claude Code seul.** Claude Code prépare les gabarits et rassemble les faits ; **Vektor écrit les parties qui engagent sa compréhension**. Les deux sont signalées ci-dessous.

## Objectif
Produire les trois documents non logiciels du rendu : la page de journal au format de l'annexe B, le README du dossier remis, et la déclaration d'usage de l'IA au format de l'annexe D.

## Contexte à lire d'abord
- `docs/00-enonce.md` — **annexes B, C et D** (formats imposés)
- `docs/04-decisions.md` — matière première du README
- Les sections « Compte rendu » de TASK-001 à TASK-008 — matière première de l'annexe D

## Périmètre

### Part de Claude Code
1. **`journal/journal-module1.md`** — reproduire la structure de l'annexe B **à l'identique** : Séance n° / Date / Heure début-fin · Membres présents et rôle du jour · Objectifs de la séance · tableau de mesures (Heure | Mesure | Conditions | **Valeur obtenue** | **Valeur prédite**) · tableau des problèmes (Problème | Cause identifiée | Solution apportée) · Captures et photos (liste des fichiers de `mesures/`) · Jalons validés + case de visa.
   Pré-remplir **uniquement les faits vérifiables** : les objectifs (repris de la diapositive 6), les valeurs obtenues issues de `resultats/`, et les problèmes réellement rencontrés pendant TASK-001 à 008 avec leur cause et leur solution. Laisser la colonne « Valeur prédite » **vide** — elle vient de la fiche A1 de Vektor. Laisser vides les heures, les membres présents et le visa.

2. **`modem_G3/README.md`** — version finale, 25 lignes maximum : à quoi sert chaque fichier, comment lancer les tests, comment lancer la boucle locale sur un fichier imposé, comment régénérer les tableaux. C'est ce que l'enseignant lira en premier. Pas de prose, des commandes.

3. **`journal/erreurs-ia.md`** — rassembler les erreurs réellement commises pendant TASK-001 à 008 : ce qui a été produit de faux, **comment ça a été détecté** (quel test, quelle mesure), et la correction. Puiser dans les sections « Compte rendu » et « Écarts » des briefs. Si aucune erreur n'a été rencontrée, l'écrire franchement — ne rien inventer.

4. **`journal/annexe-D-brouillon.md`** — gabarit de l'annexe D au format imposé : Groupe / Outils d'IA utilisés, puis le tableau Partie du projet | Question posée à l'IA (résumé) | Ce qui a été repris | Ce qui a été modifié ou vérifié, et comment. Pré-remplir la colonne « Partie du projet » et un résumé factuel des demandes par tâche. Laisser les deux dernières colonnes à compléter par Vektor.

### Part de Vektor — non délégable
5. La colonne **« Valeur prédite »** du journal, recopiée de sa fiche A1
6. La colonne **« Ce qui a été modifié ou vérifié, et comment »** de l'annexe D — c'est sa vérification, pas celle de l'IA
7. Le choix de **l'erreur de l'IA** présentée à l'enseignant (section obligatoire de l'annexe D), parmi celles de `erreurs-ia.md`
8. Les **signatures** et le passage au visa de l'enseignant

> L'annexe D se clôt par « Nous certifions l'exactitude de cette déclaration » + signatures. Une déclaration pré-remplie par l'IA sur ce qu'un humain aurait vérifié serait fausse. Claude Code fournit les faits ; l'attestation appartient au groupe.

## Rappel du barème (annexe C)
A = réussi **et bien expliqué** · B = réussi, explication partielle · C = non réussi ou non expliqué. Le journal et la déclaration sont les traces écrites de la colonne « expliqué ».

## Critères d'acceptation
- [ ] `journal-module1.md` reprend la structure de l'annexe B champ pour champ
- [ ] Aucune valeur inventée : les cellules non mesurées restent vides
- [ ] La colonne « Valeur prédite » est laissée à Vektor
- [ ] `erreurs-ia.md` ne contient que des erreurs réellement survenues
- [ ] `README.md` tient en 25 lignes et donne des commandes exécutables telles quelles
- [ ] L'annexe D est un **brouillon** : les colonnes de vérification et les signatures restent vides

---
## Compte rendu (rempli par Claude Code)
**État :** ✅ part de Claude Code terminée (2026-11-25). La part de Vektor (points 5 à 8) reste à faire.

**Fait :**
- **`modem_G3/journal/journal-module1.md`** reprend la structure de l'annexe B champ pour champ :
  - séance, date, heures ;
  - membres et rôle du jour (R1 à R5, noms vides) ;
  - objectifs (les 4 de l'énoncé) ;
  - tableau de mesures, avec 24 lignes de valeurs **obtenues** tirées de `resultats/`, des tests et de `boucle.py` ;
  - tableau des problèmes : 8 problèmes réellement rencontrés, avec cause et solution ;
  - captures (`mesures/` est vide) ;
  - jalons, avec la case de visa.

  Restent vides : date, heures, membres, **« Valeur prédite »**, la ligne « fichier imposé », la ligne « durée à 300 bit/s » (question A1 q7, qui relève de la prédiction), et le visa. La convention du bit 7 de l'octet de contrôle y est signalée.
- **`modem_G3/README.md`** : version finale de 24 lignes, avec le rôle de chaque fichier et les commandes de tests, de boucle locale (fichiers de test et fichier imposé) et de tableaux. Il rappelle d'utiliser `py` sous Windows.
- **`modem_G3/journal/erreurs-ia.md`** : 4 erreurs réellement survenues, chacune avec sa détection et sa correction :
  1. estimations de Gc fausses (réflexion), détectée par une mesure ;
  2. littéral `bytes` invalide (construction), détectée par un test ;
  3. `0xBB6A` présentée comme générale (réflexion), détectée par un calcul ;
  4. `.replace` sans effet (construction), détectée par relecture, et signalée comme ne remplissant pas l'exigence de l'annexe D.
- **`modem_G3/journal/annexe-D-brouillon.md`** : gabarit de l'annexe D. Groupe, outils, et 10 lignes « Partie du projet / Question posée » pré-remplies. Les colonnes « repris » et « vérifié », la section Erreur et les signatures sont vides.
- Vérification finale : 4/4 fichiers de test passent, la boucle donne IDENTIQUES ×3, et les tableaux ont été régénérés.

**Fichiers créés / modifiés :** `modem_G3/journal/journal-module1.md`, `modem_G3/journal/erreurs-ia.md`, `modem_G3/journal/annexe-D-brouillon.md`, `modem_G3/README.md` (réécrit).

**Écarts par rapport au brief :**
- Le brief place `journal/` sans préciser sa racine. J'ai suivi l'architecture §3 : `modem_G3/journal/`.
- La date de séance est laissée vide, car elle n'est pas confirmée (`00-enonce.md`).
- Les valeurs du journal ont été obtenues **pendant la préparation**, pas en séance, et une note dans le journal le dit. L'énoncé exige de noter les mesures au moment où elles sont faites : il faut les remesurer en séance.

**Blocages :** aucun pour la part de Claude Code. Nettoyage laissé à faire à la main, car la suppression a été refusée par une vérification de sécurité : `modem_G3/sortie/` (fichiers reçus lors des essais de `boucle.py`) et les dossiers `__pycache__/`. Ils ne doivent pas figurer dans le dossier remis.
