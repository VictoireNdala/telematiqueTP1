# TP1 — Télématique (UNH, L3 IA)

**Étudiant :** NDALA MWENZE VICTOIRE (Vektor)
**Cours :** Télématique
**Dossier de travail :** `C:\Users\Admin\Documents\COURS\TELEMATIQUE\TP1`

---

## Rôles

| Agent | Rôle |
|---|---|
| **Claude (chat)** | Agent de réflexion : lecture de l'énoncé, analyse, architecture, découpage en tâches, rédaction des briefs, validation. |
| **Claude Code** | Agent de construction : exécute les briefs de `instructions-code/`, écrit le code et les livrables. |

Règle : Claude Code ne décide pas de l'architecture. Il applique un brief. Toute question d'architecture remonte au chat.

---

## État d'avancement

| # | Jalon | État |
|---|---|---|
| 0 | Mise en place du dossier et du suivi | ✅ Fait |
| 1 | Réception et lecture des documents du TP | 🟡 Module 1 reçu — annexes A1 et D manquantes |
| 2 | Analyse et reformulation de l'énoncé (`docs/01-analyse.md`) | ✅ Fait |
| 3 | Architecture technique (`docs/02-architecture.md`) | ✅ Alignée sur le squelette de l'annexe E |
| 4 | Plan d'exécution découpé en tâches (`docs/03-plan.md`) | ✅ **9 briefs rédigés** |
| 5 | Construction par Claude Code | ⬜ |
| 6 | Validation et rendu (`docs/05-validation.md`) | ⬜ |

---

## Arborescence

```
TP1/
├── README.md               ← ce fichier : point d'entrée et état d'avancement
├── CLAUDE.md               ← contexte automatique pour Claude Code
├── docs/
│   ├── 00-enonce.md        ← énoncé du TP retranscrit (source de vérité)
│   ├── 01-analyse.md       ← compréhension, contraintes, livrables attendus
│   ├── 02-architecture.md  ← architecture et choix techniques
│   ├── 03-plan.md          ← parcours étape par étape
│   ├── 04-decisions.md     ← journal des décisions (pourquoi tel choix)
│   └── 05-validation.md    ← checklist de vérification avant rendu
├── instructions-code/      ← un fichier TASK-xxx.md par tâche confiée à Claude Code
├── sources/                ← documents originaux du TP (PDF, DOCX, images…)
└── livrables/              ← ce qui sera effectivement remis
```

---

## Le projet, en une phrase

Transmettre un fichier entre deux PC **sans réseau**, uniquement par la carte son. Le module 1 construit toute la partie numérique — codage source, tramage, CRC — et la valide en boucle locale, sans son.

## Bloquants à lever

| # | Bloquant | Impact |
|---|---|---|
| ~~1~~ | ~~Numéro de groupe~~ | ✅ **G3** — adresse `0x13`, f0 = 2 900 Hz, f1 = 3 100 Hz, N = 64 o |
| ~~2~~ | ~~Fiches A1 et annexe D~~ | ✅ Reçues dans `Annexes_TD_Modem_Acoustique (1).pdf` |
| 3 | **Pages 1 à 16 de l'énoncé général** | Le fichier d'annexes démarre page 17 : barème, consignes de rendu et protocoles détaillés manquent |
| 4 | **Le squelette de code distribué par l'enseignant** | L'annexe E dit qu'un squelette est fourni. Sans lui, on risque de réécrire ce qui existe déjà |

## Paramètres du groupe G3

| Paramètre | Valeur |
|---|---|
| Adresse | `0x13` |
| f0 (bit « 0 ») | 2 900 Hz |
| f1 (bit « 1 ») | 3 100 Hz |
| Données par trame (N) | **64 octets** |
| Trame complète | 71 octets = **568 bits** |
| Rendement théorique | **90,14 %** |

## Prochaine action

Passer les 9 briefs de `instructions-code/` à Claude Code, dans l'ordre. Module 1 entièrement spécifié.
