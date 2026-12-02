# Module 3 — Résultats obtenus en simulation (groupe G3)

Groupe G3 : MUTOMBO MUSAKA DIKONZO ENOCK · NDALA MWENZE VICTOIRE · MASANGU DYANGU HARMONY · KATSHAK A KAPEND REBECCA · TSHISHIJ MWAMBA MARIELLE

Date : 02/12/2026 13:32

> **Statut de ces valeurs** Les expériences ci-dessous ont été exécutées avec le code réel du groupe (`arq.py`, `modem_fsk.py`, `canal.py`, méthode de `teb.py`).

Reproduire : `py simulation/simuler_module3.py` (depuis `livrables/module3_G3`). Fichiers produits : `simulation/sorties/` (WAV captés, courbes de bande, fichier transféré).

## 1. Modèle de canal utilisé

| Canal | Bande du matériel | Gain onde directe | Réverbération (niveau, traîne 60 ms) | Bruit ambiant (écart type) |
|---|---|---|---|---|
| Fichier WAV | parfaite | 1,00 | aucune | 0,0000 |
| Câble jack | 20–20000 Hz | 0,80 | aucune | 0,0011 |
| Air 0,25 m | 250–7000 Hz | 1,00 | 0,10 | 0,0040 |
| Air 0,5 m | 250–7000 Hz | 0,50 | 0,10 | 0,0040 |
| Air 1 m | 250–7000 Hz | 0,25 | 0,10 | 0,0040 |

L'onde directe décroît en 1/d (référence 0,25 m) ; la réverbération de la pièce ne dépend pas de la distance. Ces paramètres sont des hypothèses raisonnables pour un portable dans une salle de cours.

## 2. Tableau de synthèse (diapositive 9)

Fichier transféré par ARQ : `releve_capteurs.csv`, 1191 octets. TEB sur la séquence de test de 10 000 bits.

Pourquoi un débit utile au-dessus de 300 bit/s ? Le fichier est compressé avant l'envoi (module 1) : 1 191 octets deviennent 451 octets de charge, soit 2,6 fois moins. Le TTD compte les bits du fichier d'origine. Rapporté aux bits réellement transmis, le débit est de 451 × 8 / 29,3 s ≈ 123 bit/s, soit environ 41 % des 300 bit/s bruts. Le reste part dans le préambule, les fanions, le CRC, le format 8N1 (10 bits pour 8), les ACK et le basculement.

| Canal | Rapidité (bauds) | Bande −3 dB (Hz) | Bande −10 dB (Hz) | S/B (dB) | TEB | Débit utile TTD (bit/s) | Shannon (bit/s) | Émissions | SHA-256 |
|---|---|---|---|---|---|---|---|---|---|
| Fichier WAV | 300 | 23391 | 23391 | ∞ (sans bruit) | 0,0e+00 (0 bits) | 324,8 | ∞ | 9 | identiques |
| Câble jack | 300 | 19594 | 21422 | 48,2 | 0,0e+00 (0 bits) | 324,8 | 313798 | 9 | identiques |
| Air 0,25 m | 300 | 6270 | 10172 | 38,9 | 0,0e+00 (0 bits) | 324,8 | 81030 | 9 | identiques |
| Air 0,5 m | 300 | 6047 | 9703 | 33,0 | 0,0e+00 (0 bits) | 324,8 | 66328 | 9 | identiques |
| Air 1 m | 300 | 5555 | 9152 | 27,5 | 4,5e-02 (453 bits) | — | 50842 | — | échec |

## 3. Jalon J6 — retransmission provoquée (air 0,5 m)

Pendant l'envoi, la 3ᵉ émission de l'émetteur et la 6ᵉ réponse du récepteur sont coupées (équivalent : micro masqué).

```
[J6] aller : émission 3 coupée (micro masqué)
I(0) trame 3/9 : rien après 3 s, réémission (1/5)
[J6] retour : émission 6 coupée (micro masqué)
I(1) trame 6/9 : rien après 3 s, réémission (1/5)
I(1) doublon : acquittée, non écrite
```

Résultat : 9 trames, 11 émissions, 2 retransmissions, durée 43,1 s, TTD 221,1 bit/s.
SHA-256 envoyé : `7e0206615e1109192faa08c01d0b1ab4c059ea196ff07e37bc4709bc4455316f`

SHA-256 reçu : `7e0206615e1109192faa08c01d0b1ab4c059ea196ff07e37bc4709bc4455316f` → **identiques**

## 4. Option « accélérer » : Bell 202 à 1 200 bauds sur câble

| Modulation | Bande occupée (99 % de la puissance) | TEB à S/B 12 / 6 / 3 / 0 / −3 dB | TTD sur câble (bit/s) | Durée du fichier (s) | SHA-256 |
|---|---|---|---|---|---|
| G3 300 bauds | 2730 – 3270 Hz | 0,0e+00 / 0,0e+00 / 0,0e+00 / 0,0e+00 / 8,0e-04 | 324,8 | 29,3 | identiques |
| Bell 103 300 bauds | 902 – 1441 Hz | 0,0e+00 / 0,0e+00 / 0,0e+00 / 0,0e+00 / 5,0e-04 | 324,8 | 29,3 | identiques |
| Bell 202 1 200 bauds | 516 – 2906 Hz | 0,0e+00 / 0,0e+00 / 5,2e-03 / 2,2e-02 / 2,0e-01 | 748,3 | 12,7 | identiques |

Carson : B ≈ |f1 − f0| + 2R → G3 : 200 + 600 = 800 Hz ; Bell 202 : 1 000 + 2 400 = 3 400 Hz. Bell 202 occupe presque toute la voie téléphonique 300–3 400 Hz.

FSK à 4 fréquences (théorie) : valence n = 4, donc 2 bits par symbole ; à 300 bauds, D = 2 × 300 = 600 bit/s, pour une bande d'environ 3 × Δf + 2R.

## 5. Jalon J7 — échange au format commun Bell 103 (1 070 / 1 270 Hz, câble)

| Fichier | Octets | Émissions | TTD (bit/s) | SHA-256 envoyé | SHA-256 reçu |
|---|---|---|---|---|---|
| tests/texte.txt | 410 | 6 | 180,9 | `baed26072b080077…` | `baed26072b080077…` |
| releve_capteurs.csv | 1191 | 9 | 324,8 | `7e0206615e110919…` | `7e0206615e110919…` |

Ce transfert a eu lieu entre deux instances de notre modem configurées en Bell 103. L'échange avec un autre groupe reste à faire.

## 6. Analyse (diapositive 9)

### Pourquoi le débit utile est-il si loin de la capacité de Shannon ?

Par l'air à 0,5 m, la capacité vaut C = B · log2(1 + S/B) ≈ 66 000 bit/s (B ≈ 6 000 Hz, S/B ≈ 33 dB). Notre modem transporte environ 120 bit/s utiles (hors compression), soit **plus de 500 fois moins**. Quatre raisons, de la plus forte à la plus faible :

1. **Une bande minuscule.** La FSK G3 n'occupe que 800 Hz environ (Carson : 200 + 2 × 300), sur les 6 000 Hz que laisse passer le canal. Plus de 85 % de la bande reste inutilisée.
2. **Un seul bit par symbole.** Avec deux fréquences, la valence vaut 2 : D = R = 300 bit/s. Avec un S/B de 33 dB, le canal pourrait distinguer bien plus d'états par symbole.
3. **Le surcoût du protocole.** Il y a d'abord le format 8N1 (20 % de bits de start et de stop), puis, par trame, la porteuse de 0,3 s, le préambule, les fanions, l'adresse, le contrôle, la longueur et le CRC. Ensuite, l'ARQ stop-and-wait ne transmet rien pendant qu'il attend l'ACK : la ligne est silencieuse la moitié du temps.
4. **Les retransmissions.** Chaque trame perdue coûte au moins 3 s d'attente (jalon J6 : 2 retransmissions ont fait passer le TTD de 325 à 221 bit/s).

### Quels choix permettraient de s'en rapprocher ?

- **Une modulation à plusieurs états** : FSK à 4 fréquences (2 bits par symbole, 600 bit/s à 300 bauds), puis PSK ou QAM (4, 16, 64 états…). Le débit croît en log2(n), mais il faut plus de S/B pour séparer les états.
- **Une rapidité plus élevée** : Bell 202 à 1 200 bauds a donné 748 bit/s utiles sur câble, au prix d'une bande de 2 400 Hz et d'un TEB plus sensible au bruit (2,2 × 10⁻² à 0 dB, contre 0 à 300 bauds).
- **La correction d'erreurs (FEC)** : codes de Hamming ou de Reed-Solomon. On corrige une partie des erreurs sans réémettre, ce qui évite les attentes de 3 s.
- **Plusieurs porteuses (OFDM)** : découper la bande en dizaines de sous-canaux lents transmis en parallèle. Chaque symbole dure longtemps, ce qui rend la transmission insensible à l'écho. C'est la méthode de l'ADSL, du Wi-Fi et de la 4G.
- **Un ARQ à fenêtre** (go-back-N, répétition sélective) au lieu du stop-and-wait, pour ne plus attendre un ACK après chaque trame.

### Pourquoi le TEB peut-il exploser par l'air alors que le S/B reste bon ?

À 1 m, le S/B vaut encore 27,5 dB, ce qui est confortable, et pourtant le TEB monte à 4,5 × 10⁻² et l'ARQ abandonne. Le S/B ne mesure que le **bruit**, c'est-à-dire ce qui est indépendant du signal. Or le principal ennemi par l'air est **l'écho de la pièce** : notre propre signal revient quelques millisecondes plus tard, réfléchi par les murs et les tables. À 300 bauds, un bit dure 3,3 ms. L'écho d'un bit tombe donc sur les bits suivants, c'est l'**interférence entre symboles**. Le démodulateur voit alors les deux fréquences à la fois et se trompe.

Plus on s'éloigne, plus l'onde directe faiblit (en 1/d) alors que la réverbération de la pièce reste à peu près la même. Le rapport « direct / écho » chute, même si le S/B reste bon. Enfin, une seule erreur de bit suffit à fausser le CRC d'une trame de 700 bits : avec un TEB de 4,5 × 10⁻², presque aucune trame n'arrive intacte, d'où l'abandon après 5 essais.
