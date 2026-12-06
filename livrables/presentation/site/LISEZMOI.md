# La Ligne 0x13 — site de présentation (séance 4, groupe G3)

## Ouvrir
Double-cliquer sur `index.html` (Chrome ou Edge). Aucune connexion n'est nécessaire : les bibliothèques sont dans `vendor/`.

## Pendant l'exposé
| Touche | Action |
|---|---|
| → ↓ espace Page↓ | station suivante (la scène se construit pendant le trajet) |
| ← ↑ Page↑ | station précédente |
| Début / Fin | première / dernière station |
| F | plein écran |

On peut aussi cliquer sur une station du plan de ligne (à gauche) ou défiler à la souris.

| Stations | Intervenant |
|---|---|
| I – III | TSHISHIJ MWAMBA MARIELLE |
| IV – V | MUTOMBO MUSAKA DIKONZO ENOCK |
| VI – VII | MASANGU DYANGU HARMONY |
| VIII – IX | KATSHAK A KAPEND REBECCA |
| X – XI | NDALA MWENZE VICTOIRE |

## Avant l'oral : saisir nos mesures
Ouvrir `js/mesures.js` et remplacer les `null` par nos valeurs réelles (bande, S/B, TEB, Shannon, débit utile).
Tant qu'une valeur vaut `null`, la page affiche « — ». Pour le ticket final, les empreintes SHA-256 peuvent rester `null` (affichage « EN DIRECT ») si la démonstration se fait devant le jury.

## Fabrication
- `../fabrication/preparer_site.py` : régénère les images de `img/` (fonds teintés, objets détourés, grain, poussière).
- Crédits des images : en bas de la page et dans `../moodboard/images/CREDITS.md`.
