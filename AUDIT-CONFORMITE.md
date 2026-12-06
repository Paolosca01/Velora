# Velora — Audit de conformité et finitions

Date : 6 décembre 2026. Document de travail (ne pas mettre en ligne : `.htaccess` bloque déjà les fichiers `.md`).

Ce document n’est pas un avis juridique. Les conclusions ci-dessous s’appuient sur les textes officiels cités et doivent être relues par un juriste (liste au § 6).

---

## 1. Audit de départ (avant modification)

État du site tel que laissé par la session précédente.

| # | Point | État trouvé | Fichier(s) | Ce qui manquait → ce qui a été fait |
|---|---|---|---|---|
| 1 | Inventaire des données | À moitié | `assets/js/site.js`, `stats.php`, `statistiques/`, `contact.php` | Statistiques internes actives par défaut (contraire à « aucune statistique ») et **tableau de bord avec identifiant et mot de passe** (`/statistiques/`, connexion HTTP Basic). → Retirés. Inventaire complet au § 2. |
| 2 | Politique de confidentialité | À moitié | `confidentialite/` | Décrivait des statistiques et une vidéo YouTube (inexistante) ; pas de date en haut ; rien sur les prestataires, l’étranger, le RGPD, les délais de réponse. → Réécrite (12 sections). |
| 3 | CG (prestations) et conditions d’utilisation du site | À moitié | `conditions-generales/` | Pas de date en haut ; annulation vide ; partie « utilisation du site » très courte ; IA non mentionnée. → Complétées (points 1, 11, 14). |
| 4 | Cookies / bannière | Fait (aucun cookie) | — | Pas de section dédiée ni de lien en pied de page. → Section « Cookies » (`/confidentialite/#cookies`) liée dans tous les pieds de page. **Pas de bannière nécessaire** (§ 5). |
| 5 | Remboursement / annulation | Pas fait | `conditions-generales/` | Simple marqueur. → Clause « Annulation et remboursement » (point 11), valeurs à valider. Pas de page séparée : non obligatoire (§ 5). |
| 6 | Mentions légales | À moitié | `mentions-legales/` | Hébergeur et registre du commerce absents, pas de date. → Complétées, coordonnées en `[À COMPLÉTER]`. |
| 7 | Formulaire | Fait | `index.html` | Champs minimaux (nom + e-mail obligatoires, reste facultatif), mention avec lien au moment de l’envoi, pas de case à cocher (inutile juridiquement, § 5). Inchangé. |
| 8 | Page 404 | À moitié | `404.html` | Message générique, un seul lien. → « Cette pièce n’existe pas. » + 5 liens (accueil, exemples, tarifs, exemple de mini-site, contact). Code 404 vérifié. |
| 9 | Page de remerciement | À moitié | `merci/`, `site.js` | Avec JavaScript, le formulaire n’y menait pas (message sur place). Contenu minimal. → Redirection après chaque envoi réussi ; suite, délai, urgence, exemple, accueil. |
| 10 | Textes alternatifs | Fait | toutes les pages | Aucun alt manquant ; images décoratives en `alt=""`. |
| 11 | Contrastes | À moitié | `site.css` | Bordure du bouton Pause à 1,32:1. → Corrigée (6,06:1). Tableau au § 3. |
| 12 | Clavier | Fait | — | Lien « Aller au contenu », focus visible, galerie en `<dialog>` natif. Ajout : le focus ne passe plus sous la barre fixe mobile (WCAG 2.4.11). |
| 13 | Structure | Fait pour l’essentiel | — | `fr-CH`, titres ordonnés, libellés, erreurs liées au champ, bouton Pause, « réduire les animations » respecté. Ajouts : barre mobile et bandeau d’exemple dans des repères (landmarks), cibles d’au moins 24 px. |
| 14 | HTML sémantique, infos en texte | Fait | `index.html` | Offres, prix, zone et contact en texte (tableaux, listes). |
| 15 | Référencement | À moitié | toutes | Domaine `velora-studio.ch` au lieu de `velora.ch` ; titres trop courts ; pas d’Open Graph sur les pages légales ; JSON-LD sans coordonnées ; pas de `llms.txt` ; exemple sans canonique (titre de 79 caractères). → Tout corrigé. |

Paiement et compte client : **aucun** sur le site (confirmé dans le code : pas de module de paiement, pas d’inscription). Seul système de connexion trouvé : le tableau de bord des statistiques, désormais supprimé.

---

## 2. Inventaire des données (après corrections)

| Élément | Situation |
|---|---|
| Formulaire | `contact.php` (PHP, sur le serveur de l’hébergeur) envoie la demande par e-mail à `VELORA_DESTINATAIRE`. Rien n’est stocké sur le site. Champs : nom, e-mail (obligatoires) ; agence, téléphone, lien, formule, message (facultatifs) ; un champ piège invisible et un horodatage (anti-robots). |
| Anti-spam | Empreinte HMAC de l’adresse IP, gardée 1 heure (`donnees/envois.json`), jamais l’IP elle-même. |
| Cookies | Aucun. |
| Stockage local | Aucun (l’ancienne clé `velora-sans-statistiques` a disparu avec les statistiques). |
| Scripts tiers | Aucun. La politique de sécurité (CSP) bloque tout contenu externe. |
| Polices | Hébergées sur le site (`assets/fonts/`). |
| Vidéos | MP4 hébergés sur le site. Aucune vidéo YouTube intégrée. |
| Cartes | Images SVG statiques ; aucune tuile chargée depuis un serveur de carte. |
| Statistiques | Aucune. |
| Journaux de l’hébergeur | Oui (IP, date, page, navigateur) : inévitables, décrits dans la politique. |
| Liens sortants | openstreetmap.org (crédit), edoeb.admin.ch : simples liens, rien n’est chargé. |

---

## 3. Contrastes (WCAG 2.2, niveau AA)

Seuils : 4,5:1 pour le texte, 3:1 pour les éléments graphiques (focus, bordures de champs). Contrôle automatique axe-core : 0 erreur de contraste sur les 7 pages, en 375 px et 1280 px.

| Paire | Ratio | Résultat |
|---|---|---|
| Texte encre #141210 / papier #F4F1EA | 16,57:1 | AA |
| Encre / blanc #FFFFFF | 18,69:1 | AA |
| Texte secondaire pierre #5F5A52 / papier | 6,06:1 | AA |
| Pierre / blanc | 6,84:1 | AA |
| Or #926216 / papier (liens, surtitres, numéros) | 4,68:1 | AA |
| Or / blanc (sections blanches, « Recommandé ») | 5,28:1 | AA |
| Lien survolé : encre / papier | 16,57:1 | AA |
| Bouton plein : papier / encre | 16,57:1 | AA |
| Bouton plein survolé : blanc / or | 5,28:1 | AA |
| Valeur à valider : encre / #EFE6D2 | 15,06:1 | AA |
| Or clair #D6AA3F / encre (section « promesse ») | 8,61:1 | AA |
| Or clair / noir (pied de page, survol) | 9,68:1 | AA |
| Texte #D9D3C7 / encre | 12,54:1 | AA |
| Pied de page #F7F6F7 / noir | 19,48:1 | AA |
| Gris du pied #B8B2A7 / noir | 9,96:1 | AA |
| Liens légaux du mini-site #B8B2A7 / encre | 8,87:1 | AA |
| Placeholder #6F6A62 / blanc | 5,37:1 | AA |
| Erreur #A3261B / blanc | 7,37:1 | AA |
| Badge « Exemple » pierre / blanc (posé sur image, fond plein) | 6,84:1 | AA |
| Étiquettes « Photo »/« Vidéo » sur image (fonds pleins papier/encre) | 16,57:1 | AA |
| Étiquettes de la carte : encre / #E3D7C1 | 13,13:1 | AA |
| Focus : or / papier — or / blanc | 4,68 / 5,28:1 | AA |
| Focus : or clair / encre — or clair / noir | 8,61 / 9,68:1 | AA |
| Poignée du comparateur : blanc / or | 5,28:1 | AA |
| Bordure des champs : encre / blanc | 18,69:1 | AA |
| **Bordure du bouton Pause : #D9D3C7 / papier** | **1,32:1 → corrigé : pierre #5F5A52, 6,06:1** | AA |

Les filets décoratifs #D9D3C7 (séparateurs) ne servent pas à identifier un contrôle : pas d’exigence.

---

## 4. Ce qui a changé

- **Statistiques et connexion retirées** : `stats.php`, `statistiques/`, code de mesure et de stockage local dans `site.js`, styles associés, ligne `Disallow` de `robots.txt`, règle d’en-tête d’identification de `.htaccess`. Récupérables dans Git (commit `edc72b4`).
- **Formulaire** : après un envoi réussi, redirection vers `/merci/` (avec ou sans JavaScript). Aucun pixel ni mesure de conversion. Correction d’un défaut trouvé en test : après avoir corrigé un champ en erreur, un clic direct sur une formule était perdu (la page bougeait au moment du clic) ; le message d’erreur disparaît désormais pendant la saisie.
- **Pages** : `merci/` et `404.html` refaites ; politique de confidentialité réécrite ; CG et mentions légales complétées ; date « Dernière mise à jour » en haut de chaque page légale ; lien « Cookies » dans tous les pieds de page (mini-site d’exemple compris).
- **Référencement** : domaine `https://velora.ch` partout ; title (49–59 caractères) et description (150–160) uniques ; un seul H1 par page ; canonique sur chaque page sauf la 404 ; Open Graph + image 1200 × 630 sur les pages indexables ; JSON-LD `ProfessionalService` avec zone (GE, VD, VS, FR, NE, JU), offres à CHF 50.– et 200.– et coordonnées `[À COMPLÉTER]` ; `sitemap.xml` (4 pages, sans 404, merci ni exemple fictif) ; `robots.txt` ouvert à tous, assistants IA compris ; `llms.txt`.
- **Accessibilité** : bordure du bouton Pause, focus jamais caché par la barre mobile, repères pour la barre mobile et le bandeau d’exemple, liens fléchés et lien du bandeau à 24 px minimum.
- **Outils** : `tools/pages.py` (textes des pages simples) et `tools/domaine.py` (domaine, sitemap, robots, llms.txt) mis à jour ; `README.md` à jour.

Vérifications faites : liens internes (0 cassé), formulaire jusqu’à `/merci/` avec et sans JavaScript (serveur PHP local), `/une-page-inconnue` → code 404 et page personnalisée, aucune requête vers un tiers et aucun cookie pendant la visite, axe-core 0 erreur WCAG A/AA sur 7 pages en 375 px et 1280 px, aucun débordement horizontal, JSON-LD (JSON valide), `sitemap.xml` (XML valide), `robots.txt` (lu correctement par l’analyseur standard : Googlebot, Bingbot, GPTBot, ClaudeBot, PerplexityBot autorisés).

---

## 5. Conclusions juridiques et sources

Textes consultés le 6 décembre 2026 sur les sites officiels.

| Question | Conclusion | Source |
|---|---|---|
| Cadre suisse | Loi fédérale sur la protection des données (LPD, RS 235.1), en vigueur depuis le 1er septembre 2023 (art. 74). | [fedlex — LPD](https://www.fedlex.admin.ch/eli/cc/2022/491/fr) |
| Information des personnes | Obligatoire lors de la collecte : identité et coordonnées du responsable, finalité, destinataires ; pays étrangers et garanties si les données y sont communiquées (art. 19 al. 2 et 4 LPD). → Politique de confidentialité. | [LPD art. 19](https://www.fedlex.admin.ch/eli/cc/2022/491/fr#art_19) |
| Case de consentement dans le formulaire ? | **Non.** La LPD n’impose le consentement que dans des cas précis ; il doit être exprès pour des données sensibles ou un profilage à risque élevé (art. 6 al. 6–7). Le traitement lié à la conclusion ou l’exécution d’un contrat est justifié (art. 31 al. 2 let. a). Une case à cocher laisserait croire que le consentement est la base du traitement. | [LPD art. 6 et 31](https://www.fedlex.admin.ch/eli/cc/2022/491/fr) |
| Cookies / bannière | **Pas de bannière.** L’art. 45c LTC impose d’informer et de permettre le refus quand des données sont traitées sur l’appareil de l’utilisateur ; le site n’y enregistre rien. Le PFPDT : « Ni la LPD ni l’art. 45c LTC n’impose de recueillir un consentement pour qu’un traitement de données par le biais de cookies non essentiels soit légal » (guide v1.1 du 6.10.2025, ch. 3.12). | [LTC art. 45c](https://www.fedlex.admin.ch/eli/cc/1997/2187_2187_2187/fr#art_45_c) · [Guide cookies du PFPDT (PDF)](https://www.edoeb.admin.ch/dam/fr/sd-web/brLL9rM3ny9d/Leitfaden%20des%20ED%C3%96B%20betreffend%20Datenbearbeitungen%20mittels%20Cookies%20und%20%C3%A4hnlichen%20Technologien%20V.%201.1%20vom%2006.10.2025_FR.pdf) |
| RGPD (visiteurs français) | **En principe non applicable.** Il vise un responsable hors UE seulement s’il offre des services à des personnes dans l’UE ou suit leur comportement (art. 3 §2). « La simple accessibilité du site internet » ou l’usage d’une langue du pays du responsable ne suffit pas (considérant 23). Velora propose ses services aux cantons romands, en CHF, sans suivi. À revoir si vous démarchez des clients en France : il faudrait alors notamment un représentant dans l’UE (art. 27). La politique contient un paragraphe neutre pour ce cas. | [RGPD](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32016R0679) |
| Cookies selon le droit de l’UE | Consentement requis pour stocker ou lire des informations sur l’appareil, sauf si c’est strictement nécessaire (directive 2002/58, art. 5 §3). Sans objet : rien n’est stocké. | [Directive vie privée et communications électroniques](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:02002L0058-20091219) |
| Mentions légales (impressum) | **Obligatoires.** Qui propose des prestations par le commerce électronique doit « indiquer de manière claire et complète son identité et son adresse de contact, y compris pour le courrier électronique » (LCD art. 3 al. 1 let. s ch. 1). Les ch. 2 à 4 (étapes de commande, correction des erreurs, confirmation par e-mail) visent la conclusion de contrats en ligne : ici, la commande est conclue par écrit après confirmation (CG point 2) ; confirmez chaque commande par e-mail. | [LCD art. 3](https://www.fedlex.admin.ch/eli/cc/1988/223_223_223/fr#art_3) |
| Droit de rétractation / page remboursement | **Pas de droit légal général pour une commande en ligne ou par e-mail.** Le droit de révocation du CO vise les contrats de consommation de plus de CHF 100.– conclus au travail, à domicile, sur la voie publique, lors d’une excursion publicitaire ou **par téléphone** (CO art. 40a–40b). Une clause d’annulation dans les CG suffit ; pas de page séparée. | [CO art. 40a–40b](https://www.fedlex.admin.ch/eli/cc/27/317_321_377/fr#art_40_a) |
| Accessibilité obligatoire ? | **Non pour une petite entreprise privée.** La LHand interdit aux particuliers de traiter une personne handicapée de façon discriminatoire (art. 6) ; l’obligation d’accessibilité des prestations internet vise les autorités (art. 14 al. 2). Dans l’UE, l’Acte européen sur l’accessibilité (directive 2019/882) exempte les microentreprises de services. Le niveau AA est donc une bonne pratique, appliquée ici. | [LHand](https://www.fedlex.admin.ch/eli/cc/2003/667/fr) · [Directive 2019/882](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32019L0882) |
| TVA | Libéré de l’assujettissement tant que le chiffre d’affaires annuel est inférieur à 100 000 francs (LTVA art. 10 al. 2 let. a). Permet la mention « non assujetti à la TVA », à confirmer. | [LTVA art. 10](https://www.fedlex.admin.ch/eli/cc/2009/615/fr#art_10) |
| Conservation des factures | 10 ans (CO art. 958f). | [CO art. 958f](https://www.fedlex.admin.ch/eli/cc/27/317_321_377/fr#art_958_f) |
| Délai de réponse au droit d’accès | 30 jours (OPDo art. 18) ; droit d’accès (LPD art. 25), remise des données (art. 28), communication à l’étranger (art. 16). | [OPDo art. 18](https://www.fedlex.admin.ch/eli/cc/2022/568/fr#art_18) |
| Limitation de responsabilité | Nulle si elle exclut le dol ou la faute grave (CO art. 100) : la clause des CG les réserve. | [CO art. 100](https://www.fedlex.admin.ch/eli/cc/27/317_321_377/fr#art_100) |

Hébergeurs (page 404) :
- **Netlify** : rien à régler. « If you add a 404.html page to your site, it will be picked up and displayed automatically for any failed paths. » — [docs.netlify.com](https://docs.netlify.com/routing/redirects/redirect-options/#custom-404-page-handling)
- **Vercel** : rien à régler. « Custom 404 pages don’t need any Vercel configuration » (fichier `404.html` à la racine). — [vercel.com](https://vercel.com/kb/guide/custom-404-page)
- **Infomaniak** (Apache) : ligne `ErrorDocument 404 /404.html` dans `.htaccess`, déjà en place. Je n’ai pas pu lire la FAQ Infomaniak sur ce point : contrôlez après l’envoi avec `curl -sI https://velora.ch/nimporte-quoi` (doit afficher 404).
- **Formulaire** : `contact.php` ne fonctionne que sur un hébergement PHP (Infomaniak). Sur Netlify ou Vercel, voir `README.md` (Netlify Forms ou service tiers) et mettre à jour la politique de confidentialité.

`llms.txt` : proposition de Jeremy Howard (3 septembre 2024), **convention récente et facultative**, sans effet garanti sur les moteurs. — [llmstxt.org](https://llmstxt.org/)
Noms des robots IA dans `robots.txt` : je n’ai pas pu ouvrir les pages officielles d’OpenAI, Anthropic, Perplexity, Google et Apple. Sans conséquence : la règle `User-agent: *` / `Allow: /` autorise déjà tous les robots.

---

## 6. Points à faire valider par un juriste

1. Forme juridique, inscription au registre du commerce, numéro IDE et statut TVA (mentions légales, CG point 3).
2. Applicabilité du RGPD si vous acceptez ou démarchez des clients en France (représentant UE, art. 27 RGPD).
3. Outil d’IA : pays de traitement, garanties en cas de transfert hors de Suisse (LPD art. 16–17, 19 al. 4), réutilisation des photos par le fournisseur (entraînement), contrat de sous-traitance.
4. Durées de conservation (demandes sans suite, photos, mini-sites).
5. CG : clause d’annulation et de remboursement (point 11), cession des droits sur la vidéo et les rendus 3D (point 8), limitation de responsabilité (point 12), for (point 15) ; validité des CG envers des **consommateurs** (propriétaires de logements de vacances) — LCD art. 8.
6. Droit de révocation si une commande d’un particulier est conclue **par téléphone** (CO art. 40b let. d) : prévoir une confirmation écrite ou l’information sur ce droit.
7. LCD art. 3 al. 1 let. s ch. 2–4 : confirmer que le formulaire (simple demande, commande conclue par e-mail) n’impose pas d’autres étapes ; confirmer chaque commande par e-mail.
8. Mini-site : publication des coordonnées du courtier (accord de la personne), droit d’auteur sur les photos fournies par le client (CG point 4).
9. Mention recommandée « Vidéo réalisée à partir des photos du bien » et transparence sur l’usage de l’IA (LCD, publicité trompeuse) : formulation des textes du site.

---

## 7. Valeurs à compléter ou à valider

Toutes sont surlignées sur le site. Pour les retrouver : `grep -rn "a-valider\|À COMPLÉTER" --include=*.html --include=*.txt .`

**Coordonnées `[À COMPLÉTER]`** : prénom et nom, forme juridique, rue, NPA et localité, e-mail, téléphone, ville (pied de page), N° IDE, registre du commerce, numéro ou statut TVA, hébergeur (nom, adresse, pays), fournisseur de messagerie, outil d’IA (nom, fournisseur, pays, réutilisation des photos), fiduciaire éventuel, pays des données traitées à l’étranger, durée des journaux de l’hébergeur.
Hors surlignage, à remplacer aussi : **données structurées JSON-LD** de `index.html` (`email`, `telephone`, `address`) et **`llms.txt`** (contact). Laisser `[À COMPLÉTER]` en ligne serait visible par Google et les assistants IA.

**Valeurs `[À VALIDER]`** : délai de livraison, délai de réponse (page merci), nombre minimum de photos, durée de la vidéo, nombre de rendus 3D (Essentiel), nombre de retouches et délai pour les demander, durée d’hébergement du mini-site, mention TVA, moment du paiement, délai de paiement, annulation après le début du travail, délai de remboursement, conditions de cession des droits, ville du for, phrase « Ce qu’aucune photo ne montre reste neutre », durées de conservation (demandes, photos), prénom de la personne qui répond (section Commander).

Dans `contact.php` : `VELORA_DESTINATAIRE` et `VELORA_EXPEDITEUR` (tant qu’ils sont vides, le formulaire affiche une erreur).

---

## 8. Après la mise en ligne

1. Acheter le domaine `velora.ch` (ou un autre : relancer `python3 tools/domaine.py https://autre-domaine.ch`).
2. Choisir l’hébergeur. Infomaniak : formulaire PHP prêt, données en Suisse, `.htaccess` actif (activer le certificat SSL avant d’envoyer `.htaccess`). Netlify / Vercel : adapter le formulaire (README).
3. Remplir `contact.php`, remplacer les `[À COMPLÉTER]` / `[À VALIDER]`, faire relire les pages légales, mettre à jour la date `MISE_A_JOUR` de `tools/pages.py` puis relancer `python3 tools/pages.py && python3 tools/domaine.py https://velora.ch`.
4. Tester en ligne : un envoi du formulaire (arrivée sur `/merci/` et e-mail reçu), `curl -sI https://velora.ch/nimporte-quoi` (404), `https://velora.ch/robots.txt`, `https://velora.ch/sitemap.xml`.
5. Google Search Console : ajouter la propriété `velora.ch` (vérification DNS), envoyer `https://velora.ch/sitemap.xml`.
6. Bing Webmaster Tools : ajouter le site (import possible depuis Search Console), envoyer le sitemap.
7. Créer la fiche Google de l’entreprise (Google Business Profile) : catégorie de service, zone desservie (les six cantons) sans afficher d’adresse si vous travaillez depuis chez vous, lien vers le site, mêmes nom et coordonnées que sur le site.
8. Tester l’aperçu de partage (WhatsApp, LinkedIn) et les données structurées (test des résultats enrichis de Google).
