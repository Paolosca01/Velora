"""Génère les pages simples du site Velora.

Usage (depuis la racine du dépôt) :
    python3 tools/pages.py
    python3 tools/domaine.py https://velora-studio.ch   # à relancer ensuite (liens canoniques)

Pages produites : mentions-legales/, confidentialite/, conditions-generales/, merci/, 404.html.
Les valeurs entre crochets sont à valider : elles s'affichent surlignées sur le site.
Modifier les textes ici plutôt que dans les fichiers HTML produits, qui seraient écrasés.
"""
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent


def av(t):
    """Valeur à valider, surlignée sur le site."""
    return f'<span class="a-valider">{t}</span>'


def page(chemin, base, titre, description, contenu, robots=None, corps_attr=""):
    r = f'\n<meta name="robots" content="{robots}">' if robots else ""
    html = f'''<!doctype html>
<html lang="fr-CH">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titre}</title>
<meta name="description" content="{description}">{r}
<meta name="theme-color" content="#F4F1EA">
<link rel="icon" href="{base}favicon.ico" sizes="32x32">
<link rel="icon" href="{base}assets/img/favicon-32.png" type="image/png">
<link rel="apple-touch-icon" href="{base}apple-touch-icon.png">
<link rel="manifest" href="{base}site.webmanifest">
<link rel="preload" href="{base}assets/fonts/newsreader-latin-opsz-400-500.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{base}assets/fonts/schibsted-grotesk-latin-400-600.woff2" as="font" type="font/woff2" crossorigin>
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
      <p class="pied-liens"><a href="{base}mentions-legales/">Mentions légales</a> · <a href="{base}confidentialite/">Politique de confidentialité</a> · <a href="{base}conditions-generales/">Conditions générales</a></p>
    </div>
    <p class="pied-signature">Seule la <em>caméra</em> bouge.</p>
    <p class="pied-copyright">© 2026 Velora</p>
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
    ("Éditeur", f'Velora, {av("[FORME JURIDIQUE À VALIDER : raison individuelle ou Sàrl]")}, {av("[PRÉNOM NOM]")}, {av("[ADRESSE]")}, {av("[NPA VILLE]")}, Suisse.'),
    ("Contact", f'{av("[E-MAIL]")} · {av("[TÉLÉPHONE]")}'),
    ("IDE et TVA", f'{av("[N° IDE]")} · {av("[STATUT TVA À VALIDER]")}'),
    ("Visuels", "Les visuels marqués « Exemple » sont des réalisations de démonstration, faites sans client."),
    ("Plateformes citées", "ImmoScout24, Homegate, Google, Airbnb, Booking, Instagram, TikTok et YouTube sont des marques de leurs propriétaires. Velora n’est lié à aucune de ces plateformes. Leurs règles peuvent changer sans préavis."),
    ("Crédits", 'Cartes © les contributeurs d’<a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>. Fond de carte de la Suisse romande © OFS, swisstopo. Polices Newsreader et Schibsted Grotesk, licence SIL Open Font License.'),
])

# ---------------------------------------------------------------- Confidentialité
confidentialite = '      <h1>Politique de confidentialité</h1>\n      <p>Cette politique suit la loi fédérale sur la protection des données (nLPD).</p>\n' + sections([
    ("Responsable", f'Velora, {av("[PRÉNOM NOM]")}, {av("[ADRESSE]")}, {av("[E-MAIL]")}.'),
    ("Données collectées", "Celles du formulaire (nom, agence, e-mail, téléphone, lien, message)&nbsp;; pour une commande, les photos, l’adresse du bien et les données de facturation&nbsp;; les journaux techniques de l’hébergeur (adresse IP, date, page consultée)&nbsp;; des statistiques de visite anonymes, décrites ci-dessous."),
    ("Utilisation", "Répondre à votre demande, réaliser et livrer la commande, facturer, et savoir quelles pages sont lues pour améliorer le site. Rien d’autre, et aucune revente."),
    ("Statistiques de visite", [
        "Nous comptons les visites avec un outil installé sur notre propre serveur, sans cookie et sans service tiers. Pour chaque jour, il enregistre seulement des totaux&nbsp;: les pages vues, le nom du site d’où vient le visiteur (par exemple google.com, sans l’adresse de la page), le type d’écran (mobile, tablette ou ordinateur), les clics sur «&nbsp;Commander&nbsp;» et l’envoi du formulaire.",
        "Aucune adresse IP, aucun identifiant et aucun profil ne sont enregistrés&nbsp;: il est impossible de savoir qui a vu quoi. Si votre navigateur envoie le signal «&nbsp;Do Not Track&nbsp;» ou «&nbsp;Global Privacy Control&nbsp;», rien n’est compté.",
    ]),
    ("Cookies", "Aucun cookie, ni de suivi, ni publicitaire, ni de mesure d’audience. C’est pourquoi le site n’affiche pas de bandeau de consentement. Une vidéo YouTube ne se charge que si vous cliquez dessus, depuis youtube-nocookie.com. Google reçoit alors des données de connexion."),
    ("Protection contre les envois abusifs", "Pour limiter le nombre de demandes envoyées depuis une même connexion, le formulaire garde pendant une heure une empreinte chiffrée et irréversible de l’adresse IP. Elle est ensuite effacée."),
    ("Destinataires", f'L’hébergeur du site {av("[INFOMANIAK, SUISSE — À VALIDER]")}&nbsp;; l’outil d’IA qui génère les vidéos {av("[NOM ET PAYS DE TRAITEMENT À VALIDER]")}. Si des photos sont traitées hors de Suisse, cette politique le dira, avec les garanties appliquées.'),
    ("Conservation", f'Demandes sans suite&nbsp;: {av("[DURÉE À VALIDER]")}&nbsp;; photos des commandes&nbsp;: {av("[DURÉE À VALIDER]")}&nbsp;; statistiques de visite&nbsp;: {av("[DURÉE À VALIDER]")}&nbsp;; pièces comptables&nbsp;: 10 ans (obligation légale).'),
    ("Vos droits", f'Accès, rectification, effacement et opposition, sur simple e-mail à {av("[E-MAIL]")}. Vous pouvez aussi vous adresser au Préposé fédéral à la protection des données et à la transparence (PFPDT).'),
    ("Mise à jour", av("[DATE DE PUBLICATION]")),
])

# ---------------------------------------------------------------- Conditions générales
conditions = '''      <h1>Conditions générales</h1>
      <p>Ces conditions s’appliquent à chaque commande passée à Velora et à l’utilisation de ce site.</p>
''' + sections([
    ("1. Le service", [
        "Velora réalise, à partir des photos d’un bien fournies par le client, une vidéo de visite et des rendus 3D. La formule Complet comprend en plus un mini-site dédié au bien et la vidéo aux formats 16:9, 9:16 et 30 secondes.",
        "Velora ne se déplace pas et ne prend aucune photo&nbsp;: le travail repose uniquement sur les photos existantes.",
    ]),
    ("2. Commande", "Le client envoie sa demande par le formulaire du site ou par e-mail. Velora confirme par écrit le prix et le délai. La commande est conclue lorsque le client accepte cette confirmation."),
    ("3. Prix et paiement", [
        f'Essentiel&nbsp;: CHF&nbsp;50.– par bien. Complet&nbsp;: CHF&nbsp;200.– par bien. Plusieurs biens par mois&nbsp;: tarif sur demande. {av("[MENTION TVA À VALIDER : « TVA incluse », « hors TVA » ou « non assujetti à la TVA »]")}',
        f'Paiement par TWINT, virement ou facture QR, {av("[MOMENT DU PAIEMENT À VALIDER : à la commande ou à la livraison]")}. Facture payable dans un délai de {av("[DÉLAI À VALIDER]")}.',
    ]),
    ("4. Photos fournies par le client", "Le client garantit qu’il a le droit d’utiliser les photos qu’il transmet (accord du photographe et du propriétaire du bien, le cas échéant) et qu’elles montrent le bien tel qu’il est. Il répond de toute réclamation d’un tiers à ce sujet."),
    ("5. Réalisation", [
        "Seule la caméra bouge&nbsp;: Velora n’ajoute, n’efface ni n’agrandit rien de ce que montrent les photos. Chaque plan est vérifié par un humain avant la livraison.",
        f'Les rendus 3D suivent le plan et l’aménagement visibles sur les photos. Ce qu’aucune photo ne montre reste neutre. {av("[À VALIDER]")}',
        "Si un numéro de rue ou une plaque est visible sur une photo, Velora le signale au client avant la livraison.",
    ]),
    ("6. Délai et livraison", f'Livraison dans un délai de {av("[DÉLAI À VALIDER]")} après réception de toutes les photos, par lien de téléchargement. Pour plusieurs biens, la date de livraison est fixée à la commande.'),
    ("7. Retouches", f'Le client a droit à {av("[NOMBRE À VALIDER]")} séries de retouches, à demander dans un délai de {av("[DÉLAI À VALIDER]")} après la livraison. Un plan qui ne convient pas est refait ou retiré.'),
    ("8. Droits d’utilisation", f'Une fois la facture payée, le client utilise la vidéo et les rendus 3D comme il le souhaite, sans limite de durée. Velora ne les montre nulle part sans l’accord écrit du client. {av("[À VALIDER : conditions exactes de cession]")}'),
    ("9. Mini-site (formule Complet)", f'Le mini-site est hébergé par Velora pendant {av("[DURÉE À VALIDER]")}. Le client fournit et vérifie les informations qui y figurent (prix, surface, disponibilité, coordonnées du courtier). L’adresse exacte du bien n’y apparaît pas&nbsp;: la carte montre une position approximative.'),
    ("10. Publication", "Le client publie la vidéo sous sa propre responsabilité. Les règles des plateformes (ImmoScout24, Homegate, Google, réseaux sociaux…) peuvent changer sans préavis. Airbnb et Booking n’acceptent pas de vidéo dans l’annonce."),
    ("11. Annulation", f'{av("[CONDITIONS D’ANNULATION À VALIDER : avant le début du travail, après le début du travail]")}'),
    ("12. Responsabilité", "La responsabilité de Velora est limitée au montant de la commande concernée, sauf faute grave ou intentionnelle. Velora ne répond pas des décisions prises par les plateformes de diffusion."),
    ("13. Utilisation du site", "Les textes, visuels et vidéos de ce site sont protégés. Les visuels marqués « Exemple » sont des démonstrations, faites sans client. Velora s’efforce de garder le site accessible, sans pouvoir le garantir en permanence."),
    ("14. Données personnelles", 'Le traitement des données est décrit dans la <a href="../confidentialite/">politique de confidentialité</a>.'),
    ("15. Droit applicable et for", f'Le droit suisse s’applique. Le for est à {av("[VILLE À VALIDER]")}, sous réserve des fors impératifs prévus par la loi.'),
    ("Version", av("[DATE DE PUBLICATION]")),
])

# ---------------------------------------------------------------- Merci et 404
merci = f'''      <h1>Merci.</h1>
      <p>Merci, votre demande est bien arrivée. Nous vous répondons sous {av("[DÉLAI DE RÉPONSE À VALIDER]")}.</p>
      <p class="page-retour"><a class="lien-fleche" href="../">Retour à l’accueil</a></p>'''

introuvable = '''      <h1>Page introuvable.</h1>
      <p>Cette page n’existe pas ou a été déplacée. Vous trouverez les exemples, les tarifs et le formulaire de commande sur la page d’accueil.</p>
      <p class="page-retour"><a class="lien-fleche" href="/">Retour à l’accueil</a></p>'''

if __name__ == "__main__":
    page("mentions-legales/index.html", "../", "Mentions légales · Velora",
         "Mentions légales du site Velora : éditeur, contact, crédits.", mentions)
    page("confidentialite/index.html", "../", "Politique de confidentialité · Velora",
         "Comment Velora traite vos données : formulaire, commandes, statistiques sans cookie, conservation et vos droits (nLPD).", confidentialite)
    page("conditions-generales/index.html", "../", "Conditions générales · Velora",
         "Conditions générales de Velora : commande, prix, paiement, délais, retouches, droits d’utilisation de la vidéo et des rendus 3D.", conditions)
    page("merci/index.html", "../", "Merci · Velora", "Votre demande est bien arrivée.", merci, robots="noindex")
    # 404 : chemins absolus, car la page peut être servie à n'importe quelle adresse.
    page("404.html", "/", "Page introuvable · Velora", "Cette page n’existe pas ou a été déplacée.",
         introuvable, robots="noindex", corps_attr=" data-page-introuvable")
