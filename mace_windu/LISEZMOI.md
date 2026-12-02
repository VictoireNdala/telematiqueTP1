# mace_windu — préparer une machine pour le test par l'air

Copier **tout le dossier `modem_G3`** (mace_windu compris) sur l'autre machine, ouvrir un terminal **dans `modem_G3`**, puis :

```bash
python mace_windu/mace_windu.py          # Windows : py mace_windu/mace_windu.py
```

Le programme vérifie, dans l'ordre, et répare ce qu'il peut :

1. **Python** : version 3.9 au minimum
2. **Dossier modem_G3** : fichiers présents, aucune faute de frappe dans les `.py`
3. **Bibliothèques** : numpy, scipy, matplotlib, sounddevice. Il propose de les installer, et installe pip s'il manque
4. **Le code, sans son** : CRC `0x29B1`, boucle locale SHA-256, FSK g3 et bell en mémoire
5. **Carte son** : haut-parleur, micro (muet ? non autorisé ?), essai par l'air sur la machine elle-même
6. **Bilan** : MACHINE PRÊTE ou non, et rapport écrit dans `mace_windu/rapports/`

Options : `--oui` (installe sans poser de question), `--sans-son` (saute l'étape 5), `--dossier CHEMIN` (si `modem_G3` est ailleurs).

## Régler la position et le volume avant le test à deux PC

| PC qui émet | PC qui reçoit |
|---|---|
| `python mace_windu/mace_windu.py tonalite g3 30` | `python mace_windu/mace_windu.py niveau g3 30` |

Le PC qui reçoit affiche un vu-mètre. Déplacez les PC et réglez le volume jusqu'à obtenir **crête 0,2 à 0,6** et « BON réglage ». Ensuite :

| | PC qui reçoit (en premier) | PC qui émet |
|---|---|---|
| Message | `python recevoir.py --micro 10 g3` | `python emettre.py "Bonjour du groupe G3 !" g3` |
| Fichier | `python arq.py recevoir g3` | `python arq.py envoyer tests/texte.txt g3` |

Par l'air, comptez 10 à 30 cm. Plus loin, l'écho de la pièce abîme les bits : passez au câble jack, en mode `bell`.

Les enregistrements des essais sont gardés dans `mace_windu/enregistrements/`, pour être analysés ou montrés à l'enseignant.
