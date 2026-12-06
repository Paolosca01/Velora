"""Génère les pages simples du site Velora.

Usage (depuis la racine du dépôt) :
    python3 tools/pages.py
    python3 tools/domaine.py https://velora.ch   # à relancer ensuite (liens canoniques, og:url, sitemap)

Pages produites : mentions-legales/, confidentialite/, conditions-generales/, merci/, 404.html.
Les valeurs entre crochets sont à compléter ou à valider : elles s'affichent surlignées sur le site.
Modifier les textes ici plutôt que dans les fichiers HTML produits, qui seraient écrasés.
"""
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent

# Date affichée en haut des pages légales. À changer à chaque modification de leur contenu.
MISE_A_JOUR = "6 décembre 2026"


def av(t):
    """Valeur à compléter ou à valider, surlignée sur le site."""
    return f'<span class="a-valider">{t}</span>'


def og(titre, description):
    """Aperçu de partage (Open Graph). L'adresse complète de l'image et og:url sont posées par tools/domaine.py."""
    return f'''
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_CH">
<meta property="og:site_name" content="Velora">
<meta property="og:title" content="{titre}">
<meta property="og:description" content="{description}">
<meta property="og:image" content="assets/img/og-velora.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Velora, « Vos photos deviennent une visite. », à côté d’un exemple de rendu 3D d’appartement">
<meta name="twitter:card" content="summary_large_image">'''


def page(chemin, base, titre, description, contenu, robots=None, corps_attr="", partage=True):
    r = f'\n<meta name="robots" content="{robots}">' if robots else ""
    o = og(titre.replace(" · Velora", ""), description) if partage else ""
    html = f'''<!doctype html>
<html lang="fr-CH">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titre}</title>
<meta name="description" content="{description}">{r}{o}
<meta name="theme-color" content="#F4F1EA">
<link rel="icon" href="{base}favicon.ico" sizes="32x32">
<link rel="icon" href="{base}assets/img/favicon-32.png" type="image/png">
<link rel="apple-touch-icon" href="{base}apple-touch-icon.png">
<link rel="manifest" href="{base}site.webmanifest">
<link rel="preload" href="{base}assets/fonts/inter-tight-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}assets/css/site.css?v=4">
<script src="{base}assets/js/site.js?v=4" defer></script>
</head>
<body{corps_attr}>
<a class="lien-evitement" href="#contenu">Aller au contenu</a>

<header class="entete" data-entete>
  <div class="wrap entete-interieur">
    <a class="marque" href="{base}" aria-label="Velora, retour à l’accueil">
      <span class="marque-plaque"><img src="{base}assets/img/logo-symbole-96.webp" srcset="{base}assets/img/logo-symbole-96.webp 1x, {base}assets/img/logo-symbole-192.webp 2x" width="44" height="44" alt=""></span>
      <span class="marque-nom" aria-hidden="true">VELORA</span>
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

<main id="contenu" class="page-simple">
  <div class="wrap grille">
    <div class="contenu">
{contenu}
    </div>
  </div>
</main>

<footer class="pied">
  <div class="wrap pied-grille">
    <div class="pied-marque">
      <img src="{base}assets/img/logo-symbole-96.webp" srcset="{base}assets/img/logo-symbole-96.webp 1x, {base}assets/img/logo-symbole-192.webp 2x, {base}assets/img/logo-symbole-288.webp 3x" width="96" height="96" alt="Velora" loading="lazy">
      <span class="marque-nom">VELORA</span>
    </div>
    <div class="pied-infos">
      <p>Vidéo de visite et rendus 3D, à partir des photos de votre bien.</p>
      <p>{av("[VILLE]")} · Suisse romande</p>
      <p>{av("[E-MAIL]")} · {av("[TÉLÉPHONE]")}</p>
      <p>{av("[N° IDE, si existant]")}</p>
      <p class="pied-liens"><a href="{base}mentions-legales/">Mentions légales</a> · <a href="{base}confidentialite/">Politique de confidentialité</a> · <a href="{base}confidentialite/#cookies">Cookies</a> · <a href="{base}conditions-generales/">Conditions générales</a></p>
    </div>
    <p class="pied-signature">Seule la <em>caméra</em> bouge.</p>
    <p class="pied-copyright">© 2026 Velora</p>
  </div>
</footer>

<nav class="barre-mobile" data-barre-mobile aria-label="Accès rapide">
  <a class="btn btn-plein" href="{base}#commander">Commander une vidéo</a>
</nav>
</body>
</html>
'''
    cible = RACINE / chemin
    cible.parent.mkdir(parents=True, exist_ok=True)
    cible.write_text(html, encoding="utf-8")
    print("écrit", cible.relative_to(RACINE))


def para(p):
    """Un paragraphe, ou une liste si l'élément est une liste Python."""
    if isinstance(p, list):
        return "      <ul>\n" + "\n".join(f"        <li>{x}</li>" for x in p) + "\n      </ul>"
    return f"      <p>{p}</p>"


def sections(items):
    blocs = []
    for item in items:
        titre, paragraphes = item[0], item[1]
        ident = f' id="{item[2]}"' if len(item) > 2 else ""
        if isinstance(paragraphes, str):
            paragraphes = [paragraphes]
        corps = "\n".join(para(p) for p in paragraphes)
        blocs.append(f"      <h2{ident}>{titre}</h2>\n{corps}")
    return "\n".join(blocs)


def entete_legal(titre, intro=""):
    t = f'      <h1>{titre}</h1>\n      <p class="maj">Dernière mise à jour&nbsp;: <time datetime="2026-12-06">{MISE_A_JOUR}</time></p>\n'
    if intro:
        t += f"      <p>{intro}</p>\n"
    return t


# ---------------------------------------------------------------- Mentions légales
mentions = entete_legal("Mentions légales") + sections([
    ("Éditeur du site", [
        f'Velora, {av("[À COMPLÉTER : forme juridique, par ex. raison individuelle ou Sàrl]")}',
        f'{av("[À COMPLÉTER : prénom et nom de la personne responsable]")}',
        f'{av("[À COMPLÉTER : rue et numéro]")}, {av("[À COMPLÉTER : NPA et localité]")}, Suisse',
    ]),
    ("Contact", f'E-mail&nbsp;: {av("[À COMPLÉTER : e-mail]")} · Téléphone&nbsp;: {av("[À COMPLÉTER : téléphone]")}'),
    ("Registre du commerce, IDE et TVA", [
        f'Numéro IDE&nbsp;: {av("[À COMPLÉTER : CHE-xxx.xxx.xxx, si existant]")}',
        f'Inscription au registre du commerce&nbsp;: {av("[À COMPLÉTER : oui (canton) ou non]")}',
        f'TVA&nbsp;: {av("[À COMPLÉTER : numéro TVA, ou « non assujetti à la TVA »]")}',
    ]),
    ("Hébergement", f'{av("[À COMPLÉTER : nom, adresse et pays de l’hébergeur, par ex. Infomaniak Network SA, Genève, Suisse]")}'),
    ("Visuels", "Les visuels marqués « Exemple » sont des réalisations de démonstration, pas des projets clients. Le bien présenté dans l’exemple de mini-site est fictif."),
    ("Plateformes citées", "ImmoScout24, Homegate, Google, Airbnb, Booking, Instagram, TikTok et YouTube sont des marques de leurs propriétaires. Velora n’est lié à aucune de ces plateformes. Leurs règles peuvent changer sans préavis."),
    ("Crédits", 'Cartes © les contributeurs d’<a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>. Fond de carte de la Suisse romande © OFS, swisstopo. Polices Inter Tight et Instrument Serif, licence SIL Open Font License, hébergées sur ce site.'),
    ("Autres textes", 'Voir aussi la <a href="../confidentialite/">politique de confidentialité</a> et les <a href="../conditions-generales/">conditions générales</a>.'),
])

# ---------------------------------------------------------------- Confidentialité
confidentialite = entete_legal(
    "Politique de confidentialité",
    "Cette page explique quelles données personnelles Velora traite, pourquoi, avec qui, et quels sont vos droits. Elle suit la loi fédérale sur la protection des données (LPD), en vigueur depuis le 1<sup>er</sup> septembre 2023.",
) + sections([
    ("1. Qui est responsable", [
        f'Velora, {av("[À COMPLÉTER : prénom et nom]")}, {av("[À COMPLÉTER : adresse, NPA et localité]")}, Suisse.',
        f'Pour toute question sur vos données&nbsp;: {av("[À COMPLÉTER : e-mail]")}.',
    ]),
    ("2. En bref", [[
        "Le site n’utilise aucun cookie, aucun outil de statistiques, aucun pixel publicitaire et aucun service tiers&nbsp;: polices, vidéos et cartes sont hébergées sur notre propre site.",
        "Nous recevons des données vous concernant seulement si vous nous écrivez ou si vous passez une commande.",
        "Nous ne vendons ni ne louons vos données, et nous ne les utilisons pas pour de la publicité.",
    ]]),
    ("3. Quand vous visitez le site", [
        "Comme pour tout site, le serveur de notre hébergeur enregistre automatiquement des journaux techniques&nbsp;: adresse IP, date et heure, page demandée, type de navigateur et page de provenance. Ils servent uniquement à afficher le site et à le protéger contre les pannes et les abus.",
        f'Hébergeur&nbsp;: {av("[À COMPLÉTER : nom et pays]")}. Durée de conservation des journaux&nbsp;: {av("[À COMPLÉTER : selon l’hébergeur]")}. Nous ne les utilisons pas pour mesurer l’audience ni pour vous identifier.',
    ]),
    ("4. Quand vous remplissez le formulaire", [
        "Données&nbsp;: nom et prénom, adresse e-mail (obligatoires)&nbsp;; agence, téléphone, lien de l’annonce ou des photos, formule souhaitée et message (facultatifs).",
        "But&nbsp;: répondre à votre demande et, si vous le souhaitez, vous faire une offre.",
        f'Le formulaire est envoyé par notre site à notre boîte e-mail. Il n’est pas enregistré dans une base de données du site. Messagerie&nbsp;: {av("[À COMPLÉTER : fournisseur de messagerie et pays]")}.',
        "Protection contre les envois automatiques&nbsp;: le serveur garde au plus une heure une empreinte chiffrée et irréversible de votre adresse IP, pour limiter le nombre d’envois. L’adresse IP elle-même n’est pas enregistrée.",
        f'Durée de conservation d’une demande sans suite&nbsp;: {av("[À VALIDER : durée, par ex. 12 mois]")}.',
    ]),
    ("5. Quand vous commandez", [
        "Données&nbsp;: vos coordonnées et celles de facturation, les photos et le lien de l’annonce, et les informations utiles sur le bien (type, nombre de pièces, surface, quartier). Pour la formule Complet, les informations publiées sur le mini-site du bien, dont le nom et les coordonnées professionnelles de la personne de contact que vous nous indiquez.",
        "But&nbsp;: réaliser, livrer et facturer la commande, et héberger le mini-site.",
        "Les photos peuvent montrer des objets personnels. Merci de ne pas nous envoyer de photos où des personnes sont reconnaissables. Si un numéro de rue ou une plaque est visible, nous vous le signalons avant la livraison.",
        f'Création de la vidéo et des rendus 3D&nbsp;: les photos sont traitées avec {av("[À COMPLÉTER : nom de l’outil d’intelligence artificielle et de son fournisseur]")}, {av("[À COMPLÉTER : pays de traitement]")}. {av("[À COMPLÉTER : le fournisseur peut-il réutiliser les photos, par ex. pour entraîner ses modèles ? Si oui, comment c’est désactivé]")}',
        "Paiement (TWINT, virement ou facture QR)&nbsp;: les données de paiement sont traitées par votre banque ou par TWINT, selon leurs propres règles. Nous recevons seulement la confirmation du paiement (nom, montant, date, référence).",
        f'Durées de conservation&nbsp;: photos et fichiers de travail, {av("[À VALIDER : durée après la livraison]")}&nbsp;; mini-site, pendant la durée d’hébergement prévue à la commande, puis supprimé&nbsp;; factures et pièces comptables, 10 ans (obligation légale, art.&nbsp;958f du Code des obligations).',
    ]),
    ("6. Cookies et stockage dans votre navigateur", [
        "Le site ne dépose aucun cookie et n’enregistre rien dans votre navigateur&nbsp;: ni stockage local, ni identifiant, ni empreinte de l’appareil. Il ne charge aucun contenu provenant d’un autre site.",
        "C’est pourquoi aucune bannière de consentement n’est affichée&nbsp;: il n’y a rien à accepter ni à refuser. Si cela change, cette page sera mise à jour avant.",
    ], "cookies"),
    ("7. Qui reçoit vos données", [
        "Nous confions certaines tâches à des prestataires, qui traitent les données pour notre compte et uniquement selon nos instructions&nbsp;:",
        [
            f'l’hébergeur du site&nbsp;: {av("[À COMPLÉTER]")}&nbsp;;',
            f'le fournisseur de messagerie&nbsp;: {av("[À COMPLÉTER]")}&nbsp;;',
            f'le fournisseur de l’outil d’intelligence artificielle&nbsp;: {av("[À COMPLÉTER]")}&nbsp;;',
            f'{av("[À COMPLÉTER : fiduciaire ou comptable, si vous en avez un — sinon supprimer cette ligne]")}.',
        ],
        "Nous transmettons aussi des données aux autorités si la loi nous y oblige.",
    ]),
    ("8. Données traitées à l’étranger", [
        f'{av("[À COMPLÉTER : « Toutes les données sont traitées en Suisse. » ou la liste des pays concernés]")}',
        "Si un prestataire traite des données dans un pays dont la protection n’est pas reconnue comme adéquate par le Conseil fédéral, nous l’indiquons ici avec les garanties utilisées, par exemple les clauses contractuelles types reconnues par le Préposé fédéral à la protection des données et à la transparence (PFPDT).",
    ]),
    ("9. Sécurité", "Le site est servi uniquement en connexion chiffrée (HTTPS). Les demandes envoyées par le formulaire ne sont pas stockées sur le serveur du site. Seules les personnes qui en ont besoin pour traiter votre demande ou votre commande ont accès à vos données."),
    ("10. Vos droits", [
        "Vous pouvez à tout moment&nbsp;:",
        [
            "savoir si nous traitons des données vous concernant et en recevoir une copie (droit d’accès)&nbsp;;",
            "faire corriger des données inexactes&nbsp;;",
            "demander leur effacement ou vous opposer à un traitement, sauf si la loi nous oblige à les garder (par exemple les factures)&nbsp;;",
            "recevoir les données que vous nous avez fournies dans un format électronique courant.",
        ],
        f'Écrivez-nous à {av("[À COMPLÉTER : e-mail]")}. Nous répondons dans les 30 jours. Nous pouvons vous demander de prouver votre identité.',
        'Si vous estimez que vos données sont mal traitées, vous pouvez vous adresser au Préposé fédéral à la protection des données et à la transparence (PFPDT)&nbsp;: <a href="https://www.edoeb.admin.ch/fr">www.edoeb.admin.ch</a>.',
    ]),
    ("11. Personnes qui se trouvent dans l’Union européenne", "Velora est établi en Suisse et propose ses services en Suisse romande. Si le règlement général sur la protection des données de l’UE (RGPD) s’applique à votre situation, vous disposez des droits qu’il prévoit. Nous traitons alors vos données pour répondre à votre demande et exécuter le contrat (art.&nbsp;6, par.&nbsp;1, let.&nbsp;b RGPD), pour respecter nos obligations légales (let.&nbsp;c) et, pour la sécurité du site, sur la base de notre intérêt légitime (let.&nbsp;f)."),
    ("12. Modifications", "Nous pouvons adapter cette politique, par exemple si nous changeons de prestataire. La version publiée sur cette page fait foi&nbsp;; la date en haut de page indique la dernière mise à jour."),
])

# ---------------------------------------------------------------- Conditions générales
conditions = entete_legal(
    "Conditions générales",
    "Ces conditions comprennent deux parties&nbsp;: les prestations de Velora (points 1 à 13) et l’utilisation de ce site (point 14). Elles s’appliquent à chaque commande passée à Velora.",
) + sections([
    ("1. Le service", [
        "Velora réalise, à partir des photos d’un bien fournies par le client, une vidéo de visite et des rendus 3D, à l’aide d’outils d’intelligence artificielle. Chaque plan est vérifié par un humain. La formule Complet comprend en plus un mini-site dédié au bien et la vidéo aux formats 16:9, 9:16 et 30 secondes.",
        "Velora ne se déplace pas et ne prend aucune photo&nbsp;: le travail repose uniquement sur les photos existantes.",
    ]),
    ("2. Commande", "Le client envoie sa demande par le formulaire du site ou par e-mail. Velora confirme par écrit le prix et le délai. La commande est conclue lorsque le client accepte cette confirmation par écrit (un e-mail suffit)."),
    ("3. Prix et paiement", [
        f'Essentiel&nbsp;: CHF&nbsp;50.– par bien. Complet&nbsp;: CHF&nbsp;200.– par bien. Plusieurs biens par mois&nbsp;: tarif sur demande. Les prix sont en francs suisses. {av("[MENTION TVA À VALIDER : « TVA incluse », « hors TVA » ou « non assujetti à la TVA »]")}',
        f'Paiement par TWINT, virement ou facture QR, {av("[MOMENT DU PAIEMENT À VALIDER : à la commande ou à la livraison]")}. Facture payable dans un délai de {av("[DÉLAI À VALIDER]")}.',
    ]),
    ("4. Photos fournies par le client", "Le client garantit qu’il a le droit d’utiliser les photos qu’il transmet (accord du photographe et du propriétaire du bien, le cas échéant), qu’elles montrent le bien tel qu’il est et qu’aucune personne n’y est reconnaissable sans son accord. Il répond de toute réclamation d’un tiers à ce sujet."),
    ("5. Réalisation", [
        "Seule la caméra bouge&nbsp;: Velora n’ajoute, n’efface ni n’agrandit rien de ce que montrent les photos.",
        f'Les rendus 3D suivent le plan et l’aménagement visibles sur les photos. Ce qu’aucune photo ne montre reste neutre. {av("[À VALIDER]")}',
        "Si un numéro de rue ou une plaque est visible sur une photo, Velora le signale au client avant la livraison.",
    ]),
    ("6. Délai et livraison", f'Livraison dans un délai de {av("[DÉLAI À VALIDER]")} après réception de toutes les photos, par lien de téléchargement. Pour plusieurs biens, la date de livraison est fixée à la commande.'),
    ("7. Retouches", f'Le client a droit à {av("[NOMBRE À VALIDER]")} séries de retouches, à demander dans un délai de {av("[DÉLAI À VALIDER]")} après la livraison. Un plan qui ne convient pas est refait ou retiré.'),
    ("8. Droits d’utilisation", f'Une fois la facture payée, le client utilise la vidéo et les rendus 3D comme il le souhaite, sans limite de durée. Velora ne les montre nulle part sans l’accord écrit du client. {av("[À VALIDER : conditions exactes de cession]")}'),
    ("9. Mini-site (formule Complet)", f'Le mini-site est hébergé par Velora pendant {av("[DURÉE À VALIDER]")}, puis supprimé. Le client fournit et vérifie les informations qui y figurent (prix, surface, disponibilité, coordonnées du courtier) et s’assure que les personnes dont les coordonnées sont publiées sont d’accord. L’adresse exacte du bien n’y apparaît pas&nbsp;: la carte montre une position approximative.'),
    ("10. Publication", "Le client publie la vidéo sous sa propre responsabilité. Les règles des plateformes (ImmoScout24, Homegate, Google, réseaux sociaux…) peuvent changer sans préavis. Airbnb et Booking n’acceptent pas de vidéo dans l’annonce. Velora recommande d’indiquer sous la vidéo qu’elle a été réalisée à partir des photos du bien."),
    ("11. Annulation et remboursement", [
        "Avant le début du travail, le client peut annuler sa commande gratuitement, par e-mail. Un montant déjà payé lui est remboursé par le même moyen de paiement.",
        f'Après le début du travail et avant la livraison&nbsp;: {av("[À VALIDER : par ex. 50 % du prix reste dû]")}.',
        "Après la livraison, la commande ne peut plus être annulée&nbsp;; les retouches prévues au point 7 restent possibles.",
        f'Délai de remboursement&nbsp;: {av("[À VALIDER : par ex. 10 jours]")}.',
    ], "annulation"),
    ("12. Responsabilité", "La responsabilité de Velora est limitée au montant de la commande concernée, sauf faute grave ou intentionnelle. Velora ne répond pas des décisions prises par les plateformes de diffusion."),
    ("13. Données personnelles", 'Le traitement des données est décrit dans la <a href="../confidentialite/">politique de confidentialité</a>.'),
    ("14. Utilisation du site", [
        "Le site présente les services de Velora. Il est gratuit et ne demande aucune inscription. Les textes, visuels et vidéos sont protégés par le droit d’auteur&nbsp;: ils ne peuvent pas être réutilisés sans accord écrit.",
        "Les visuels marqués « Exemple » sont des démonstrations, pas des projets clients. Les informations sur les plateformes (point 10 et section « Où publier ») sont données à titre indicatif.",
        "Velora s’efforce de garder le site accessible et à jour, sans pouvoir le garantir en permanence. Les liens vers d’autres sites sont fournis par commodité&nbsp;; Velora ne répond pas de leur contenu.",
    ], "utilisation-du-site"),
    ("15. Droit applicable et for", f'Le droit suisse s’applique. Le for est à {av("[VILLE À VALIDER]")}, sous réserve des fors impératifs prévus par la loi, notamment pour les consommateurs.'),
])

# ---------------------------------------------------------------- Merci et 404
merci = f'''      <h1>Merci, votre demande est bien arrivée.</h1>
      <p class="chapeau">Nous la lisons personnellement. Vous n’avez rien d’autre à faire pour l’instant.</p>
      <h2>Et maintenant&nbsp;?</h2>
      <ol class="liste-numerotee">
        <li>Nous vous répondons par e-mail sous {av("[DÉLAI DE RÉPONSE À VALIDER]")}, avec le prix et le délai de livraison.</li>
        <li>Si vous n’avez pas encore de lien vers les photos, nous vous expliquons comment nous les envoyer.</li>
        <li>Vous confirmez, puis nous créons la vidéo et les rendus 3D.</li>
      </ol>
      <p>Pas de réponse dans ce délai&nbsp;? Regardez dans vos courriels indésirables.</p>
      <h2>C’est urgent&nbsp;?</h2>
      <p>Appelez-nous au {av("[TÉLÉPHONE]")} ou écrivez à {av("[E-MAIL]")}.</p>
      <ul class="liens-utiles">
        <li><a class="lien-fleche" href="../exemple-de-bien/">Voir un exemple de mini-site</a></li>
        <li><a class="lien-fleche" href="../">Retour à l’accueil</a></li>
      </ul>'''

introuvable = '''      <h1>Cette pièce n’existe pas.</h1>
      <p class="chapeau">Nous avons fait le tour du plan&nbsp;: l’adresse demandée ne mène à aucune page. Elle a peut-être été déplacée, ou une lettre manque dans le lien.</p>
      <h2>Où voulez-vous aller&nbsp;?</h2>
      <ul class="liens-utiles">
        <li><a class="lien-fleche" href="/">Accueil</a></li>
        <li><a class="lien-fleche" href="/#exemples">Exemples de vidéos</a></li>
        <li><a class="lien-fleche" href="/#tarifs">Tarifs</a></li>
        <li><a class="lien-fleche" href="/exemple-de-bien/">Exemple de mini-site</a></li>
        <li><a class="lien-fleche" href="/#commander">Contact et commande</a></li>
      </ul>'''

if __name__ == "__main__":
    page("mentions-legales/index.html", "../", "Mentions légales · Velora, vidéo immobilière en Suisse",
         "Mentions légales du site Velora : éditeur, coordonnées, numéro IDE, statut TVA, hébergement et crédits. Vidéo de visite et rendus 3D en Suisse romande.", mentions)
    page("confidentialite/index.html", "../", "Confidentialité et cookies : vos données chez Velora",
         "Données traitées par Velora (formulaire, commandes), destinataires, durées de conservation et vos droits selon la LPD suisse. Aucun cookie, aucun traçage.", confidentialite)
    page("conditions-generales/index.html", "../", "Conditions générales de Velora : commande, prix, annulation",
         "Conditions générales de Velora : commande, prix, paiement, délais, retouches, annulation, droits sur la vidéo et les rendus 3D, et utilisation du site.", conditions)
    page("merci/index.html", "../", "Merci, votre demande est bien arrivée · Velora",
         "Votre demande de vidéo de visite est bien arrivée chez Velora. Voici la suite : notre réponse par e-mail, le prix, le délai et la livraison de la vidéo.",
         merci, robots="noindex", partage=False)
    # 404 : chemins absolus, car la page peut être servie à n'importe quelle adresse.
    page("404.html", "/", "Page introuvable : cette pièce n’existe pas · Velora",
         "Cette page n’existe pas ou a été déplacée. Retrouvez les exemples de vidéos, les tarifs et le formulaire de commande de Velora depuis la page d’accueil.",
         introuvable, robots="noindex", partage=False)
