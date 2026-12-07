# La Ligne 0x13 — guide des concepts, station par station

Groupe G3 · TP Télématique, modem acoustique · L3 Intelligence Artificielle, UNH

Ce guide suit le diaporama (le site `site/index.html`) page par page. Pour chaque station :

- **Sur la page** : ce que le public voit.
- **Le concept** : l'idée expliquée simplement, puis plus précisément.
- **Les chiffres** : ce qu'il faut savoir calculer de tête.
- **Dans notre code** : où ça se trouve dans `module3_G3/`.
- **Questions possibles** : ce que l'enseignant peut demander, avec une réponse courte.

L'enseignant interroge n'importe qui sur n'importe quelle partie, et l'explication compte autant que le résultat. Chacun doit donc avoir lu tout le guide, pas seulement ses stations.

> **Les chiffres de ce guide** sont soit des calculs (durée d'un bit, bande occupée, rendement…), soit des résultats de **simulation** signalés comme tels. Nos **mesures par l'air** (bande, S/B, TEB, débit utile) ne sont pas encore saisies : là où elles manquent, le guide écrit « *nos valeurs* ». Ne jamais citer à l'oral un chiffre que l'on n'a pas mesuré.

---

## Vue d'ensemble : la ligne complète

Un fichier part d'un ordinateur et arrive sur un autre, **par le son**. Chaque étape a un rôle précis :

```
ÉMETTEUR                                                         RÉCEPTEUR
fichier ─▶ compression ─▶ trames HDLC + CRC ─▶ 8N1 ─▶ FSK ─▶ )))  air  ((( ─┐
                                                                             │
fichier ◀─ décompression ◀─ vérif. CRC ◀─ trames ◀─ 8N1 ◀─ démodulation ◀───┘
   │                              │
SHA-256 = SHA-256 ?         ACK / NAK renvoyé à l'émetteur (ARQ)
```

| Module | Question à laquelle il répond | Stations |
|---|---|---|
| 1 — Préparer | Comment transformer un fichier en bits sûrs ? | IV |
| 2 — Moduler | Comment transformer des bits en son, et le son en bits ? | V |
| 3 — Fiabiliser, accélérer, mesurer | Comment survivre aux pertes, aller plus vite, et juger le canal ? | VI à IX |

**Paramètres du groupe G3** (imposés par l'énoncé) :

| Paramètre | Valeur |
|---|---|
| Adresse | `0x13` (d'où le nom « Ligne 0x13 ») |
| f0 (bit « 0 ») | 2 900 Hz |
| f1 (bit « 1 ») | 3 100 Hz |
| Données par trame (N) | 64 octets |
| Rapidité | 300 bauds |
| Échantillonnage | 48 000 Hz |

---

## Le fil rouge (lore) : pourquoi un métro ?

La présentation raconte le voyage d'un fichier comme celui d'un train sur une ligne de métro. Chaque diapositive est une **station**, et chaque intervenant conduit un **tronçon**. Entre deux tronçons, un **tableau des départs** (les interludes) annonce le changement d'opérateur ou d'opératrice : c'est le moment de passer la parole.

| Image du métro | Concept technique |
|---|---|
| Le train, les voyageurs | Le fichier, les octets |
| Les wagons | Les trames de 64 octets |
| Le cadenas du Verrou | Le CRC-16 |
| Le chant des rails | La modulation FSK |
| Le chef de gare qui attend et renvoie | L'ARQ (accusés de réception, délai, réémission) |
| L'express | La transmission plus rapide (Bell 202, 1 200 bauds) |
| L'arpenteur qui mesure la voie | La caractérisation du canal |
| La cathédrale des échos | Les échos de la salle, ennemi principal par l'air |
| Le carnet de bord | Le journal des problèmes et l'usage de l'IA |
| Le ticket composté à l'arrivée | La comparaison des empreintes SHA-256 |

| Tronçon | Pages | Intervenant·e |
|---|---|---|
| Prologue | I à III | TSHISHIJ MWAMBA MARIELLE |
| II | IV et V | MUTOMBO MUSAKA DIKONZO ENOCK |
| III | VI et VII | MASANGU DYANGU HARMONY |
| IV | VIII et IX | KATSHAK A KAPEND REBECCA |
| V | X et XI | NDALA MWENZE VICTOIRE |

---

## Station I — Le Départ

*Intervenante : TSHISHIJ MWAMBA MARIELLE*

**Sur la page.** Le titre « Ligne 0x13 » et une phrase : *un fichier qui voyage par le son ; deux ordinateurs, aucun réseau, seulement un haut-parleur et un micro.*

**Le concept : qu'est-ce qu'un modem ?**
Le mot vient de **mo**dulateur-**dém**odulateur.

- **Moduler**, c'est transformer des bits en un signal capable de traverser un support (ici, l'air).
- **Démoduler**, c'est retrouver les bits à partir du signal reçu.

Les anciens modems téléphoniques faisaient exactement cela : ils « chantaient » les données dans une ligne prévue pour la voix. Notre modem fait pareil, sans téléphone : le **haut-parleur** émet, le **micro** reçoit, et le **support de transmission** est l'air de la salle.

**Pourquoi c'est intéressant.** Le canal acoustique est mauvais : bande étroite, bruit de la pièce, écho sur les murs, traitements automatiques du micro. Tous les problèmes classiques de la télématique y apparaissent, mais à une échelle qu'on peut écouter et mesurer.

**Questions possibles**
- *Que veut dire « modem » ?* Modulateur-démodulateur : bits vers signal à l'émission, signal vers bits à la réception.
- *Quel est le support de transmission ?* L'air, entre un haut-parleur et un micro. Le câble audio n'a servi que pour les tests.

---

## Station II — Le Défi

*Intervenante : TSHISHIJ MWAMBA MARIELLE*

**Sur la page.** La chaîne complète, wagon par wagon : Fichier → Compression → Trames → FSK → Air → Démodulation → Fichier, avec le critère de réussite : **SHA-256 envoyé = SHA-256 reçu**.

**Le concept.** C'est la chaîne de transmission vue en entier. Chaque étape répond à un problème précis :

| Étape | Problème résolu |
|---|---|
| Compression | Le canal est lent (300 bit/s) : moins d'octets, c'est moins de temps dans l'air. |
| Trames | On découpe en paquets de 64 octets, numérotés et protégés : une erreur ne coûte qu'un paquet, pas tout le fichier. |
| FSK | Les bits deviennent des sons (une fréquence par valeur de bit). |
| Air | Le canal lui-même : bruit, écho, atténuation. C'est **le problème**. |
| Démodulation | Retrouver les bits dans le son reçu. |
| SHA-256 | Prouver que le fichier reçu est **identique** à l'original, au bit près. |

**Le critère de réussite.** On ne dit pas « ça a l'air de marcher » : on calcule l'empreinte SHA-256 du fichier des deux côtés. Si les deux empreintes sont identiques, le fichier est intact (voir station XI).

**Questions possibles**
- *Pourquoi découper en trames au lieu d'envoyer tout le fichier d'un coup ?* Parce qu'une seule erreur obligerait à tout renvoyer. Avec des trames, on ne renvoie que la trame abîmée.
- *Pourquoi compresser ?* Pour réduire la durée d'émission, puisque le débit est très faible.

---

## Station III — Le Plan de ligne (notre architecture)

*Intervenante : TSHISHIJ MWAMBA MARIELLE*

**Sur la page.** Un plan de métro à trois lignes (modules 1, 2 et 3) avec leurs stations. À côté, le plan de bande : la voix, et nos deux fréquences à 2 900 et 3 100 Hz. En bas : *2 900 / 3 100 Hz · 300 bauds · adresse 0x13 · N = 64 octets*.

**Le concept : une architecture en couches.**
Chaque module ne connaît que ce qu'il reçoit et ce qu'il produit. C'est le même principe que les couches du modèle OSI :

| Module | Entrée | Sortie | Rôle |
|---|---|---|---|
| 1 — Préparer | un fichier | un flot de bits | compression, trames HDLC, CRC-16 |
| 2 — Moduler | un flot de bits | un signal audio | FSK, format 8N1, démodulation |
| 3 — Fiabiliser | des trames | un fichier intact | ARQ, mesures du canal |

Le point de raccord le plus important est le **flot de bits** : le module 2 commence exactement là où le module 1 s'arrête. On a ainsi pu ajouter la modulation sans réécrire le tramage.

**Le plan de bande et le FDMA.** Plusieurs groupes émettent en même temps dans la même salle. Pour ne pas se brouiller, chaque groupe a **sa propre paire de fréquences** : G1 à 1 070/1 270 Hz, G2 à 2 025/2 225 Hz, G3 à 2 900/3 100 Hz, et ainsi de suite. Partager un canal en bandes de fréquences distinctes, c'est le **multiplexage fréquentiel**, ou **FDMA** (*Frequency Division Multiple Access*).

**Questions possibles**
- *Pourquoi chaque groupe a-t-il des fréquences différentes ?* Pour que plusieurs groupes puissent émettre en même temps dans la même salle sans se gêner : c'est du FDMA.
- *Pourquoi séparer le programme en modules ?* Pour tester chaque partie séparément, et pour pouvoir changer la modulation sans toucher au tramage.

---

## Interlude II — Changement d'opérateur

Le tableau des départs annonce le tronçon d'**ENOCK** : *chaque fichier est découpé en trames, scellé par un code de contrôle, puis transformé en chant.*

---

## Station IV — Le Verrou (préparer les données)

*Intervenant : MUTOMBO MUSAKA DIKONZO ENOCK*

**Sur la page.** Une trame dessinée case par case : `7E | 13 | CTRL | LG | données | CRC-16 | 7E`. Les données « G3 » défilent bit par bit, et un cadenas s'ouvre si la trame est bonne ou reste fermé si un bit a changé.

### 1. La compression

**Le concept.** Un fichier contient souvent des répétitions (des mots, des pixels identiques). La compression **sans perte** les remplace par des références plus courtes, et la décompression redonne exactement le fichier d'origine. Nous utilisons **zlib** (algorithme DEFLATE : LZ77 puis codage de Huffman).

**L'entropie** mesure la quantité d'information réelle d'un fichier, en bits par octet :

> H = − Σ p(x) · log₂ p(x), où p(x) est la fréquence de l'octet x dans le fichier.

- H = 8 bits/octet : le contenu semble aléatoire, il est **incompressible**.
- H faible (un texte, par exemple) : beaucoup de redondance, la compression sera efficace.

**Compression conditionnelle.** Sur un fichier aléatoire, zlib **grossit** le fichier (il ajoute ses propres en-têtes). Le programme compare donc les deux tailles, n'envoie la version compressée que si elle est plus petite, et l'indique dans l'en-tête (méthode 0 = brut, 1 = zlib).

### 2. La trame TLM-HDLC

| Champ | Taille | Contenu |
|---|---|---|
| Fanion | 1 octet | `0x7E` = `01111110` : marque le début |
| Adresse | 1 octet | `0x13` : notre groupe |
| Contrôle | 1 octet | numéro de trame, type (information ou supervision), drapeaux |
| Longueur | 1 octet | nombre d'octets de données |
| Données | 0 à 64 octets | un morceau du fichier |
| CRC-16 | 2 octets | le code de contrôle, octet de poids fort d'abord |
| Fanion | 1 octet | `0x7E` : marque la fin |

**Les chiffres.** Une trame pleine fait 64 + 7 = **71 octets = 568 bits**. Le **rendement** de la trame, c'est-à-dire la part utile, vaut 64 / 71 ≈ **90,1 %**.

**L'octet de contrôle** dans notre code (`arq.py`, `trame.py`) :

| Bit | Sens |
|---|---|
| bit 0 | numéro de trame N(S), qui alterne 0, 1, 0, 1… (dans un ACK, c'est N(R)) |
| bit 1 | 1 = NAK (dans une trame de supervision) |
| bit 6 | 1 = dernière trame du fichier |
| bit 7 | 0 = trame d'information (I), 1 = trame de supervision (S : ACK ou NAK) |

**La première trame** est un **en-tête** qui décrit le fichier : le mot magique `TLM1`, la méthode de compression, la taille d'origine, la taille transmise et le nom du fichier. Sans lui, le récepteur ne saurait ni comment nommer le fichier ni s'il faut le décompresser.

### 3. Le bit stuffing (transparence)

**Le problème.** Le fanion `01111110` délimite les trames. Si cette suite de bits apparaît par hasard dans les données, le récepteur croira que la trame est finie.

**La solution.** À l'émission, après **cinq 1 consécutifs**, on insère un **0**. Exemple : `11111` devient `111110`. Ainsi, six 1 de suite n'apparaissent jamais à l'intérieur d'une trame : seul un vrai fanion en contient. À la réception, on supprime le 0 qui suit cinq 1. Le stuffing s'applique à tout ce qui est entre les fanions, jamais aux fanions eux-mêmes.

**Le prix.** Quelques bits en plus, selon le contenu. Le rendement réel est donc un peu inférieur à 90,1 %.

### 4. Le CRC-16 (le cadenas)

**L'idée.** L'émetteur calcule, à partir des octets de la trame, un nombre de 16 bits : le **CRC** (*Cyclic Redundancy Check*), et l'ajoute en fin de trame. Le récepteur refait le même calcul sur ce qu'il a reçu. S'il trouve le même nombre, la trame est acceptée ; sinon, elle est **refusée** et le récepteur répond **NAK**.

**Le calcul.** On traite les données comme un grand polynôme en binaire et on le divise par un **polynôme générateur**. Le CRC est le **reste** de cette division (modulo 2, c'est-à-dire avec des XOR au lieu de soustractions).

| Paramètre | Valeur |
|---|---|
| Variante | CRC-16/CCITT-FALSE |
| Polynôme | `0x1021` = x¹⁶ + x¹² + x⁵ + 1 |
| Valeur initiale | `0xFFFF` |
| Ordre | bit de poids fort d'abord, sans réflexion, sans XOR final |
| Test de référence (jalon J1) | CRC("123456789") = **`0x29B1`** |

**Ce qu'il détecte.**
- **Toutes** les erreurs de 1 bit et **toutes** les erreurs de 2 bits dans une trame (vérifié exhaustivement sur une trame G3 de 568 bits).
- Toutes les erreurs portant sur un nombre impair de bits, car le polynôme est divisible par x + 1.
- Toutes les rafales d'erreurs de 16 bits ou moins.
- Pour le reste, il laisse passer environ **1 erreur sur 2¹⁶ ≈ 65 536**.

**Pourquoi le poids fort d'abord.** Avec cet ordre, si l'on recalcule le CRC sur toute la trame **y compris** les 2 octets de CRC, on obtient **0** quand la trame est intacte. C'est une propriété mathématique du CRC.

**Le piège des deux ordres de bits.** Le CRC se **calcule** bit de poids fort d'abord, mais chaque octet est **émis** sur la ligne bit de poids faible d'abord. Ces deux ordres coexistent dans le même programme : les confondre donne un CRC juste en test unitaire et faux en transmission réelle.

> ⚠️ **Phrase à corriger sur la page IV.** La page dit : *« à l'arrivée, le contrôle doit valoir 0x29B1 »*. C'est inexact.
> - `0x29B1` est le résultat du test de référence sur la chaîne `"123456789"` (jalon J1). C'est ce qui prouve que notre CRC est la bonne variante.
> - À l'arrivée, le récepteur recalcule le CRC de la trame et le compare aux 2 octets reçus. De façon équivalente : le CRC calculé sur la trame entière, CRC compris, doit valoir `0x0000`.
>
> À l'oral, dire la version correcte. Si l'enseignant pointe la phrase, répondre : « 0x29B1 est la valeur de test du jalon J1 ; à l'arrivée, on compare le CRC recalculé à celui reçu. »

**Dans notre code.** `crc.py` (calcul bit à bit, 8 tours par octet), `trame.py` (`construire_trame`, `bourrer`, `debourrer`, `analyser_corps`), `source.py` (`compresser`, `decompresser`).

**Questions possibles**
- *Que vaut CRC("123456789") et pourquoi ce test ?* `0x29B1`. C'est la valeur de référence de la variante CCITT-FALSE : si on l'obtient, on a le bon polynôme, la bonne valeur initiale et le bon ordre des bits.
- *Le CRC peut-il corriger une erreur ?* Non, il la **détecte** seulement. La correction passe par la retransmission (l'ARQ).
- *Pourquoi le bit stuffing ?* Pour que le fanion `01111110` ne puisse jamais apparaître au milieu d'une trame.
- *Quel est le rendement d'une trame G3 ?* 64 / 71 ≈ 90,1 %, sans compter le bit stuffing.
- *Notre TLM-HDLC est-il le vrai HDLC ?* Non. Le vrai HDLC utilise la variante X-25 du CRC (réfléchie, avec un XOR final). L'énoncé impose une version simplifiée.

---

## Station V — Le Chant (moduler en FSK)

*Intervenant : MUTOMBO MUSAKA DIKONZO ENOCK*

**Sur la page.** Un oscilloscope : le signal change de fréquence à chaque bit. *Grave pour 0, aigu pour 1.* Et quatre notions : phase continue, 8N1, démodulation, Bell 103.

### 1. La modulation FSK

**Le concept.** La FSK (*Frequency Shift Keying*, modulation par déplacement de fréquence) représente chaque bit par une fréquence :
- bit **0** → **2 900 Hz** (f0, le grave) ;
- bit **1** → **3 100 Hz** (f1, l'aigu).

Le signal reste une sinusoïde d'amplitude constante ; seule sa fréquence change.

**Les chiffres à 300 bauds**

| Grandeur | Calcul | Valeur |
|---|---|---|
| Durée d'un bit | 1 / 300 | **3,33 ms** |
| Échantillons par bit | 48 000 / 300 | **160** |
| Écart entre les fréquences | 3 100 − 2 900 | 200 Hz |
| Bande occupée (règle de Carson) | \|f1 − f0\| + 2R = 200 + 2 × 300 | **≈ 800 Hz** |

Avec FSK à deux fréquences, un symbole porte 1 bit : 300 bauds = 300 bit/s.

**Bauds et bits par seconde.** Les **bauds** comptent les **symboles** par seconde (la rapidité de modulation) ; les **bit/s** comptent les bits. Ils ne sont égaux que lorsqu'un symbole porte un seul bit, ce qui est notre cas.

### 2. La phase continue

**Le problème.** Si, à chaque changement de bit, on repartait d'une nouvelle sinusoïde commençant à zéro, le signal ferait un **saut brusque**. Un saut produit un « clic » audible et étale de l'énergie sur beaucoup de fréquences : on déborde sur la bande des autres groupes.

**La solution.** On **accumule la phase** d'un échantillon au suivant, sans jamais la remettre à zéro : la sinusoïde change de fréquence en douceur. Dans `modem_fsk.py` : `phase = 2π · cumsum(freq) / fe`.

### 3. Le format 8N1 (transmission asynchrone)

Chaque octet est encadré :

```
 start   8 bits de données (poids faible d'abord)   stop
   0        b0 b1 b2 b3 b4 b5 b6 b7                   1
```

- Le **bit de start** (0) signale au récepteur : « un octet commence ». Il lui permet de se resynchroniser à chaque octet, sans horloge partagée : c'est le principe de la transmission **asynchrone**.
- Le **bit de stop** (1) termine l'octet et remet la ligne au repos.
- **Rendement** : 8 / 10 = **80 %**.

### 4. La démodulation (retrouver les bits)

C'est la partie la plus délicate. Notre démodulateur (`demoduler` dans `modem_fsk.py`) travaille en quatre temps :

1. **Mesurer l'énergie à f0 et à f1.** Sur une fenêtre glissante de la durée d'un bit, on calcule la « ressemblance » (corrélation) entre le son reçu et une sinusoïde à 2 900 Hz, puis à 3 100 Hz. La plus grande énergie indique le bit.
2. **Détecter la porteuse.** Avant les données, l'émetteur joue 0,3 s de f1 continu. Le récepteur considère qu'un message commence quand f1 domine pendant au moins 90 % de 0,1 s **et** que la puissance dépasse un seuil. Sans cette exigence, le simple bruit de la pièce passait pour une porteuse.
3. **Se synchroniser sur le bit de start.** Comme une puce série (UART), il cherche le premier passage à f0 : c'est le start. Il se place ensuite **au milieu** de chaque bit, là où la décision est la plus sûre.
4. **Décider et assembler.** Il lit 10 bits (start, 8 données, stop), reconstitue l'octet (poids faible d'abord) et passe au suivant.

### 5. Bell 103

**Bell 103** est une norme de modem téléphonique des années 1960 : 300 bauds, et 1 070 / 1 270 Hz dans le sens « appelant ». Elle sert de **langue commune** : pour échanger un fichier avec un autre groupe (jalon J7), tout le monde passe en 1 070 / 1 270 Hz, sur câble ou par fichier WAV. Le jalon J4 vérifie notre compatibilité avec un logiciel de référence (minimodem).

**Questions possibles**
- *Combien d'échantillons par bit, et pourquoi ?* 160, car 48 000 échantillons par seconde ÷ 300 bits par seconde.
- *Quelle bande occupe notre signal ?* Environ 800 Hz, d'après |f1 − f0| + 2R. Elle va donc à peu près de 2 600 à 3 400 Hz.
- *Pourquoi la phase continue ?* Pour éviter les sauts du signal, qui font des clics et élargissent le spectre.
- *À quoi sert le bit de start ?* À resynchroniser le récepteur au début de chaque octet.
- *Comment le récepteur sait-il si c'est un 0 ou un 1 ?* Il compare l'énergie du signal à 2 900 Hz et à 3 100 Hz au milieu du bit : la plus forte l'emporte.

---

## Interlude III — Changement d'opératrice

Le tableau des départs annonce le tronçon d'**HARMONY** : *des trames se perdent ; quelqu'un doit attendre la réponse, compter jusqu'à trois, et renvoyer. Puis on tente l'express.*

---

## Station VI — Le Chef de gare (fiabiliser : l'ARQ)

*Intervenante : MASANGU DYANGU HARMONY*

**Sur la page.** Un chronogramme émetteur ↔ récepteur : I(0) → ACK, I(1) → **perdue**, l'horloge compte 3 s, I(1) **renvoyée** → ACK. *Le chef de gare attend la réponse. Pas de réponse ? On renvoie.*

**Le concept.** Le CRC **détecte** les erreurs, mais ne les corrige pas. L'**ARQ** (*Automatic Repeat reQuest*, demande automatique de répétition) répare en **renvoyant** les trames abîmées ou perdues. Nous utilisons la version la plus simple : **stop-and-wait** (« envoie et attends »).

**Les règles** (`arq.py`) :

1. **Émettre** : l'émetteur envoie une trame d'information I, puis se tait et écoute.
2. **Acquitter** : si le CRC est bon, le récepteur répond **ACK** ; si une trame G3 abîmée a été entendue, il répond **NAK**.
3. **Réémettre** : si l'émetteur reçoit un NAK, un ACK incohérent, ou **rien après 3 s**, il renvoie la même trame.
4. **Abandonner** : après **5 tentatives** sur la même trame, il abandonne et signale l'échec.
5. **Doublons** : si le récepteur reçoit une trame qu'il a déjà, il l'acquitte à nouveau mais ne l'écrit pas deux fois.

**Pourquoi des doublons ?** Si l'**ACK** se perd, l'émetteur croit que sa trame est perdue et la renvoie, alors que le récepteur l'avait déjà. C'est pour reconnaître ce cas que les trames sont **numérotées** 0, 1, 0, 1… (bit alterné N(S)). L'ACK annonce le numéro de la **prochaine** trame attendue, N(R).

**Semi-duplex.** Les deux machines utilisent les mêmes fréquences dans le même air : elles ne peuvent pas parler en même temps, sinon les signaux se mélangent. Chacun parle donc **à son tour** : c'est le mode **semi-duplex** (*half-duplex*). Le récepteur attend 0,3 s avant de répondre, pour laisser l'émetteur passer en écoute. Le stop-and-wait convient naturellement à ce mode.

**Ordre de grandeur d'un cycle à 300 bauds** (calcul sans bit stuffing ni latence de décodage) :

| Élément | Calcul | Durée |
|---|---|---|
| Trame I pleine | (2 octets de préambule + 71) × 10 bits ÷ 300, plus 0,3 s de porteuse et 0,1 s de fin | ≈ 2,8 s |
| Basculement | attente du récepteur | 0,3 s |
| ACK | (2 + 7) × 10 bits ÷ 300, plus 0,4 s | ≈ 0,7 s |
| **Cycle** | pour 64 octets utiles | **≈ 3,8 s** |

L'émetteur ne fait rien pendant qu'il attend l'ACK : c'est la principale faiblesse du stop-and-wait.

**Le jalon J6** consiste à **provoquer** une retransmission (par exemple en coupant le son pendant une trame) et à montrer que le fichier arrive quand même intact.

**Résultats de simulation** (pertes et bruit simulés sur `tests/texte.txt`, signal réellement modulé puis démodulé ; ce ne sont **pas** des mesures par l'air) :

| Mode | S/B | Pertes | Émissions | Débit utile (TTD) |
|---|---|---|---|---|
| g3 | sans bruit | 0 % | 6 | 180,9 bit/s |
| g3 | 0 dB | 20 % | 10 | 74,2 bit/s |

Dans tous les cas où le transfert aboutit, les SHA-256 sont identiques. Le TTD peut dépasser ce que laisse prévoir le cycle, car il compte les octets du fichier **d'origine** alors que c'est la version compressée qui voyage.

**Questions possibles**
- *Pourquoi 3 s de délai ?* C'est la valeur imposée. Elle doit dépasser le temps d'une trame plus celui de l'ACK ; sinon l'émetteur renverrait avant que la réponse ait pu arriver. Dans le code, l'émetteur écoute 3 s **plus 1 s** pour laisser l'ACK arriver en entier.
- *Que se passe-t-il si l'ACK est perdu ?* L'émetteur renvoie la trame. Le récepteur reconnaît le doublon grâce au numéro, l'acquitte et ne l'écrit pas deux fois.
- *Différence entre ACK et NAK ?* ACK : « reçu, envoie la suivante ». NAK : « j'ai entendu une trame abîmée, renvoie-la tout de suite », sans attendre la fin du délai de 3 s.
- *Pourquoi pas plusieurs trames à la suite ?* Ce serait l'ARQ à fenêtre (go-back-N, répétition sélective). C'est plus efficace mais plus complexe, et il faudrait un canal retour simultané (voir station XI).

---

## Station VII — L'Express (accélérer)

*Intervenante : MASANGU DYANGU HARMONY*

**Sur la page.** Un compteur passe de 300 à 1 200 bauds. *L'express va plus vite, et pardonne moins.* Bell 202, FSK à 4 fréquences, et le compromis.

**Le concept.** Deux façons d'aller plus vite :

**1. Augmenter la rapidité : Bell 202.** On passe de 300 à **1 200 bauds**, quatre fois plus de symboles par seconde, avec 1 200 Hz et 2 200 Hz.
- ⚠️ **Convention inverse** : en Bell 202, le « 1 » est la fréquence **basse** (1 200 Hz), contrairement à nos paires où le 1 est l'aigu.
- Un bit dure 0,83 ms, soit **40 échantillons** à 48 kHz.
- Bande occupée : |2 200 − 1 200| + 2 × 1 200 ≈ **3 400 Hz**, plus de quatre fois la bande de notre mode à 300 bauds.
- Il s'essaie **sur câble** : par l'air, la bande disponible et les échos ne le permettent pas de façon fiable.

**2. Mettre plus de bits par symbole : FSK à 4 fréquences.** Avec 4 fréquences, chaque symbole représente **2 bits** (00, 01, 10, 11). Le débit binaire devient :

> **D = n · R**, avec n = log₂(M) bits par symbole (M = nombre d'états) et R la rapidité en bauds.

À 300 bauds avec M = 4 : D = 2 × 300 = **600 bit/s**, sans changer la rapidité.

**Le compromis (« et pardonne moins »).** Aller plus vite coûte toujours quelque chose :
- **Plus de bande** : le spectre s'élargit avec la rapidité.
- **Plus de sensibilité au bruit** : à 1 200 bauds, chaque bit dure quatre fois moins longtemps, donc il porte quatre fois moins d'énergie face au même bruit (−6 dB). Avec 4 fréquences, il faut distinguer des fréquences plus proches, ou occuper plus de bande.

**Résultats de simulation** (pas des mesures par l'air) :

| Mode | S/B | Pertes | Débit utile (TTD) |
|---|---|---|---|
| bell202 | sans bruit | 0 % | 403,3 bit/s |
| bell202 | 0 dB | 0 % | 295,1 bit/s |
| bell202 | 6 dB | 20 % | 117,8 bit/s |
| bell202 | 0 dB | 20 % | abandon |

Bell 202 va plus vite sur un bon canal, mais il cède là où le mode à 300 bauds tient encore (comparer avec la station VI : g3 à 0 dB et 20 % de pertes aboutit). De plus, le délai fixe de 3 s pèse davantage quand les trames sont courtes.

**Questions possibles**
- *Quelle différence entre bauds et bit/s ?* Les bauds comptent les symboles par seconde ; les bit/s comptent les bits. D = n · R.
- *Pourquoi Bell 202 sur câble et pas par l'air ?* Il occupe environ 3 400 Hz de bande et chaque bit dure 0,83 ms : les échos de la salle et le bruit le rendent trop fragile.
- *Quel débit pour une FSK à 4 fréquences à 300 bauds ?* 600 bit/s, car chaque symbole porte 2 bits.

---

## Interlude IV — Changement d'opératrice

Le tableau des départs annonce le tronçon de **REBECCA** : *on ne répare pas une voie qu'on n'a pas mesurée.*

---

## Station VIII — L'Arpenteur (caractériser le canal)

*Intervenante : KATSHAK A KAPEND REBECCA*

**Sur la page.** Trois mesures : la **bande passante** (à −3 dB et à −10 dB), le **rapport S/B**, et la **capacité de Shannon**. En bas, le **TEB** à 0,25 m, 0,5 m et 1 m entre l'émetteur et le récepteur.

> Les valeurs s'affichent « — » tant qu'elles ne sont pas saisies dans `site/js/mesures.js`. À l'oral, citer *nos valeurs* mesurées.

### 1. La bande passante

**Le concept.** La bande passante, c'est la plage de fréquences que le canal laisse passer correctement. Haut-parleur, air et micro forment ensemble un **filtre** : certaines fréquences passent bien, d'autres sont atténuées.

**La mesure** (`canal.py bande`) :
1. Le PC A joue un **bruit blanc**, qui contient toutes les fréquences avec la même puissance.
2. Le PC B l'enregistre au micro.
3. On calcule le **spectre** de l'enregistrement (méthode de Welch : on moyenne plusieurs spectres pour lisser).
4. On repère le maximum, puis la plage où le niveau reste à moins de **3 dB** sous ce maximum (la moitié de la puissance), puis à moins de **10 dB** (un dixième de la puissance).

**Le décibel.** Le dB exprime un **rapport** de puissances en échelle logarithmique : 10 · log₁₀(P₁ / P₂). Ainsi, −3 dB ≈ puissance divisée par 2, −10 dB = puissance divisée par 10, et +20 dB = puissance multipliée par 100.

### 2. Le rapport signal sur bruit (S/B)

**Le concept.** Le S/B compare la puissance du signal utile à celle du bruit. Plus il est grand, plus il est facile de distinguer les bits.

**La mesure** (`canal.py sb`) :
1. On enregistre **5 s de silence** : seulement le bruit de la pièce.
2. On enregistre **5 s de signal** : le signal plus le bruit.
3. P_signal = P(enregistrement du signal) − P(silence), et P_bruit = P(silence).
4. S/B en dB = 10 · log₁₀(P_signal / P_bruit).

Le programme le calcule sur toute la bande, puis seulement dans la bande du modem (2 600 à 3 400 Hz), qui est celle qui compte pour nous.

### 3. La capacité de Shannon

> **C = B · log₂(1 + S/B)**

C'est le **débit maximal théorique** qu'on peut faire passer **sans erreur** dans un canal de bande B (en Hz) avec un rapport S/B donné. Aucun modem ne peut le dépasser ; les meilleurs s'en approchent.

⚠️ **Piège** : dans la formule, S/B est un **rapport linéaire**, pas des dB. Il faut d'abord convertir : S/B = 10^(dB / 10).

*Exemple de calcul, pas notre mesure* : B = 3 000 Hz et S/B = 20 dB, soit un rapport de 100. Alors C = 3 000 × log₂(101) ≈ **19 975 bit/s**.

### 4. Le TEB (taux d'erreur binaire)

> **TEB = nombre de bits faux / nombre de bits envoyés**

On envoie une séquence de test connue des deux côtés (10 000 bits pseudo-aléatoires, graine 2026, fournie par l'enseignant). On la démodule, puis on compare bit à bit. On répète la mesure à **0,25 m**, **0,5 m** et **1 m** pour voir l'effet de la distance.

**Du TEB à la perte de trame.** Si chaque bit a une probabilité p d'être faux, une trame de n bits est abîmée avec la probabilité :

> P(trame abîmée) = 1 − (1 − p)ⁿ

Pour une trame G3 (n = 568 bits), c'est un **calcul**, pas une mesure :

| TEB p | Trames abîmées |
|---|---|
| 10⁻⁴ | ≈ 5,5 % |
| 10⁻³ | ≈ 43 % |
| 10⁻² | ≈ 99,7 % |

Un TEB qui paraît faible (10⁻³) fait donc déjà perdre près d'une trame sur deux : c'est pourquoi l'ARQ est indispensable par l'air.

**Questions possibles**
- *Pourquoi un bruit blanc pour mesurer la bande ?* Parce qu'il contient toutes les fréquences avec la même puissance : ce qui en ressort montre directement le filtre du canal.
- *Que veut dire −3 dB ?* La puissance est divisée par deux par rapport au maximum.
- *Comment mesure-t-on le S/B si le bruit est toujours présent ?* On enregistre d'abord le silence (bruit seul), puis le signal (signal plus bruit), et on soustrait les puissances.
- *Calculez C pour B et S/B donnés.* Convertir les dB en rapport, puis appliquer C = B · log₂(1 + S/B).

---

## Station IX — La Cathédrale des échos (théorie contre mesure)

*Intervenante : KATSHAK A KAPEND REBECCA*

**Sur la page.** La phrase *« Le bruit n'est pas l'ennemi : c'est notre propre voix qui revient »*, répétée comme un écho. La **capacité de Shannon** comparée au **débit utile mesuré**, puis trois constats : le tableau de synthèse, la bande peu utilisée, et le TEB qui explose malgré un bon S/B.

### 1. Le tableau de synthèse

On compare le même transfert dans quatre conditions, du plus simple au plus difficile : **fichier WAV** (aucun canal physique), **câble**, **air à 0,5 m**, **air à 1 m**. Chaque colonne ajoute une difficulté réelle. *Remplir avec nos valeurs.*

### 2. Pourquoi le débit utile est très loin de Shannon

Shannon donne une limite théorique de plusieurs milliers de bit/s ; nous obtenons quelques centaines au mieux. Trois raisons :

1. **Nous utilisons peu de bande.** Notre signal occupe environ 800 Hz, alors que le canal en laisse passer bien plus.
2. **Un seul bit par symbole.** La FSK binaire est robuste mais peu efficace. Shannon suppose une modulation idéale qui exploite chaque hertz et chaque décibel.
3. **Le surcoût du protocole.** Les bits de start et stop (8N1 : 20 %), les champs de trame et le CRC (7 octets sur 71), le bit stuffing, la porteuse et le préambule de chaque trame, les ACK, le temps de basculement, et surtout l'**attente** du stop-and-wait. Pendant tout ce temps, aucun bit utile ne passe.

> **Débit utile (TTD) = bits du fichier / durée totale du transfert.**
> C'est le débit que voit l'utilisateur, tout compris. Il est toujours inférieur à la rapidité de 300 bit/s.

### 3. L'écho : pourquoi le TEB explose par l'air malgré un bon S/B

C'est le point clé de la présentation.

**Le phénomène.** Dans une salle, le son du haut-parleur arrive au micro par le chemin direct, mais aussi après avoir **rebondi** sur les murs, le plafond et les tables. Ces copies arrivent **en retard** : c'est la **propagation par trajets multiples**, ou réverbération.

**Pourquoi c'est grave à 300 bauds.** Le son parcourt environ 340 m/s, soit **0,34 m par milliseconde**. Un bit dure 3,33 ms, ce qui représente environ **1,1 m** de parcours. Un rebond qui fait un détour d'un mètre arrive donc avec presque un bit de retard : l'écho du bit précédent se superpose au bit actuel. C'est l'**interférence entre symboles**.

**Pourquoi le S/B ne le voit pas.** On mesure le S/B en comparant le signal au **silence**. Or l'écho n'existe pas pendant le silence : c'est **notre propre signal**, retardé. Le S/B peut donc être bon, et le TEB mauvais quand même. D'où la phrase de la page : *« le bruit n'est pas l'ennemi : c'est notre propre voix qui revient »*.

**Autres causes réelles** (voir station X) : les traitements automatiques du micro sous Windows (réduction de bruit, gain automatique) déforment le signal, et le bruit de la pièce pouvait déclencher de faux départs.

**Questions possibles**
- *Pourquoi un si grand écart avec Shannon ?* Peu de bande utilisée, 1 bit par symbole, et le surcoût du protocole, surtout les attentes de l'ARQ.
- *Pourquoi le TEB est-il mauvais alors que le S/B est bon ?* À cause de l'écho : c'est notre propre signal retardé, qui crée de l'interférence entre symboles, et que la mesure du S/B (faite contre le silence) ne compte pas comme du bruit.
- *Comment réduire l'effet de l'écho ?* Rapprocher les machines, émettre moins fort, se placer loin des murs, baisser la rapidité (des bits plus longs) ou utiliser une modulation conçue pour les échos, comme l'OFDM.

---

## Interlude V — Dernier tronçon

Le tableau des départs annonce le tronçon de **VICTOIRE** : *le voyage a eu ses pannes ; il est temps de les écrire dans le carnet de bord, puis d'arriver à quai.*

---

## Station X — Le Carnet de bord (difficultés et usage de l'IA)

*Intervenante : NDALA MWENZE VICTOIRE*

**Sur la page.** Trois entrées datées et un extrait de code « bug / corrigé » tiré de `arq.py`.

### 1. 01/12 : échec par l'air

Trois causes identifiées :
- **Faux NAK sur le bruit de la pièce.** Le récepteur prenait le bruit ambiant pour des trames abîmées et répondait NAK pendant que la vraie trame arrivait (mesuré : **37 fois sur 40**). Son NAK couvrait alors la trame elle-même.
- **L'écho** de la salle (station IX).
- **Les traitements du micro Windows** : réduction de bruit et gain automatique, qui modifient le signal.

### 2. 02/12 : correction

- Le démodulateur exige maintenant **une vraie porteuse d'au moins 0,1 s** (f1 dominant à 90 % et puissance suffisante). Un bruit bref ne déclenche plus de décodage.
- Un **NAK n'est envoyé que pour une vraie trame G3 abîmée** : déstuffing possible, taille plausible et adresse `0x13` (fonction `ressemble_trame`). Le reste est ignoré comme du bruit.

Résultat : **0 faux NAK sur 40**. Une vraie trame abîmée déclenche toujours un NAK (9 fois sur 10) ; la dixième est rattrapée par le délai de 3 s.

**La leçon.** On a d'abord **mesuré** le problème (37 sur 40), puis corrigé, puis **re-mesuré** (0 sur 40). C'est la démarche demandée par le TP.

### 3. 02/12 : l'erreur de l'IA, déclarée

L'énoncé (annexe D) exige de déclarer l'usage de l'IA et de présenter **une erreur de l'IA détectée par un test, puis corrigée**.

**Le bug** (dans `decoder_octets`) :

```python
t = analyser_corps(morceau)
trames.append(t)          # None ajouté !
```

`analyser_corps` renvoie `None` quand une trame est refusée (CRC faux…). Le code proposé par l'IA ajoutait ce `None` à la liste des trames **valides**, sans vérifier. Une trame refusée se retrouvait donc parmi les trames acceptées, et aucun NAK n'était compté.

**Comment on l'a détecté.** Par le test « trame abîmée » : on envoie volontairement une trame avec un bit inversé, et l'on vérifie que le récepteur la refuse et répond NAK. Le test a échoué.

**La correction** :

```python
t = analyser_corps(morceau)
if t is not None:
    trames.append(t)           # trame valide
elif ressemble_trame(morceau):
    rejets += 1                # trame G3 abîmée -> NAK
```

**Questions possibles**
- *Comment avez-vous utilisé l'IA ?* Comme assistant pour écrire et relire du code. Chaque proposition a été testée et chaque ligne doit pouvoir être expliquée. Tout est déclaré en annexe D.
- *Comment savez-vous que la correction fonctionne ?* Le test « trame abîmée » passe désormais, et la mesure par l'air est passée de 37 faux NAK sur 40 à 0 sur 40.

---

## Station XI — L'Arrivée

*Intervenante : NDALA MWENZE VICTOIRE*

**Sur la page.** Un ticket : *SHA-256 envoyé*, *SHA-256 reçu*, tampon **Identiques**. Puis la démonstration en direct, ce que nous avons appris, les pistes pour aller plus loin, et « Merci ».

### 1. SHA-256 : la preuve finale

**Le concept.** SHA-256 est une **fonction de hachage** : elle transforme un fichier de n'importe quelle taille en une **empreinte** de 256 bits, écrite en 64 caractères hexadécimaux.
- Le même fichier donne **toujours** la même empreinte.
- Changer **un seul bit** du fichier change complètement l'empreinte (effet avalanche).
- Il est pratiquement impossible de trouver deux fichiers différents ayant la même empreinte.

Donc : **empreinte envoyée = empreinte reçue ⇒ le fichier reçu est identique à l'original.**

**CRC et SHA-256 ne font pas le même travail.**

| | CRC-16 | SHA-256 |
|---|---|---|
| Porte sur | une trame | le fichier entier |
| Taille | 16 bits | 256 bits |
| Rôle | détecter une erreur de transmission et déclencher une réémission | prouver, de bout en bout, que le fichier final est intact |
| Ce qu'il voit | les bits abîmés dans la trame | aussi une trame manquante, un mauvais ré-assemblage, une erreur de décompression |

### 2. La démonstration en direct

Un fichier « mystère » est envoyé par l'air avec l'ARQ. On affiche les deux empreintes : si elles sont identiques, le transfert est réussi.

### 3. Ce que nous avons appris

- **Mesurer avant de corriger** : sans la mesure « 37 faux NAK sur 40 », on aurait corrigé au hasard.
- **Tester chaque correction** : c'est un test qui a démasqué l'erreur de l'IA.

### 4. Pour aller plus loin

| Piste | Idée | Ce que ça apporterait |
|---|---|---|
| Modulation à plusieurs états | Plus de bits par symbole (4-FSK, PSK, QAM) | Plus de débit dans la même bande (D = n · R) |
| FEC (*Forward Error Correction*) | Ajouter de la redondance qui permet de **corriger** des erreurs sans renvoyer (Hamming, Reed-Solomon…) | Moins de retransmissions par l'air |
| OFDM | Répartir les données sur de nombreuses fréquences lentes en parallèle, avec un intervalle de garde | Résiste bien à l'écho ; c'est le principe du Wi-Fi et de la 4G |
| ARQ à fenêtre | Envoyer plusieurs trames avant d'attendre les ACK (go-back-N, répétition sélective) | Supprime le temps mort du stop-and-wait |

**Questions possibles**
- *Pourquoi SHA-256 en plus du CRC ?* Le CRC protège chaque trame ; SHA-256 vérifie le résultat final de bout en bout, y compris le ré-assemblage et la décompression.
- *Quelle amélioration choisiriez-vous en premier ?* Contre l'écho : l'OFDM ou la FEC. Pour le débit : une ARQ à fenêtre.

---

## Aide-mémoire : les formules

| Formule | Sens | Valeur G3 |
|---|---|---|
| H = − Σ p(x) log₂ p(x) | Entropie, en bits par octet (de 0 à 8) | dépend du fichier |
| durée d'un bit = 1 / R | Durée d'un symbole | 1 / 300 = 3,33 ms |
| échantillons par bit = fe / R | Taille d'un bit dans le signal | 48 000 / 300 = 160 |
| B ≈ \|f1 − f0\| + 2R | Bande occupée par la FSK (Carson) | 200 + 600 = 800 Hz |
| D = n · R, n = log₂(M) | Débit binaire | 1 × 300 = 300 bit/s |
| rendement 8N1 = 8 / 10 | Part utile d'un octet émis | 80 % |
| rendement trame = N / (N + 7) | Part utile d'une trame | 64 / 71 ≈ 90,1 % |
| n = 8 × (N + 7) | Bits d'une trame, fanions compris | 568 bits |
| 1 − (1 − p)ⁿ | Probabilité qu'une trame soit abîmée | 43 % pour p = 10⁻³ |
| S/B (dB) = 10 log₁₀(Ps / Pb) | Rapport signal sur bruit | *nos valeurs* |
| C = B · log₂(1 + S/B) | Capacité de Shannon (S/B linéaire !) | *nos valeurs* |
| TEB = bits faux / bits envoyés | Taux d'erreur binaire | *nos valeurs* |
| TTD = bits du fichier / durée totale | Débit utile | *nos valeurs* |

## Glossaire

| Terme | Définition courte |
|---|---|
| **ACK / NAK** | Accusé de réception positif (« reçu ») ou négatif (« abîmé, renvoie »). |
| **ARQ** | Retransmission automatique des trames perdues ou abîmées. |
| **Baud** | Unité de rapidité de modulation : un symbole par seconde. |
| **Bit stuffing** | Insertion d'un 0 après cinq 1, pour que le fanion n'apparaisse jamais dans une trame. |
| **CRC** | Code de contrôle calculé par division polynomiale ; détecte les erreurs. |
| **dB** | Rapport de puissances en échelle logarithmique : 10 · log₁₀(P₁ / P₂). |
| **FDMA** | Partage d'un canal en bandes de fréquences distinctes, une par utilisateur. |
| **Fanion** | Octet `0x7E` (`01111110`) qui délimite une trame HDLC. |
| **FSK** | Modulation où chaque valeur de bit est une fréquence. |
| **Interférence entre symboles** | Un symbole déborde sur le suivant, ici à cause de l'écho. |
| **Porteuse** | Son continu émis avant les données, pour signaler un message et se synchroniser. |
| **Semi-duplex** | Les deux côtés parlent chacun à son tour, jamais en même temps. |
| **SHA-256** | Fonction de hachage : empreinte de 256 bits d'un fichier. |
| **Stop-and-wait** | ARQ où l'on attend l'accusé de chaque trame avant d'envoyer la suivante. |
| **TEB** | Proportion de bits reçus faux. |
| **TTD** | Débit utile réel, tout compris. |
| **8N1** | Octet encadré par un bit de start et un bit de stop, sans parité. |
