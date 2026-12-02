# 04 — Journal des décisions

Une ligne par décision structurante. Format court, daté, avec la raison.

| Date | Décision | Raison | Prise par |
|---|---|---|---|
| 2026-11-25 | Séparation réflexion (chat) / construction (Claude Code), suivi par fichiers Markdown dans `docs/` | Traçabilité du raisonnement et briefs reproductibles pour l'agent de construction | Vektor + Claude |
| 2026-11-25 | CRC-16 = variante **CCITT-FALSE** (poly 0x1021, init 0xFFFF, non réfléchi, xorout 0x0000) | Seule variante donnant la valeur de contrôle imposée 0x29B1 ; vérifié par calcul contre X-25 (0x906E) et KERMIT (0x2189) | Claude |
| 2026-11-25 | Les 2 octets du CRC émis poids fort d'abord | Non spécifié par l'énoncé ; choix figé maintenant car l'échange entre groupes du module 3 en dépendra | Claude — à confirmer avec l'enseignant |
| 2026-11-25 | Trame d'en-tête de 32 octets exactement (magie 4 + compression 1 + tailles 4+4 + longueur nom 1 + nom 18) | Doit tenir dans le plus petit N des groupes (32 o) ; explique la limite de 18 caractères de l'énoncé | Claude |
| 2026-11-25 | Contrat d'interface entre modules = flot de bits en `list[int]` de 0/1 | Permet au module 2 (FSK) de se brancher sans modifier `trame.py` ; explicable en une phrase à l'oral | Claude |
| 2026-11-25 | CRC implémenté bit à bit, pas par table précalculée | Le jalon J1 exige d'expliquer le polynôme ; la boucle est la définition, la table est une optimisation opaque | Claude |
| 2026-11-25 | Un seul récepteur (`extraire_trames`) pour la boucle locale **et** les mesures d'erreurs | Mesurer avec un autre code que celui de la démo invaliderait les chiffres | Claude |
| 2026-11-25 | Colonne « rendement mesuré » obtenue en comptant les bits émis, jamais par la formule | Sinon la mesure est circulaire et l'écart théorie/mesure — ce que l'enseignant veut voir — disparaît | Claude |
| 2026-11-25 | Compression zlib conditionnelle (brut si zlib n'aide pas) | zlib grossit `aleatoire.bin` ; justifie le drapeau de compression de l'en-tête | Claude |
| 2026-11-25 | PDF source laissé à la racine au lieu de `sources/` | Le déplacement exige une permission de suppression sur le dossier, disproportionnée pour un rangement | Claude |
| 2026-11-25 | Groupe **G3** : adresse 0x13, f0 = 2900 Hz, f1 = 3100 Hz, N = 64 octets. Dossier remis = `modem_G3/` | Confirmé par Vektor | Vektor |
| 2026-11-25 | Ordre des octets du CRC **confirmé** : poids fort d'abord | Vérifié par calcul : seul cet ordre donne CRC(trame + CRC) = 0x0000, ce qui permet au récepteur de tester `== 0` sans séparer le CRC du message. Lève l'hypothèse A2. | Claude |
| 2026-11-25 | Tests exécutables **sans pytest** (asserts + bloc `__main__` + `lancer_tests.py`) | Une dépendance en moins à installer le jour du TP, et chaque fichier de test reste lisible et explicable à l'oral | Claude |
| 2026-11-25 | Génération des fichiers de test placée dans `tests/generer_fichiers.py`, pas dans `source.py` | `source.py` reste un module de codage source ; les fixtures appartiennent aux tests. Amende la §3 de l'architecture. | Claude |
| 2026-11-25 | Qc / ζc / Gc calculés sur la taille **réelle** produite par zlib, pas sur la taille transmise | Sinon `aleatoire.bin` afficherait Gc = 0 % au lieu d'un gain négatif, et la question de l'énoncé (« pourquoi ça ne compresse pas ? ») perdrait sa démonstration chiffrée | Claude |
| 2026-11-25 | Fichiers de test générés avec `random.Random(graine)` et non `os.urandom` | Les chiffres des tableaux doivent être reproductibles à l'identique | Claude |
| 2026-11-25 | **Règle générale : les signatures de l'annexe E gagnent toujours** sur mes propositions | Barème où « bien expliqué » vaut autant que « réussi » (annexe C) : faire lire à l'enseignant une structure qu'il ne reconnaît pas est un handicap gratuit | Claude |
| 2026-11-25 | `crc16` → `crc16_ccitt(donnees, init=0xFFFF)` | Signature imposée annexe E | Annexe E |
| 2026-11-25 | `compresser()` renvoie `bytes` sans drapeau ; la décision de compresser remonte dans `boucle.py` | Signature imposée ; et `construire_entete` reçoit `compression` en paramètre, donc l'enseignant a prévu que l'appelant décide | Annexe E |
| 2026-11-25 | `construire_entete` déplacé de `trame.py` vers `source.py` | Emplacement imposé annexe E ; cohérent car l'en-tête décrit le fichier source | Annexe E |
| 2026-11-25 | `extraire_trames` renvoie `list[dict]` avec une clé `crc_ok` ; les trames rejetées restent dans la liste | Signature imposée. Bénéfice : le tableau 3 compte les `crc_ok == False` du vrai récepteur, sans second parseur | Annexe E + Claude |
| 2026-11-25 | `stuffer`/`destuffer` → `bit_stuffing`/`bit_destuffing` ; `encoder_8n1` → brique `octet_vers_bits_8N1(o)` par octet | Noms et granularité imposés annexe E | Annexe E |
| 2026-11-25 | Mon `mesures.py` renommé **`tableaux.py`** | `fourni/mesures.py` appartient à l'enseignant et `mesures/` est le dossier de captures de l'annexe B : trois collisions de nom évitées | Claude |
| 2026-11-25 | `FE` corrigé de 44100 à **48000** Hz ; ajout de `R = 300` bauds | Annexe E (`fe=48000`) et annexe A1 question 7 (300 bit/s) | Annexe E |
| 2026-11-25 | Chaque fonction tient en **10 à 40 lignes** | Contrainte explicite de l'annexe E | Annexe E |
| 2026-11-25 | Hypothèse A7 **confirmée** : `n = 8 × (N + 7)` = 568 bits pour G3 | Annexe A1 question 6 l'écrit littéralement | Annexe A1 |
| 2026-11-25 | Hypothèse A4 **confirmée** : chaque trame porte ses deux fanions | Annexe A1 q4 (« compter tous les octets de service ») + q6 (`n = 8 × (N+7)`) : le compte ne tombe sur 7 octets de service que si les 2 fanions sont inclus | Annexe A1 |
| 2026-11-25 | Hypothèse A6 **révisée** : l'injection d'erreurs couvre tout le flot, fanions inclus | `n = 568` inclut les fanions, donc la formule porte sur la trame complète. Définition retenue : « trame rejetée » = non correctement délivrée (CRC invalide OU trame introuvable OU longueur incohérente OU destuffing impossible), avec ventilation par cause | Claude |
| 2026-11-25 | `bit_destuffing` signale six `1` consécutifs en levant `ValueError`, intercepté par `extraire_trames` (→ `erreur = "destuffing"`) | Le brief laisse le choix ; la signature imposée `-> list[int]` ne laisse pas de place à un indicateur sans la modifier | Claude Code (TASK-005) |
| 2026-11-25 | Segment entre fanions dont le nombre de bits n'est pas multiple de 8, **ou** de moins de 5 octets → `erreur = "tronquee"` ; champ longueur ≠ taille réelle ou > N → `"longueur"`. Contrôles dans l'ordre du brief : destuffing → taille → longueur → CRC | Le brief liste les contrôles et les 4 motifs sans dire quel motif va avec « non multiple de 8 » | Claude Code (TASK-005) |
| 2026-11-25 | Dans le dict d'une trame rejetée, les champs illisibles valent `0` (entiers) ou `b""` (données) ; seul `erreur` fait foi | Garder les types de l'architecture §4.2 (`int`, `bytes`) plutôt qu'introduire `None` | Claude Code (TASK-005) |
| 2026-11-25 | Outils internes `_positions_fanions` et `_analyser_segment` dans `trame.py` (marqués AJOUT) | Garder `extraire_trames` sous 40 lignes (annexe E) | Claude Code (TASK-005) |
| 2026-12-02 | Module 3 (`livrables/module3_G3`) : le récepteur ARQ n'envoie un NAK que si le morceau rejeté ressemble à une trame G3 (déstuffing possible, octets entiers, 5 à N+5 octets, adresse 0x13) ; le démodulateur refuse la porteuse courte de 2 bits (`porteuse_courte=False`) | Le bruit de la pièce produisait de faux NAK (37/40) et de fausses porteuses (40/40), qui couvraient la vraie trame par l'air. Après correction : 0/40 | Claude Code |
| 2026-12-02 | « Accélérer » réalisé par un mode `bell202` : 1 200 bauds, f0 = 2 200 Hz, f1 = 1 200 Hz (convention inverse), R passé en paramètre à `moduler`/`demoduler` | Diapositive 5 (« la norme Bell 202 du module 3 ») ; les diapositives du module 3 manquent, choix à confirmer avec l'enseignant | Claude Code |
