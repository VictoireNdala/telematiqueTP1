# module3_G3 — Module 3 : fiabiliser, accélérer, mesurer le canal (groupe G3)

Groupe G3 : MUTOMBO MUSAKA DIKONZO ENOCK · NDALA MWENZE VICTOIRE · MASANGU DYANGU HARMONY · KATSHAK A KAPEND REBECCA · TSHISHIJ MWAMBA MARIELLE

Ce dossier est autonome : il contient uniquement ce qu'il faut pour le module 3 et fonctionne sans le reste de `modem_G3`.
**La transmission se fait par l'air** (haut-parleur → micro). Le câble n'a servi qu'à tester.

| Fichier | Rôle |
|---|---|
| `arq.py` | **Module 3**. Transfert fiable stop-and-wait : trame I → ACK ou NAK, délai de 3 s, 5 essais, doublons gérés. Trois modes : `g3`, `bell`, `bell202`. |
| `canal.py` | **Module 3**. Bruit blanc, bande passante du canal, S/B mesuré, capacité de Shannon. |
| `recevoir.py` | Enregistrement au micro, ou décodage d'un WAV, dans les trois modes. |
| `modem_fsk.py` | Modulation et démodulation FSK, rapidité R réglable (300 ou 1 200 bauds). |
| `trame.py`, `crc.py`, `source.py` | Trames TLM-HDLC, CRC-16 et compression (module 1, utilisés par arq). |
| `tests/` | texte.txt, image.png, aleatoire.bin |
| `simulation/` et `RESULTATS_SIMULATION.md` | Toutes les expériences du module 3 sur un canal modélisé (air à 0,25, 0,5 et 1 m, câble, WAV), en attendant les mesures réelles |

Installation : `py -m pip install -r requirements.txt`

## Les modes

| Mode | f0 (« 0 ») | f1 (« 1 ») | Rapidité | Usage |
|---|---|---|---|---|
| `g3` | 2 900 Hz | 3 100 Hz | 300 bauds | Transmission par l'air du groupe G3 |
| `bell` | 1 070 Hz | 1 270 Hz | 300 bauds | Bell 103, échange avec un autre groupe (J7) |
| `bell202` | 2 200 Hz | 1 200 Hz | 1 200 bauds | « Accélérer » : 4 fois plus rapide. Convention inverse : le 1 est la fréquence basse. |

## Commandes (depuis ce dossier ; `py` sous Windows)

```
# Transfert fiable PAR L'AIR entre deux PC (lancer le récepteur en premier)
py arq.py recevoir g3                       # PC qui reçoit (fichier écrit dans recu_arq/)
py arq.py envoyer tests/texte.txt g3        # PC qui émet
#   plus rapide : remplacer g3 par bell202 ; avec un autre groupe : bell

# Test sans son sur un seul PC (pertes et bruit simulés)
py arq.py simuler tests/texte.txt --perte 0.2 --sb 0 --graine 1
py arq.py simuler tests/texte.txt bell202 --perte 0.2 --sb 6 --graine 1

# Mesurer le canal par l'air
py canal.py bruit                                              # crée mesures/bruit_blanc.wav
py canal.py jouer mesures/bruit_blanc.wav                      # PC A joue le bruit
py recevoir.py --micro 8 g3 --sortie mesures/air_bruit_50cm.wav  # PC B enregistre
py canal.py bande mesures/air_bruit_50cm.wav                   # bande à -3 dB et -10 dB
py canal.py sb mesures/air_silence.wav mesures/air_signal.wav  # S/B mesuré
py canal.py shannon 3000 20                                    # capacité de Shannon
```

## Corrections du 2 décembre 2026

1. **Faux NAK sur le bruit de la pièce.** Le récepteur prenait le bruit pour des trames abîmées et répondait NAK pendant que la vraie trame arrivait (37 fois sur 40). Deux corrections :
   - le démodulateur exige maintenant une vraie porteuse de 0,1 s (`porteuse_courte=False`) ;
   - un NAK n'est envoyé que si le morceau reçu ressemble à une trame G3 : déstuffing possible, taille plausible, adresse 0x13.

   Résultat : 0 faux NAK sur 40. Une vraie trame abîmée déclenche toujours un NAK (9 fois sur 10 ; la 10ᵉ est rattrapée par le délai de 3 s).
2. **Accélérer.** Ajout du mode `bell202` (1 200 bauds). La rapidité R est maintenant un paramètre de `moduler` et `demoduler`.
3. La simulation s'arrête proprement si le récepteur n'a rien reconstitué.

Résultats vérifiés le 2 décembre 2026 (simulation, `tests/texte.txt`, SHA-256 identiques dans tous les cas où le transfert aboutit) :

| Mode | S/B | Pertes | Émissions | TTD | Efficacité |
|---|---|---|---|---|---|
| g3 | sans bruit | 0 % | 6 | 180,9 bit/s | 60 % |
| g3 | 0 dB | 20 % | 10 | 74,2 bit/s | 25 % |
| bell202 | sans bruit | 0 % | 6 | 403,3 bit/s | 34 % |
| bell202 | 0 dB | 0 % | 8 | 295,1 bit/s | 25 % |
| bell202 | 6 dB | 20 % | 10 | 117,8 bit/s | 10 % |
| bell202 | 0 dB | 20 % | abandon | — | — |

Lecture : à 1 200 bauds, chaque bit dure 4 fois moins longtemps et porte donc 4 fois moins d'énergie face au même bruit (−6 dB). Bell 202 va plus vite mais résiste moins bien au bruit, et le délai fixe de 3 s pèse davantage sur son efficacité.
