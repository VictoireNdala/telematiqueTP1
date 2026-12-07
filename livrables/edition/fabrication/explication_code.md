# Partie II — Le code, fichier par fichier

Cette partie explique **tout le code** du modem, ligne à ligne quand c'est utile. Le code est reproduit **tel qu'il est dans les fichiers**, avec ses numéros de ligne d'origine : on peut ouvrir le fichier et retrouver chaque passage.

## Quelle version du code ?

Le code existe dans deux dossiers :

| Dossier | Contenu |
|---|---|
| `modem_G3/` | Le dossier de travail des modules 1 et 2, et une première version de l'ARQ (27 novembre). |
| `livrables/module3_G3/` | La version **corrigée du 2 décembre** (porteuse d'au moins 0,1 s, filtre anti-faux NAK, mode Bell 202), rendue pour le module 3. |

`crc.py`, `source.py`, `trame.py` et `canal.py` sont **identiques** dans les deux dossiers. Pour `modem_fsk.py`, `recevoir.py` et `arq.py`, ce document explique la version **corrigée** de `module3_G3/`, celle dont parle le diaporama (station X). Les outils de mesure du module 2 (`emettre.py`, `spectre.py`, `bruiter.py`, `teb.py`, `mesures.py`) n'existent que dans `modem_G3/`.

## Comment les fichiers s'enchaînent

```
crc.py ──▶ trame.py ◀── source.py
              │
              ▼
         modem_fsk.py ──▶ emettre.py, recevoir.py, spectre.py, teb.py, canal.py
              │
              ▼
           arq.py ──▶ simulation/simuler_module3.py
```

- `crc.py`, `source.py` et `trame.py` forment le **module 1** : ils transforment un fichier en bits protégés, et inversement.
- `modem_fsk.py` est le cœur du **module 2** : des bits vers le son, et du son vers les bits.
- `arq.py` et `canal.py` forment le **module 3** : le transfert fiable et la mesure du canal.

## Les commandes

| Commande (depuis le dossier du fichier, `py` sous Windows) | Ce qu'elle fait |
|---|---|
| `py crc.py` | Vérifie le jalon J1 : CRC("123456789") = 0x29B1. |
| `py source.py tests/texte.txt` | Entropie, taille compressée, Qc, ζc et Gc d'un fichier. |
| `py trame.py tests/texte.txt` | Boucle locale du jalon J2 : fichier → bits → fichier, comparaison des SHA-256. |
| `py mesures.py` | Rendements des formats et détection d'erreurs par le CRC (tableaux du module 1). |
| `py modem_fsk.py` | Fabrique les WAV de test (message G3, message Bell 103, signal pour le spectre). |
| `py emettre.py "message" g3` | Joue un message en FSK par le haut-parleur (`--wav` pour écrire un fichier). |
| `py recevoir.py --micro 8 g3` | Écoute 8 s au micro et démodule (ou décode un WAV). |
| `py spectre.py mesures/spectre_G3.wav` | Trace le spectre d'un WAV et mesure la bande occupée. |
| `py teb.py creer`, `py bruiter.py …`, `py teb.py mesurer` | Courbe du TEB en fonction du S/B (bruit simulé). |
| `py canal.py bruit / bande / sb / shannon` | Caractérisation du canal (module 3). |
| `py arq.py recevoir g3` puis `py arq.py envoyer fichier g3` | Transfert fiable entre deux PC, par l'air. |
| `py arq.py simuler fichier --perte 0.2 --sb 0` | Le même transfert sur un seul PC, canal simulé. |

---

## 1. `crc.py` — le CRC-16

Un seul calcul : le CRC-16/CCITT-FALSE, **bit à bit**, sans table précalculée, pour pouvoir l'expliquer ligne par ligne.

@@ livrables/module3_G3/crc.py 1-11

**Ligne par ligne :**

- **l. 2** : le registre de 16 bits démarre à `0xFFFF` (valeur initiale de la variante CCITT-FALSE).
- **l. 4** : chaque octet est « injecté » dans les 8 bits de poids fort du registre par un XOR. Le calcul se fait donc **bit de poids fort d'abord**.
- **l. 5 à 9** : 8 tours, un par bit. Si le bit de poids fort vaut 1, on décale à gauche puis on fait un XOR avec le polynôme `0x1021` (x¹⁶ + x¹² + x⁵ + 1) : c'est **une étape de la division polynomiale modulo 2**. Sinon, on décale seulement.
- **l. 10** : le décalage à gauche peut faire sortir un 17ᵉ bit ; on le coupe pour rester sur 16 bits.
- **l. 11** : ce qui reste dans le registre est le **reste de la division**, c'est-à-dire le CRC.

@@ livrables/module3_G3/crc.py 13-16

Le bloc `if __name__ == "__main__"` ne s'exécute que si on lance `py crc.py`. C'est le test du **jalon J1** : le CRC de la chaîne `"123456789"` doit valoir `0x29B1`. `assert` arrête le programme avec une erreur si ce n'est pas le cas.

---

## 2. `source.py` — entropie et compression

@@ livrables/module3_G3/source.py 1-12

**`entropie`** calcule H = − Σ p(x) · log₂ p(x), en bits par octet.

- **l. 9** : on regarde le fichier comme un tableau d'entiers de 0 à 255.
- **l. 10** : `bincount` compte combien de fois chaque valeur apparaît (256 compteurs).
- **l. 11** : on ne garde que les valeurs présentes (log₂ 0 n'existe pas) et on divise par la taille : ce sont les probabilités p(x).
- **l. 12** : la formule de Shannon. Résultat entre 0 (un seul octet répété) et 8 (octets parfaitement aléatoires).

@@ livrables/module3_G3/source.py 14-22

**`compresser`** applique zlib au niveau maximal (9) et ne garde la version compressée **que si elle est plus petite**. Elle renvoie aussi la **méthode** utilisée (1 = zlib, 0 = brut), qui sera écrite dans l'en-tête pour que le récepteur sache s'il doit décompresser. Sur un fichier aléatoire, zlib grossirait le fichier : c'est pour cela que la compression est conditionnelle.

**`decompresser`** fait l'inverse, selon la méthode reçue.

@@ livrables/module3_G3/source.py 24-34

Le programme de mesure du module 1 (`py source.py fichiers…`). Pour chaque fichier :

- **l. 29** : vérifie que compresser puis décompresser redonne exactement le fichier (compression **sans perte**).
- **l. 30** : **Qc** = taille d'origine / taille compressée (le taux de compression).
- **l. 31** : **ζc** = 1 / Qc (la part qui reste).
- **l. 32** : **Gc** = (1 − ζc) × 100 : le gain en pourcentage, c'est-à-dire la part économisée.

---

## 3. `trame.py` — tramage, bit stuffing et boucle locale

Le fichier central du module 1.

@@ livrables/module3_G3/trame.py 1-13

Les constantes du groupe : adresse `0x13`, **N = 64** octets de données par trame, le fanion `0x7E` écrit sous forme de liste de bits, et le drapeau « dernière trame » (bit 6 de l'octet de contrôle).

### Octets et bits

@@ livrables/module3_G3/trame.py 16-23

- **`octets_vers_bits`** : pour chaque octet, `(o >> i) & 1` extrait le bit numéro i, avec i de 0 à 7. Le bit 0 (poids faible) sort en premier : c'est l'ordre **LSB d'abord** imposé pour l'émission.
- **`bits_vers_octets`** : l'inverse. On prend les bits 8 par 8 et on les recombine : le bit numéro i vaut 2ⁱ.

### Les formats asynchrones 8N1 et 8E2

@@ livrables/module3_G3/trame.py 26-41

- **`coder_8n1`** : chaque octet devient 10 bits : un **start** (0), les 8 bits de données, un **stop** (1).
- **`decoder_8n1`** : on lit par paquets de 10. Si le start n'est pas 0 ou le stop n'est pas 1, le cadrage est perdu : on lève une erreur au lieu de rendre des données fausses.

@@ livrables/module3_G3/trame.py 44-61

- **`coder_8e2`** : 12 bits par octet : start, 8 données, un **bit de parité paire**, puis **deux stops**. Le bit de parité vaut `sum(d) % 2` : il rend pair le nombre total de 1.
- **`decoder_8e2`** : vérifie le start, les deux stops, puis la parité sur les 9 bits (données + parité). Une erreur sur un seul bit rend le total impair : elle est détectée. Deux erreurs se compensent et passent inaperçues : c'est la limite de la parité.

### Le bit stuffing

@@ livrables/module3_G3/trame.py 64-91

- **`bourrer`** : `uns` compte les 1 consécutifs (remis à 0 dès qu'un 0 passe). Au cinquième 1, on insère un 0 et on remet le compteur à zéro.
- **`debourrer`** : on recopie les bits en comptant aussi les 1. Après cinq 1 :
  - si le bit suivant est 0, c'est le 0 inséré par l'émetteur : on le **saute** (l. 88) ;
  - si le bit suivant est 1, on aurait six 1 de suite, ce qui est impossible à l'intérieur d'une trame correcte : on lève une erreur (l. 87).

### Construire et lire une trame TLM-HDLC

@@ livrables/module3_G3/trame.py 94-101

**`construire_trame`** :

- **l. 96** : le corps = adresse, contrôle, longueur, puis les données.
- **l. 97** : on calcule le CRC du corps et on l'ajoute sur 2 octets, **poids fort d'abord** (`"big"`). Avec cet ordre, le CRC de la trame entière (CRC compris) vaut 0 si elle est intacte.
- **l. 98 à 100** : passage en bits (LSB d'abord), puis bit stuffing. Le paramètre `stuffing=False` sert seulement aux mesures de rendement.
- **l. 101** : on encadre avec les deux fanions, qui ne sont jamais « bourrés ».

@@ livrables/module3_G3/trame.py 104-119

**`analyser_corps`** reçoit les bits trouvés entre deux fanions et renvoie `(contrôle, données)`, ou **`None`** si la trame doit être refusée. Elle refuse dans quatre cas :

1. le déstuffing échoue (six 1 de suite) ;
2. le nombre de bits n'est pas un multiple de 8, ou il y en a moins de 40 (adresse + contrôle + longueur + CRC = 5 octets) ;
3. **le CRC recalculé sur le corps ne correspond pas aux 2 octets reçus** (l. 113-115) ;
4. l'adresse n'est pas `0x13`, ou le champ longueur ne correspond pas au nombre d'octets reçus.

@@ livrables/module3_G3/trame.py 122-137

**`extraire_trames`** parcourt le flot de bits reçu. Pour chercher facilement le motif, on transforme la liste de bits en texte `"0110…"` et on utilise `find`. Chaque morceau situé entre deux fanions est confié à `analyser_corps` ; seules les trames valides sont gardées. La ligne 136 (`debut = fin`) réutilise le fanion de fin comme début possible de la trame suivante.

### Du fichier aux bits, et retour

@@ livrables/module3_G3/trame.py 140-146

**`nom_court`** raccourcit le nom du fichier à 18 octets au plus, en gardant l'extension : le récepteur doit pouvoir recréer un fichier avec le bon type.

@@ livrables/module3_G3/trame.py 149-164

**`fichier_vers_bits`** : toute la chaîne d'émission du module 1.

- **l. 152** : compression conditionnelle.
- **l. 154 à 156** : l'**en-tête**. `struct.pack(">4sBII", …)` écrit en binaire, poids fort d'abord (`>`) : 4 caractères (`TLM1`), 1 octet (la méthode), puis deux entiers de 4 octets (la taille avant et après compression). Soit 13 octets, suivis du nom (18 au plus), ce qui tient dans une trame.
- **l. 157** : l'en-tête forme le premier bloc ; la charge est ensuite découpée en blocs de 64 octets.
- **l. 160 à 162** : le bit 0 du contrôle alterne 0, 1, 0, 1… (numéro de séquence) ; la dernière trame porte le drapeau `DERNIERE`.

@@ livrables/module3_G3/trame.py 167-186

**`bits_vers_fichier`** : toute la chaîne de réception, avec des contrôles à chaque étape.

- **l. 169-170** : si la dernière trame n'est pas arrivée, la transmission est incomplète.
- **l. 171-173** : les numéros de séquence doivent alterner. Un saut veut dire qu'une trame a disparu.
- **l. 175-178** : lecture de l'en-tête et vérification du mot magique et de la taille transmise.
- **l. 179-181** : décompression, puis vérification de la taille d'origine.
- **l. 182-186** : écriture du fichier dans le dossier `recu/`.

@@ livrables/module3_G3/trame.py 189-199

**`sha256`** calcule l'empreinte d'un fichier. Le programme principal fait la **boucle locale** du jalon J2 : fichier → bits → fichier, sans aucun son, et compare les deux empreintes.

---

## 4. `mesures.py` — les tableaux du module 1 (`modem_G3/`)

Ce script ne définit pas de fonction : il s'exécute de haut en bas et imprime deux tableaux.

@@ modem_G3/mesures.py 1-13

On lit `tests/aleatoire.bin` (données aléatoires, donc incompressibles) et on le découpe en blocs de 64 octets. On compte les bits réellement produits par les trames, **sans** puis **avec** bit stuffing.

@@ modem_G3/mesures.py 15-22

**Tableau des rendements** : rendement = bits utiles / bits émis. La colonne « théorique » vient de la formule, la colonne « mesuré » du **comptage** des bits réellement produits par notre code :

- 8N1 : 8 / 10 ; 8E2 : 8 / 12 ; HDLC sans stuffing : N / (N + 7).
- HDLC avec stuffing : sur des bits aléatoires, on insère **en moyenne un 0 tous les 62 bits** ; d'où le terme `corps / 62` ajouté au dénominateur.

@@ modem_G3/mesures.py 24-39

**Tableau de détection des erreurs**, pour trois TEB p (10⁻⁴, 10⁻³, 10⁻²) et 1 000 trames chacun :

- **l. 32** : chaque bit de la trame est inversé avec la probabilité p (`b ^ True` inverse un bit) : c'est l'**injection d'erreurs**.
- **l. 31** : la théorie 1 − (1 − p)ⁿ, la probabilité qu'une trame de n bits contienne au moins une erreur.
- **l. 33 à 37** : on passe la trame bruitée au **vrai récepteur** (`extraire_trames`). Si rien n'en sort, la trame est **rejetée** ; si une trame en sort mais différente de l'originale, l'erreur est **non détectée** (ce qui devrait arriver environ une fois sur 65 536).

---

## 5. `modem_fsk.py` — moduler et démoduler

@@ livrables/module3_G3/modem_fsk.py 1-14

Les constantes : 48 000 échantillons par seconde, 300 bauds, donc **160 échantillons par bit**, et les deux paires de fréquences utilisées (Bell 103 pour les échanges, G3 pour l'air).

### La modulation

@@ livrables/module3_G3/modem_fsk.py 17-30

**`moduler`** fabrique le son :

- **l. 22** : `np.where` choisit f1 pour chaque bit 1 et f0 pour chaque 0, puis `np.repeat` répète cette fréquence 160 fois (un bit = 160 échantillons). On obtient **une fréquence par échantillon**.
- **l. 23 à 27** : on ajoute **0,3 s de porteuse** (f1 continu) au début, pour que le récepteur détecte le message, et 0,1 s à la fin.
- **l. 29** : la **phase continue**. La phase est la somme cumulée (`cumsum`) des fréquences : elle avance un peu à chaque échantillon et ne repart jamais de zéro, donc le signal ne fait pas de saut quand la fréquence change.
- **l. 30** : le signal est `0,5 × sin(phase)`, une amplitude de 0,5 pour garder de la marge avant la saturation.

### Mesurer l'énergie à une fréquence

@@ livrables/module3_G3/modem_fsk.py 33-39

**`energie`** mesure, pour chaque position n, combien le signal « ressemble » à une sinusoïde de fréquence f sur une fenêtre d'un bit.

- **l. 37** : on multiplie le signal par e^(−j2πft) (un cosinus et un sinus à la fois). Si le signal contient la fréquence f, ces produits s'additionnent ; sinon, ils s'annulent en moyenne.
- **l. 38-39** : la somme sur une fenêtre glissante se calcule d'un coup grâce à une **somme cumulée** : la somme de n à n + taille vaut `cumul[n + taille] − cumul[n]`. Le module au carré donne l'énergie.

C'est une **corrélation**, la même idée qu'un coefficient de la transformée de Fourier, calculée pour une seule fréquence.

### La démodulation

@@ livrables/module3_G3/modem_fsk.py 42-53

Préparation : l'énergie à f0 (`e0`) et à f1 (`e1`) est calculée pour chaque échantillon.

- **`d = e1 − e0`** : positif quand c'est plutôt un « 1 », négatif quand c'est plutôt un « 0 ».
- **`puissance = e0 + e1`** : la force totale du signal à nos fréquences.
- **`seuil`** : un quart de la puissance atteinte 95 % du temps. Il sépare « il y a du signal » de « il n'y a que du bruit », en s'adaptant au volume de l'enregistrement.

@@ livrables/module3_G3/modem_fsk.py 55-70

**Étape 1 : détecter la porteuse.** Toujours avec des sommes cumulées, on cherche une fenêtre de **0,1 s** où :

- f1 l'emporte sur au moins **90 %** des échantillons (`gagne`) ;
- la puissance **moyenne** dépasse le seuil (`fort`).

La première position qui remplit les deux conditions marque le début du message. Le repli sur une porteuse de 2 bits n'existe que pour lire les fichiers de minimodem (`porteuse_courte=True`). L'ARQ l'interdit (`porteuse_courte=False`), car du simple bruit de pièce passait alors pour une porteuse (mesuré : 40 fois sur 40).

@@ livrables/module3_G3/modem_fsk.py 72-97

**Étape 2 : trouver le bit de start**, comme une puce série (UART).

- **l. 77** : la liste de tous les échantillons où « 0 » l'emporte.
- **l. 86-89** : à partir de la position courante, le premier de ces échantillons est le **front** du bit de start.
- **l. 91-92** : la fenêtre de mesure est centrée sur le front ; on calcule donc les **centres** des 10 bits (start, 8 données, stop), un tous les 160 échantillons. C'est au centre d'un bit que la décision est la plus sûre.
- **l. 95-97** : si au centre du start ce n'est pas un « 0 », ou si le signal est trop faible, c'était un **faux départ** (un pic de bruit) : on avance d'un échantillon et on recommence.

@@ livrables/module3_G3/modem_fsk.py 98-116

**Étapes 3 et 4 : décider et décoder.**

- **l. 99** : aux 10 centres, `d > 0` donne 1, sinon 0 : **la plus grande énergie l'emporte**.
- **l. 100-101** : un bit de stop qui ne vaut pas 1 est compté comme une anomalie.
- **l. 103** : les bits 1 à 8 forment l'octet, poids faible d'abord.
- **l. 108-113** : en 8N1 continu, le start suivant arrive exactement 10 bits plus tard. On ne cherche son front que dans une petite zone (± ¼ de bit) autour de l'endroit prévu : un pic de bruit pendant le stop ne peut plus décaler toute la suite.

### Lire et écrire des WAV

@@ livrables/module3_G3/modem_fsk.py 119-145

- **`lire_wav`** renvoie la fréquence d'échantillonnage et le signal en nombres à virgule. Un WAV 8 bits est centré sur 128, on le recentre ; un WAV stéréo est réduit à sa première voie.
- **`ecrire_wav`** convertit le signal (entre −1 et 1) en entiers de 16 bits.
- Le programme principal fabrique les WAV de test : un message en Bell 103, le même en G3, et un signal d'**une seconde de 0 puis une seconde de 1** pour observer le spectre (jalon J3).

---

## 6. `emettre.py` — émettre un message (`modem_G3/`)

@@ modem_G3/emettre.py 1-24

Le mode choisit la paire de fréquences ; `SILENCE` ajoute 0,5 s de silence avant et après le signal, pour que le récepteur ne coupe pas le début.

@@ modem_G3/emettre.py 27-46

- **`ecrire_wav`** crée le dossier si besoin, puis écrit un WAV mono, 16 bits, 48 kHz. `np.clip` empêche les valeurs de sortir de [−1, 1].
- **`valeur_option`** renvoie la valeur qui suit une option (par exemple le nom après `--wav`), avec un message clair si elle manque.

@@ modem_G3/emettre.py 49-70

**`lire_arguments`** interprète la ligne de commande : le message vient soit du texte tapé, soit d'un fichier (`--fichier`). Le mode vaut `bell` par défaut. Chaque erreur (fichier introuvable, mode inconnu, message vide) arrête le programme avec une phrase compréhensible.

@@ modem_G3/emettre.py 73-111

- **`jouer`** envoie le signal à la carte son (bibliothèque `sounddevice`) et attend la fin de la lecture (`sd.wait()`).
- **`main`** enchaîne tout : 8N1, puis FSK, puis le silence autour, puis l'écriture du WAV ou la lecture par le haut-parleur. Il affiche la durée et l'amplitude maximale.

---

## 7. `recevoir.py` — écouter et démoduler

@@ livrables/module3_G3/recevoir.py 1-45

**`enregistrer`** enregistre `duree` secondes au micro (mono, 48 kHz), **sauvegarde** l'enregistrement en WAV (preuve pour les mesures) et affiche le **niveau maximal**. À 0,99 ou plus, le signal est **écrêté** : le sommet des sinusoïdes est coupé et la mesure n'est plus fiable.

@@ livrables/module3_G3/recevoir.py 48-84

**`main`** choisit la source (micro avec `--micro`, sinon un fichier WAV) et le mode. Il démodule, puis affiche le message en texte. `errors="replace"` remplace les octets qui ne forment pas du texte valide au lieu de planter. Le mode `bell202` utilise 1 200 bauds et la convention inverse (le 1 est la fréquence basse).

---

## 8. `spectre.py` — observer le spectre (`modem_G3/`)

Ce script remplace la fonction « Tracer le spectre » d'Audacity (absente de la version 4). Il sert au jalon J3 : vérifier que le spectre FSK est conforme.

@@ modem_G3/spectre.py 1-30

- **l. 21** : on normalise le signal pour que son maximum vaille 1.
- **l. 25 à 28** : **méthode de Welch**. Le signal est découpé en blocs de 16 384 échantillons qui se chevauchent de moitié. Chaque bloc est multiplié par une **fenêtre de Hann** (qui adoucit les bords et évite les fausses fréquences), puis transformé par FFT. On fait la moyenne des spectres obtenus pour lisser le bruit. Résolution : 48 000 / 16 384 ≈ 2,9 Hz.
- **l. 30** : passage en dB par rapport au maximum.

@@ modem_G3/spectre.py 32-67

- **l. 33 à 39** : on cherche les deux pics les plus forts, éloignés d'au moins 50 Hz : ce doivent être f0 et f1.
- **l. 42** : la **bande occupée** est mesurée ici comme la zone où le niveau reste au-dessus de −20 dB.
- **l. 45 à 62** : la figure, avec dans le titre la valeur théorique B = |f1 − f0| + 2R, pour comparer mesure et théorie.

---

## 9. `bruiter.py` et `teb.py` — le TEB en fonction du S/B (`modem_G3/`)

Ces deux scripts mesurent la courbe TEB = f(S/B) sur un **canal simulé** : on ajoute nous-mêmes un bruit connu à un signal propre.

### `bruiter.py`

@@ modem_G3/bruiter.py 1-35

- **`lire_wav`** lit un WAV mono 16 bits et ramène les valeurs entre −1 et 1.
- **`ecrire_wav`** écrit le résultat ; si le pic dépasse 0,95, tout le signal est réduit dans la même proportion, ce qui évite l'écrêtage sans changer le S/B.

@@ modem_G3/bruiter.py 38-56

**`main`**, pour chaque S/B de la liste (de +6 à −12 dB) :

- **l. 41** : P_signal = moyenne des carrés des échantillons.
- **l. 45** : la puissance de bruit nécessaire : P_bruit = P_signal / 10^(S/B / 10).
- **l. 46-47** : un **bruit gaussien** (blanc) de cette puissance est ajouté au signal. La graine fixe (42) rend le tirage reproductible.
- **l. 49** : on recalcule le S/B réellement obtenu, pour le vérifier.

### `teb.py`

@@ modem_G3/teb.py 1-32

La séquence de test : **1 250 octets = 10 000 bits** pseudo-aléatoires (graine 2026), ou la séquence fournie par l'enseignant. `frequences` choisit la paire G3 ou Bell 103.

@@ modem_G3/teb.py 35-58

**`creer`** fabrique la séquence, la module en FSK, l'écrit en WAV, puis la **redémodule aussitôt** : sur ce canal parfait, il doit y avoir 0 erreur. C'est un contrôle du modem avant toute mesure.

@@ modem_G3/teb.py 61-87

- **`bits_differents`** : le XOR de deux octets met à 1 les bits qui diffèrent ; `unpackbits(...).sum()` les compte.
- **`erreurs`** : si **un octet entier est perdu**, toute la suite est décalée et une comparaison directe trouverait la moitié des bits faux (TEB ≈ 0,5), ce qui ne mesure plus rien. On **réaligne** donc les deux séquences avec `SequenceMatcher` (bibliothèque standard `difflib`) : on compare les octets mis en face l'un de l'autre, et chaque octet perdu compte pour 8 bits faux.

@@ modem_G3/teb.py 90-110

**`mesurer`**, première partie : pour chaque WAV bruité, démodulation, comptage des erreurs, affichage, et sauvegarde dans `mesures/teb.csv`.

@@ modem_G3/teb.py 112-142

Seconde partie : la courbe, en **échelle logarithmique** pour le TEB. Comme 0 erreur ne peut pas se placer sur une échelle log, on le dessine à 1/(2N) et on l'annote « 0 erreur ».

La courbe **théorique** (FSK non cohérente) vaut TEB = ½ · exp(−Eb / 2N₀). Le bruit ajouté couvre toute la bande de 0 à 24 kHz, alors que le démodulateur n'écoute qu'environ R = 300 Hz : Eb/N₀ = S/B × (fe/2) / R, soit S/B + 19 dB. C'est pourquoi un S/B négatif fonctionne encore.

@@ modem_G3/teb.py 145-172

**`canal`** fait la même mesure sur un **vrai enregistrement** (câble ou air), et signale si l'enregistrement est écrêté. Le programme principal associe chaque mot de commande (`creer`, `mesurer`, `canal`) à sa fonction.

---

## 10. `canal.py` — caractériser le canal

@@ livrables/module3_G3/canal.py 1-33

- **`charger`** lit un WAV et le ramène entre −1 et 1 s'il est en entiers 16 bits.
- **`spectre`** : la densité spectrale moyenne par la méthode de Welch (blocs de 4 096 échantillons, fenêtre de Hann, recouvrement de moitié), en dB.

@@ livrables/module3_G3/canal.py 36-74

**`bande`** mesure la bande passante à partir d'un **bruit blanc** enregistré :

- **l. 40-41** : le spectre est lissé sur environ 100 Hz, pour ne pas s'arrêter sur un creux isolé.
- **l. 42** : on ignore le continu (moins de 100 Hz) et le bord haut du spectre.
- **l. 43** : la référence est le maximum du spectre.
- **l. 46 à 52** : pour −3 dB puis −10 dB, la bande va de la plus basse à la plus haute fréquence dont le niveau reste au-dessus de « maximum − seuil ».
- **l. 54 à 73** : une figure avec les deux seuils et la position de f0 et f1.

@@ livrables/module3_G3/canal.py 77-106

- **`puissance`** : la moyenne des carrés. Avec `f_min` et `f_max`, on met à zéro, dans la FFT, tout ce qui est hors de la bande, puis on revient au signal : c'est un **filtre passe-bande** idéal.
- **`sb`** : l'enregistrement du signal contient aussi le bruit. Donc P_signal = P(enregistrement) − P(silence), et S/B = 10 · log₁₀(P_signal / P_bruit). Il est calculé sur toute la bande, puis dans la bande du modem (2 600 à 3 400 Hz).
- **`shannon`** : convertit le S/B de dB en rapport (`10 ** (sb_db / 10)`), puis applique C = B · log₂(1 + S/B).

@@ livrables/module3_G3/canal.py 109-136

**`main`** associe chaque commande à sa fonction : `bruit` fabrique 5 s de bruit blanc (graine 2026, écart type 0,15), `jouer` le diffuse par le haut-parleur, `bande`, `sb` et `shannon` font les calculs.

---

## 11. `arq.py` — le transfert fiable

Le fichier du module 3. Il réutilise tout le reste : trames et CRC du module 1, modulation du module 2.

@@ livrables/module3_G3/arq.py 1-52

Le texte d'aide en tête du fichier résume les **cinq règles** du protocole. Les constantes :

| Constante | Valeur | Rôle |
|---|---|---|
| `DELAI` | 3 s | temps sans réponse avant de réémettre |
| `ESSAIS` | 5 | tentatives au plus pour une même trame |
| `BASCULEMENT` | 0,3 s | le récepteur attend que l'émetteur passe en écoute |
| `SUPERVISION` | `0x80` | bit 7 du contrôle : trame de supervision (ACK ou NAK) |
| `NAK` | `0x02` | bit 1 du contrôle : NAK (sinon c'est un ACK) |
| `PREAMBULE` | `0x55 0x55` | `01010101` : bits alternés, qui aident le récepteur à se caler |

### Préparer et reconnaître les trames

@@ livrables/module3_G3/arq.py 53-74

- **`trame_vers_octets`** : la trame du module 1 (fanions, corps, CRC, stuffing) est complétée avec des 1 jusqu'à un multiple de 8 bits (le 1 est l'état de repos de la ligne), puis précédée du préambule. Le résultat est une suite d'octets, prête à passer en 8N1.
- **`ressemble_trame`** : le **filtre anti-faux NAK** ajouté le 2 décembre. Un morceau refusé n'est considéré comme « une trame G3 abîmée » que s'il se déstuffe, fait un nombre entier d'octets, a une taille plausible et commence par l'adresse `0x13`. Sinon, c'est du bruit, et on l'ignore.

@@ livrables/module3_G3/arq.py 75-112

- **`decoder_octets`** : cherche les fanions, garde les trames valides et compte les **rejets**, c'est-à-dire les trames G3 abîmées qui mériteront un NAK. C'est ici que se trouvait **l'erreur de l'IA** (station X du diaporama) : la première version ajoutait le résultat `None` d'une trame refusée à la liste des trames valides. La version corrigée teste `if t is not None` (l. 93).
- **`decoder_signal`** : démodule le son (porteuse longue obligatoire), puis appelle `decoder_octets`. Les avertissements du démodulateur sont masqués : c'est le CRC qui décide.

### Les deux canaux : le vrai et le simulé

Le protocole ne parle qu'à un objet « canal » qui sait faire trois choses : `emettre`, `ecouter` et donner l'heure (`horloge`). Le même code peut donc tourner sur le vrai son ou en simulation.

@@ livrables/module3_G3/arq.py 113-162

**`CanalSon`**, le vrai canal (haut-parleur et micro) :

- **`emettre`** : 8N1, FSK, puis lecture par la carte son.
- **`ecouter`** : ouvre le micro en flux continu. La fonction `rappel` est appelée par la carte son à chaque petit bloc enregistré et le range dans une file. On garde les **8 dernières secondes** de son. Toutes les 0,3 s, on tente un décodage : dès qu'une trame (bonne ou abîmée) est reconnue, on rend la main. Si rien n'arrive avant la fin de la durée, on renvoie une liste vide.

@@ livrables/module3_G3/arq.py 163-199

**`CanalSimule`**, pour tester le protocole sur un seul PC :

- le signal FSK est **réellement modulé**, puis démodulé à l'arrivée : la simulation passe par le vrai modem ;
- une trame peut être **perdue** au hasard (`perte`) et un **bruit** gaussien peut être ajouté pour un S/B donné ;
- les deux « machines » communiquent par deux files (`queue.Queue`), une par sens ;
- le temps est accéléré (`ECHELLE = 0,2`), mais l'horloge compte le temps qu'aurait pris le son dans l'air, pour que le débit calculé soit réaliste.

### Le fichier en blocs

@@ livrables/module3_G3/arq.py 200-233

- **`preparer_blocs`** : le même découpage qu'au module 1 : un en-tête (`TLM1`, méthode, tailles, nom), puis la charge en blocs de 64 octets.
- **`assembler`** : l'inverse, avec les mêmes vérifications (mot magique, tailles avant et après décompression).
- **`sha256`** : l'empreinte du fichier.

### L'émetteur

@@ livrables/module3_G3/arq.py 234-279

**`envoyer_fichier`**, le stop-and-wait côté émetteur :

- **l. 241** : l'émetteur écoute 3 s **plus 1 s**, le temps d'entendre l'ACK en entier.
- **l. 249-250** : le numéro N(S) alterne 0, 1, 0, 1… ; la dernière trame porte le drapeau `DERNIERE`.
- **l. 252** : jusqu'à 5 essais pour la même trame.
- **l. 253 à 258** : émettre, puis écouter, et ne garder que les trames de supervision.
- **l. 259 à 266** : trois raisons de réémettre : **rien** reçu, un **NAK**, ou un ACK qui n'annonce pas la trame suivante (N(R) ≠ 1 − N(S)). Sinon, c'est le bon ACK : on passe à la trame suivante (`break`).
- **l. 269-271** : le `else` d'une boucle `for` ne s'exécute que si la boucle n'a jamais fait `break` : 5 échecs, on **abandonne**.
- **l. 273-276** : statistiques : durée totale, et **TTD** = bits du fichier / durée.

### Le récepteur

@@ livrables/module3_G3/arq.py 280-316

**`recevoir_fichier`**, le stop-and-wait côté récepteur :

- **l. 285** : `vr` = V(R), le numéro de la trame **attendue**.
- **l. 291** : écoute. Après la dernière trame, on reste encore 3 × 3 + 5 = 14 s à l'écoute : si notre dernier ACK s'est perdu, l'émetteur va renvoyer la trame, et il faut l'acquitter à nouveau.
- **l. 299 à 303** : si le numéro est celui attendu, on garde les données et on attend la trame suivante (`vr = 1 − vr`).
- **l. 304-305** : sinon, c'est un **doublon** : on l'acquittera, mais on ne l'écrit pas deux fois.
- **l. 306** : on attend 0,3 s (le **basculement**) pour laisser l'émetteur passer en écoute : on est en **semi-duplex**.
- **l. 307 à 312** : une trame valide reçue → **ACK** avec N(R) ; seulement une trame abîmée → **NAK**.
- **l. 313-315** : à la fin, assemblage du fichier et affichage de son SHA-256.

### Les commandes

@@ livrables/module3_G3/arq.py 317-383

- **`afficher_stats`** : trames, émissions, retransmissions, durée, TTD et efficacité (TTD / rapidité).
- **`option`** : lit une option de la ligne de commande (`--perte 0.2`), avec une valeur par défaut, convertie dans le même type que celle-ci.
- **`main`** : choisit le mode (`g3`, `bell` ou `bell202`) et fixe la graine si `--graine` est donné (tirages reproductibles).
- **`executer`** :
  - `envoyer` et `recevoir` utilisent le vrai canal ;
  - `simuler` crée les deux canaux simulés reliés par deux files. Le récepteur tourne dans un **fil d'exécution** séparé (`threading.Thread`), en parallèle de l'émetteur. À la fin, les deux SHA-256 sont comparés.

---

## 12. `simulation/simuler_module3.py` — toutes les expériences en simulation

Ce script rejoue toutes les expériences du module 3 sur un **modèle numérique du canal**, en passant par le **vrai code** du groupe. Les paramètres du modèle sont **choisis, pas mesurés** : ses résultats préparent et vérifient la méthode, mais **ne remplacent pas les mesures par l'air**.

@@ livrables/module3_G3/simulation/simuler_module3.py 1-56

Les cinq modèles de canal, du plus simple au plus difficile : fichier WAV (parfait), câble jack (bande large, bruit faible), et l'air à 0,25 m, 0,5 m et 1 m. Pour l'air : un passe-bande de 250 Hz à 7 kHz (haut-parleur et micro), une onde directe qui faiblit en 1/d, une **réverbération** de la pièce de niveau constant, et un bruit ambiant.

@@ livrables/module3_G3/simulation/simuler_module3.py 57-98

- **`reponse_piece`** : la **réponse impulsionnelle** de la pièce : une traîne d'échos qui commence après 3 ms et décroît en exp(−t / 60 ms).
- **`passer_canal`** : ce que le micro capte = onde directe + convolution du signal avec la réponse de la pièce (les échos) + filtrage passe-bande (filtre de Butterworth d'ordre 2) + bruit.
- **`CanalModele`** : reprend `CanalSimule` d'`arq.py`, mais fait passer le signal dans le modèle de canal. `coupures` supprime volontairement certaines émissions, pour provoquer des retransmissions (jalon J6).

@@ livrables/module3_G3/simulation/simuler_module3.py 99-162

- **`transfert`** : un transfert ARQ complet, émetteur et récepteur en parallèle, avec capture du journal et comparaison des SHA-256.
- **`teb`** : TEB sur la séquence de 10 000 bits, avec la même méthode que `teb.py` (et éventuellement un bruit supplémentaire).
- **`erreurs`** : copie du calcul d'erreurs avec réalignement de `teb.py`.

@@ livrables/module3_G3/simulation/simuler_module3.py 163-201

- **`wav_capte`** : enregistre en WAV ce que le micro aurait capté.
- **`mesurer_canal`** : bande à −3 et −10 dB (bruit blanc de 5 s) et S/B (5 s de silence, puis 5 s de signal), calculés avec les fonctions de `canal.py`.
- **`bande_occupee`** : la bande qui contient 99 % de la puissance du signal FSK émis.

@@ livrables/module3_G3/simulation/simuler_module3.py 202-229

`ANALYSE` est le texte d'analyse recopié tel quel dans le rapport de simulation. Ses chiffres sont des **résultats de simulation**.

@@ livrables/module3_G3/simulation/simuler_module3.py 230-294

- **`fichier_libre`** : fabrique un petit CSV de relevés de capteurs (2 Ko au plus) pour l'essai « fichier libre ».
- **`main`** : enchaîne les quatre séries d'expériences : caractérisation des 5 canaux, J6 (retransmissions provoquées), comparaison 300 / 1 200 bauds sur câble, J7 au format Bell 103.
- **`f`** : met en forme un nombre à la française (virgule), ou « — » s'il manque.

@@ livrables/module3_G3/simulation/simuler_module3.py 295-373

**`ecrire_md`** met en forme tous les résultats dans `RESULTATS_SIMULATION.md` : des tableaux Markdown, le journal du jalon J6 et l'analyse. Ce code ne fait aucun calcul : il ne fait qu'écrire le rapport.
