# Étape 2 — App Store et Google Play : plan (rien n’est commencé)

Sources vérifiées le 6.12.2026 : aide Google Play Console, documentation Chrome (Trusted Web Activity), règles de l’App Store et pages du programme Apple Developer. Les montants de développement sont des **ordres de grandeur**, pas des devis.

## 1. Android : publier la PWA sur Google Play

- **Principe** : l’app de l’étape 1 est « emballée » dans une app Android de type *Trusted Web Activity* (TWA). Chrome affiche velora-studio.ch en plein écran, sans barre d’adresse. Le contenu reste celui du site : une mise à jour du site met l’app à jour, sans republier.
- **Outils** : PWABuilder (site web, fonctionne depuis Windows, génère le paquet Android à partir de l’adresse du site) ou Bubblewrap (outil en ligne de commande de Google).
- **Lien de confiance** : un fichier `/.well-known/assetlinks.json` sur le site, avec l’empreinte de la clé de signature donnée par la Play Console. Sans lui, la barre d’adresse reste visible. À vérifier : que Netlify publie bien ce dossier dont le nom commence par un point (sinon, une ligne dans `_redirects`).
- **Compte développeur** : **25 USD, une seule fois**. Identité vérifiée (nom légal, adresse, téléphone). Compte d’organisation : numéro D-U-N-S obligatoire.
- **Nouveau compte personnel** (créé après le 13.11.2023) : **test fermé obligatoire avec au moins 12 testeurs inscrits pendant 14 jours sans interruption**, puis demande d’accès en production, examinée par Google. La règle vise les comptes personnels, pas les comptes d’organisation.
- **À remplir** : fiche Play (captures, description), lien vers la politique de confidentialité, formulaire « Sécurité des données » (le formulaire de contact transmet nom, e-mail, téléphone), classification du contenu.
- **Délai et coût** : 1 à 2 jours de travail, puis environ 3 semaines (14 jours de test, examen). 25 USD.
- **Risque** : faible. Google peut refuser une app jugée trop pauvre ; Velora a un vrai usage (calculateur, commande).

## 2. iPhone : l’App Store

- **Règle 4.2** : l’app doit offrir des fonctions, du contenu et une interface qui vont « au-delà d’un site web reconditionné » ; 4.2.2 : pas d’app qui soit surtout du marketing ou une collection de liens. Un simple emballage du site serait très probablement refusé.
- **Fonctions natives qui auraient un sens pour Velora** :
  1. Commande guidée : photos choisies dans la galerie ou prises avec l’appareil photo, formule, pièces et niveaux, prix, envoi.
  2. Suivi de la commande : reçue, en cours, livrée.
  3. Réception des vidéos et plans 3D dans l’app : lecture, partage, téléchargement.
  4. Notification « votre vidéo est prête ».
- **Ce que cela implique** :
  - Un **serveur** et une base de données. Le site actuel est statique : rien de tel n’existe aujourd’hui.
  - Des **comptes clients**, et la **suppression du compte depuis l’app** (règle 5.1.1(v), obligatoire dès qu’on peut créer un compte).
  - Le **stockage des photos des clients** : de préférence en Suisse (par ex. Infomaniak), accès protégé, suppression 90 jours après la livraison comme annoncé ; politique de confidentialité, registre des traitements et contrats de sous-traitance à mettre à jour (nLPD). Le transfert des photos à Higgsfield (États-Unis) reste un point juridique ouvert.
  - Les **étiquettes de confidentialité de l’App Store** : déclarer chaque donnée collectée (nom, e-mail, photos, identifiants…) ; URL de la politique de confidentialité obligatoire.
  - Les **notifications** : service d’Apple (et de Google pour Android), consentement, déclaration.
  - Le **compte Apple Developer** : **99 USD par an** (prix en francs affiché à l’inscription). Individuel : carte de crédit à votre nom. Organisation : numéro D-U-N-S.
  - **Sans Mac** (vous êtes sur Windows) : l’outil d’Apple (Xcode) n’existe que sur Mac. Solutions : compilation dans le cloud (par ex. Expo EAS Build avec React Native, Codemagic) ou location d’un Mac à distance. Il faut tout de même un vrai iPhone pour tester (TestFlight). Prix et conditions de ces services à vérifier au moment du choix.
- **Coûts et délais (ordres de grandeur)** : une app iPhone + Android (un seul code) avec serveur et espace client, c’est plusieurs semaines à quelques mois de travail ; sous-traité en Suisse, plutôt des dizaines de milliers de francs. Ensuite : hébergement du serveur et des photos (quelques dizaines de francs par mois), 99 USD par an chez Apple, mises à jour à chaque nouvelle version d’iOS et d’Android, et un examen d’Apple à chaque version.
- **Risques** : refus d’Apple si les fonctions natives sont jugées faibles ; responsabilité accrue sur les photos et les données des clients ; maintenance et support dans la durée.

## 3. Ma recommandation honnête

1. **Maintenant** : rester sur l’app installable de l’étape 1. Coût nul, elle s’installe déjà sur iPhone et Android.
2. **Si des clients la demandent sur Google Play** : la TWA. Peu cher (25 USD, 1 à 2 jours), mais avec un compte personnel il faut réunir 12 testeurs pendant 14 jours. Si Velora devient une Sàrl, un compte d’organisation évite ce test (il faut alors un numéro D-U-N-S).
3. **App Store** : pas avant d’avoir un vrai besoin de commande avec photos et suivi, par exemple plusieurs commandes par semaine. Commencer alors par cette fonction sur le site (espace client web) : elle servira de base à l’app et se teste sans passer par Apple.

Rien ne démarre sans votre « go ».
