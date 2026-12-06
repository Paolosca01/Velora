/* Velora — scripts du site (aucune dépendance, aucun cookie). */
(function () {
  "use strict";
  var scriptSite = document.currentScript; // lu tout de suite : n'existe que pendant le premier passage

  /* Textes de l'interface. Pour la version allemande, compléter « de ». */
  var TEXTES = {
    fr: {
      menu: "Menu",
      fermer: "Fermer",
      voirVideo: "Voir la vidéo",
      voirPhoto: "Voir la photo",
      pause: "Pause",
      lire: "Lire",
      pauseLong: "Mettre la vidéo en pause",
      lireLong: "Lire la vidéo",
      envoi: "Envoi en cours…",
      ok: "Merci, votre demande est bien arrivée. Nous vous répondons en moins de 24 h.",
      erreur: "L’envoi n’a pas fonctionné. Réessayez, ou écrivez-nous à contact@velora-studio.ch.",
      erreurCode: "Code d’erreur : ",
      horsLigne: "Vous êtes hors ligne : votre demande n’a pas pu être envoyée. Réessayez une fois connecté.",
      majTexte: "Nouvelle version disponible",
      majBouton: "Mettre à jour",
      majFermer: "Fermer ce message",
      demoContact: "Exemple : sur un vrai mini-site, ce bouton joint directement le courtier.",
      fermerImage: "Fermer",
      precedente: "Image précédente",
      suivante: "Image suivante",
      calcPlus10: "Plus de 10",
      calcPlus4: "Plus de 4",
      calcBase: "Prix de base",
      calcPiece: "{n} pièce en plus",
      calcPieces: "{n} pièces en plus",
      calcNiveau: "{n} niveau en plus",
      calcNiveaux: "{n} niveaux en plus",
      calcExpress: "Express",
      calcDevis: "Sur devis",
      calcChoisir: "Choisir",
      calcDemanderDevis: "Demander un devis",
      calcMessage: "Estimation du calculateur : {formule}, {pieces} pièces, {niveaux} {niveauxMot}{express} → {prix}.",
      niveau: "niveau",
      niveaux: "niveaux",
      formules: { essentiel: "Essentiel", complet: "Complet" }
    },
    de: {}
  };
  var langue = (document.documentElement.lang || "fr").slice(0, 2);

  /* Tarifs (calculateur de la section 07). Modifier ici ET dans le tableau de index.html. */
  var TARIFS = {
    CHF: { essentiel: 50, complet: 200, piece: 10, niveau: 20, express: 20 },
    // Prix en euros, fixes (aucune conversion automatique) : [MONTANTS EN EUROS À COMPLÉTER].
    // Remplacer null par { essentiel: …, complet: …, piece: …, niveau: …, express: … } :
    // le choix CHF / EUR apparaît alors dans le calculateur.
    EUR: null,
    inclus: {
      essentiel: { pieces: 3, niveaux: 1, photos: 15 },
      complet: { pieces: 5, niveaux: 2, photos: 30 }
    },
    maxPieces: 10,
    maxNiveaux: 4,
    // Mention affichée sous les prix, par exemple "TVA incluse". Vide : aucune mention. Assujettissement [À CONFIRMER].
    mentionTVA: ""
  };

  /* Formats : CHF 1'250.– et 1 250 € (espace fine insécable). */
  function groupes(n, separateur) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, separateur); }
  function formaterPrix(montant, devise) {
    var m = Math.round(montant);
    if (devise === "EUR") return groupes(m, "\u202F") + "\u00A0€";
    return "CHF\u00A0" + groupes(m, "'") + ".–";
  }
  function calculerPrix(formule, pieces, niveaux, express, devise) {
    if (pieces === "plus" || niveaux === "plus" || pieces > TARIFS.maxPieces || niveaux > TARIFS.maxNiveaux) return { devis: true };
    var prix = TARIFS[devise] || TARIFS.CHF;
    var inc = TARIFS.inclus[formule];
    var piecesEnPlus = Math.max(0, pieces - inc.pieces);
    var niveauxEnPlus = Math.max(0, niveaux - inc.niveaux);
    var r = {
      devis: false,
      base: prix[formule],
      piecesEnPlus: piecesEnPlus,
      niveauxEnPlus: niveauxEnPlus,
      prixPieces: piecesEnPlus * prix.piece,
      prixNiveaux: niveauxEnPlus * prix.niveau,
      prixExpress: express ? prix.express : 0
    };
    r.total = r.base + r.prixPieces + r.prixNiveaux + r.prixExpress;
    return r;
  }
  function t(cle) {
    var l = TEXTES[langue] || {};
    return l[cle] !== undefined ? l[cle] : TEXTES.fr[cle];
  }

  var mouvementReduit = window.matchMedia("(prefers-reduced-motion: reduce)");
  var tactile = window.matchMedia("(pointer: coarse)");

  /* ---------- Menu mobile ---------- */
  var entete = document.querySelector("[data-entete]");
  var boutonMenu = document.querySelector("[data-menu]");
  var barreMobile = document.querySelector("[data-barre-mobile]");
  // Repli pour Safari < 15.4 (qui ignore :has) : marge du pied de page sous la barre fixe
  if (barreMobile) document.body.classList.add("avec-barre");
  function fermerMenu() {
    if (!entete || !boutonMenu) return;
    entete.classList.remove("ouvert");
    boutonMenu.setAttribute("aria-expanded", "false");
    boutonMenu.textContent = t("menu");
    majBarre();
  }
  if (entete && boutonMenu) {
    boutonMenu.addEventListener("click", function () {
      var ouvert = entete.classList.toggle("ouvert");
      boutonMenu.setAttribute("aria-expanded", String(ouvert));
      boutonMenu.textContent = ouvert ? t("fermer") : t("menu");
      majBarre();
    });
    entete.querySelectorAll(".nav a").forEach(function (a) { a.addEventListener("click", fermerMenu); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && entete.classList.contains("ouvert")) { fermerMenu(); boutonMenu.focus(); }
    });
  }

  /* ---------- Barre fixe mobile : masquée tant que le bouton du haut est visible,
     puis près du formulaire et du pied de page ---------- */
  var zonesVisibles = new Set();
  function majBarre() {
    if (!barreMobile) return;
    var masquer = zonesVisibles.size > 0 || (entete && entete.classList.contains("ouvert"));
    barreMobile.classList.toggle("masquee", masquer);
  }
  if (barreMobile && "IntersectionObserver" in window) {
    var cibles = document.querySelectorAll(".hero .actions, #commander, #contact, .pied, .ms-pied");
    if (document.querySelector(".hero .actions")) barreMobile.classList.add("masquee");
    var ioBarre = new IntersectionObserver(function (entrees) {
      entrees.forEach(function (e) { if (e.isIntersecting) zonesVisibles.add(e.target); else zonesVisibles.delete(e.target); });
      majBarre();
    }, { rootMargin: "0px 0px -10% 0px" });
    cibles.forEach(function (c) { ioBarre.observe(c); });
  }

  /* ---------- Vidéos : chargement différé, lecture muette en boucle, bouton pause ---------- */
  function sourceVideo(v) {
    var largeur = window.innerWidth * (window.devicePixelRatio || 1);
    return (largeur > 1100 && v.dataset.srcHd) ? v.dataset.srcHd : (v.dataset.srcSd || v.dataset.srcHd);
  }
  function boutonPause(v) {
    var fig = v.closest("figure, .video-bloc");
    return fig ? fig.querySelector("[data-pause]") : null;
  }
  function majBouton(v) {
    var b = boutonPause(v);
    if (!b) return;
    var enPause = v.paused;
    b.setAttribute("aria-pressed", String(enPause));
    b.setAttribute("aria-label", enPause ? t("lireLong") : t("pauseLong"));
    var txt = b.querySelector(".comp-pause-texte");
    if (txt) txt.textContent = enPause ? t("lire") : t("pause");
  }
  function charger(v) {
    if (v.dataset.charge) return;
    v.dataset.charge = "1";
    v.muted = true;
    v.defaultMuted = true;
    v.setAttribute("muted", "");
    v.playsInline = true;
    v.src = sourceVideo(v);
    v.load();
  }
  function lire(v) {
    if (v.dataset.pauseUtilisateur || mouvementReduit.matches) { majBouton(v); return; }
    charger(v);
    var p = v.play();
    if (p && p.catch) p.catch(function () { majBouton(v); });
  }
  var videos = Array.prototype.slice.call(document.querySelectorAll("video[data-video]"));
  videos.forEach(function (v) {
    v.addEventListener("play", function () { majBouton(v); });
    v.addEventListener("pause", function () { majBouton(v); });
    var b = boutonPause(v);
    if (b) {
      b.addEventListener("click", function () {
        if (v.paused) {
          delete v.dataset.pauseUtilisateur;
          charger(v);
          var p = v.play();
          if (p && p.catch) p.catch(function () {});
        } else {
          v.dataset.pauseUtilisateur = "1";
          v.pause();
        }
      });
    }
    majBouton(v);
  });
  var immediates = videos.filter(function (v) { return v.dataset.chargement === "immediat"; });
  var differees = videos.filter(function (v) { return v.dataset.chargement === "visible"; });
  function demarrerImmediates() { immediates.forEach(lire); }
  if (document.readyState === "complete") demarrerImmediates();
  else window.addEventListener("load", demarrerImmediates);
  if ("IntersectionObserver" in window) {
    var ioVideo = new IntersectionObserver(function (entrees) {
      entrees.forEach(function (e) {
        var v = e.target;
        if (e.isIntersecting) lire(v);
        else if (!v.paused) v.pause();
      });
    }, { rootMargin: "200px 0px", threshold: 0.15 });
    differees.forEach(function (v) { ioVideo.observe(v); });
  } else {
    differees.forEach(lire);
  }

  /* ---------- Comparateur photo / vidéo ---------- */
  document.querySelectorAll("[data-comparateur]").forEach(function (fig) {
    var curseur = fig.querySelector(".comp-curseur");
    var media = fig.querySelector(".comp-media");
    var bascule = fig.querySelector("[data-bascule]");
    function poser(val, anime) {
      fig.classList.toggle("anime", Boolean(anime));
      fig.style.setProperty("--pos", val + "%");
    }
    if (curseur) {
      curseur.addEventListener("input", function () { poser(curseur.value, false); });
      poser(curseur.value, false);
    }
    var surPhoto = true;
    function majBascule() {
      poser(surPhoto ? 100 : 0, true);
      if (bascule) {
        bascule.textContent = surPhoto ? t("voirVideo") : t("voirPhoto");
        bascule.setAttribute("aria-pressed", String(!surPhoto));
      }
    }
    function basculer() { surPhoto = !surPhoto; majBascule(); }
    function appliquerMode() {
      if (tactile.matches) {
        fig.classList.add("bascule");
        majBascule();
      } else {
        fig.classList.remove("bascule");
        if (curseur) poser(curseur.value, false);
      }
    }
    if (media) media.addEventListener("click", function () { if (tactile.matches) basculer(); });
    if (bascule) bascule.addEventListener("click", basculer);
    if (tactile.addEventListener) tactile.addEventListener("change", appliquerMode);
    appliquerMode();
  });

  /* ---------- Calculateur de prix (section Tarifs) ----------
     On décrit le bien une seule fois ; le prix des deux formules s'affiche côte à côte.
     prix = prix de base + max(0, pièces − pièces comprises) × prix par pièce
            + max(0, niveaux − niveaux compris) × prix par niveau + supplément Express.
     Au-delà de 10 pièces ou de 4 niveaux : « Sur devis » pour les deux. Aucun cookie, rien n'est envoyé. */
  var calc = document.querySelector("[data-calc]");
  if (calc) {
    var FORMULES = ["essentiel", "complet"];
    var selPieces = calc.querySelector("[data-calc-pieces]");
    var selNiveaux = calc.querySelector("[data-calc-niveaux]");
    var caseExpress = calc.querySelector("[data-calc-express]");
    var blocDevise = calc.querySelector("[data-calc-devise]");
    var noteDevis = calc.querySelector("[data-calc-devis]");
    var annonce = calc.querySelector("[data-calc-annonce]");
    var sorties = {}, details = {}, boutons = {};
    FORMULES.forEach(function (f) {
      sorties[f] = calc.querySelector('[data-calc-prix="' + f + '"]');
      details[f] = calc.querySelector('[data-calc-detail="' + f + '"]');
      boutons[f] = calc.querySelector('[data-calc-commander="' + f + '"]');
    });
    var dernierMessage = "";

    var option = function (sel, valeur, texte, choisie) {
      var o = document.createElement("option");
      o.value = valeur; o.textContent = texte; o.selected = choisie;
      sel.appendChild(o);
    };
    for (var p = 1; p <= TARIFS.maxPieces; p += 0.5) option(selPieces, String(p), String(p), p === 3);
    option(selPieces, "plus", t("calcPlus10"), false);
    for (var n = 1; n <= TARIFS.maxNiveaux; n += 1) option(selNiveaux, String(n), String(n), n === 1);
    option(selNiveaux, "plus", t("calcPlus4"), false);
    // Le choix de devise n'apparaît que lorsque les prix en euros sont renseignés.
    if (TARIFS.EUR && blocDevise) blocDevise.hidden = false;

    var remplacer = function (modele, valeurs) {
      return modele.replace(/\{(\w+)\}/g, function (m, cle) { return valeurs[cle] !== undefined ? valeurs[cle] : m; });
    };
    var etat = function () {
      var d = calc.querySelector('input[name="calc-devise"]:checked');
      return {
        pieces: selPieces.value === "plus" ? "plus" : parseFloat(selPieces.value),
        niveaux: selNiveaux.value === "plus" ? "plus" : parseInt(selNiveaux.value, 10),
        express: caseExpress.checked,
        devise: d && TARIFS[d.value] ? d.value : "CHF"
      };
    };
    var ligne = function (liste, texte, montant) {
      var li = document.createElement("li");
      var a = document.createElement("span"); a.textContent = texte;
      var b = document.createElement("span"); b.textContent = montant;
      li.appendChild(a); li.appendChild(b);
      liste.appendChild(li);
    };
    var majCalc = function (annoncer) {
      var e = etat();
      var resume = [];
      var surDevis = false;
      FORMULES.forEach(function (f) {
        var r = calculerPrix(f, e.pieces, e.niveaux, e.express, e.devise);
        var texte = r.devis ? t("calcDevis") : formaterPrix(r.total, e.devise);
        var nom = t("formules")[f];
        surDevis = r.devis;
        // Grand prix : espace normale (« CHF » peut passer à la ligne si le texte est très agrandi).
        var texteGrand = texte.replace(/\u00A0/g, " ");
        if (sorties[f].textContent !== texteGrand) sorties[f].textContent = texteGrand;
        details[f].textContent = "";
        details[f].hidden = r.devis;
        if (!r.devis) {
          ligne(details[f], t("calcBase"), formaterPrix(r.base, e.devise));
          if (r.piecesEnPlus > 0) ligne(details[f], remplacer(t(r.piecesEnPlus >= 2 ? "calcPieces" : "calcPiece"), { n: String(r.piecesEnPlus) }), "+ " + formaterPrix(r.prixPieces, e.devise));
          if (r.niveauxEnPlus > 0) ligne(details[f], remplacer(t(r.niveauxEnPlus >= 2 ? "calcNiveaux" : "calcNiveau"), { n: String(r.niveauxEnPlus) }), "+ " + formaterPrix(r.prixNiveaux, e.devise));
          if (e.express) ligne(details[f], t("calcExpress"), "+ " + formaterPrix(r.prixExpress, e.devise));
        }
        var bouton = boutons[f];
        bouton.querySelector("[data-calc-bouton-texte]").textContent = r.devis ? t("calcDemanderDevis") : t("calcChoisir");
        bouton.dataset.message = remplacer(t("calcMessage"), {
          formule: nom,
          pieces: e.pieces === "plus" ? t("calcPlus10").toLowerCase() : String(e.pieces),
          niveaux: e.niveaux === "plus" ? t("calcPlus4").toLowerCase() : String(e.niveaux),
          niveauxMot: e.niveaux === 1 ? t("niveau") : t("niveaux"),
          express: e.express ? ", Express" : "",
          prix: texte
        });
        resume.push(nom + " : " + texte);
      });
      if (noteDevis) noteDevis.hidden = !surDevis;
      // Lecteurs d'écran : une seule annonce pour les deux prix, seulement après un changement.
      if (annonce && annoncer) annonce.textContent = resume.join(". ") + ".";
      // Repli de :has() (Safari < 15.4) : l'option de devise choisie est marquée par une classe.
      calc.querySelectorAll(".calc-options label").forEach(function (l) {
        var i = l.querySelector("input");
        l.classList.toggle("coche-active", Boolean(i && i.checked));
      });
    };
    calc.addEventListener("change", function () { majCalc(true); });
    calc.addEventListener("submit", function (e) { e.preventDefault(); });
    // « Choisir » : coche la formule dans le formulaire (voir plus bas) et reprend l'estimation
    // dans le message, s'il est vide ou s'il contient encore une estimation précédente.
    FORMULES.forEach(function (f) {
      boutons[f].addEventListener("click", function () {
        var message = document.getElementById("f-message");
        if (message && (message.value === "" || message.value === dernierMessage)) {
          message.value = boutons[f].dataset.message;
          dernierMessage = message.value;
        }
      });
    });
    majCalc(false);
    calc.hidden = false;
  }

  /* ---------- Choix de formule depuis les cartes tarifs et le calculateur ---------- */
  document.querySelectorAll("[data-formule-choix]").forEach(function (lien) {
    lien.addEventListener("click", function () {
      var radio = document.querySelector('input[name="formule"][value="' + lien.dataset.formuleChoix + '"]');
      if (radio) radio.checked = true;
    });
  });

  /* ---------- Formulaire ---------- */
  var form = document.querySelector("[data-formulaire]");
  if (form) {
    form.noValidate = true; // la validation native reste active si ce script ne se charge pas
    var statut = form.querySelector("[data-statut]");
    var bouton = form.querySelector('button[type="submit"]');
    var reEmail = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

    function erreurChamp(input, visible) {
      var msg = document.getElementById(input.id + "-erreur");
      input.setAttribute("aria-invalid", visible ? "true" : "false");
      if (msg) msg.hidden = !visible;
    }
    function verifierChamp(el) {
      var v = el.value.trim();
      var ok = el.name === "email" ? reEmail.test(v) : v.length >= 2;
      erreurChamp(el, !ok);
      return ok;
    }
    function valider() {
      var nom = form.elements.nom, email = form.elements.email;
      var okNom = verifierChamp(nom);
      var okEmail = verifierChamp(email);
      if (!okNom) { nom.focus(); return false; }
      if (!okEmail) { email.focus(); return false; }
      return true;
    }
    // Une fois signalé, un champ est revérifié quand on le quitte, sans déplacer le curseur.
    ["nom", "email"].forEach(function (n) {
      var el = form.elements[n];
      el.addEventListener("blur", function () {
        if (el.getAttribute("aria-invalid") === "true") verifierChamp(el);
      });
    });
    function afficher(type, morceaux) {
      statut.hidden = false;
      statut.className = "formulaire-statut champ-large " + type;
      statut.textContent = "";
      if (typeof morceaux === "string") { statut.textContent = morceaux; return; }
      morceaux.forEach(function (m, i) {
        if (i === 1) { var s = document.createElement("span"); s.className = "a-valider"; s.textContent = m; statut.appendChild(s); }
        else statut.appendChild(document.createTextNode(m));
      });
    }
    // Envoi à Netlify Forms, comme dans sa documentation : POST sur « / », données encodées comme un formulaire
    // classique (pas en JSON), avec form-name. Le service worker laisse passer tous les envois (voir sw.js).
    // Netlify accepte la demande en répondant 200, ou par une redirection vers la page de remerciement :
    // cette redirection n'est pas suivie (redirect: "manual"), car elle peut pointer vers une autre adresse
    // du site (domaine principal) que le navigateur refuserait ; on ouvre nous-mêmes la page /merci/.
    // Refus de Netlify (formulaire non détecté : 404…) : message d'erreur avec le code, les champs restent remplis.
    // Hors ligne : message clair, rien n'est perdu.
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!valider()) return;
      if (navigator.onLine === false) { afficher("erreur", t("horsLigne")); statut.focus(); return; }
      bouton.disabled = true;
      afficher("", t("envoi"));
      var donnees = new URLSearchParams(new FormData(form));
      donnees.set("form-name", form.getAttribute("name"));
      fetch("/", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: donnees.toString(),
        redirect: "manual"
      }).then(function (r) {
        if (r.ok || r.type === "opaqueredirect") {
          afficher("ok", t("ok"));
          form.reset();
          window.location.assign(form.getAttribute("action") || "/merci/");
        } else {
          afficher("erreur", t("erreur") + " " + t("erreurCode") + r.status + ".");
        }
      }).catch(function () {
        afficher("erreur", navigator.onLine === false ? t("horsLigne") : t("erreur"));
      }).then(function () {
        bouton.disabled = false;
        statut.focus();
      });
    });
  }

  /* ---------- Mini-site : lecteur de la visite ---------- */
  document.querySelectorAll("[data-visite]").forEach(function (bloc) {
    var v = bloc.querySelector("video");
    var bouton = bloc.querySelector("[data-visite-lire]");
    if (!v || !bouton) return;
    bouton.addEventListener("click", function () {
      if (!v.dataset.charge) {
        v.dataset.charge = "1";
        v.src = v.dataset.src;
      }
      v.controls = true;
      bloc.classList.add("en-lecture");
      var p = v.play();
      if (p && p.catch) p.catch(function () {});
      v.focus();
    });
  });

  /* ---------- Mini-site : galerie ---------- */
  var dialogue = document.querySelector("[data-galerie-dialogue]");
  // Safari < 15.4 n'a pas <dialog> : la galerie s'ouvre alors en couche fixe (voir site.css, .galerie-ouverte).
  if (dialogue) {
    var modale = typeof dialogue.showModal === "function";
    var vignettes = Array.prototype.slice.call(document.querySelectorAll("[data-galerie-index]"));
    var grandeImage = dialogue.querySelector("img");
    var source = dialogue.querySelector("source");
    var legende = dialogue.querySelector("figcaption");
    var boutonFermer = dialogue.querySelector("[data-galerie-fermer]");
    var index = 0;
    var ouvertPar = null;
    function montrer(i) {
      index = (i + vignettes.length) % vignettes.length;
      var v = vignettes[index];
      if (source) source.srcset = v.dataset.grandeAvif;
      grandeImage.src = v.dataset.grande;
      grandeImage.alt = v.querySelector("img").alt;
      legende.textContent = v.dataset.legende + " · " + (index + 1) + " / " + vignettes.length;
    }
    function ouvrir(i, declencheur) {
      montrer(i);
      if (modale) { dialogue.showModal(); return; }
      ouvertPar = declencheur;
      dialogue.setAttribute("open", "");
      document.body.classList.add("galerie-ouverte");
      boutonFermer.focus();
    }
    function fermer() {
      if (modale) { dialogue.close(); return; }
      dialogue.removeAttribute("open");
      document.body.classList.remove("galerie-ouverte");
      if (ouvertPar) ouvertPar.focus();
    }
    vignettes.forEach(function (v, i) {
      v.addEventListener("click", function () { ouvrir(i, v); });
    });
    document.querySelectorAll("[data-galerie-ouvrir]").forEach(function (b) {
      b.addEventListener("click", function () { ouvrir(0, b); });
    });
    boutonFermer.addEventListener("click", fermer);
    dialogue.querySelector("[data-galerie-prec]").addEventListener("click", function () { montrer(index - 1); });
    dialogue.querySelector("[data-galerie-suiv]").addEventListener("click", function () { montrer(index + 1); });
    dialogue.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") montrer(index - 1);
      if (e.key === "ArrowRight") montrer(index + 1);
      if (!modale && (e.key === "Escape" || e.key === "Esc")) fermer();
    });
    dialogue.addEventListener("click", function (e) { if (e.target === dialogue) fermer(); });
  }

  /* ---------- Mention TVA sous les prix (vide tant que l'assujettissement n'est pas confirmé) ---------- */
  document.querySelectorAll("[data-mention-tva]").forEach(function (el) { el.textContent = TARIFS.mentionTVA; });

  /* ---------- App installable (PWA) : service worker, mise à jour, installation ----------
     Aucune notification, aucune donnée collectée : le service worker garde seulement une copie
     technique des pages et fichiers du site (voir sw.js). Ne fonctionne qu'en https (ou sur localhost). */
  var racineSite = null;
  try { racineSite = scriptSite ? new URL("../../", scriptSite.src) : null; } catch (e) { racineSite = null; }
  var miseAJourDemandee = false;

  function proposerMiseAJour(travailleur) {
    if (!travailleur || document.querySelector("[data-maj]")) return;
    var bandeau = document.createElement("div");
    bandeau.className = "maj";
    bandeau.setAttribute("data-maj", "");
    bandeau.setAttribute("role", "status");
    var texte = document.createElement("p");
    texte.textContent = t("majTexte");
    var bouton = document.createElement("button");
    bouton.type = "button";
    bouton.className = "maj-bouton";
    bouton.textContent = t("majBouton");
    var fermer = document.createElement("button");
    fermer.type = "button";
    fermer.className = "maj-fermer";
    fermer.setAttribute("aria-label", t("majFermer"));
    fermer.textContent = "×";
    bouton.addEventListener("click", function () {
      miseAJourDemandee = true;
      bouton.disabled = true;
      travailleur.postMessage({ type: "MISE_A_JOUR" });
      // Si la nouvelle version était déjà active (autre onglet), on recharge simplement.
      setTimeout(function () { location.reload(); }, 3000);
    });
    fermer.addEventListener("click", function () { bandeau.remove(); });
    bandeau.appendChild(texte);
    bandeau.appendChild(bouton);
    bandeau.appendChild(fermer);
    document.body.appendChild(bandeau);
  }

  if ("serviceWorker" in navigator && racineSite && /^https?:$/.test(location.protocol)) {
    var rechargement = false;
    navigator.serviceWorker.addEventListener("controllerchange", function () {
      // Première installation : rien à recharger. Mise à jour demandée : on recharge une seule fois.
      if (miseAJourDemandee && !rechargement) { rechargement = true; location.reload(); }
    });
    window.addEventListener("load", function () {
      navigator.serviceWorker.register(new URL("sw.js", racineSite).href, { scope: racineSite.pathname }).then(function (reg) {
        if (reg.waiting && navigator.serviceWorker.controller) proposerMiseAJour(reg.waiting);
        reg.addEventListener("updatefound", function () {
          var nouveau = reg.installing;
          if (!nouveau) return;
          nouveau.addEventListener("statechange", function () {
            if (nouveau.state === "installed" && navigator.serviceWorker.controller) proposerMiseAJour(nouveau);
          });
        });
        // App restée ouverte : on vérifie au plus toutes les 30 minutes, quand on y revient.
        var derniereVerification = Date.now();
        document.addEventListener("visibilitychange", function () {
          if (document.visibilityState !== "visible" || Date.now() - derniereVerification < 30 * 60 * 1000) return;
          derniereVerification = Date.now();
          reg.update().catch(function () {});
        });
      }).catch(function () { /* sans service worker, le site fonctionne normalement */ });
    });
  }

  // Bouton « Installer l'app » : invite native (Android, Chrome, Edge), instructions sur iPhone,
  // sinon lien vers la page /app/. Masqué quand l'app est déjà installée.
  var racineDoc = document.documentElement;
  var modeApp = window.matchMedia("(display-mode: standalone)");
  function majModeApp() {
    racineDoc.classList.toggle("app-installee", modeApp.matches || window.navigator.standalone === true);
  }
  majModeApp();
  if (modeApp.addEventListener) modeApp.addEventListener("change", majModeApp);
  var ios = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  var inviteInstallation = null;
  window.addEventListener("beforeinstallprompt", function (e) {
    e.preventDefault(); // pas de bannière automatique : seulement le bouton discret
    inviteInstallation = e;
    racineDoc.classList.add("installation-possible");
  });
  window.addEventListener("appinstalled", function () {
    inviteInstallation = null;
    racineDoc.classList.remove("installation-possible");
    racineDoc.classList.add("app-installee");
  });
  document.querySelectorAll("[data-installer-bouton]").forEach(function (b) {
    b.addEventListener("click", function (e) {
      var bloc = b.closest("[data-installer]");
      var aide = bloc ? bloc.querySelector("[data-installer-aide]") : null;
      if (inviteInstallation) {
        e.preventDefault();
        var invite = inviteInstallation;
        inviteInstallation = null; // une invite ne sert qu'une fois ; le navigateur en propose une autre plus tard
        racineDoc.classList.remove("installation-possible");
        invite.prompt();
      } else if (ios && aide) {
        e.preventDefault();
        aide.hidden = false;
      }
    });
  });

  /* ---------- Page hors ligne ---------- */
  document.querySelectorAll("[data-recharger]").forEach(function (b) {
    b.addEventListener("click", function () { location.reload(); });
  });
  if ("caches" in window) {
    document.querySelectorAll("[data-si-en-cache]").forEach(function (el) {
      var cible = new URL(el.getAttribute("data-si-en-cache"), location.href).href;
      caches.match(cible, { ignoreSearch: true }).then(function (r) { if (!r) el.hidden = true; }).catch(function () {});
    });
  }

  /* ---------- Mini-site : boutons de contact de démonstration ---------- */
  var noteContact = document.querySelector("[data-contact-note]");
  document.querySelectorAll("[data-contact-demo]").forEach(function (b) {
    b.addEventListener("click", function () {
      if (noteContact) { noteContact.hidden = false; noteContact.textContent = t("demoContact"); }
    });
  });
})();
