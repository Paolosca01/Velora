<?php
/**
 * Velora — tableau de bord des statistiques de visite (privé).
 *
 * À CONFIGURER avant la mise en ligne : choisir un mot de passe, puis coller son empreinte ci-dessous.
 *   php -r 'echo password_hash("votre-mot-de-passe", PASSWORD_DEFAULT), "\n";'
 * Identifiant : STATS_UTILISATEUR. Tant que l'empreinte est vide, le tableau de bord reste fermé.
 */
const STATS_UTILISATEUR = 'velora';
const STATS_MOT_DE_PASSE_HASH = '';

date_default_timezone_set('Europe/Zurich');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');
header('Content-Type: text/html; charset=utf-8');

const STATS_DOSSIER = __DIR__ . '/../donnees/statistiques';

function e($v): string
{
    return htmlspecialchars((string) $v, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function nombre(int $n): string
{
    return number_format($n, 0, '.', "'"); // format suisse : 1'250
}

function pageHtml(string $titre, string $corps): void
{
    echo '<!doctype html>
<html lang="fr-CH">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>' . e($titre) . ' · Velora</title>
<meta name="robots" content="noindex, nofollow">
<link rel="icon" href="../favicon.ico" sizes="32x32">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../assets/css/tokens.css?v=4">
<link rel="stylesheet" href="../assets/css/site.css?v=4">
<script src="../assets/js/site.js?v=4" defer></script>
</head>
<body class="stats">
<main id="contenu" class="page-simple">
  <div class="wrap">
' . $corps . '
  </div>
</main>
</body>
</html>
';
    exit;
}

// ---------- Accès ----------
if (STATS_MOT_DE_PASSE_HASH === '') {
    http_response_code(503);
    pageHtml('Statistiques', '<h1>Statistiques</h1><p>Le tableau de bord n’est pas encore configuré. Renseignez le mot de passe en haut du fichier <code>statistiques/index.php</code> (voir README.md).</p>');
}

$utilisateur = $_SERVER['PHP_AUTH_USER'] ?? null;
$motDePasse = $_SERVER['PHP_AUTH_PW'] ?? null;
if ($utilisateur === null) {
    $entete = $_SERVER['HTTP_AUTHORIZATION'] ?? $_SERVER['REDIRECT_HTTP_AUTHORIZATION'] ?? '';
    if (stripos($entete, 'basic ') === 0) {
        $decode = base64_decode(substr($entete, 6), true);
        if ($decode !== false && strpos($decode, ':') !== false) {
            [$utilisateur, $motDePasse] = explode(':', $decode, 2);
        }
    }
}
$autorise = is_string($utilisateur) && is_string($motDePasse)
    && hash_equals(STATS_UTILISATEUR, $utilisateur)
    && password_verify($motDePasse, STATS_MOT_DE_PASSE_HASH);
if (!$autorise) {
    if ($utilisateur !== null) {
        sleep(2); // freine les essais répétés
    }
    header('WWW-Authenticate: Basic realm="Statistiques Velora", charset="UTF-8"');
    http_response_code(401);
    pageHtml('Accès refusé', '<h1>Accès réservé</h1><p>Identifiant ou mot de passe requis.</p><p class="page-retour"><a class="lien-fleche" href="../">Retour au site</a></p>');
}

// ---------- Lecture des données ----------
$periodes = [7 => '7 jours', 30 => '30 jours', 90 => '3 mois', 365 => '12 mois'];
$jours = (int) ($_GET['jours'] ?? 30);
if (!isset($periodes[$jours])) {
    $jours = 30;
}
$aujourdhui = new DateTimeImmutable('today');
$debut = $aujourdhui->modify('-' . ($jours - 1) . ' days');

$total = ['vues' => 0, 'visites' => 0];
$pages = $sources = $ecrans = $introuvables = $demandesPar = [];
$demandes = $clics = 0;
$parJour = [];
$parMois = [];

for ($m = $debut->modify('first day of this month'); $m <= $aujourdhui; $m = $m->modify('+1 month')) {
    $fichier = STATS_DOSSIER . '/' . $m->format('Y-m') . '.json';
    if (!is_file($fichier)) {
        continue;
    }
    $mois = json_decode((string) file_get_contents($fichier), true);
    if (!is_array($mois)) {
        continue;
    }
    foreach ($mois as $jour => $d) {
        if ($jour < $debut->format('Y-m-d') || $jour > $aujourdhui->format('Y-m-d') || !is_array($d)) {
            continue;
        }
        $vues = (int) ($d['vues'] ?? 0);
        $visites = (int) ($d['visites'] ?? 0);
        $total['vues'] += $vues;
        $total['visites'] += $visites;
        $parJour[$jour] = ['vues' => $vues, 'visites' => $visites, 'demandes' => array_sum($d['evenements']['demande'] ?? [])];
        $cleMois = substr($jour, 0, 7);
        $parMois[$cleMois] = $parMois[$cleMois] ?? ['vues' => 0, 'visites' => 0, 'demandes' => 0];
        $parMois[$cleMois]['vues'] += $vues;
        $parMois[$cleMois]['visites'] += $visites;
        $parMois[$cleMois]['demandes'] += $parJour[$jour]['demandes'];
        foreach ($d['pages'] ?? [] as $cle => $n) {
            $pages[$cle] = ($pages[$cle] ?? 0) + (int) $n;
        }
        foreach ($d['sources'] ?? [] as $cle => $n) {
            $sources[$cle] = ($sources[$cle] ?? 0) + (int) $n;
        }
        foreach ($d['ecrans'] ?? [] as $cle => $n) {
            $ecrans[$cle] = ($ecrans[$cle] ?? 0) + (int) $n;
        }
        foreach ($d['evenements']['demande'] ?? [] as $cle => $n) {
            $demandes += (int) $n;
            $demandesPar[$cle] = ($demandesPar[$cle] ?? 0) + (int) $n;
        }
        foreach ($d['evenements']['clic-commander'] ?? [] as $n) {
            $clics += (int) $n;
        }
        foreach ($d['evenements']['404'] ?? [] as $cle => $n) {
            $introuvables[$cle] = ($introuvables[$cle] ?? 0) + (int) $n;
        }
    }
}
arsort($pages);
arsort($sources);
arsort($introuvables);

function tableau(string $titre, array $lignes, string $colonne, string $vide, int $max = 20): string
{
    $h = '<h2>' . e($titre) . '</h2>';
    if (!$lignes) {
        return $h . '<p>' . e($vide) . '</p>';
    }
    $h .= '<table class="stats-table"><thead><tr><th scope="col">' . e($colonne) . '</th><th scope="col">Nombre</th></tr></thead><tbody>';
    foreach (array_slice($lignes, 0, $max, true) as $cle => $n) {
        $h .= '<tr><th scope="row">' . e($cle) . '</th><td>' . nombre((int) $n) . '</td></tr>';
    }
    return $h . '</tbody></table>';
}

$nomsEcrans = ['m' => 'Mobile', 't' => 'Tablette', 'd' => 'Ordinateur'];
$ecransLisibles = [];
foreach ($nomsEcrans as $cle => $nom) {
    if (!empty($ecrans[$cle])) {
        $ecransLisibles[$nom] = $ecrans[$cle];
    }
}
$taux = $total['visites'] > 0 ? number_format(100 * $demandes / $total['visites'], 1, '.', "'") . ' %' : '—';

// ---------- Affichage ----------
$nav = '<p class="stats-periodes">';
foreach ($periodes as $n => $nom) {
    $nav .= $n === $jours
        ? '<strong aria-current="page">' . e($nom) . '</strong> '
        : '<a href="?jours=' . $n . '">' . e($nom) . '</a> ';
}
$nav .= '</p>';

$corps = '<h1>Statistiques de visite</h1>' . $nav
    . '<p>Du ' . e($debut->format('j.n.Y')) . ' au ' . e($aujourdhui->format('j.n.Y')) . '.</p>'
    . '<dl class="stats-resume">'
    . '<div><dt>Visites</dt><dd>' . nombre($total['visites']) . '</dd></div>'
    . '<div><dt>Pages vues</dt><dd>' . nombre($total['vues']) . '</dd></div>'
    . '<div><dt>Clics « Commander »</dt><dd>' . nombre($clics) . '</dd></div>'
    . '<div><dt>Demandes envoyées</dt><dd>' . nombre($demandes) . '</dd></div>'
    . '<div><dt>Visites → demande</dt><dd>' . e($taux) . '</dd></div>'
    . '</dl>';

$corps .= '<h2>' . ($jours <= 31 ? 'Par jour' : 'Par mois') . '</h2><table class="stats-table"><thead><tr><th scope="col">' . ($jours <= 31 ? 'Jour' : 'Mois') . '</th><th scope="col">Visites</th><th scope="col">Pages vues</th><th scope="col">Demandes</th></tr></thead><tbody>';
if ($jours <= 31) {
    for ($j = $aujourdhui; $j >= $debut; $j = $j->modify('-1 day')) {
        $l = $parJour[$j->format('Y-m-d')] ?? ['vues' => 0, 'visites' => 0, 'demandes' => 0];
        $corps .= '<tr><th scope="row">' . e($j->format('j.n.Y')) . '</th><td>' . nombre($l['visites']) . '</td><td>' . nombre($l['vues']) . '</td><td>' . nombre($l['demandes']) . '</td></tr>';
    }
} else {
    krsort($parMois);
    foreach ($parMois as $mois => $l) {
        [$a, $mm] = explode('-', $mois);
        $corps .= '<tr><th scope="row">' . e((int) $mm . '.' . $a) . '</th><td>' . nombre($l['visites']) . '</td><td>' . nombre($l['vues']) . '</td><td>' . nombre($l['demandes']) . '</td></tr>';
    }
    if (!$parMois) {
        $corps .= '<tr><td colspan="4">Aucune donnée pour cette période.</td></tr>';
    }
}
$corps .= '</tbody></table>';

$corps .= tableau('Pages les plus vues', $pages, 'Page', 'Aucune page vue pour cette période.')
    . tableau('D’où viennent les visites', $sources, 'Site d’origine', 'Aucune visite pour cette période.')
    . tableau('Écrans', $ecransLisibles, 'Type', 'Aucune donnée.')
    . tableau('Demandes envoyées depuis', $demandesPar, 'Page', 'Aucune demande pour cette période.')
    . tableau('Pages introuvables (liens cassés)', $introuvables, 'Adresse demandée', 'Aucune page introuvable : aucun lien cassé signalé.');

$corps .= '<h2>Vos propres visites</h2><p>Pour ne pas fausser les chiffres, excluez chaque appareil que vous utilisez (ordinateur, téléphone). Le réglage reste dans ce navigateur.</p>'
    . '<p><button type="button" class="btn btn-contour" data-stats-exclusion aria-pressed="false">Ne plus compter mes visites sur cet appareil</button></p>'
    . '<p class="note">Sans cookie ni adresse IP : une « visite » est une arrivée sur le site depuis l’extérieur (moteur de recherche, lien, accès direct). Les robots et les navigateurs qui demandent à ne pas être suivis ne sont pas comptés.</p>'
    . '<p class="page-retour"><a class="lien-fleche" href="../">Retour au site</a></p>';

pageHtml('Statistiques', $corps);
