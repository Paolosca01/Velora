# Velora — site vitrine

Site statique (HTML, CSS, JavaScript, sans framework ni service tiers) de Velora : vidéo de visite et rendus 3D réalisés à partir des photos existantes d’un bien, en Suisse romande.

Direction artistique A « Galerie ». Textes : document « Velora — Textes du site (FR) », validé.

## Contenu

| Chemin | Rôle |
| --- | --- |
| `index.html` | Page d’accueil (sections 01 à 12) |
| `exemple-de-bien/` | Exemple de mini-site (bien fictif, non indexé) |
| `mentions-legales/`, `confidentialite/`, `conditions-generales/` | Pages légales et conditions générales (CGU/CGV) |
| `merci/` | Confirmation du formulaire quand JavaScript est désactivé |
| `404.html` | Page introuvable (liens en chemins absolus `/…`) |
| `contact.php` | Réception du formulaire, envoi par e-mail (PHP), protection anti-spam |
| `stats.php`, `statistiques/` | Statistiques de visite sans cookie et tableau de bord privé (PHP) |
| `donnees/` | Créé automatiquement par le serveur (statistiques, limite d’envois). Jamais dans Git, jamais public |
| `sitemap.xml`, `robots.txt` | Pour les moteurs de recherche (générés par `tools/domaine.py`) |
| `favicon.ico`, `site.webmanifest`, `assets/img/icon-*.png`, `apple-touch-icon.png` | Icônes du site |
| `assets/css/site.css`, `assets/js/site.js` | Style et comportements |
| `assets/fonts/` | Inter Tight et Instrument Serif, hébergées sur le site (licence OFL incluse) |
| `assets/img/`, `assets/video/` | Images (AVIF + WebP) et vidéos (MP4 H.264) |
| `.htaccess` | HTTPS obligatoire, adresse sans `www`, redirections, en-têtes de sécurité (CSP, HSTS), cache, fichiers protégés (Apache / Infomaniak) |
| `tools/` | Scripts de génération et fichiers sources. **Ne pas mettre en ligne.** |

## Voir le site en local

Ouvrir `index.html` dans un navigateur suffit (tous les chemins sont relatifs, sauf `404.html`).
Pour tester aussi le formulaire :

```bash
php -S localhost:8000
```

puis ouvrir http://localhost:8000. Les statistiques ne sont pas enregistrées depuis un fichier ouvert directement (`file:`).

Avant chaque mise en ligne, contrôler les liens internes (pages, ancres, images, vidéos, polices) :

```bash
python3 tools/verifier-liens.py
```

## Avant la mise en ligne

1. **Remplacer les valeurs à valider.** Elles sont surlignées sur le site (classe `a-valider`). Pour les retrouver :

   ```bash
   grep -rn "À VALIDER" --include=*.html --include=*.js .
   ```

   Liste actuelle : délai de livraison, délai de réponse, nombre minimum de photos, nombre de retouches incluses et délai pour les demander, durée de la vidéo, TVA (statut et mention sur les prix), moment du paiement, conditions d’annulation, conditions de cession des droits, ville, e-mail, téléphone, N° IDE, forme juridique, nom et adresse de l’éditeur, hébergeur, outil d’IA et pays de traitement, durées de conservation (demandes et statistiques), date de publication, phrase sur les rendus 3D (« Ce qu’aucune photo ne montre reste neutre »).
   Le message de confirmation du formulaire est aussi dans `assets/js/site.js` (objet `TEXTES`).
2. **Configurer `contact.php`** : renseigner `VELORA_DESTINATAIRE` (adresse qui reçoit les demandes) et `VELORA_EXPEDITEUR` (adresse du domaine du site, par ex. `site@velora-studio.ch`). Tant qu’elles sont vides, le formulaire affiche un message d’erreur.
3. **Mot de passe des statistiques** : choisir un mot de passe, calculer son empreinte et la coller dans `STATS_MOT_DE_PASSE_HASH`, en haut de `statistiques/index.php`. Le mot de passe lui-même n’est écrit nulle part.

   ```bash
   php -r 'echo password_hash("votre-mot-de-passe", PASSWORD_DEFAULT), "\n";'
   ```

   Identifiant : `velora`. Tant que l’empreinte est vide, le tableau de bord reste fermé.
4. **Remplacer les vidéos provisoires** (voir plus bas).
5. **Contrôle juridique** : Mentions légales, Confidentialité et Conditions générales sont des projets. Les faire relire par un juriste avant la mise en ligne.

## Mise en ligne

**Infomaniak (recommandé, PHP disponible)** : envoyer à la racine du site tout le contenu du dépôt **sauf** `tools/`, `README.md`, `.git/` et `.gitignore`. Le fichier `.htaccess` doit être envoyé (fichier caché). Activer le certificat SSL (Let’s Encrypt, gratuit) dans la console Infomaniak **avant** d’envoyer `.htaccess` : il impose le HTTPS.
Lors des mises à jour suivantes, ne pas écraser ni supprimer le dossier `donnees/` sur le serveur (statistiques et limite d’envois).

**Netlify ou Vercel** : le site s’affiche, mais `contact.php` et les statistiques ne fonctionnent pas (pas de PHP) et `.htaccess` est ignoré. Il faudra un autre moyen de recevoir le formulaire et recopier les en-têtes de sécurité dans la configuration de l’hébergeur.

Après chaque modification de `site.css` ou `site.js`, augmenter le numéro `?v=4` dans toutes les pages, `tools/pages.py` et `statistiques/index.php` compris (cache navigateur d’un an).

### Domaine

Le domaine `https://velora-studio.ch` est déjà appliqué (lien canonique, `og:url`, image de partage en adresse complète, données structurées, `sitemap.xml`, `robots.txt`). En cas de changement de domaine, ou après avoir régénéré les pages simples avec `tools/pages.py` :

```bash
python3 tools/domaine.py https://velora-studio.ch
```

Après la mise en ligne, déclarer `https://velora-studio.ch/sitemap.xml` dans Google Search Console.

### Redirections et liens cassés

- `http://` et `www.` mènent à `https://velora-studio.ch` ; `/index.html` mène à `/`.
- Adresses courtes déjà prévues : `/cgu`, `/cgv`, `/conditions` → Conditions générales ; `/contact`, `/commander` → formulaire ; `/confidentialite.html` etc. → page correspondante.
- Pour une page renommée ou supprimée, ajouter une ligne dans `.htaccess` (modèle en commentaire).
- Toute autre adresse inconnue affiche `404.html` (code 404). Les adresses introuvables demandées par les visiteurs apparaissent dans le tableau de bord des statistiques, rubrique « Pages introuvables ».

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

L’image « Photo » du comparateur (`*-photo-1280.webp/.avif` et `*-photo-854.*`) doit être **la première image de la vidéo**, sinon la comparaison saute. Elle sert aussi d’affiche tant que la vidéo n’a pas démarré (la vidéo est posée au-dessus de la photo) : pas d’attribut `poster`, donc aucune image en double à télécharger.
Pour l’extraire :

```bash
ffmpeg -i hero-appartement-1280.mp4 -frames:v 1 premiere.png
```

**Ajouter une vidéo de démonstration** : dans `index.html`, section 04, copier un bloc `<article class="exemple">` et changer les fichiers, les numéros (`Exemple 03`) et la légende. Garder le badge « Exemple » tant qu’il ne s’agit pas d’un projet client (avec son accord écrit).

Les vidéos ne démarrent qu’une fois la page chargée (accueil) ou visibles à l’écran (exemples). Elles sont muettes, en boucle, compatibles iPhone (`playsinline`), et ne bougent pas si le visiteur a demandé de réduire les animations. Un bouton Pause est toujours présent.

## Régénérer les médias et les cartes

- `python3 tools/media.py` : logo, favicons, images AVIF/WebP et vidéos provisoires, depuis `tools/sources/` (Pillow avec AVIF, ffmpeg).
- `assets/img/og-velora.jpg` : image de partage 1200×630.

### Cartes

Deux cartes en SVG fixe, au style « Encre » (fond noir encre, un seul élément doré) : aucun script, aucune requête vers un service de cartes à l’affichage, donc aucun cookie ni clé d’accès.

| Carte | Où | Script | Données |
| --- | --- | --- | --- |
| Zone d’intervention (6 cantons, trame de points dorés) | `index.html`, section 10 | `tools/cartes/romandie.mjs` | © OFS, swisstopo (paquet npm `swiss-maps`, millésime 2025) |
| Quartier du bien (cercle « zone du bien », repères avec temps de marche) | `exemple-de-bien/index.html` et vignette `assets/img/carte-quartier.svg` (accueil, section 05) | `tools/cartes/quartier.mjs` | © les contributeurs d’OpenStreetMap, tuiles vectorielles OpenFreeMap (zoom 14, sans clé) |

Principes : la carte ne montre que ce qui sert à s’orienter (lac, parcs, rues en trois épaisseurs, voies ferrées en une bande) ; ni bâtiment, ni commerce, ni icône, ni nom de rue. Le seul élément doré est la zone (cantons couverts, ou cercle autour du bien). Les étiquettes sont posées par-dessus le fond en pixels réels (13 px, 12 px sur mobile) : elles restent lisibles quelle que soit la largeur de la carte. La mention « © OpenStreetMap » doit rester visible.

**Adresse exacte : jamais.** Pour un vrai bien, régler `CENTRE` dans `quartier.mjs` sur un point décalé de 50 à 100 m de l’adresse, au hasard. Le cercle fait 150 m de rayon (`RAYON_M`). Les temps de marche sont calculés sur le plan des rues, à 80 m/min (`quartier-reperes.json`). Les repères et la place de leur étiquette (`cote` : `e` à droite, `o` à gauche, `n` dessus, `s` dessous) se règlent dans `REPERES` ; vérifier ensuite qu’aucune étiquette ne déborde à 375 px.

Régénérer (Node 18 ou plus récent) :

```bash
mkdir -p /tmp/cartes && cd /tmp/cartes && npm init -y && npm install swiss-maps@4.7.0 d3-geo topojson-client topojson-simplify @mapbox/vector-tile@1 pbf@3
```

```bash
python3 tools/cartes/tuiles.py /tmp/cartes/tuiles
```

```bash
NODE_PATH=/tmp/cartes/node_modules node tools/cartes/quartier.mjs /tmp/cartes/tuiles encre /tmp/cartes/quartier-page.svg /tmp/cartes/quartier-image.svg tools/cartes/quartier-reperes.json
```

```bash
NODE_PATH=/tmp/cartes/node_modules node tools/cartes/romandie.mjs /tmp/cartes/node_modules/swiss-maps/2025/ch-combined.json encre /tmp/cartes/romandie.svg
```

```bash
python3 tools/cartes/inserer.py encre /tmp/cartes
```

`inserer.py` remplace les deux cartes, la vignette et la liste des repères dans les pages, sans toucher au reste. Le thème `clair` (aplats papier, rues blanches) est aussi disponible dans les scripts : régénérer les trois fichiers et relancer `inserer.py` avec `clair`.

## Respect de la vie privée

Aucun cookie, aucune police ni script externe : **aucun bandeau de consentement n’est donc nécessaire**. La politique de sécurité (CSP) de `.htaccess` bloque tout contenu tiers, sauf un éventuel lecteur `youtube-nocookie.com`, prévu pour être chargé uniquement au clic. Ajouter un outil tiers (Google Analytics, pixel publicitaire, carte Google, vidéo YouTube intégrée d’office…) obligerait à ajouter un bandeau de consentement et à mettre à jour la politique de confidentialité.

### Statistiques de visite

`assets/js/site.js` envoie à `stats.php`, à chaque page vue : le chemin de la page, le nom du site d’origine (ex. `google.com`), si c’est une arrivée depuis l’extérieur, le type d’écran (mobile, tablette, ordinateur) et trois événements (`clic-commander`, `demande`, `404`). `stats.php` n’enregistre que des **totaux par jour** dans `donnees/statistiques/AAAA-MM.json` : ni adresse IP, ni identifiant, ni cookie. Les robots et les navigateurs qui demandent à ne pas être suivis (Do Not Track, Global Privacy Control) ne sont pas comptés.

Tableau de bord : `https://velora-studio.ch/statistiques/` (mot de passe, voir « Avant la mise en ligne »). Le bouton « Ne plus compter mes visites sur cet appareil » exclut vos propres appareils.

### Anti-spam du formulaire

Sans captcha ni service tiers : champ piège invisible (`site_web`), envoi refusé en moins de 3 secondes, message ignoré s’il contient plus de 6 liens, et au plus 5 demandes par heure et par connexion (40 au total). L’adresse IP n’est jamais stockée : seulement une empreinte chiffrée avec une clé propre au site, effacée après une heure. Réglages en haut de `contact.php`.

## Version allemande

La structure est prête : textes de l’interface regroupés dans `TEXTES` (`assets/js/site.js`, clé `de`), langue lue depuis `<html lang>`. Prévoir un dossier `/de/` avec les pages traduites et les balises `hreflang` (modèle en commentaire dans `index.html`).
