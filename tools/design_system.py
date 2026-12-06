"""Contenu de la page /design-system/ (non indexée), produite par tools/pages.py.

Toutes les couleurs de la page viennent des variables de assets/css/tokens.css.
Les ratios de contraste sont calculés selon WCAG 2.2 (luminance relative).
"""

L = "../assets/img/logo/"

CONTENU = f'''      <p class="num">Velora · Design system · Page non indexée</p>
      <h1>Design system</h1>
      <p class="ds-intro">L’identité du site en une page&nbsp;: 3 couleurs, 3 polices, des angles droits, des filets de 1&nbsp;px et une échelle d’espacements de 8. Les valeurs sont dans <code>assets/css/tokens.css</code>&nbsp;; aucune autre couleur n’est utilisée dans les feuilles de style.</p>

      <h2 id="ds-couleurs">01 / 07 · Couleurs</h2>
      <div class="ds-proportions" aria-hidden="true"><span class="ds-p-sand">60&nbsp;%</span><span class="ds-p-mocha">30&nbsp;%</span><span class="ds-p-terracotta">10</span></div>
      <ul class="ds-nuances">
        <li><span class="ds-pastille ds-sand"></span><strong>Sable</strong> <code>--sand</code> · #F0E5DB<br>Fond, environ 60&nbsp;%.</li>
        <li><span class="ds-pastille ds-mocha"></span><strong>Mocha</strong> <code>--mocha</code> · #474329<br>Texte, titres, sections foncées, filets, environ 30&nbsp;%.</li>
        <li><span class="ds-pastille ds-terracotta"></span><strong>Terre cuite</strong> <code>--terracotta</code> · #A44A2A<br>Accent, 10&nbsp;% au plus&nbsp;: bouton principal, liens, un mot mis en valeur.</li>
      </ul>
      <p>Un seul ton de texte&nbsp;: mocha sur sable, sable sur mocha. La hiérarchie se fait par la taille et la graisse. Pas de gris, pas de noir, pas de blanc pur, pas d’opacité sur le texte.</p>
      <table class="ds-table">
        <caption class="visuellement-cache">Paires de couleurs utilisées et contraste</caption>
        <thead><tr><th scope="col">Premier plan</th><th scope="col">Fond</th><th scope="col">Contraste</th><th scope="col">Usage</th><th scope="col">Statut</th></tr></thead>
        <tbody>
          <tr><td>Mocha</td><td>Sable</td><td>8.05:1</td><td>Texte courant, titres, filets, contours, focus</td><td>AAA</td></tr>
          <tr><td>Sable</td><td>Mocha</td><td>8.05:1</td><td>Texte et filets des sections foncées, bouton sable</td><td>AAA</td></tr>
          <tr><td>Terre cuite</td><td>Sable</td><td>4.72:1</td><td>Liens, mot mis en valeur, erreurs, valeurs à compléter</td><td>AA</td></tr>
          <tr><td>Sable</td><td>Terre cuite</td><td>4.72:1</td><td>Texte du bouton principal</td><td>AA</td></tr>
          <tr><td>Terre cuite</td><td>Mocha</td><td>1.71:1</td><td>Aucun&nbsp;: ni texte, ni bouton terre cuite sur une section mocha</td><td><strong>Interdit</strong></td></tr>
        </tbody>
      </table>

      <h2 id="ds-polices">02 / 07 · Polices</h2>
      <p>Trois familles libres (licence SIL OFL 1.1), hébergées sur le site avec leur licence dans <code>assets/fonts/</code>.</p>
      <div class="ds-specimen">
        <p class="etiquette">Titres · Anton</p>
        <p class="ds-display">Vos photos deviennent une visite.</p>
        <p>Linéale ultra-condensée et très grasse, en capitales, interlignage 0.88, lettres serrées. Préférée à Big Shoulders Display Black&nbsp;: ses courbes rondes (C, O, S) et ses fûts réguliers sont plus proches de la référence. Taille fluide&nbsp;: <code>clamp(56px, 18vw, 200px)</code> sur mobile, <code>clamp(56px, 14vw, 200px)</code> dès 900&nbsp;px&nbsp;; jamais de débordement à 375&nbsp;px. Un liseré de la couleur du fond détache les accents (É, È) de la ligne du dessus.</p>
      </div>
      <div class="ds-specimen">
        <p class="etiquette">Manuscrite · Herr Von Muellerhoff</p>
        <p class="ds-script" aria-hidden="true">Velora</p>
        <p>Écriture de signature fine et penchée, la plus proche du mot de la référence (comparée à Mrs Saint Delafield, trop ornée, et à Allison, trop ronde). Une fois par écran au plus, en décoration seulement, jamais pour une information&nbsp;: elle est masquée aux lecteurs d’écran.</p>
      </div>
      <div class="ds-specimen">
        <p class="etiquette">Texte · Archivo</p>
        <p class="ds-etiquettes"><span class="etiquette">Lausanne</span> <span class="etiquette">Suisse romande</span> <span class="etiquette">Livré en 24–48&nbsp;h</span></p>
        <p>Linéale grasse pour les étiquettes en capitales (12 à 13&nbsp;px, graisse 700, approche 0.08&nbsp;em) et même famille pour le texte courant&nbsp;: 16&nbsp;px au minimum, interlignage 1.5.</p>
      </div>
      <table class="ds-table">
        <caption class="visuellement-cache">Échelle typographique</caption>
        <thead><tr><th scope="col">Jeton</th><th scope="col">Valeur</th><th scope="col">Usage</th></tr></thead>
        <tbody>
          <tr><td><code>--fs-hero</code></td><td>clamp(56px, 18vw, 160px) · dès 900&nbsp;px&nbsp;: 11.5vw</td><td>Titre géant de l’accueil</td></tr>
          <tr><td><code>--fs-h1</code></td><td>clamp(44px, 8vw, 96px)</td><td>Titre des pages simples, promesse</td></tr>
          <tr><td><code>--fs-h2</code></td><td>clamp(40px, 5.6vw, 80px)</td><td>Titres de section (4.5 fois le texte au plus)</td></tr>
          <tr><td><code>--fs-h3</code></td><td>clamp(24px, 2.2vw, 32px)</td><td>Sous-titres en Anton</td></tr>
          <tr><td><code>--fs-lead</code></td><td>clamp(18px, 1.4vw, 20px)</td><td>Chapeau</td></tr>
          <tr><td><code>--fs-text</code></td><td>18px</td><td>Texte principal des sections</td></tr>
          <tr><td><code>--fs-body</code></td><td>16px</td><td>Texte courant (minimum)</td></tr>
          <tr><td><code>--fs-label</code> · <code>--fs-label-small</code></td><td>13px · 12px</td><td>Étiquettes en capitales</td></tr>
        </tbody>
      </table>

      <h2 id="ds-formes">03 / 07 · Espacements et formes</h2>
      <ul class="ds-espaces">
        <li><span class="ds-barre ds-e1"></span><code>--space-1</code> 8&nbsp;px</li>
        <li><span class="ds-barre ds-e2"></span><code>--space-2</code> 16&nbsp;px</li>
        <li><span class="ds-barre ds-e3"></span><code>--space-3</code> 24&nbsp;px</li>
        <li><span class="ds-barre ds-e4"></span><code>--space-4</code> 40&nbsp;px</li>
        <li><span class="ds-barre ds-e5"></span><code>--space-5</code> 64&nbsp;px</li>
        <li><span class="ds-barre ds-e6"></span><code>--space-6</code> 104&nbsp;px</li>
      </ul>
      <p>Une seule échelle d’espacement, sans autre valeur. Marge verticale de chaque section&nbsp;: <code>--section</code> (64&nbsp;px sur mobile, 104&nbsp;px dès 900&nbsp;px). Entre l’introduction d’une section et son contenu&nbsp;: <code>--bloc</code> (40&nbsp;px, puis 64&nbsp;px). Largeur du contenu&nbsp;: 1200&nbsp;px au plus (<code>--contenu</code>). Blocs de texte&nbsp;: <code>--mesure</code> (30&nbsp;em), soit 60 à 75 caractères par ligne. Images d’une même grille&nbsp;: même ratio.</p>
      <p>Angles droits partout (<code>--radius: 0</code>). Filets de 1&nbsp;px en mocha (<code>--rule</code>), en sable sur les sections mocha. Aucune ombre.</p>

      <h2 id="ds-composants">04 / 07 · Boutons, liens et focus</h2>
      <div class="ds-panneaux">
        <div class="ds-panneau">
          <p class="etiquette">Sur le sable</p>
          <p class="ds-rangee"><a class="btn btn-plein" href="#ds-composants">Bouton principal</a> <a class="btn btn-contour" href="#ds-composants">Bouton secondaire</a></p>
          <p>Un <a href="#ds-composants">lien souligné</a> en terre cuite. Survol du bouton principal&nbsp;: fond mocha, texte sable.</p>
          <p class="ds-rangee"><span class="btn btn-contour ds-focus">Focus clavier</span> <span class="ds-note">contour 2&nbsp;px mocha, décalé de 2&nbsp;px</span></p>
        </div>
        <div class="ds-panneau section-mocha">
          <p class="etiquette">Sur le mocha</p>
          <p class="ds-rangee"><a class="btn btn-plein" href="#ds-composants">Bouton sable</a></p>
          <p>Un <a href="#ds-composants">lien souligné</a> en sable. Jamais de terre cuite ici.</p>
          <p class="ds-rangee"><span class="btn btn-plein ds-focus">Focus clavier</span> <span class="ds-note">contour 2&nbsp;px sable, décalé de 2&nbsp;px</span></p>
        </div>
      </div>

      <h2 id="ds-etiquettes">05 / 07 · Étiquettes et numérotation</h2>
      <p class="ds-rangee"><span class="etiquette">01 / 11</span> <span class="badge-texte">Exemple</span> <span class="statut statut-oui">Oui</span> <span class="statut statut-non">Non</span> <span class="a-valider">[À COMPLÉTER]</span></p>
      <p>Les étiquettes en capitales se placent dans les coins des compositions (Lausanne, Suisse romande, Livré en 24–48&nbsp;h). Chaque section est numérotée discrètement, du type «&nbsp;02 / 11&nbsp;». Les valeurs encore inconnues sont encadrées en pointillés tant qu’elles ne sont pas remplacées.</p>

      <h2 id="ds-logo">06 / 07 · Logo</h2>
      <p>Le contour de maison et le V au trait s’entrecroisent&nbsp;; la pointe du V sort par le bas de la maison. Dessin relevé sur le logo fourni, sans modification. Monochrome&nbsp;: mocha sur sable (version principale) et sable sur mocha. Jamais sur fond noir, jamais déformé&nbsp;; pas de terre cuite (le monochrome reste plus net).</p>
      <div class="ds-logos">
        <figure class="ds-logo"><img src="{L}velora-symbole.svg" width="120" height="137" alt="Symbole Velora, mocha sur sable"><figcaption>Symbole</figcaption></figure>
        <figure class="ds-logo"><img src="{L}velora-horizontal.svg" width="300" height="119" alt="Logo Velora horizontal, mocha sur sable"><figcaption>Horizontal</figcaption></figure>
        <figure class="ds-logo"><img src="{L}velora-vertical.svg" width="140" height="185" alt="Logo Velora vertical, mocha sur sable"><figcaption>Vertical</figcaption></figure>
        <figure class="ds-logo section-mocha"><img src="{L}velora-symbole-sable.svg" width="120" height="137" alt="Symbole Velora, sable sur mocha"><figcaption>Symbole</figcaption></figure>
        <figure class="ds-logo section-mocha"><img src="{L}velora-horizontal-sable.svg" width="300" height="119" alt="Logo Velora horizontal, sable sur mocha"><figcaption>Horizontal</figcaption></figure>
        <figure class="ds-logo section-mocha"><img src="{L}velora-vertical-sable.svg" width="140" height="185" alt="Logo Velora vertical, sable sur mocha"><figcaption>Vertical</figcaption></figure>
      </div>
      <div class="ds-panneaux">
        <div class="ds-panneau">
          <p class="etiquette">Zone de protection</p>
          <div class="ds-protection"><img src="{L}velora-symbole.svg" width="96" height="110" alt="Symbole Velora entouré de sa zone de protection"></div>
          <p>Autour du logo, laisser vide une marge égale au quart de la hauteur du symbole (zone en pointillés).</p>
        </div>
        <div class="ds-panneau">
          <p class="etiquette">Tailles</p>
          <p class="ds-tailles">
            <img src="{L}velora-symbole-petit.svg" width="21" height="24" alt="Symbole à 24 pixels">
            <img src="{L}velora-symbole-petit.svg" width="28" height="32" alt="Symbole à 32 pixels">
            <img src="{L}velora-symbole-petit.svg" width="42" height="48" alt="Symbole à 48 pixels">
            <img src="{L}velora-symbole.svg" width="56" height="64" alt="Symbole à 64 pixels">
            <img src="{L}velora-symbole.svg" width="84" height="96" alt="Symbole à 96 pixels">
          </p>
          <p>Taille minimum du symbole&nbsp;: 24&nbsp;px de haut. De 24 à 63&nbsp;px, version «&nbsp;petit&nbsp;» au trait renforcé (même dessin)&nbsp;; dès 64&nbsp;px, version standard. Fichiers dans <code>assets/img/logo/</code> (générés par <code>tools/logo.py</code>).</p>
        </div>
      </div>

      <h2 id="ds-derives">07 / 07 · Favicon, icônes de l’app et image de partage</h2>
      <div class="ds-derives">
        <figure><img src="../favicon.svg" width="32" height="32" alt="Favicon Velora, 32 pixels"><figcaption>Favicon SVG · 32&nbsp;px (et favicon.ico)</figcaption></figure>
        <figure><img src="../apple-touch-icon.png" width="90" height="90" alt="Icône Apple Velora"><figcaption>Icône Apple · 180&nbsp;px</figcaption></figure>
        <figure><img src="../assets/img/icon-512.png" width="90" height="90" loading="lazy" alt="Icône de l’app Velora"><figcaption>Icône de l’app · 192 et 512&nbsp;px</figcaption></figure>
        <figure><img src="../assets/img/icon-maskable-512.png" width="90" height="90" loading="lazy" alt="Icône de l’app Velora, version à découper"><figcaption>Icône «&nbsp;maskable&nbsp;» · 512&nbsp;px, logo dans les 80&nbsp;% du centre</figcaption></figure>
        <figure class="ds-og"><img src="../assets/img/og-velora.jpg" width="600" height="315" loading="lazy" alt="Image de partage Velora : logo mocha sur fond sable"><figcaption>Image de partage · 1200 × 630, fond sable, logo mocha</figcaption></figure>
      </div>'''
