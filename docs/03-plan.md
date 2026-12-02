# 03 — Plan d'exécution

> Chaque tâche donne lieu à un brief `instructions-code/TASK-xxx.md` rédigé par l'agent de réflexion et exécuté par Claude Code.
> Aucune tâche ne démarre avant que `02-architecture.md` soit validé.

## Jalons

| ID | Tâche | Dépend de | Agent | Livrable | État |
|---|---|---|---|---|---|
| TASK-001 | Squelette `modem_G3/`, `config.py`, `requirements.txt`, `env_check.py` | — | Code | arborescence + test d'installation | 📋 **brief prêt** |
| TASK-002 | `crc.py` bit à bit + `test_crc.py` | 001 | Code | **jalon J1** : `0x29B1` | 📋 **brief prêt** |
| TASK-003 | `source.py` complet (dont `construire_entete`) + 3 fichiers de test + `test_source.py` | 001 | Code | entropie, compression, en-tête | 📋 **brief prêt (révisé annexe E)** |
| TASK-004 | `trame.py` : `octet_vers_bits_8N1/8E2`, `bits_8N1_vers_octets` (recherche du start) | 001 | Code | encodage/décodage asynchrone réversible | 📋 **brief prêt** |
| TASK-005 | `trame.py` : `bit_stuffing`/`bit_destuffing`, `construire_trame`, `emettre_trame`, `extraire_trames` → `list[dict]` | 002, 004 | Code | TLM-HDLC opérationnel et robuste au bruit | 📋 **brief prêt** |
| TASK-006 | `trame.py` : `decouper`, `octet_controle` (l'en-tête est passée à TASK-003, annexe E) | 003, 005 | Code | segmentation + octet de contrôle | 📋 **brief prêt** |
| TASK-007 | `boucle.py` + `test_boucle.py` | 006 | Code | **jalon J2** : SHA-256 identiques sur 3 fichiers | 📋 **brief prêt** |
| TASK-008 | **`tableaux.py`** → les 3 tableaux de l'énoncé (nom changé : `mesures.py` appartient à l'enseignant) | 007 | Code | `resultats/tableau{1,2,3}.md` | 📋 **brief prêt** |
| TASK-009 | Journal de laboratoire (**format annexe B**), README, déclaration IA (**format annexe D**) | 008 | Vektor + réflexion | page visée + annexe D remplie | 📋 **brief prêt** |
| — | Relecture et appropriation du code | après chaque tâche | **Vektor seul** | capacité à expliquer chaque ligne | ⬜ |
| — | Fiche de prédiction A1 | début de séance | **Vektor seul, sans machine** | fiche remise | ⬜ |

## Ordre d'exécution et chemin critique

```
TASK-001
   ├──▶ TASK-002 (CRC) ──────┐
   ├──▶ TASK-004 (async) ────┴──▶ TASK-005 (HDLC) ──┐
   └──▶ TASK-003 (source) ───────────────────────────┴──▶ TASK-006 ──▶ TASK-007 ──▶ TASK-008 ──▶ TASK-009
```

**Chemin critique :** 001 → 004 → 005 → 006 → 007 → 008. Les tâches 002 et 003 sont indépendantes et peuvent être traitées en parallèle si on travaille à plusieurs, ou intercalées en cas de blocage sur le chemin critique.

**Pourquoi le CRC en premier malgré tout :** le jalon J1 peut tomber à n'importe quel moment de la séance et c'est une interrogation orale. Autant l'avoir acquis tôt.

## Correspondance avec le déroulement imposé des 4 heures

| Créneau de l'énoncé | Tâches couvertes |
|---|---|
| 0:00 — Prédiction (fiche A1) | **Vektor seul**, aucune machine |
| 0:30 — Installer | TASK-001 |
| 1:10 — Codage source | TASK-003 |
| 2:00 — Tramage + CRC | TASK-002, 004, 005, 006, 007 |
| 3:00 — Mesures | TASK-008 |
| 3:40 — Bilan | TASK-009 |

> Si tout est construit avant la séance, le temps de la séance passe en vérification, mesures faites sur place et appropriation du code. C'est le bon usage : les mesures doivent être relevées au moment où elles sont faites.

## Définition de « terminé »

Une tâche est terminée quand les quatre conditions sont réunies :

1. Le livrable existe à l'emplacement prévu par `02-architecture.md`
2. Ses tests passent, exécutables en une seule commande
3. Le « Compte rendu » du brief est rempli par Claude Code
4. **Vektor a relu le code et peut en expliquer chaque ligne** — sinon la tâche repart en simplification

La condition 4 n'est pas une formalité : c'est le critère noté par l'enseignant.
