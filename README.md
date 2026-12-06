# Velora — site vitrine

Site statique (HTML, CSS, JavaScript, sans framework ni service tiers) de Velora, petite entreprise basée à Lausanne : vidéo de visite et plans 3D réalisés à partir des photos existantes d’un bien, en Suisse romande.

Identité visuelle (décembre 2026) : 3 couleurs (sable, mocha, terre cuite), 3 polices (Anton, Herr Von Muellerhoff, Archivo), mise en page éditoriale. Tout est décrit sur la page `/design-system/` (non indexée) ; les valeurs sont dans `assets/css/tokens.css`. **Aucune autre couleur que les 3 variables ne doit apparaître dans les feuilles de style.**

## Contenu

| Chemin | Rôle |
| --- | --- |
| `index.html` | Page d’accueil (sections 01 à 11 et pied de page) |
| `exemple-de-bien/` | Exemple de mini-site (bien fictif, non indexé) |
| `mentions-legales/`, `confidentialite/`, `conditions-generales/` | Pages légales et conditions générales (CGU/CGV) |
| `merci/` | Confirmation du formulaire quand JavaScript est désactivé |
| `design-system/` | Design system : couleurs et contrastes, polices, espacements, boutons, logo (non indexé) |
| `404.html` | Page introuvable (liens en chemins absolus `/…`) |
| `contact.php` | Réception du formulaire, envoi par e-mail (PHP), protection anti-spam |
| `stats.php`, `statistiques/` | Statistiques de visite sans cookie et tableau de bord privé (PHP) |
| `donnees/` | Créé automatiquement par le serveur (statistiques, limite d’envois). Jamais dans Git, jamais public |
| `sitemap.xml`, `robots.txt` | Pour les moteurs de recherche (générés par `tools/domaine.py`) |
| `favicon.svg`, `favicon.ico`, `apple-touch-icon.png`, `site.webmanifest`, `assets/img/icon-*.png` | Icônes du site |
| `assets/img/logo/` | Logo en SVG : symbole, horizontal, vertical ; mocha et sable ; versions « petit » au trait renforcé |
| `assets/css/tokens.css` | Jetons du design system (couleurs, polices, tailles, espacements) |
| `assets/css/site.css`, `assets/js/site.js` | Style et comportements (calculateur de prix compris) |
| `assets/fonts/` | Anton, Archivo et Herr Von Muellerhoff, hébergées sur le site (licences OFL incluses) |
| `assets/img/` | Images (AVIF + WebP), cartes (SVG), image de partage |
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

1. **Remplacer les valeurs à compléter.** Elles sont encadrées en pointillés sur le site (classe `a-valider`). Pour les retrouver :

   ```bash
   grep -rn "À COMPLÉTER\|À CONFIRMER" --include=*.html --include=*.js --include=*.php --include=*.py .
   ```

   Les pages légales se modifient dans `tools/pages.py` (puis relancer `tools/pages.py` et `tools/domaine.py`), pas dans les fichiers HTML produits.
2. **Comptes à créer** (aucun mot de passe ne doit être écrit dans le code ni envoyé par message) :
   - un hébergement PHP avec le domaine `velora-studio.ch` et le certificat SSL (ex. Infomaniak) ;
   - deux adresses e-mail chez cet hébergeur : celle qui reçoit les demandes, et une adresse d’envoi du domaine (ex. `site@velora-studio.ch`), à recopier dans `contact.php` ;
   - un mot de passe pour le tableau de bord des statistiques, dont vous collez seulement l’empreinte (étape 4).
3. **Configurer `contact.php`** : renseigner `VELORA_DESTINATAIRE` et `VELORA_EXPEDITEUR`. Tant qu’elles contiennent « À COMPLÉTER », le formulaire affiche un message d’erreur.
4. **Mot de passe des statistiques** : choisir un mot de passe, calculer son empreinte sur votre ordinateur et la coller dans `STATS_MOT_DE_PASSE_HASH`, en haut de `statistiques/index.php`. Le mot de passe lui-même n’est écrit nulle part.

   ```bash
   php -r 'echo password_hash(readline("Mot de passe : "), PASSWORD_DEFAULT), "\n";'
   ```

   Identifiant : `velora`. Tant que l’empreinte est vide, le tableau de bord reste fermé.
5. **Prix en euros et TVA** : dans `assets/js/site.js`, objet `TARIFS` en haut du fichier. Remplacer `EUR: null` par les montants fixes en euros : le choix CHF / EUR apparaît alors dans le calculateur. Pour la TVA, mettre par exemple `mentionTVA: "TVA incluse"` : la mention s’affiche sous les prix.
6. **Points juridiques sensibles** (pas de relecture par un juriste pour l’instant) : transfert des photos à Higgsfield (États-Unis, Kazakhstan) et garanties à confirmer ; usage possible des photos pour entraîner leurs modèles ; conditions de cession des droits ; conditions d’annulation ; assujettissement à la TVA ; moment et délai de paiement ; services de paiement réellement utilisés.

## Tarifs

Essentiel CHF 50.– (jusqu’à 3 pièces, 1 niveau, 15 photos, 1 série de retouches) ; Complet CHF 200.– (jusqu’à 5 pièces, 2 niveaux, 30 photos, 2 séries). Suppléments : + CHF 10.– par pièce (+ 5.– par demi-pièce), + CHF 20.– par niveau, Express + CHF 20.–. Au-delà de 10 pièces, 4 niveaux ou des photos comprises : sur devis.
En cas de changement, modifier : le tableau et la liste des suppléments de `index.html` (section 07), l’objet `TARIFS` de `assets/js/site.js`, les conditions générales dans `tools/pages.py`, `FORMULES` dans `contact.php` et les offres des données structurées (JSON-LD) de `index.html`.

## Mise en ligne

**Infomaniak (recommandé, PHP disponible)** : envoyer à la racine du site tout le contenu du dépôt **sauf** `tools/`, `README.md`, `.git/` et `.gitignore`. Le fichier `.htaccess` doit être envoyé (fichier caché). Activer le certificat SSL (Let’s Encrypt, gratuit) dans la console Infomaniak **avant** d’envoyer `.htaccess` : il impose le HTTPS.
Lors des mises à jour suivantes, ne pas écraser ni supprimer le dossier `donnees/` sur le serveur (statistiques et limite d’envois).

**Netlify ou Vercel** : le site s’affiche, mais `contact.php` et les statistiques ne fonctionnent pas (pas de PHP) et `.htaccess` est ignoré. Il faudra un autre moyen de recevoir le formulaire et recopier les en-têtes de sécurité dans la configuration de l’hébergeur.

Après chaque modification de `tokens.css`, `site.css` ou `site.js`, augmenter le numéro `?v=4` dans toutes les pages, `tools/pages.py` et `statistiques/index.php` compris (cache navigateur d’un an).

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

## Vidéos d’exemple

Il n’y a **pas encore de vidéo d’exemple** : le site montre les plans 3D et un emplacement « Vidéo d’exemple bientôt disponible » (accueil, section 04 et aperçu du mini-site ; mini-site d’exemple). Aucune fausse vidéo.

Quand une vidéo existe :

- Accueil, section 04 : remplacer le bloc `<div class="video-bientot">` par le comparateur photo / vidéo dont le modèle est en commentaire juste en dessous (CSS et JavaScript déjà prêts). La photo du comparateur doit être **la première image de la vidéo**.
- Mini-site d’exemple : dans `.ms-lecteur`, ajouter la vidéo et retirer `.ms-bientot`.
- Garder le badge « Exemple » tant qu’il ne s’agit pas d’un projet client (avec son accord écrit).

Réglages : MP4 H.264 (profil High), `yuv420p`, sans piste audio, `+faststart`, 25 images/s, idéalement moins de 1,5 Mo, 16:9 en 1280×720 et 854×480. Commande type :

```bash
ffmpeg -i source.mov -an -vf "scale=1280:-2,fps=25" -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 26 -preset slow -movflags +faststart exemple-1280.mp4
```

Pour extraire la première image :

```bash
ffmpeg -i exemple-1280.mp4 -frames:v 1 premiere.png
```

Les vidéos ne démarrent qu’une fois visibles à l’écran. Elles sont muettes, en boucle, compatibles iPhone (`playsinline`), et ne bougent pas si le visiteur a demandé de réduire les animations. Un bouton Pause est toujours présent.

## Régénérer les médias et les cartes

- `python3 tools/media.py` : plans 3D, galerie, image 16:9 de l’emplacement vidéo et plan 3D détouré de l’accueil (AVIF/WebP), depuis `tools/sources/` (Pillow avec AVIF, numpy).
- `python3 tools/logo.py` puis `node tools/logo-png.mjs` : logo SVG (dessin relevé sur `tools/sources/logo-2026.jpg`), favicons, icônes et image de partage (fontTools, brotli, Playwright).
- `python3 tools/pages.py` : pages légales, merci, 404 et design system (contenu dans `tools/design_system.py`), puis `python3 tools/domaine.py https://velora-studio.ch`.
- `tools/cartes/romandie.mjs` : carte des cantons (données OFS/swisstopo du paquet npm `swiss-maps`). Elle est intégrée directement dans `index.html`, section 10.
- `tools/cartes/quartier.mjs` : carte du quartier de l’exemple (données © les contributeurs d’OpenStreetMap, tuiles vectorielles OpenFreeMap au zoom 14) et temps de marche calculés sur le plan des rues, à 80 m/min (`quartier-reperes.json`). Le SVG est utilisé dans l’aperçu de l’accueil et intégré dans `exemple-de-bien/index.html`.
- `assets/img/og-velora.jpg` : image de partage 1200×630 (fond sable, logo mocha), produite par `tools/logo-png.mjs`.

## Respect de la vie privée

Aucun cookie, aucune police ni script externe, et le calculateur de prix fonctionne entièrement dans le navigateur : **aucun bandeau de consentement n’est donc nécessaire**. La politique de sécurité (CSP) de `.htaccess` bloque tout contenu tiers, sauf un éventuel lecteur `youtube-nocookie.com`, prévu pour être chargé uniquement au clic. Ajouter un outil tiers (Google Analytics, pixel publicitaire, carte Google, vidéo YouTube intégrée d’office…) obligerait à ajouter un bandeau de consentement et à mettre à jour la politique de confidentialité.

### Statistiques de visite

`assets/js/site.js` envoie à `stats.php`, à chaque page vue : le chemin de la page, le nom du site d’origine (ex. `google.com`), si c’est une arrivée depuis l’extérieur, le type d’écran (mobile, tablette, ordinateur) et trois événements (`clic-commander`, `demande`, `404`). `stats.php` n’enregistre que des **totaux par jour** dans `donnees/statistiques/AAAA-MM.json`, gardés 24 mois puis supprimés automatiquement : ni adresse IP, ni identifiant, ni cookie. Les robots et les navigateurs qui demandent à ne pas être suivis (Do Not Track, Global Privacy Control) ne sont pas comptés.

Tableau de bord : `https://velora-studio.ch/statistiques/` (mot de passe, voir « Avant la mise en ligne »). Le bouton « Ne plus compter mes visites sur cet appareil » exclut vos propres appareils.

### Anti-spam du formulaire

Sans captcha ni service tiers : champ piège invisible (`site_web`), envoi refusé en moins de 3 secondes, message ignoré s’il contient plus de 6 liens, et au plus 5 demandes par heure et par connexion (40 au total). L’adresse IP n’est jamais stockée : seulement une empreinte chiffrée avec une clé propre au site, effacée après une heure. Réglages en haut de `contact.php`.

## Version allemande

La structure est prête : textes de l’interface regroupés dans `TEXTES` (`assets/js/site.js`, clé `de`), langue lue depuis `<html lang>`. Prévoir un dossier `/de/` avec les pages traduites et les balises `hreflang` (modèle en commentaire dans `index.html`).
