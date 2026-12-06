# Mise en ligne de l’étape 1 et tests sur téléphone

## 1. Mettre en ligne (Netlify)

1. Télécharger `velora-netlify.zip`, clic droit → **Extraire tout**. On obtient un dossier `velora-netlify`.
2. Netlify → votre site → **Deploys** → glisser le dossier `velora-netlify` (pas le .zip) dans la zone de dépôt en bas de la page.
3. **Forms** → **Enable form detection** (une seule fois), puis glisser **à nouveau** le même dossier : la détection ne s’applique qu’aux déploiements suivants.
4. **Forms** → **Submission notifications** → e-mail : votre adresse de réception. Si ce n’est pas l’e-mail de votre compte Netlify, cliquez sur **Confirm** dans l’e-mail que Netlify y envoie.
5. Envoyer une demande de test depuis le site : la page « Merci » s’affiche. Vérifier qu’elle arrive dans **Forms** et par e-mail (sinon, regarder dans **Spam submissions**), puis la supprimer.
   - Si le site affiche « L’envoi n’a pas fonctionné… Code d’erreur : 404 » : Netlify n’a pas détecté le formulaire. Dans **Forms**, le formulaire « commande » doit figurer dans la liste ; sinon, vérifier que la détection est activée puis glisser **à nouveau** le dossier (republier un ancien déploiement ne suffit pas).

Chaque mise en ligne consomme 15 crédits sur les 300 du plan Free : regrouper les modifications.

## 2. iPhone (Safari)

- [ ] velora-studio.ch s’ouvre en HTTPS (cadenas).
- [ ] Pied de page → **Installer l’app** : les instructions « Partager → Sur l’écran d’accueil » s’affichent.
- [ ] Partager → **Sur l’écran d’accueil** → **Ajouter** : l’icône Velora (maison et V, fond sable) apparaît, avec le nom « Velora ».
- [ ] L’app s’ouvre en plein écran, sans barre Safari ; rien n’est caché sous l’encoche ni sous la barre du bas (bouton « Commander une vidéo » compris).
- [ ] Le bouton « Installer l’app » n’apparaît plus dans l’app ; la page /app/ indique « vous utilisez déjà l’app ».
- [ ] Calculateur (les deux prix s’affichent côte à côte) : 3 pièces, 1 niveau → Essentiel CHF 50.–, Complet CHF 200.– ; 4.5 pièces, 2 niveaux → 85.– et 200.– ; 6.5 pièces, 3 niveaux + Express → 145.– et 255.– ; plus de 10 pièces ou plus de 4 niveaux → « Sur devis » pour les deux.
- [ ] Téléphone en mode sombre : le site reste clair (sable et mocha), rien n’est inversé.
- [ ] Texte agrandi au maximum (réglage du téléphone, ou bouton « aA » de Safari) : rien ne sort de l’écran, les deux prix du calculateur s’empilent.
- [ ] Le zoom à deux doigts fonctionne.
- [ ] Mode Avion, puis rouvrir l’app : l’accueil et le calculateur fonctionnent ; une page jamais ouverte affiche « Vous êtes hors ligne » ; l’envoi du formulaire affiche le message hors ligne.
- [ ] Hors mode Avion : envoyer une demande de test : la page « Merci » s’affiche et la demande arrive par e-mail.

## 3. Android (Chrome)

- [ ] velora-studio.ch s’ouvre en HTTPS.
- [ ] Pied de page → **Installer l’app** : la fenêtre d’installation de Chrome s’ouvre (sinon : menu ⋮ → **Installer l’application**).
- [ ] L’icône Velora apparaît avec les applications, sans bord blanc ni logo coupé.
- [ ] Appui long sur l’icône : raccourcis **Calculer mon prix** et **Demander une démo**, qui ouvrent le calculateur et le formulaire.
- [ ] L’app s’ouvre en plein écran, barre d’état couleur sable.
- [ ] Mêmes tests que sur iPhone : calculateur, mode sombre, texte agrandi, zoom, mode Avion, envoi d’une demande de test.
- [ ] Samsung Internet : mêmes tests (son mode sombre ne doit pas assombrir le site).

## 4. Mise à jour (lors du prochain déploiement)

- [ ] Après avoir glissé une nouvelle version, rouvrir l’app (déjà installée) : le bandeau « Nouvelle version disponible — Mettre à jour » apparaît (parfois seulement à la deuxième ouverture). Toucher **Mettre à jour** : la page se recharge.
