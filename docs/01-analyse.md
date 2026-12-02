# 01 — Analyse et compréhension

## 1. Ce qui est réellement demandé

**En une phrase :** construire en Python la partie **numérique** d'un modem acoustique — tout sauf le son — et prouver par la mesure qu'elle est correcte.

Trois livrables de nature différente, qui comptent tous :

1. **Un logiciel** — `source.py`, `crc.py`, `trame.py`, `tests/`
2. **Des mesures chiffrées** — trois tableaux à remplir avec des vraies valeurs obtenues en exécutant le code
3. **Une compréhension défendable à l'oral** — l'enseignant interroge n'importe qui sur n'importe quelle partie

> ⚠️ **Lecture importante de l'énoncé :** ce n'est pas un TP de programmation, c'est un TP de **mesure**. Le code est l'instrument, pas le but. Un code parfait avec des tableaux vides = TP raté. C'est pourquoi le découpage en tâches place les mesures comme livrable de premier rang, pas comme une finition.

## 2. Notions de télématique mobilisées

| Notion | Où elle apparaît |
|---|---|
| Entropie de Shannon, redondance, limite de compression | Étape 2 — codage source |
| Codage source / compression sans perte (DEFLATE via zlib) | Étape 2 |
| Transmission **asynchrone** : start/stop, bit de parité | 8N1, 8E2 |
| Transmission **synchrone orientée bit** (HDLC) : fanion, transparence | TLM-HDLC, bit stuffing |
| Détection d'erreurs par CRC, arithmétique polynomiale modulo 2 | `crc.py`, jalon J1 |
| Rendement de protocole / surcoût d'encapsulation | Étape 4, tableau 1 |
| Passage taux d'erreur **binaire** → taux d'erreur **de trame** | Étape 4, tableau 2 |
| Intégrité par fonction de hachage (SHA-256) | Boucle locale, jalon J2 |
| FDMA, FSK, Bell 103/202 | Préparé ici (paramètres du groupe), exploité modules 2-3 |

## 3. Livrables attendus

| # | Livrable | Forme | Critère de réussite |
|---|---|---|---|
| L1 | `crc.py` | module Python | `CRC(b"123456789") == 0x29B1` — **jalon J1** |
| L2 | `source.py` | module Python | H, Qc, ζc, Gc calculés sur les 3 fichiers de test |
| L3 | `trame.py` | module Python | 8N1, 8E2, TLM-HDLC + stuffing/destuffing réversibles |
| L4 | `tests/` | tests automatisés | tous verts, exécutables en une commande |
| L5 | Boucle locale | démonstration | SHA-256 identiques sur 3 fichiers + 1 fichier imposé — **jalon J2** |
| L6 | Tableau entropie/compression | tableau rempli | 3 lignes × 5 colonnes, valeurs réelles |
| L7 | Tableau rendements | tableau rempli | 4 lignes × 2 colonnes (théorique **et** mesuré) |
| L8 | Tableau erreurs détectées | tableau rempli | 3 lignes × 3 colonnes |
| L9 | Page de journal de laboratoire | document | visée par l'enseignant en fin de séance |
| L10 | Déclaration d'usage de l'IA | annexe D | + **une erreur de l'IA** détectée par un test et corrigée |
| L11 | Sauvegarde `modem_G3/` | 2 supports | — |

## 4. Contraintes techniques

- **Langage :** Python. Paquets : `numpy`, `scipy`, `sounddevice`, `matplotlib`. Logiciel : Audacity.
- **Interdits formellement :** `amodem`, `ggwave`, `pyaudible`, et tout appel à `minimodem` depuis le programme. Sanction annoncée : 0 à la partie concernée.
- **Conséquence directe :** le CRC et le bit stuffing s'écrivent **à la main**. Pas de `crcmod`, pas de `binascii.crc_hqx`, pas de bibliothèque HDLC. `zlib` reste permis : c'est du codage source, pas un modem.
- **Pas de son dans le module 1.** Tout se valide en boucle locale, en mémoire. Le seul usage de l'audio est le test d'installation (tonalité 1 kHz).
- **Nom du dossier projet imposé :** `modem_G3/` avec x = numéro de groupe.
- **Chaque ligne de code doit être explicable.** Cela interdit les astuces illisibles : pas de table CRC précalculée sans la version bit-à-bit à côté, pas de one-liner cryptique.

## 5. Points ambigus et hypothèses retenues

| # | Point | Décision | Statut |
|---|---|---|---|
| **A1** | Variante exacte du CRC-16 | CRC-16/CCITT-FALSE : poly `0x1021`, init `0xFFFF`, **non réfléchi**, xorout `0x0000` | ✅ **Résolu par calcul** |
| **A2** | Ordre des 2 octets du CRC sur la ligne | Octet de poids fort d'abord (big-endian) | ✅ **Résolu par calcul** — seul ordre donnant la propriété d'auto-vérification |
| **A3** | Structure exacte de la trame d'en-tête | Définie par nous, 32 octets pile | ✅ Résolu, cohérent avec l'énoncé |
| **A4** | Fanions partagés entre trames consécutives ? | Non : chaque trame porte ses deux fanions | ✅ **Confirmé par l'annexe A1 q4** — les 7 octets de service incluent les 2 fanions |
| **A5** | Périmètre du bit stuffing | Tout ce qui est entre les fanions (Adresse → CRC inclus) ; les fanions ne sont jamais stuffés | 🟡 Hypothèse (conforme HDLC) |
| **A6** | Où injecter les erreurs | Sur **tout** le flot émis, fanions inclus ; « trame rejetée » = trame non correctement délivrée, avec ventilation des causes | ✅ **Révisé** — n = 568 compte les fanions, l'injection doit donc les couvrir |
| **A7** | Quel `n` dans 1 − (1 − p)ⁿ | `n = 8 × (N + 7)` = **568 bits** pour G3 | ✅ **Confirmé par l'annexe A1, question 6** |
| **A8** | Compression systématique ou conditionnelle ? | Conditionnelle, mais **la décision remonte à l'appelant** : `compresser()` a la signature imposée `-> bytes` sans drapeau, et c'est `boucle.py` qui choisit et renseigne le champ `compression` de l'en-tête | ✅ Résolu par l'annexe E |
| **A9** | Entropie mesurée sur quel fichier | Sur le fichier **brut**, avant compression | 🟡 Hypothèse (lecture du tableau) |
| **A10** | Groupe de Vektor | **G3** : adresse `0x13`, f0 = 2 900 Hz, f1 = 3 100 Hz, N = 64 octets | ✅ Résolu |

### A1 — Détail, parce que c'est le piège central du TP

J'ai calculé les trois variantes classiques sur la chaîne `"123456789"` :

| Variante | Paramètres | Résultat |
|---|---|---|
| **CCITT-FALSE** | poly `0x1021`, init `0xFFFF`, non réfléchi, xorout `0x0000` | **`0x29B1`** ✅ |
| X-25 (le vrai HDLC) | poly `0x8408` réfléchi, init `0xFFFF`, xorout `0xFFFF` | `0x906E` ❌ |
| KERMIT | poly `0x8408` réfléchi, init `0x0000` | `0x2189` ❌ |

Seule la première donne la valeur imposée. Donc : **CRC calculé bit de poids fort en premier (MSB first)**.

**Le piège :** l'énoncé dit aussi « chaque octet est émis bit de poids faible en premier (LSB first) ». Ce sont **deux ordres de bits différents qui coexistent dans le même programme** :
- Le **calcul** du CRC parcourt les octets MSB d'abord
- L'**émission** sur la ligne sort les bits LSB d'abord

Les confondre donne un CRC qui passe les tests unitaires mais casse la boucle locale, ou l'inverse. C'est exactement le genre d'erreur que l'enseignant cherche en interrogeant sur « le polynôme et la valeur initiale ». À écrire noir sur blanc dans le code et dans le journal.

À noter aussi pour l'oral : le vrai HDLC utilise X-25, pas CCITT-FALSE. L'énoncé impose volontairement une variante simplifiée. Savoir dire « notre TLM-HDLC n'est pas le HDLC de l'UIT, voici la différence » est un point marqué.

### A2 — Pourquoi le poids fort d'abord, et pas l'inverse

Vérifié par calcul sur une trame G3 réelle :

| Ce qu'on calcule | Résultat |
|---|---|
| `CRC(message)` | `0x9C4F` |
| `CRC(message + CRC, poids fort d'abord)` | **`0x0000`** |
| `CRC(message + CRC, poids faible d'abord)` | `0xBB6A` |

En émettant l'octet de poids fort en premier, le récepteur n'a pas besoin de séparer le CRC du message : il recalcule le CRC sur **toute** la trame, CRC inclus, et teste `== 0`. C'est plus simple, moins sujet aux erreurs d'indice, et c'est une propriété mathématique du CRC — pas une convention qu'on aurait choisie au hasard. Réponse toute prête si l'enseignant demande pourquoi cet ordre.

### A3 — Pourquoi 18 caractères pour le nom de fichier

L'en-tête doit tenir dans une seule trame, donc dans N octets de données. Le plus petit N des groupes est **32**. Structure proposée :

| Champ | Taille |
|---|---|
| Magie `"TLM1"` | 4 o |
| Drapeau de compression | 1 o |
| Taille originale (uint32) | 4 o |
| Taille transmise (uint32) | 4 o |
| Longueur du nom | 1 o |
| Nom du fichier | 18 o |
| **Total** | **32 o** |

Ça tombe **exactement** sur 32. La limite de 18 caractères de l'énoncé n'est pas arbitraire : c'est ce qui reste quand on a placé le reste. Bonne confirmation que la structure proposée est celle qu'attend l'enseignant.

### A7 — Valeurs de référence calculées

Rendements théoriques :

| Format | Calcul | Théorique |
|---|---|---|
| 8N1 | 8 / 10 | **80,00 %** |
| 8E2 | 8 / 12 | **66,67 %** |
| TLM-HDLC, N = 32 | 32 / 39 | **82,05 %** (trame = 312 bits) |
| TLM-HDLC, N = 48 | 48 / 55 | **87,27 %** (trame = 440 bits) |
| TLM-HDLC, N = 64 | 64 / 71 | **90,14 %** (trame = 568 bits) |

Taux d'erreur de trame attendus, 1 − (1 − p)ⁿ :

| N (octets) | n (bits) | p = 10⁻⁴ | p = 10⁻³ | p = 10⁻² |
|---|---|---|---|---|
| 32 | 312 | 3,07 % | 26,8 % | 95,65 % |
| 48 | 440 | 4,30 % | 35,6 % | 98,80 % |
| **64 — G3** | **568** | **5,52 %** → ~55/1000 | **43,35 %** → ~434/1000 | **99,67 %** → ~997/1000 |

Capacité de détection vérifiée par balayage exhaustif sur une trame G3 complète (568 bits) :

| Type d'erreur | Détectées |
|---|---|
| 1 bit inversé, toutes positions | 536 / 536 — **100 %** |
| 2 bits inversés, toutes les paires | 143 380 / 143 380 — **100 %** |
| Erreurs non détectées, cas général | ≈ 1 / 2¹⁶ = 0,015 trame pour 1 000 |

> Ces valeurs servent de **garde-fou** : si le code mesure très loin de là, c'est le code qui a tort. Elles ne servent **pas** à remplir la fiche A1 (voir §7).

**Observation à mettre dans le journal :** le nombre de trames *rejetées par le CRC* sera légèrement **inférieur** au nombre de trames *erronées* prédit par la formule. C'est normal, ce n'est pas un bug : un CRC-16 laisse passer environ 1 erreur sur 2¹⁶ ≈ 1 sur 65 536. L'écart mesuré est précisément la capacité de détection résiduelle du code. Savoir expliquer cet écart vaut plus que de le masquer.

## 6. Hors périmètre du module 1

- ❌ Modulation et démodulation FSK → module 2 (seule exception : le test d'installation à 1 kHz)
- ❌ ARQ et retransmission → module 3 (mais l'octet de contrôle réserve déjà ses bits)
- ❌ Compatibilité Bell 103 et échange entre groupes → modules 2-3
- ❌ Mesures de TEB sur canal réel, courbes S/B → modules 2-3

**Mais** l'architecture est conçue dès maintenant pour que les modules 2 et 3 se branchent **sans réécrire** le module 1. Le point de raccordement est explicite : le **flot de bits**. Le module 1 produit un flot de bits, le module 2 le transformera en son. Rien d'autre à l'interface.

## 7. Le vrai risque de ce TP, et ce qu'on ne peut pas déléguer

Le code n'est pas le risque. Les trois risques réels :

1. **L'oral.** « Expliquer chaque ligne » est une contrainte de conception, pas une formalité. Chaque brief passé à Claude Code impose du code commenté en français et sans astuce illisible — et après chaque tâche, tu relis. Si une partie te reste opaque, on la réécrit plus simplement, même si elle marche.

2. **Les mesures notées au moment où elles sont faites.** L'énoncé l'exige explicitement. Reconstituer les tableaux après coup se voit et se sanctionne.

3. **La fiche A1.** Elle est ramassée en **début** de séance, remplie **sans ordinateur ni téléphone**, et comparée à tes mesures à la fin. Toute sa valeur pédagogique est dans l'écart entre ce que tu prévoyais et ce que tu as mesuré. Donc : ce qu'on prépare ensemble, c'est que tu **sache raisonner** sur l'entropie, le rendement et le CRC — pas que tu arrives avec les réponses. Les valeurs de référence du §5 sont là pour vérifier le code **après** la mesure, pas pour alimenter la fiche. Si tu la remplis avec des chiffres mémorisés, tu perds l'exercice et tu ne survivras pas à la question de suivi.

4. **La déclaration d'usage de l'IA + une erreur de l'IA à présenter.** À tenir à jour **au fil de l'eau**, pas à reconstruire à la fin. Chaque brief a une section « Compte rendu » qui sert de matière première. Et une vraie erreur arrivera — c'est statistiquement certain sur un TP de cette taille. Le jour où un test tombe en rouge : on l'archive dans `journal/erreurs-ia.md` au lieu de corriger discrètement.


---

## 8. Ce que les annexes ont changé (révision du 2026-11-25, 10 h 50)

L'annexe E impose un **squelette de code de l'enseignant**. Règle adoptée : **ses signatures gagnent**, toujours. Un code qui ne suit pas le squelette oblige l'enseignant à lire une structure qu'il ne reconnaît pas — avec un barème où « bien expliqué » vaut autant que « réussi », c'est un handicap gratuit.

| # | Conflit avec mon architecture initiale | Résolution |
|---|---|---|
| C1 | `crc16()` → imposé : **`crc16_ccitt(donnees, init=0xFFFF)`** | Renommer. `init` devient un paramètre avec valeur par défaut. |
| C2 | `compresser() -> tuple[bytes, bool]` → imposé : **`-> bytes`** | La règle conditionnelle remonte dans `boucle.py`, qui décide et renseigne le champ `compression` de l'en-tête. `compresser()` compresse, point. |
| C3 | `construire_entete` était dans `trame.py` → imposé : **dans `source.py`** | Déplacer. Cohérent : l'en-tête décrit le fichier source. |
| C4 | `encoder_8n1(bytes)` → imposé : **`octet_vers_bits_8N1(o: int)`**, par octet | La fonction imposée devient la brique ; mes versions sur `bytes` deviennent de simples enveloppes. |
| C5 | `extraire_trames -> tuple[list, dict]` → imposé : **`-> list[dict]`** | Chaque dict décrit une trame détectée **et porte `crc_ok`**. Les trames rejetées restent dans la liste. Meilleur, en fait : les mesures d'erreurs comptent les `crc_ok == False` du vrai récepteur, sans second code. |
| C6 | `stuffer` / `destuffer` → imposé : **`bit_stuffing` / `bit_destuffing`** | Renommer. |
| C7 | `FE = 44100` → annexes : **`fe = 48000`** | Corriger `config.py`. Ajouter `R = 300` bauds (annexe A1 q7). |
| C8 | Mon `mesures.py` **écrase** `fourni/mesures.py` de l'enseignant | Renommer en **`tableaux.py`**. `mesures/` reste un dossier de captures, comme l'exige l'annexe B. |
| C9 | Longueur des fonctions libre | Annexe E : **10 à 40 lignes** par fonction. Devient un critère d'acceptation. |

**Ce qui ne change pas :** la variante du CRC (CCITT-FALSE), l'ordre des octets du CRC, l'en-tête de 32 octets, le contrat « flot de bits en `list[int]` », le principe d'un seul récepteur, le rendement mesuré par comptage. Mes ajouts hors squelette (`boucle.py`, `tableaux.py`, `env_check.py`, `statistiques()`) restent — ce sont des **compléments**, pas des substitutions : toutes les fonctions imposées existent avec leur signature exacte.

## 9. Nouveau bloquant : il manque les pages 1 à 16

Le fichier d'annexes porte l'en-tête « Partie I — Énoncé étudiants » et démarre **page 17**. L'énoncé général — 16 pages — n'est pas dans le dossier. C'est là que se trouvent très probablement : le barème détaillé, les consignes de rendu, les protocoles précis des modules 2 et 3, et peut-être des précisions sur l'en-tête et le découpage qui lèveraient mes hypothèses restantes (A4, A5, A6).

Et surtout : **le squelette de code existe en tant que fichier**, distribué par l'enseignant. Travailler sans lui, c'est risquer de réécrire ce qui est déjà fourni.


## 10. Le décompte des 7 octets de service (révision du 2026-11-25, 11 h)

L'annexe A1 question 4 demande le rendement « sans bit stuffing (**compter tous les octets de service**) », et la question 6 donne `n = 8 × (N + 7)`. Ces deux énoncés se recoupent et lèvent deux hypothèses d'un coup :

| Octet de service | Taille |
|---|---|
| Fanion ouvrant | 1 o |
| Adresse | 1 o |
| Contrôle | 1 o |
| Longueur | 1 o |
| CRC-16 | 2 o |
| Fanion fermant | 1 o |
| **Total** | **7 o** |

Le compte tombe sur 7 **seulement si les deux fanions sont comptés**. Pour G3 : 1+1+1+64+2 = 69 octets de trame, plus 2 fanions = 71 octets = **568 bits**, ce qui est exactement `8 × (64 + 7)`.

**Deux conséquences :**

1. **A4 est confirmée.** Chaque trame porte ses deux fanions, sans partage entre trames consécutives. Avec des fanions partagés on compterait 6 octets de service, pas 7.

2. **A6 doit être révisée.** Puisque `n = 568` inclut les fanions, la formule `1 − (1 − p)ⁿ` donne la probabilité qu'**une trame complète, fanions comprise**, porte au moins un bit inversé. L'injection d'erreurs doit donc couvrir tout le flot émis, fanions inclus — et non seulement l'intérieur de la trame comme je l'avais supposé.

Mais alors une trame dont un **fanion** est touché n'est pas « rejetée par le CRC » : elle n'est simplement plus détectée comme trame. D'où la définition retenue pour le tableau 3 :

> **Trame rejetée = trame non correctement délivrée**, c'est-à-dire : CRC invalide, **ou** trame introuvable (fanion corrompu), **ou** champ longueur incohérent, **ou** destuffing impossible.

Et `tableaux.py` publie la **ventilation par cause**. C'est là que se gagne un A plutôt qu'un B : savoir dire « sur 434 trames erronées attendues à p = 10⁻³, j'en compte X rejetées par le CRC et Y perdues par corruption de fanion » montre qu'on a compris la différence entre *détecter une erreur* et *délimiter une trame*. Les deux sont des fonctions distinctes du tramage par fanion.
