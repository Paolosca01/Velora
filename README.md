# Velora — site vitrine

Site statique (HTML, CSS, JavaScript, sans framework ni service tiers) de Velora : vidéo de visite et rendus 3D réalisés à partir des photos existantes d’un bien, en Suisse romande.

Direction artistique A « Galerie ». Textes : document « Velora — Textes du site (FR) », validé.

## Contenu

| Chemin | Rôle |
| --- | --- |
| `index.html` | Page d’accueil (sections 01 à 12) |
| `exemple-de-bien/` | Exemple de mini-site (bien fictif, non indexé) |
| `mentions-legales/`, `confidentialite/` | Pages légales |
| `merci/` | Confirmation du formulaire quand JavaScript est désactivé |
| `404.html` | Page introuvable (liens en chemins absolus `/…`) |
| `contact.php` | Réception du formulaire, envoi par e-mail (PHP) |
| `assets/css/site.css`, `assets/js/site.js` | Style et comportements |
| `assets/fonts/` | Inter Tight et Instrument Serif, hébergées sur le site (licence OFL incluse) |
| `assets/img/`, `assets/video/` | Images (AVIF + WebP) et vidéos (MP4 H.264) |
| `.htaccess` | HTTPS, en-têtes de sécurité (CSP), cache, types de fichiers (Apache / Infomaniak) |
| `tools/` | Scripts de génération et fichiers sources. **Ne pas mettre en ligne.** |

## Voir le site en local

Ouvrir `index.html` dans un navigateur suffit (tous les chemins sont relatifs, sauf `404.html`).
Pour tester aussi le formulaire :

```bash
php -S localhost:8000
```

puis ouvrir http://localhost:8000.

## Avant la mise en ligne

1. **Remplacer les valeurs à valider.** Elles sont surlignées sur le site (classe `a-valider`). Pour les retrouver :

   ```bash
   grep -rn "a-valider\|\[À VALIDER\]" --include=*.html .
   ```

   Liste actuelle : délai de livraison, délai de réponse, durée de la vidéo, TVA, ville, e-mail, téléphone, N° IDE, forme juridique, nom et adresse de l’éditeur, hébergeur, outil d’IA et pays de traitement, durées de conservation, date de publication, phrase sur les rendus 3D (« Ce qu’aucune photo ne montre reste neutre »).
   Le message de confirmation du formulaire est aussi dans `assets/js/site.js` (objet `TEXTES`).
2. **Configurer `contact.php`** : renseigner `VELORA_DESTINATAIRE` (adresse qui reçoit les demandes) et `VELORA_EXPEDITEUR` (adresse du domaine du site, par ex. `site@votre-domaine.ch`). Tant qu’elles sont vides, le formulaire affiche un message d’erreur.
3. **Remplacer les vidéos provisoires** (voir plus bas).
4. **Domaine définitif** : ajouter `<link rel="canonical">`, `og:url` et une adresse absolue pour `og:image` (`https://votre-domaine.ch/assets/img/og-velora.jpg`), créer `sitemap.xml` et décommenter la ligne `Sitemap:` de `robots.txt`. Activer ensuite la ligne HSTS dans `.htaccess`.
5. **Contrôle juridique** : les pages Mentions légales et Confidentialité ne remplacent pas l’avis d’un juriste.

## Mise en ligne

**Infomaniak (recommandé, PHP disponible)** : envoyer à la racine du site tout le contenu du dépôt **sauf** `tools/`, `README.md`, `.git/` et `.gitignore`. Le fichier `.htaccess` doit être envoyé (fichier caché).

**Netlify ou Vercel** : le site s’affiche, mais `contact.php` ne fonctionne pas (pas de PHP) et `.htaccess` est ignoré. Il faudra un autre moyen de recevoir le formulaire et recopier les en-têtes de sécurité dans la configuration de l’hébergeur.

Après chaque modification de `site.css` ou `site.js`, augmenter le numéro `?v=1` dans toutes les pages (cache navigateur d’un an).

## Vidéos

Les vidéos actuelles sont **provisoires** : un mouvement de caméra sur les deux rendus 3D fournis, rien d’ajouté ni d’effacé. Les remplacer par les vraies vidéos de démonstration avant la mise en ligne (la FAQ dit que les exemples sont réalisés de la même manière que les commandes).

Pour remplacer une vidéo, garder le même nom de fichier :

| Fichier | Où | Format |
| --- | --- | --- |
| `hero-appartement-1280.mp4` / `-854.mp4` | Accueil, en haut | 16:9, 1280×720 et 854×480 |
| `exemple-appartement-*.mp4`, `exemple-maison-*.mp4` | Section 04 | idem |
| `visite-appartement-1280.mp4` | Exemple de mini-site | 16:9, 1280×720 |

Réglages : MP4 H.264 (profil High), `yuv420p`, sans piste audio, `+faststart`, 25 images/s, idéalement moins de 1,5 Mo par vidéo d’accueil. Commande type :

```bash
ffmpeg -i source.mov -an -vf "scale=1280:-2,fps=25" -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 26 -preset slow -movflags +faststart hero-appartement-1280.mp4
```

L’image « Photo » du comparateur (`*-photo-1280.webp/.avif` et `*-photo-854.*`) doit être **la première image de la vidéo**, sinon la comparaison saute.
Pour l’extraire :

```bash
ffmpeg -i hero-appartement-1280.mp4 -frames:v 1 premiere.png
```

**Ajouter une vidéo de démonstration** : dans `index.html`, section 04, copier un bloc `<article class="exemple">` et changer les fichiers, les numéros (`Exemple 03`) et la légende. Garder le badge « Exemple » tant qu’il ne s’agit pas d’un projet client (avec son accord écrit).

Les vidéos ne démarrent qu’une fois la page chargée (accueil) ou visibles à l’écran (exemples). Elles sont muettes, en boucle, compatibles iPhone (`playsinline`), et ne bougent pas si le visiteur a demandé de réduire les animations. Un bouton Pause est toujours présent.

## Régénérer les médias et les cartes

- `python3 tools/media.py` : logo, favicons, images AVIF/WebP et vidéos provisoires, depuis `tools/sources/` (Pillow avec AVIF, ffmpeg).
- `tools/cartes/romandie.mjs` : carte des cantons (données OFS/swisstopo du paquet npm `swiss-maps`). Elle est intégrée directement dans `index.html`, section 10.
- `tools/cartes/quartier.mjs` : carte du quartier de l’exemple (données © les contributeurs d’OpenStreetMap, tuiles vectorielles OpenFreeMap au zoom 14) et temps de marche calculés sur le plan des rues, à 80 m/min (`quartier-reperes.json`). Le SVG est utilisé dans l’aperçu de l’accueil et intégré dans `exemple-de-bien/index.html`.
- `assets/img/og-velora.jpg` : image de partage 1200×630.

## Respect de la vie privée

Aucun cookie, aucune statistique, aucune police ni script externe. La politique de sécurité (CSP) de `.htaccess` bloque tout contenu tiers, sauf un éventuel lecteur `youtube-nocookie.com`, prévu pour être chargé uniquement au clic. Si des statistiques sont ajoutées plus tard, mettre à jour la politique de confidentialité.

## Version allemande

La structure est prête : textes de l’interface regroupés dans `TEXTES` (`assets/js/site.js`, clé `de`), langue lue depuis `<html lang>`. Prévoir un dossier `/de/` avec les pages traduites et les balises `hreflang` (modèle en commentaire dans `index.html`).
