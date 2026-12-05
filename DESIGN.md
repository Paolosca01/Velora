# Velora — règles de design

Ce que le site **ne fait jamais**, à la demande du fondateur. Toute modification du site (pages, mini-sites, image de partage) doit les respecter.

## Ce que le site évite

| À éviter | Sur le site Velora |
| --- | --- |
| Dégradé violet et noir, couleurs néon, pastels délavés, couleurs arc-en-ciel | Palette fixe tirée du logo : papier `#F4F1EA`, papier clair `#FAF8F3`, encre `#141210`, pierre `#5F5A52`, or `#926216` (or clair `#D6AA3F` sur fond sombre uniquement). Aucun dégradé décoratif. |
| Fond blanc pur | Jamais de `#FFFFFF`. Les zones claires utilisent `--clair` (`#FAF8F3`). Les rendus 3D sont posés sur la couleur papier (`tools/media.py`). |
| Bande colorée en haut de la page | Aucune bande ni barre d’annonce au-dessus de l’en-tête, sur aucune page (mini-sites compris). |
| Rangées de 3 ou 4 « features » côte à côte, grille bento | Le contenu se lit en lignes (liste, tableau, colonne de texte), pas en cartes alignées. |
| Coins trop arrondis | Angles droits (`border-radius: 0`). Seuls les éléments vraiment ronds (poignée du comparateur, numéros sur la carte) sont des cercles. |
| Ombres portées partout, liquid glass (verre dépoli), points en grille, orbes floues en fond | Aucune ombre, aucun flou d’arrière-plan (`backdrop-filter`), aucun motif décoratif. Les séparations se font par des filets de 1 px. |
| Icônes d’étoiles scintillantes, emojis dans les titres, puces avec coches vertes | Aucune. Les listes utilisent un filet ou une numérotation. |
| Flèches animées, animation au survol partout | Pas de flèche décorative dans les liens. Au survol : changement de couleur immédiat, seulement sur ce qui est cliquable. Rien ne bouge, ne grossit ni ne se soulève. |
| Polices Inter, Geist, Space Grotesk (et leurs variantes) | Titres en **Newsreader**, texte en **Schibsted Grotesk**, hébergées sur le site. |
| La tournure « ce n’est pas X, c’est Y » (et « X, pas Y ») | Phrases directes. On dit ce que fait Velora, sans l’opposer à autre chose. |
| Témoignages inventés | Uniquement de vrais retours, avec nom et accord écrit (bloc prévu en commentaire dans `index.html`). |
| Trois paliers de prix | Deux formules (Essentiel, Complet) et un tarif sur demande pour les volumes. |
| Aucune vraie démo du produit | Les exemples doivent être de vraies vidéos réalisées à partir de vraies photos, avec l’accord du propriétaire des photos. Les vidéos actuelles sont provisoires (voir README, « Vidéos »). |

## Typographie

- Titres, grands chiffres et prix : Newsreader, graisse 400, taille optique automatique. Approche légèrement serrée sur les grands titres (`-0.02em`), presque nulle sur les petits.
- Texte et interface : Schibsted Grotesk, 400 à 600. Interlignage 1.55 pour le texte courant.
- Petites étiquettes en capitales : approche positive (`.1em` à `.14em`).
- Un seul mot mis en couleur (or) : dans le titre d’accueil et dans « Seule la *caméra* bouge ». Pas de mot en italique dans les autres titres.

## Mouvement et accessibilité

- Retour visuel dès l’appui sur un bouton (`:active`), sans délai ni mouvement.
- Les vidéos respectent « réduire les animations ». Le site respecte aussi « augmenter le contraste » (`prefers-contrast: more`).
- Le skill de design `apple-design` (`.claude/skills/`) s’applique, **sauf** sa partie « matières translucides » : pas de verre dépoli sur ce site.
