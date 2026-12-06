# La Ligne 0x13 — site de présentation (séance 4, groupe G3)

## Ouvrir
Double-cliquer sur `index.html` (Chrome ou Edge). Aucune connexion n'est nécessaire : les bibliothèques sont dans `vendor/`.

En ligne : https://victoirendala.github.io/telematiqueTP1/ (republié automatiquement par
`.github/workflows/pages.yml` à chaque push sur `main` qui modifie ce dossier).

## Pendant l'exposé
| Touche | Action |
|---|---|
| → ↓ espace Page↓ | page suivante (la page se révèle, puis sa scène se construit) |
| ← ↑ Page↑ | page précédente |
| Début / Fin | première / dernière page |
| F | plein écran |
| M | couper / remettre le son (aussi : bouton « Son » en haut à droite) |

Au clavier, le défilement avance à **vitesse de croisière constante** (une demi-hauteur d'écran par seconde) :
chaque transition et chaque scène se joue à son rythme, et les sons sont calés sur ce tempo.
Pour aller plus vite ou plus lentement, changer `CROISIERE` en haut de `js/site.js` (0,5 par défaut).
Début, Fin et les clics sur le plan de ligne font un saut rapide, sans les sons des scènes.

## Le son
Le navigateur n'active le son qu'après une première action : le premier appui sur → suffit.
Vérifier le volume de la salle avant l'oral. Les bruitages (CC0) sont intégrés dans `js/sons.js`,
fabriqué par `../fabrication/preparer_sons.py` ; les notes FSK (2 900 / 3 100 Hz), cloches et échos
sont synthétisés par `js/audio.js`.

On peut aussi cliquer sur une station du plan de ligne (à gauche) ou défiler à la souris.

Le site compte 16 pages : 11 stations (les diapositives) et 5 interludes « tableau des départs ».
Chaque interlude ouvre le tronçon d'un intervenant : c'est le moment de passer la parole.

| Pages | Intervenant |
|---|---|
| Prologue, I – III | TSHISHIJ MWAMBA MARIELLE |
| Tronçon II, IV – V | MUTOMBO MUSAKA DIKONZO ENOCK |
| Tronçon III, VI – VII | MASANGU DYANGU HARMONY |
| Tronçon IV, VIII – IX | KATSHAK A KAPEND REBECCA |
| Tronçon V, X – XI | NDALA MWENZE VICTOIRE |

## Avant l'oral : saisir nos mesures
Ouvrir `js/mesures.js` et remplacer les `null` par nos valeurs réelles (bande, S/B, TEB, Shannon, débit utile).
Tant qu'une valeur vaut `null`, la page affiche « — ». Pour le ticket final, les empreintes SHA-256 peuvent rester `null` (affichage « En direct ») si la démonstration se fait devant le jury.

## Fabrication
- `../fabrication/preparer_site.py` : régénère les images de `img/` (fonds teintés, objets détourés, grain, poussière).
- Crédits des images : en bas de la page et dans `../moodboard/images/CREDITS.md`.
