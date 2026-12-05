# Velora — consignes pour Claude

- Site statique en français (Suisse romande) : HTML, CSS, JavaScript sans framework ni service tiers. Mode d’emploi complet : `README.md`.
- Avant toute modification visuelle, lire `DESIGN.md` : la liste de ce que le site évite est une exigence du fondateur, pas une suggestion.
- Le skill `apple-design` sert pour la typographie, les interactions et l’accessibilité, mais jamais pour ajouter du verre dépoli ou des ombres.
- Les pages simples (mentions légales, confidentialité, conditions générales, merci, 404) se modifient dans `tools/pages.py`, puis `python3 tools/pages.py` et `python3 tools/domaine.py https://velora-studio.ch`.
- Après une modification de `site.css` ou `site.js`, augmenter le numéro `?v=` partout (voir README).
- Ne jamais inventer de témoignage, de chiffre ou de client. Les valeurs inconnues restent marquées `À VALIDER` (classe `a-valider`).
- Avant de livrer, contrôler les liens : `python3 tools/verifier-liens.py`.
