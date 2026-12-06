"""Génère les pages simples du site Velora.

Usage (depuis la racine du dépôt) :
    python3 tools/pages.py
    python3 tools/domaine.py https://velora-studio.ch   # à relancer ensuite (liens canoniques)

Pages produites : mentions-legales/, confidentialite/, conditions-generales/, merci/, 404.html,
app/ (installer l'app), offline.html (page hors ligne du service worker)
et design-system/ (non indexée, contenu dans tools/design_system.py).
Les valeurs entre crochets [À COMPLÉTER] ou [À CONFIRMER] s'affichent surlignées sur le site.
Modifier les textes ici plutôt que dans les fichiers HTML produits, qui seraient écrasés.
"""
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent


def av(t):
    """Valeur à compléter ou à confirmer, surlignée sur le site."""
    return f'<span class="a-valider">{t}</span>'


def page(chemin, base, titre, description, contenu, robots=None, corps_attr="", main_classe="page-simple"):
    r = f'\n<meta name="robots" content="{robots}">' if robots else ""
    html = f'''<!doctype html>
<html lang="fr-CH">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{titre}</title>
<meta name="description" content="{description}">{r}
<meta name="theme-color" content="#F0E5DB">
<!-- Thème clair uniquement : empêche le mode sombre forcé (Chrome Android, Samsung Internet) d’inverser les couleurs, les cartes et les images. -->
<meta name="color-scheme" content="only light">
<meta name="apple-mobile-web-app-title" content="Velora">
<link rel="icon" href="{base}favicon.ico" sizes="32x32">
<link rel="icon" href="{base}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{base}apple-touch-icon.png">
<link rel="manifest" href="{base}manifest.webmanifest">
<link rel="preload" href="{base}assets/fonts/anton-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{base}assets/fonts/archivo-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}assets/css/tokens.css?v=5">
<link rel="stylesheet" href="{base}assets/css/site.css?v=5">
<script src="{base}assets/js/site.js?v=5" defer></script>
</head>
<body{corps_attr}>
<a class="lien-evitement" href="#contenu">Aller au contenu</a>

<header class="entete" data-entete>
  <div class="wrap entete-interieur">
    <a class="marque" href="{base}" aria-label="Velora, retour à l’accueil">
      <img src="{base}assets/img/logo/velora-horizontal-petit.svg" width="91" height="36" alt="">
    </a>
    <nav class="nav" id="nav" aria-label="Navigation principale">
      <ul>
        <li><a href="{base}#exemples">Exemples</a></li>
        <li><a href="{base}#mini-site">Mini-site</a></li>
        <li><a href="{base}#tarifs">Tarifs</a></li>
        <li><a href="{base}#ou-publier">Où publier</a></li>
        <li><a href="{base}#faq">FAQ</a></li>
      </ul>
    </nav>
    <a class="btn btn-plein btn-entete" href="{base}#commander">Commander une vidéo</a>
    <button class="menu-bouton" type="button" aria-expanded="false" aria-controls="nav" data-menu>Menu</button>
  </div>
</header>

<main id="contenu" class="{main_classe}">
  <div class="wrap grille">
    <div class="contenu">
{contenu}
    </div>
  </div>
</main>

<footer class="pied">
  <div class="wrap pied-grille">
    <div class="pied-marque">
      <img src="{base}assets/img/logo/velora-vertical-sable.svg" width="128" height="169" alt="Velora" loading="lazy">
    </div>
    <div class="pied-infos">
      <p>Vidéo de visite et plans 3D, à partir des photos de votre bien.</p>
      <p>Lausanne · Suisse romande</p>
      <p>{av("[E-MAIL À COMPLÉTER]")} · {av("[TÉLÉPHONE À COMPLÉTER]")}</p>
      <p>{av("[N° IDE À COMPLÉTER]")}</p>
      <p class="pied-liens"><a href="{base}mentions-legales/">Mentions légales</a> · <a href="{base}confidentialite/">Politique de confidentialité</a> · <a href="{base}conditions-generales/">Conditions générales</a></p>
{installer(base)}
    </div>
    <p class="pied-signature">Seule la caméra bouge.</p>
    <p class="pied-copyright">© 2026 Velora · Lausanne</p>
  </div>
</footer>

<div class="barre-mobile" data-barre-mobile>
  <a class="btn btn-plein" href="{base}#commander">Commander une vidéo</a>
</div>
</body>
</html>
'''
    cible = RACINE / chemin
    cible.parent.mkdir(parents=True, exist_ok=True)
    cible.write_text(html, encoding="utf-8")
    print("écrit", cible.relative_to(RACINE))


def installer(base):
    """Lien discret « Installer l'app » du pied de page (masqué quand l'app est déjà installée)."""
    return f'''      <div class="pied-app" data-installer>
        <a class="pied-app-lien" href="{base}app/" data-installer-bouton>Installer l’app</a>
        <p class="pied-app-aide" data-installer-aide hidden>Sur iPhone, dans Safari&nbsp;: touchez <strong>Partager</strong>, puis <strong>Sur l’écran d’accueil</strong>. <a href="{base}app/">Toutes les étapes</a></p>
      </div>'''


def sections(items):
    blocs = []
    for titre, paragraphes in items:
        if isinstance(paragraphes, str):
            paragraphes = [paragraphes]
        corps = "\n".join(f"      <p>{p}</p>" for p in paragraphes)
        blocs.append(f"      <h2>{titre}</h2>\n{corps}")
    return "\n".join(blocs)


# ---------------------------------------------------------------- Mentions légales
mentions = '      <h1>Mentions légales</h1>\n' + sections([
    ("Éditeur", f'Velora, {av("[FORME JURIDIQUE À COMPLÉTER : raison individuelle ou Sàrl]")}, {av("[PRÉNOM NOM À COMPLÉTER]")}, {av("[ADRESSE À COMPLÉTER]")}, Lausanne, Suisse.'),
    ("Contact", f'{av("[E-MAIL À COMPLÉTER]")} · {av("[TÉLÉPHONE À COMPLÉTER]")}'),
    ("IDE et TVA", f'{av("[N° IDE À COMPLÉTER]")} · {av("[TVA : ASSUJETTISSEMENT À CONFIRMER]")}'),
    ("Hébergeur", "Netlify, Inc., 101 2nd Street, San Francisco, CA 94105, États-Unis."),
    ("Visuels", "Les visuels marqués « Exemple » sont des réalisations de démonstration, pas des projets clients. Les vidéos d’exemple seront ajoutées dès qu’elles existeront."),
    ("Plateformes citées", "ImmoScout24, Homegate, Google, Airbnb, Booking, Instagram, TikTok et YouTube sont des marques de leurs propriétaires. Velora n’est lié à aucune de ces plateformes. Leurs règles peuvent changer sans préavis."),
    ("Crédits", 'Cartes © les contributeurs d’<a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>. Fond de carte de la Suisse romande © OFS, swisstopo. Polices Anton, Archivo et Herr Von Muellerhoff, licence SIL Open Font License.'),
])

# ---------------------------------------------------------------- Confidentialité
# Outil d'IA : politique de confidentialité de Higgsfield consultée le 6.12.2026 (version du 31.10.2026),
# https://higgsfield.ai/privacy-policy : société américaine (San Francisco), traitement aux États-Unis,
# site au Kazakhstan, prestataires dans le monde ; garanties citées : EU-U.S. DPF, extension UK, clauses types ;
# entrées et résultats utilisables pour entraîner ses modèles ; contenus supprimés gardés jusqu'à 30 jours.
# Hébergement et formulaire : documents de Netlify consultés le 6.12.2026 — politique de confidentialité
# (version du 4.11.2026, https://www.netlify.com/privacy/ : Netlify, Inc., 101 2nd Street, San Francisco ; §13 certifiée
# EU-U.S. DPF et Swiss-U.S. DPF), contrat de traitement (DPA, version du 13.11.2026, §14.2 : transferts depuis la Suisse
# sur la base du Swiss-U.S. DPF), liste des sous-traitants (https://www.netlify.com/trust-center/ : Amazon Web Services,
# hébergement et stockage, US ; Automattic, Inc. (Akismet), filtrage du spam des formulaires, US) et documentation
# Netlify Forms (https://docs.netlify.com/manage/forms/ : filtre Akismet, messages gardés jusqu'à leur suppression).
# Messagerie : Infomaniak Network SA, Rue Eugène-Marziano 25, 1227 Les Acacias (GE) (mentions légales d'Infomaniak).
confidentialite = '      <h1>Politique de confidentialité</h1>\n      <p>Cette politique suit la loi fédérale sur la protection des données (nLPD).</p>\n' + sections([
    ("Responsable", f'Velora, {av("[PRÉNOM NOM À COMPLÉTER]")}, {av("[ADRESSE À COMPLÉTER]")}, Lausanne, {av("[E-MAIL À COMPLÉTER]")}.'),
    ("Données collectées", "Celles du formulaire (nom, agence, e-mail, téléphone, lien, message)&nbsp;; pour une commande, les photos du bien, son adresse et les données de facturation&nbsp;; les journaux techniques de l’hébergeur (adresse IP, date, page consultée). Le site ne mesure pas son audience&nbsp;: aucun outil de statistiques, ni chez nous, ni chez un tiers."),
    ("Utilisation", "Répondre à votre demande, réaliser et livrer la commande, facturer. Rien d’autre, et aucune revente."),
    ("Formulaire et hébergement du site&nbsp;: Netlify", [
        "Ce site est hébergé par Netlify (Netlify, Inc., 101 2nd Street, San Francisco, CA 94105, États-Unis). Les messages envoyés avec le formulaire sont reçus et stockés par Netlify, puis nous sont transmis par e-mail. Netlify les garde jusqu’à ce que nous les supprimions.",
        "Netlify stocke ces données aux États-Unis, chez son prestataire d’hébergement Amazon Web Services. Pour écarter les envois abusifs, chaque message est analysé par le filtre anti-spam Akismet (Automattic, Inc., États-Unis), un prestataire de Netlify.",
        "Vos données quittent donc la Suisse. Netlify, Inc. est certifiée selon le Swiss-U.S. Data Privacy Framework (sa politique de confidentialité du 4 novembre 2026 et son contrat de traitement des données du 13 novembre 2026)&nbsp;: la Suisse reconnaît un niveau de protection adéquat aux entreprises américaines certifiées selon ce cadre.",
    ]),
    ("Outil d’intelligence artificielle et transfert hors de Suisse", [
        "Pour créer la vidéo, nous envoyons les photos du bien à Higgsfield (Higgsfield Inc., San Francisco, États-Unis). Nous n’y joignons ni votre nom, ni vos coordonnées, ni l’adresse exacte du bien.",
        "Selon sa politique de confidentialité (version du 31 octobre 2026), Higgsfield traite les données aux États-Unis, dispose d’un site au Kazakhstan et fait appel à des prestataires dans le monde entier. Vos photos quittent donc la Suisse. Pour les États-Unis, la Suisse ne reconnaît un niveau de protection adéquat qu’aux entreprises certifiées selon le Swiss-U.S. Data Privacy Framework&nbsp;; la politique de Higgsfield cite le cadre européen et britannique, pas le cadre suisse. Le Kazakhstan ne figure pas parmi les pays reconnus par la Suisse.",
        f'Garanties appliquées&nbsp;: {av("[À CONFIRMER : clauses contractuelles types reconnues par le PFPDT, ou votre consentement exprès à la commande]")}.',
        f'Higgsfield indique pouvoir utiliser les contenus reçus et produits pour entraîner et améliorer ses modèles d’IA, et garder jusqu’à 30 jours (plus ses sauvegardes) les contenus supprimés. {av("[À CONFIRMER : possibilité de désactiver cet usage avec l’offre utilisée]")}',
    ]),
    ("Cookies et stockage sur votre appareil", [
        "Aucun cookie, ni de suivi, ni publicitaire, ni de mesure d’audience. C’est pourquoi le site n’affiche pas de bandeau de consentement. Le calculateur de prix fonctionne entièrement dans votre navigateur&nbsp;: rien n’est envoyé ni enregistré. Une vidéo YouTube ne se charge que si vous cliquez dessus, depuis youtube-nocookie.com. Google reçoit alors des données de connexion.",
        'Pour que le site et l’<a href="../app/">app Velora</a> s’ouvrent vite et restent lisibles hors ligne, votre navigateur garde une copie des pages et des fichiers du site (textes, styles, polices, images). C’est un stockage technique, géré par un «&nbsp;service worker&nbsp;»&nbsp;: il ne contient aucune donnée personnelle, ne nous est pas transmis et ne sert pas à vous suivre. Vous pouvez l’effacer dans les réglages de votre navigateur (données des sites) ou en supprimant l’app. L’app n’envoie aucune notification et ne demande aucune autorisation.',
    ]),
    ("Protection contre les envois abusifs", "Le formulaire contient un champ invisible qui piège les robots, et Netlify filtre les messages avec Akismet (voir plus haut). Il n’y a ni captcha, ni cookie."),
    ("Destinataires", [
        "L’hébergeur du site et du formulaire&nbsp;: Netlify, Inc., États-Unis (voir plus haut), avec son prestataire anti-spam Akismet.",
        "Notre messagerie&nbsp;: Infomaniak Network SA, Les Acacias (Genève), Suisse. Elle reçoit vos e-mails et la copie des messages du formulaire.",
        "Higgsfield, pour la création des vidéos (voir plus haut).",
        f'Pour le paiement, uniquement le service que vous choisissez&nbsp;: {av("[SERVICES DE PAIEMENT RÉELLEMENT UTILISÉS À CONFIRMER : par ex. TWINT, Revolut, banque, PayPal, prestataire du lien de paiement par carte]")}. Aucun paiement ne se fait sur ce site.',
    ]),
    ("Conservation", [
        "Messages du formulaire&nbsp;: supprimés au bout de 12 mois sans suite, dans notre messagerie et chez Netlify.",
        "Photos et fichiers des clients&nbsp;: supprimés 90 jours après la livraison.",
        f'Mini-site&nbsp;: conservé pendant la durée d’hébergement prévue ({av("[DURÉE D’HÉBERGEMENT À COMPLÉTER]")}), puis supprimé.',
        f'Journaux techniques de l’hébergeur&nbsp;: {av("[DURÉE FIXÉE PAR L’HÉBERGEUR À COMPLÉTER]")}. Pièces comptables&nbsp;: 10 ans (obligation légale).',
    ]),
    ("Vos droits", f'Accès, rectification, effacement et opposition, sur simple e-mail à {av("[E-MAIL À COMPLÉTER]")}. Vous pouvez aussi vous adresser au Préposé fédéral à la protection des données et à la transparence (PFPDT).'),
    ("Mise à jour", av("[DATE DE PUBLICATION À COMPLÉTER]")),
])

# ---------------------------------------------------------------- Conditions générales
conditions = """      <h1>Conditions générales</h1>
      <p>Ces conditions s’appliquent à chaque commande passée à Velora et à l’utilisation de ce site.</p>
""" + sections([
    ("1. Le service", [
        "Velora réalise, à partir des photos d’un bien fournies par le client, une vidéo de visite créée avec un outil d’intelligence artificielle et deux plans 3D. La formule Complet comprend en plus un mini-site dédié au bien et la vidéo aux formats 16:9, 9:16 et 30 secondes.",
        "Velora ne se déplace pas et ne prend aucune photo&nbsp;: le travail repose uniquement sur les photos existantes.",
    ]),
    ("2. Commande", "Le client envoie sa demande par le formulaire du site ou par e-mail. Velora répond en moins de 24&nbsp;h et confirme par écrit le prix et le délai. La commande est conclue lorsque le client accepte cette confirmation."),
    ("3. Prix et paiement", [
        "Prix de base par bien&nbsp;: Essentiel CHF&nbsp;50.–, jusqu’à 3 pièces, 1 niveau habitable et 15 photos&nbsp;; Complet CHF&nbsp;200.–, jusqu’à 5 pièces, 2 niveaux habitables et 30 photos.",
        "Suppléments&nbsp;: + CHF&nbsp;10.– par pièce au-delà de celles comprises (+ CHF&nbsp;5.– par demi-pièce)&nbsp;; + CHF&nbsp;20.– par niveau habitable en plus&nbsp;; Express, livraison en moins de 24&nbsp;h, + CHF&nbsp;20.–. Au-delà de 10 pièces, de 4 niveaux ou du nombre de photos compris&nbsp;: sur devis. Plusieurs biens par mois&nbsp;: tarif sur demande.",
        "Le prix donné par le calculateur du site est indicatif. Le prix final dépend du bien et il est confirmé par écrit avant le début du travail.",
        f'Prix en francs suisses. Prix fixes en euros&nbsp;: {av("[MONTANTS EN EUROS À COMPLÉTER]")}. {av("[TVA : ASSUJETTISSEMENT À CONFIRMER]")}',
        f'Paiement sur facture, par TWINT, Revolut, virement bancaire ou facture QR, carte bancaire ou PayPal (par un lien de paiement envoyé avec la facture). Aucun paiement ne se fait sur le site. {av("[MOMENT DU PAIEMENT À COMPLÉTER : à la commande ou à la livraison]")}. Facture payable dans un délai de {av("[DÉLAI À COMPLÉTER]")}.',
    ]),
    ("4. Photos fournies par le client", [
        "Le client garantit qu’il a le droit d’utiliser les photos qu’il transmet (accord du photographe et du propriétaire du bien, le cas échéant) et qu’elles montrent le bien tel qu’il est. Il répond de toute réclamation d’un tiers à ce sujet.",
        'Pour créer la vidéo, les photos sont transmises à l’outil d’IA Higgsfield, aux États-Unis. Les détails figurent dans la <a href="../confidentialite/">politique de confidentialité</a>. Les photos et fichiers du client sont supprimés 90 jours après la livraison.',
    ]),
    ("5. Réalisation", [
        "Seule la caméra bouge&nbsp;: Velora n’ajoute, n’efface ni n’agrandit rien de ce que montrent les photos. Chaque séquence est vérifiée par un humain avant la livraison.",
        "Les plans 3D suivent le plan et l’aménagement visibles sur les photos. Ce que la photo ne montre pas, on ne l’invente pas.",
        "Si un numéro de rue ou une plaque est visible sur une photo, Velora le signale au client avant la livraison.",
    ]),
    ("6. Délai et livraison", "Livraison en 24 à 48&nbsp;h après réception de toutes les photos&nbsp;; en Express, en moins de 24&nbsp;h. La livraison se fait par lien de téléchargement. Pour plusieurs biens, la date de livraison est fixée à la commande."),
    ("7. Retouches", f'Une série de retouches est comprise dans l’Essentiel, deux dans le Complet. Elles sont livrées en moins de 24&nbsp;h et doivent être demandées dans un délai de {av("[DÉLAI À COMPLÉTER]")} après la livraison. Une séquence qui ne convient pas est refaite ou retirée.'),
    ("8. Droits d’utilisation", f'Une fois la facture payée, le client utilise la vidéo et les plans 3D comme il le souhaite, sans limite de durée. Velora ne les montre nulle part sans l’accord écrit du client. {av("[CONDITIONS EXACTES DE CESSION À COMPLÉTER]")}'),
    ("9. Mini-site (formule Complet)", f'Le mini-site est hébergé par Velora pendant {av("[DURÉE D’HÉBERGEMENT À COMPLÉTER]")}, puis supprimé. Le client fournit et vérifie les informations qui y figurent (prix, surface, disponibilité, coordonnées du courtier). L’adresse exacte du bien n’y apparaît pas&nbsp;: la carte montre une position approximative.'),
    ("10. Publication", "Le client publie la vidéo sous sa propre responsabilité. Les règles des plateformes (ImmoScout24, Homegate, Google, réseaux sociaux…) peuvent changer sans préavis. Airbnb et Booking n’acceptent pas de vidéo dans l’annonce."),
    ("11. Annulation", av("[CONDITIONS D’ANNULATION À COMPLÉTER : avant le début du travail, après le début du travail]")),
    ("12. Responsabilité", "La responsabilité de Velora est limitée au montant de la commande concernée, sauf faute grave ou intentionnelle. Velora ne répond pas des décisions prises par les plateformes de diffusion."),
    ("13. Utilisation du site", "Les textes, visuels et vidéos de ce site sont protégés. Les visuels marqués « Exemple » sont des démonstrations, pas des projets clients. Velora s’efforce de garder le site accessible, sans pouvoir le garantir en permanence."),
    ("14. Données personnelles", 'Le traitement des données est décrit dans la <a href="../confidentialite/">politique de confidentialité</a>.'),
    ("15. Droit applicable et for", "Le droit suisse s’applique. Le for est à Lausanne, sous réserve des fors impératifs prévus par la loi."),
    ("Version", av("[DATE DE PUBLICATION À COMPLÉTER]")),
])

# ---------------------------------------------------------------- Merci et 404
merci = '''      <h1>Merci.</h1>
      <p>Merci, votre demande est bien arrivée. Nous vous répondons en moins de 24&nbsp;h.</p>
      <p class="page-retour"><a class="lien-fleche" href="../">Retour à l’accueil</a></p>'''

introuvable = '''      <h1>Page introuvable.</h1>
      <p>Cette page n’existe pas ou a été déplacée. Vous trouverez les exemples, les tarifs et le formulaire de commande sur la page d’accueil.</p>
      <p class="page-retour"><a class="lien-fleche" href="/">Retour à l’accueil</a></p>'''

# ---------------------------------------------------------------- Installer l'app
# Aucune fausse mention « Disponible sur l'App Store / Google Play » : l'app s'installe depuis le site.
app = f'''      <h1>Installer l’app Velora</h1>
      <p>Velora s’installe sur votre téléphone comme une application, directement depuis ce site&nbsp;: sans passer par un store, sans compte, gratuitement. Elle a sa propre icône, s’ouvre en plein écran et se charge vite. Les pages déjà ouvertes restent lisibles hors ligne, le calculateur de prix compris.</p>
      <p class="app-deja"><strong>C’est fait&nbsp;: vous utilisez déjà l’app Velora.</strong></p>
      <p class="installer-natif" data-installer><button class="btn btn-plein" type="button" data-installer-bouton>Installer l’app</button></p>
      <h2>Sur iPhone et iPad (Safari)</h2>
      <ol class="etapes-installation">
        <li>Ouvrez <strong>velora-studio.ch</strong> dans Safari.</li>
        <li>Touchez le bouton <strong>Partager</strong> (le carré avec une flèche vers le haut). Selon la version d’iOS, il se trouve dans la barre du bas ou dans le menu <strong>···</strong>.</li>
        <li>Touchez <strong>Sur l’écran d’accueil</strong> (faites défiler la liste si besoin).</li>
        <li>Touchez <strong>Ajouter</strong>. L’icône Velora apparaît sur l’écran d’accueil.</li>
      </ol>
      <h2>Sur Android (Chrome)</h2>
      <ol class="etapes-installation">
        <li>Ouvrez <strong>velora-studio.ch</strong> dans Chrome.</li>
        <li>Touchez <strong>Installer</strong> si le message apparaît en bas de l’écran. Sinon, ouvrez le menu <strong>⋮</strong> en haut à droite.</li>
        <li>Touchez <strong>Installer l’application</strong> ou <strong>Ajouter à l’écran d’accueil</strong>, selon la version.</li>
        <li>Confirmez avec <strong>Installer</strong>. L’icône Velora apparaît avec vos applications.</li>
      </ol>
      <h2>Sur ordinateur (Chrome ou Edge)</h2>
      <p>Cliquez sur l’icône d’installation à droite de la barre d’adresse, puis sur <strong>Installer</strong>.</p>
      <h2>Bon à savoir</h2>
      <ul>
        <li>L’app ne collecte aucune donnée, n’envoie aucune notification et ne demande aucune autorisation.</li>
        <li>Elle se met à jour toute seule. Quand une nouvelle version est en ligne, un petit bandeau vous propose de la charger.</li>
        <li>Pour la supprimer&nbsp;: appui long sur l’icône, puis <strong>Supprimer</strong> (iPhone) ou <strong>Désinstaller</strong> (Android).</li>
        <li>Détails sur le stockage technique dans la <a href="../confidentialite/">politique de confidentialité</a>.</li>
      </ul>
      <p class="page-retour"><a class="lien-fleche" href="../">Retour à l’accueil</a></p>'''

# ---------------------------------------------------------------- Hors ligne (servie par sw.js, chemins absolus)
hors_ligne = f'''      <h1>Vous êtes hors ligne.</h1>
      <p>Cette page n’a pas pu se charger&nbsp;: votre appareil n’est pas connecté à internet.</p>
      <p class="page-retour"><button class="btn btn-plein" type="button" data-recharger>Réessayer</button></p>
      <h2>Ce qui fonctionne encore</h2>
      <ul>
        <li>Les pages déjà ouvertes sur cet appareil.</li>
        <li data-si-en-cache="/">Le <a href="/#calculateur">calculateur de prix</a>, qui fonctionne sans connexion.</li>
        <li>Le formulaire de commande s’affiche, mais il ne peut être envoyé qu’une fois connecté.</li>
      </ul>
      <h2>Nous joindre</h2>
      <p>{av("[E-MAIL À COMPLÉTER]")} · {av("[TÉLÉPHONE À COMPLÉTER]")}</p>'''

if __name__ == "__main__":
    page("mentions-legales/index.html", "../", "Mentions légales · Velora",
         "Mentions légales du site Velora : éditeur, contact, crédits.", mentions)
    page("confidentialite/index.html", "../", "Politique de confidentialité · Velora",
         "Comment Velora traite vos données : formulaire, commandes, formulaire et hébergement (Netlify), outil d’IA et transfert hors de Suisse, conservation et vos droits (nLPD).", confidentialite)
    page("conditions-generales/index.html", "../", "Conditions générales · Velora",
         "Conditions générales de Velora : commande, prix et suppléments, paiement, délais, retouches, droits d’utilisation de la vidéo et des plans 3D.", conditions)
    page("merci/index.html", "../", "Merci · Velora", "Votre demande est bien arrivée.", merci, robots="noindex")
    # 404 : chemins absolus, car la page peut être servie à n'importe quelle adresse.
    page("404.html", "/", "Page introuvable · Velora", "Cette page n’existe pas ou a été déplacée.",
         introuvable, robots="noindex")
    page("app/index.html", "../", "Installer l’app Velora · Velora",
         "Installez l’app Velora sur iPhone ou Android, directement depuis le site : sans store, sans compte, utilisable hors ligne.", app)
    page("offline.html", "/", "Hors ligne · Velora", "Vous êtes hors ligne.", hors_ligne, robots="noindex")
    from design_system import CONTENU as DS
    page("design-system/index.html", "../", "Design system · Velora",
         "Couleurs, polices, espacements, boutons et logo du site Velora.", DS,
         robots="noindex, nofollow", main_classe="page-simple page-ds")
