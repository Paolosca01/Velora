# Velora — site vitrine

Site statique (HTML, CSS, JavaScript, sans framework ni service tiers, sans cookie ni statistiques) de Velora : vidéo de visite et rendus 3D réalisés à partir des photos existantes d’un bien, en Suisse romande.

Direction artistique A « Galerie ». Textes : document « Velora — Textes du site (FR) », validé.

## Contenu

| Chemin | Rôle |
| --- | --- |
| `index.html` | Page d’accueil (sections 01 à 12) |
| `exemple-de-bien/` | Exemple de mini-site (bien fictif, non indexé) |
| `mentions-legales/`, `confidentialite/`, `conditions-generales/` | Pages légales et conditions générales (CGU/CGV) |
| `merci/` | Page de remerciement, affichée après chaque envoi réussi du formulaire (non indexée) |
| `404.html` | Page introuvable (liens en chemins absolus `/…`, non indexée) |
| `contact.php` | Réception du formulaire, envoi par e-mail (PHP), protection anti-spam |
| `donnees/` | Créé automatiquement par le serveur (limite d’envois du formulaire). Jamais dans Git, jamais public |
| `sitemap.xml`, `robots.txt` | Pour les moteurs de recherche et les assistants IA (générés par `tools/domaine.py`) |
| `llms.txt` | Présentation courte pour les assistants IA (convention récente, facultative) |
| `favicon.ico`, `site.webmanifest`, `assets/img/icon-*.png`, `apple-touch-icon.png` | Icônes du site |
| `assets/css/site.css`, `assets/js/site.js` | Style et comportements |
| `assets/fonts/` | Inter Tight et Instrument Serif, hébergées sur le site (licence OFL incluse) |
| `assets/img/`, `assets/video/` | Images (AVIF + WebP) et vidéos (MP4 H.264) |
| `.htaccess` | HTTPS obligatoire, adresse sans `www`, redirections, en-têtes de sécurité (CSP, HSTS), cache, fichiers protégés (Apache / Infomaniak) |
| `tools/` | Scripts de génération et fichiers sources. **Ne pas mettre en ligne.** |
| `AUDIT-CONFORMITE.md` | Audit, sources juridiques, valeurs à compléter, points pour le juriste. **Ne pas mettre en ligne.** |

## Voir le site en local

Ouvrir `index.html` dans un navigateur suffit (tous les chemins sont relatifs, sauf `404.html`).
Pour tester aussi le formulaire :

```bash
php -S localhost:8000
```

puis ouvrir http://localhost:8000. Un envoi réussi mène à la page `merci/` (sans `VELORA_DESTINATAIRE` configuré, le formulaire affiche un message d’erreur).

Avant chaque mise en ligne, contrôler les liens internes (pages, ancres, images, vidéos, polices) :

```bash
python3 tools/verifier-liens.py
```

## Avant la mise en ligne

1. **Remplacer les valeurs à valider.** Elles sont surlignées sur le site (classe `a-valider`). Pour les retrouver :

   ```bash
   grep -rn "À VALIDER" --include=*.html --include=*.js .
   ```

   Les coordonnées de l’entreprise sont marquées `[À COMPLÉTER]` (pages légales, données structurées de `index.html`, `llms.txt`) :

   ```bash
   grep -rn "À COMPLÉTER" --include=*.html --include=*.txt .
   ```

   Liste actuelle : délai de livraison, délai de réponse, nombre minimum de photos, nombre de retouches incluses et délai pour les demander, durée de la vidéo, TVA (statut et mention sur les prix), moment du paiement, conditions d’annulation et de remboursement, conditions de cession des droits, ville, e-mail, téléphone, N° IDE, registre du commerce, forme juridique, nom et adresse de l’éditeur, hébergeur, messagerie, outil d’IA et pays de traitement, durées de conservation, phrase sur les rendus 3D (« Ce qu’aucune photo ne montre reste neutre »).
   Les messages d’erreur du formulaire sont dans `assets/js/site.js` (objet `TEXTES`). La date « Dernière mise à jour » des pages légales est la constante `MISE_A_JOUR` de `tools/pages.py`.
2. **Configurer `contact.php`** : renseigner `VELORA_DESTINATAIRE` (adresse qui reçoit les demandes) et `VELORA_EXPEDITEUR` (adresse du domaine du site, par ex. `site@velora.ch`). Tant qu’elles sont vides, le formulaire affiche un message d’erreur.
3. **Remplacer les vidéos provisoires** (voir plus bas).
4. **Contrôle juridique** : Mentions légales, Confidentialité et Conditions générales sont des projets. Les faire relire par un juriste avant la mise en ligne.

## Mise en ligne

**Infomaniak (recommandé, PHP disponible)** : envoyer à la racine du site tout le contenu du dépôt **sauf** `tools/`, `README.md`, `AUDIT-CONFORMITE.md`, `.git/` et `.gitignore` (sur Netlify ou Vercel, ne pas publier non plus ces fichiers). Le fichier `.htaccess` doit être envoyé (fichier caché). Activer le certificat SSL (Let’s Encrypt, gratuit) dans la console Infomaniak **avant** d’envoyer `.htaccess` : il impose le HTTPS.
Lors des mises à jour suivantes, ne pas écraser ni supprimer le dossier `donnees/` sur le serveur (limite d’envois du formulaire).

**Netlify ou Vercel** : le site s’affiche, mais `contact.php` ne fonctionne pas (pas de PHP) et `.htaccess` est ignoré. Il faudra recevoir le formulaire autrement et recopier les en-têtes de sécurité dans la configuration de l’hébergeur :

- *Netlify* : Netlify Forms. Dans `index.html`, remplacer `action="contact.php"` par `action="/merci/"`, ajouter `name="commande" data-netlify="true" netlify-honeypot="site_web"` sur la balise `<form>`, et un champ caché `<input type="hidden" name="form-name" value="commande">`. Dans `site.js`, l’envoi doit alors se faire vers `/` en `application/x-www-form-urlencoded` (voir la documentation « Submit HTML forms with AJAX »). Les demandes sont alors stockées chez Netlify (États-Unis) : **mettre à jour la politique de confidentialité** (destinataires, pays, garanties).
- *Vercel* : pas de formulaire intégré. Il faut un service tiers ou une fonction serveur avec un service d’envoi d’e-mails ; même remarque pour la politique de confidentialité.

Après chaque modification de `site.css` ou `site.js`, augmenter le numéro `?v=4` dans toutes les pages et dans `tools/pages.py` (cache navigateur d’un an).

### Domaine

Le domaine `https://velora.ch` est déjà appliqué (lien canonique, `og:url`, image de partage en adresse complète, données structurées, `sitemap.xml`, `robots.txt`, `llms.txt`). En cas de changement de domaine, ou après avoir régénéré les pages simples avec `tools/pages.py` :

```bash
python3 tools/domaine.py https://velora.ch
```

Après la mise en ligne, déclarer `https://velora.ch/sitemap.xml` dans Google Search Console et Bing Webmaster Tools.

### Redirections et liens cassés

- `http://` et `www.` mènent à `https://velora.ch` ; `/index.html` mène à `/`.
- Adresses courtes déjà prévues : `/cgu`, `/cgv`, `/conditions` → Conditions générales ; `/contact`, `/commander` → formulaire ; `/confidentialite.html` etc. → page correspondante.
- Pour une page renommée ou supprimée, ajouter une ligne dans `.htaccess` (modèle en commentaire).
- Toute autre adresse inconnue affiche `404.html` avec un vrai code 404 :
  - *Infomaniak* (Apache) : ligne `ErrorDocument 404 /404.html` de `.htaccess`, déjà en place ;
  - *Netlify* : rien à régler, un `404.html` à la racine est utilisé automatiquement ;
  - *Vercel* : rien à régler, un `404.html` à la racine est utilisé automatiquement.
  Contrôle après la mise en ligne : `curl -sI https://velora.ch/nimporte-quoi` doit afficher `404`.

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
- `tools/cartes/romandie.mjs` : carte des cantons (données OFS/swisstopo du paquet npm `swiss-maps`). Elle est intégrée directement dans `index.html`, section 10.
- `tools/cartes/quartier.mjs` : carte du quartier de l’exemple (données © les contributeurs d’OpenStreetMap, tuiles vectorielles OpenFreeMap au zoom 14) et temps de marche calculés sur le plan des rues, à 80 m/min (`quartier-reperes.json`). Le SVG est utilisé dans l’aperçu de l’accueil et intégré dans `exemple-de-bien/index.html`.
- `assets/img/og-velora.jpg` : image de partage 1200×630.

## Respect de la vie privée

Aucun cookie, aucun stockage dans le navigateur, aucune statistique de visite, aucune police ni script externe : **aucune bannière de consentement n’est donc nécessaire**. La politique de sécurité (CSP) de `.htaccess` bloque tout contenu tiers, sauf un éventuel lecteur `youtube-nocookie.com` (aucun n’est intégré aujourd’hui ; s’il l’est un jour, il doit se charger uniquement au clic). Ajouter un outil tiers (Google Analytics, pixel publicitaire, carte Google, vidéo YouTube intégrée d’office…) obligerait à revoir la question du consentement et à mettre à jour la politique de confidentialité.

Statistiques : aucune pour l’instant. Les statistiques internes (`stats.php`, `statistiques/`) de la version précédente ont été retirées (récupérables dans l’historique Git, commit `edc72b4`). Si un jour il en faut, préférer un outil sans cookie (Plausible ou Umami) et mettre à jour la politique de confidentialité.

### Anti-spam du formulaire

Sans captcha ni service tiers : champ piège invisible (`site_web`), envoi refusé en moins de 3 secondes, message ignoré s’il contient plus de 6 liens, et au plus 5 demandes par heure et par connexion (40 au total). L’adresse IP n’est jamais stockée : seulement une empreinte chiffrée avec une clé propre au site, effacée après une heure. Réglages en haut de `contact.php`.

## Version allemande

La structure est prête : textes de l’interface regroupés dans `TEXTES` (`assets/js/site.js`, clé `de`), langue lue depuis `<html lang>`. Prévoir un dossier `/de/` avec les pages traduites et les balises `hreflang` (modèle en commentaire dans `index.html`).
