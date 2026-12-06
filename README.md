# Velora — site vitrine

Site statique (HTML, CSS, JavaScript, sans framework), hébergé sur Netlify, de Velora, petite entreprise basée à Lausanne : vidéo de visite et plans 3D réalisés à partir des photos existantes d’un bien, en Suisse romande.

Identité visuelle (décembre 2026) : 3 couleurs (sable, mocha, terre cuite), 3 polices (Anton, Herr Von Muellerhoff, Archivo), mise en page éditoriale. Tout est décrit sur la page `/design-system/` (non indexée) ; les valeurs sont dans `assets/css/tokens.css`. **Aucune autre couleur que les 3 variables ne doit apparaître dans les feuilles de style.**

## Contenu

| Chemin | Rôle |
| --- | --- |
| `index.html` | Page d’accueil (sections 01 à 11 et pied de page) |
| `exemple-de-bien/` | Exemple de mini-site (bien fictif, non indexé) |
| `mentions-legales/`, `confidentialite/`, `conditions-generales/` | Pages légales et conditions générales (CGU/CGV) |
| `merci/` | Page de confirmation affichée par Netlify après l’envoi du formulaire sans JavaScript |
| `design-system/` | Design system : couleurs et contrastes, polices, espacements, boutons, logo (non indexé) |
| `404.html` | Page introuvable (liens en chemins absolus `/…`) |
| `sitemap.xml`, `robots.txt` | Pour les moteurs de recherche (générés par `tools/domaine.py`) |
| `favicon.svg`, `favicon.ico`, `apple-touch-icon.png`, `site.webmanifest`, `assets/img/icon-*.png` | Icônes du site |
| `assets/img/logo/` | Logo en SVG : symbole, horizontal, vertical ; mocha et sable ; versions « petit » au trait renforcé |
| `assets/css/tokens.css` | Jetons du design system (couleurs, polices, tailles, espacements) |
| `assets/css/site.css`, `assets/js/site.js` | Style et comportements (calculateur de prix compris) |
| `assets/fonts/` | Anton, Archivo et Herr Von Muellerhoff, hébergées sur le site (licences OFL incluses) |
| `assets/img/` | Images (AVIF + WebP), cartes (SVG), image de partage |
| `_headers`, `_redirects` | Netlify : en-têtes de sécurité (CSP, HSTS…) et redirections (`/cgu`, `/contact`…) |
| `tools/` | Scripts de génération et fichiers sources. **Ne pas mettre en ligne.** |
| `docs/` | Mise en ligne et tests sur téléphone, plan de l’étape 2 (stores). **Ne pas mettre en ligne.** |
| `livraison/` | Dossier et .zip à glisser dans Netlify, produits par `tools/preparer-netlify.py` (hors Git) |

## Voir le site en local

Ouvrir `index.html` dans un navigateur suffit pour voir les pages (tous les chemins sont relatifs, sauf `404.html`). Le formulaire, lui, ne fonctionne qu’une fois en ligne sur Netlify.

Avant chaque mise en ligne, contrôler les liens internes (pages, ancres, images, vidéos, polices) :

```bash
python3 tools/verifier-liens.py
```

## Avant la mise en ligne

1. **Remplacer les valeurs à compléter.** Elles sont encadrées en pointillés sur le site (classe `a-valider`). Pour les retrouver :

   ```bash
   grep -rn "À COMPLÉTER\|À CONFIRMER" --include=*.html --include=*.js --include=*.py .
   ```

   Les pages légales se modifient dans `tools/pages.py` (puis relancer `tools/pages.py` et `tools/domaine.py`), pas dans les fichiers HTML produits.
2. **Formulaire (Netlify Forms)** : dans Netlify, ouvrir le site, puis **Forms** → **Enable form detection** (une seule fois), et redéployer. Ensuite **Forms** → **Submission notifications** → e-mail : indiquer l’adresse qui reçoit les demandes (si ce n’est pas celle du compte Netlify, confirmer l’e-mail que Netlify y envoie). Les messages sont aussi visibles dans **Forms**. Les supprimer chez Netlify après 12 mois sans suite (durée annoncée dans la politique de confidentialité).
3. **Prix en euros et TVA** : dans `assets/js/site.js`, objet `TARIFS` en haut du fichier. Remplacer `EUR: null` par les montants fixes en euros : le choix CHF / EUR apparaît alors dans le calculateur. Pour la TVA, mettre par exemple `mentionTVA: "TVA incluse"` : la mention s’affiche sous les prix.
4. **Points juridiques sensibles** (pas de relecture par un juriste pour l’instant) : transfert des photos à Higgsfield (États-Unis, Kazakhstan) et garanties à confirmer ; usage possible des photos pour entraîner leurs modèles ; conditions de cession des droits ; conditions d’annulation ; assujettissement à la TVA ; moment et délai de paiement ; services de paiement réellement utilisés.

## Tarifs

Essentiel CHF 50.– (jusqu’à 3 pièces, 1 niveau, 15 photos, 1 série de retouches) ; Complet CHF 200.– (jusqu’à 5 pièces, 2 niveaux, 30 photos, 2 séries). Suppléments : + CHF 10.– par pièce (+ 5.– par demi-pièce), + CHF 20.– par niveau, Express + CHF 20.–. Au-delà de 10 pièces, 4 niveaux ou des photos comprises : sur devis.
Présentation (section 07 de `index.html`) : deux cartes (Essentiel, puis Complet = « Tout l’Essentiel, plus : » et ses seuls ajouts ; sur mobile, le Complet en premier), les options et suppléments (l’Express n’y figure qu’une fois), un comparatif et un calculateur qui affiche les deux prix côte à côte.
En cas de changement, modifier : les cartes, les options et le comparatif de `index.html` (section 07), l’objet `TARIFS` de `assets/js/site.js`, les conditions générales dans `tools/pages.py`, les choix « Formule souhaitée » du formulaire et les offres des données structurées (JSON-LD) de `index.html`.

## Mise en ligne

Hébergement : **Netlify**, mise en ligne par glisser-déposer (Netlify → le site → **Deploys** → zone de dépôt). Ne déposer que le dossier préparé par `python3 tools/preparer-netlify.py` (voir « App installable »), jamais la racine du dépôt (`tools/`, `README.md`…).
Le domaine `velora-studio.ch` est acheté chez Infomaniak et relié à Netlify ; les e-mails restent chez Infomaniak.

Formules Netlify à crédits (comptes créés depuis le 4 septembre 2025) : le formulaire est gratuit et illimité, mais chaque mise en ligne en production consomme 15 crédits sur les 300 du plan Free (et la bande passante 20 crédits par Go). Regrouper les modifications avant de redéployer. Sur un ancien plan Free/Starter : 100 envois de formulaire par mois.

Les numéros `?v=6` des CSS et JS sont remplacés automatiquement, au moment de préparer le dossier Netlify, par l’empreinte de chaque fichier (et la version du cache de l’app par l’empreinte du site) : rien à changer à la main. Toujours passer par `tools/preparer-netlify.py`.

### Domaine

Le domaine `https://velora-studio.ch` est déjà appliqué (lien canonique, `og:url`, image de partage en adresse complète, données structurées, `sitemap.xml`, `robots.txt`). En cas de changement de domaine, ou après avoir régénéré les pages simples avec `tools/pages.py` :

```bash
python3 tools/domaine.py https://velora-studio.ch
```

Après la mise en ligne, déclarer `https://velora-studio.ch/sitemap.xml` dans Google Search Console.

### Redirections et liens cassés

- HTTPS et domaine principal (avec ou sans `www`) : réglés dans Netlify (**Domain management**).
- Adresses courtes déjà prévues : `/cgu`, `/cgv`, `/conditions` → Conditions générales ; `/contact`, `/commander` → formulaire ; `/confidentialite.html` etc. → page correspondante.
- Pour une page renommée ou supprimée, ajouter une ligne dans `_redirects`.
- Toute autre adresse inconnue affiche `404.html` (code 404).

## App installable (PWA)

Le site s’installe comme une app (« Velora ») sur iPhone, Android et ordinateur, sans store : page `/app/` et lien discret « Installer l’app » dans le pied de page (masqué quand l’app est déjà installée). Aucune notification, aucune statistique, aucune donnée collectée.

| Fichier | Rôle |
| --- | --- |
| `manifest.webmanifest` | Nom, icônes (192, 512, 512 « maskable »), couleurs sable, plein écran, raccourcis « Calculer mon prix » (`/#calculateur`) et « Demander une démo » (`/#commander`) |
| `sw.js` | Service worker : pages en réseau d’abord puis copie en cache, sinon `offline.html` ; CSS, JS, polices et images en cache, mis à jour en arrière-plan ; caches versionnés ; jamais les envois de formulaire ni les autres sites |
| `offline.html` | Page hors ligne (générée par `tools/pages.py`, chemins absolus) |
| `app/` | Installer l’app : étapes iPhone et Android |
| `assets/img/icon-maskable-512.png` | Icône découpable par Android (logo dans les 80 % du centre), produite par `tools/logo.py` et `tools/logo-png.mjs` |

**Mise en ligne** : toujours préparer le dossier avec

```bash
python3 tools/preparer-netlify.py
```

puis glisser `livraison/velora-netlify/` dans Netlify → le site → **Deploys** (le `.zip` est le même dossier, à décompresser d’abord). Le script contrôle les liens et écrit dans `sw.js` un numéro de version calculé sur le contenu : l’app installée affiche alors « Nouvelle version disponible — Mettre à jour ». Dans le dépôt, `sw.js` garde `VERSION = "dev"`.

Les numéros `?v=` de la liste `FICHIERS` de `sw.js` sont remplacés en même temps que ceux des pages (`tools/verifier-liens.py` signale un écart). Une nouvelle page principale se met en cache en l’ajoutant à `PAGES`.

Tester en local (un service worker ne fonctionne pas en ouvrant le fichier par double-clic) : `python3 -m http.server 8000` dans `livraison/velora-netlify/`, puis http://localhost:8000 dans Chrome, F12 → onglet **Application** (manifeste, service worker, case **Offline** de l’onglet Réseau). Le formulaire ne s’envoie que sur Netlify.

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

Aucun cookie, aucune police ni script externe, et le calculateur de prix fonctionne entièrement dans le navigateur : **aucun bandeau de consentement n’est donc nécessaire**. La politique de sécurité (CSP) de `_headers` bloque tout contenu tiers, sauf un éventuel lecteur `youtube-nocookie.com`, prévu pour être chargé uniquement au clic. Ajouter un outil tiers (Google Analytics, pixel publicitaire, carte Google, vidéo YouTube intégrée d’office…) obligerait à ajouter un bandeau de consentement et à mettre à jour la politique de confidentialité.

Le site ne mesure pas son audience (les anciennes statistiques en PHP ont été retirées avec le passage à Netlify).

### Anti-spam du formulaire

Sans captcha : champ piège invisible (`site_web`, attribut `netlify-honeypot`) et filtre Akismet de Netlify. Les messages classés comme spam sont dans Netlify → **Forms** → **Spam submissions**.

## Version allemande

La structure est prête : textes de l’interface regroupés dans `TEXTES` (`assets/js/site.js`, clé `de`), langue lue depuis `<html lang>`. Prévoir un dossier `/de/` avec les pages traduites et les balises `hreflang` (modèle en commentaire dans `index.html`).
