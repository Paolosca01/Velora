/* Velora — scripts du site (aucune dépendance, aucun cookie). */
(function () {
  "use strict";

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
      ok: ["Merci, votre demande est bien arrivée. Nous vous répondons sous ", "[DÉLAI DE RÉPONSE À VALIDER]", "."],
      erreur: ["L’envoi n’a pas fonctionné. Réessayez, ou écrivez-nous à ", "[E-MAIL]", "."],
      limite: ["Plusieurs demandes sont déjà parties depuis cette connexion. Réessayez dans une heure, ou écrivez-nous à ", "[E-MAIL]", "."],
      demoContact: "Exemple : sur un vrai mini-site, ce bouton joint directement le courtier.",
      fermerImage: "Fermer",
      precedente: "Image précédente",
      suivante: "Image suivante",
      statsExclure: "Ne plus compter mes visites sur cet appareil",
      statsInclure: "Compter à nouveau mes visites sur cet appareil"
    },
    de: {}
  };
  var langue = (document.documentElement.lang || "fr").slice(0, 2);
  function t(cle) {
    var l = TEXTES[langue] || {};
    return l[cle] !== undefined ? l[cle] : TEXTES.fr[cle];
  }

  /* ---------- Statistiques de visite : sans cookie, sans identifiant, sans service tiers ----------
     Envoie à stats.php la page vue, le nom du site d'origine et le type d'écran. Rien n'est envoyé
     si le navigateur demande à ne pas être suivi (Do Not Track, Global Privacy Control),
     ni sur l'appareil du propriétaire s'il l'a exclu depuis le tableau de bord. */
  var scriptSite = document.currentScript;
  var racineSite = null;
  try { racineSite = scriptSite ? new URL("../../", scriptSite.src) : null; } catch (e) { racineSite = null; }
  var cleExclusion = "velora-sans-statistiques";
  function statsExclues() {
    try { if (window.localStorage.getItem(cleExclusion) === "1") return true; } catch (e) { /* stockage indisponible */ }
    return navigator.doNotTrack === "1" || window.doNotTrack === "1" || navigator.globalPrivacyControl === true;
  }
  function mesurer(evenement) {
    if (!racineSite || !/^https?:$/.test(location.protocol) || statsExclues()) return;
    var chemin = location.pathname;
    if (chemin.indexOf(racineSite.pathname) === 0) chemin = "/" + chemin.slice(racineSite.pathname.length);
    var origine = "";
    try { if (document.referrer) { var r = new URL(document.referrer); if (r.host !== location.host) origine = r.hostname; } } catch (e) { origine = ""; }
    var largeur = window.innerWidth;
    var donnees = JSON.stringify({
      p: chemin,
      r: origine,
      n: document.referrer && origine === "" ? 0 : 1,
      e: evenement || "",
      l: largeur < 760 ? "m" : (largeur < 1100 ? "t" : "d")
    });
    var url = new URL("stats.php", racineSite).href;
    try {
      if (navigator.sendBeacon && navigator.sendBeacon(url, new Blob([donnees], { type: "text/plain" }))) return;
      fetch(url, { method: "POST", body: donnees, keepalive: true, headers: { "Content-Type": "text/plain" } }).catch(function () {});
    } catch (e) { /* la mesure ne doit jamais gêner la visite */ }
  }

  var mouvementReduit = window.matchMedia("(prefers-reduced-motion: reduce)");
  var tactile = window.matchMedia("(pointer: coarse)");

  /* ---------- Menu mobile ---------- */
  var entete = document.querySelector("[data-entete]");
  var boutonMenu = document.querySelector("[data-menu]");
  var barreMobile = document.querySelector("[data-barre-mobile]");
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

  /* ---------- Choix de formule depuis la fiche tarifs ---------- */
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
    var horodatage = form.querySelector("[data-horodatage]");
    if (horodatage) horodatage.value = String(Date.now());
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
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!valider()) return;
      bouton.disabled = true;
      afficher("", t("envoi"));
      fetch(form.action, {
        method: "POST",
        body: new FormData(form),
        headers: { "Accept": "application/json" }
      }).then(function (r) {
        return r.json().catch(function () { return { ok: false }; }).then(function (data) {
          return { ok: r.ok && data.ok, statut: r.status };
        });
      }).then(function (reponse) {
        if (reponse.ok) {
          afficher("ok", t("ok"));
          mesurer("demande");
          form.reset();
          if (horodatage) horodatage.value = String(Date.now());
        } else {
          afficher("erreur", reponse.statut === 429 ? t("limite") : t("erreur"));
        }
      }).catch(function () {
        afficher("erreur", t("erreur"));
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
  if (dialogue && typeof dialogue.showModal === "function") {
    var vignettes = Array.prototype.slice.call(document.querySelectorAll("[data-galerie-index]"));
    var grandeImage = dialogue.querySelector("img");
    var source = dialogue.querySelector("source");
    var legende = dialogue.querySelector("figcaption");
    var index = 0;
    function montrer(i) {
      index = (i + vignettes.length) % vignettes.length;
      var v = vignettes[index];
      if (source) source.srcset = v.dataset.grandeAvif;
      grandeImage.src = v.dataset.grande;
      grandeImage.alt = v.querySelector("img").alt;
      legende.textContent = v.dataset.legende + " · " + (index + 1) + " / " + vignettes.length;
    }
    vignettes.forEach(function (v, i) {
      v.addEventListener("click", function () { montrer(i); dialogue.showModal(); });
    });
    document.querySelectorAll("[data-galerie-ouvrir]").forEach(function (b) {
      b.addEventListener("click", function () { montrer(0); dialogue.showModal(); });
    });
    dialogue.querySelector("[data-galerie-fermer]").addEventListener("click", function () { dialogue.close(); });
    dialogue.querySelector("[data-galerie-prec]").addEventListener("click", function () { montrer(index - 1); });
    dialogue.querySelector("[data-galerie-suiv]").addEventListener("click", function () { montrer(index + 1); });
    dialogue.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") montrer(index - 1);
      if (e.key === "ArrowRight") montrer(index + 1);
    });
    dialogue.addEventListener("click", function (e) { if (e.target === dialogue) dialogue.close(); });
  }

  /* ---------- Statistiques : page vue, page introuvable, clics sur « Commander » ---------- */
  mesurer(document.body.hasAttribute("data-page-introuvable") ? "404" : "");
  document.addEventListener("click", function (e) {
    var lien = e.target.closest ? e.target.closest('a[href$="#commander"]') : null;
    if (lien) mesurer("clic-commander");
  });
  var boutonExclusion = document.querySelector("[data-stats-exclusion]");
  if (boutonExclusion) {
    var majExclusion = function () {
      var exclu = false;
      try { exclu = window.localStorage.getItem(cleExclusion) === "1"; } catch (e) { exclu = false; }
      boutonExclusion.textContent = exclu ? t("statsInclure") : t("statsExclure");
      boutonExclusion.setAttribute("aria-pressed", String(exclu));
    };
    boutonExclusion.addEventListener("click", function () {
      try {
        if (window.localStorage.getItem(cleExclusion) === "1") window.localStorage.removeItem(cleExclusion);
        else window.localStorage.setItem(cleExclusion, "1");
      } catch (e) { /* stockage indisponible */ }
      majExclusion();
    });
    majExclusion();
  }

  /* ---------- Mini-site : boutons de contact de démonstration ---------- */
  var noteContact = document.querySelector("[data-contact-note]");
  document.querySelectorAll("[data-contact-demo]").forEach(function (b) {
    b.addEventListener("click", function () {
      if (noteContact) { noteContact.hidden = false; noteContact.textContent = t("demoContact"); }
    });
  });
})();
