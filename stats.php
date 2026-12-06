<?php
/**
 * Velora — mesure d'audience interne, sans cookie et sans donnée personnelle.
 *
 * Reçoit depuis assets/js/site.js : la page (p), le nom du site d'origine (r), une nouvelle visite (n),
 * un événement (e : demande, clic-commander, 404) et le type d'écran (l : m, t, d).
 * N'enregistre que des totaux par jour, dans donnees/statistiques/AAAA-MM.json, gardés STATS_MOIS_CONSERVES mois
 * (durée annoncée dans la politique de confidentialité).
 * Aucune adresse IP, aucun identifiant, aucun cookie. Lecture : statistiques/ (protégé par mot de passe).
 */
date_default_timezone_set('Europe/Zurich');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');

const STATS_DOSSIER = __DIR__ . '/donnees/statistiques';
const STATS_EVENEMENTS = ['demande', 'clic-commander', '404'];
const STATS_ECRANS = ['m', 't', 'd'];
const STATS_MAX_CLES = 300; // par jour et par rubrique, contre le remplissage abusif
const STATS_MOIS_CONSERVES = 24;

function fin(int $code = 204): void
{
    http_response_code($code);
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    fin(405);
}

// Robots, aperçus de liens et outils d'audit : non comptés.
$agent = $_SERVER['HTTP_USER_AGENT'] ?? '';
if ($agent === '' || preg_match('/bot|crawl|spider|slurp|preview|headless|lighthouse|pagespeed|facebookexternalhit|whatsapp|curl|wget|python|java\//i', $agent)) {
    fin();
}
// Envois depuis le site lui-même uniquement.
$origine = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origine !== '' && $origine !== 'null' && strcasecmp((string) parse_url($origine, PHP_URL_HOST), (string) parse_url('//' . ($_SERVER['HTTP_HOST'] ?? ''), PHP_URL_HOST)) !== 0) {
    fin();
}

$brut = file_get_contents('php://input', false, null, 0, 2000);
$d = json_decode((string) $brut, true);
if (!is_array($d)) {
    fin();
}

// Page : chemin simple, sans paramètres.
$page = is_string($d['p'] ?? null) ? strtolower(substr($d['p'], 0, 200)) : '';
$page = preg_replace('#index\.html$#', '', $page);
if ($page === '' || $page[0] !== '/' || !preg_match('#^/[a-z0-9/_.\-]*$#', $page)) {
    $page = '/(autre)';
}
// Site d'origine : nom de domaine seul.
$source = is_string($d['r'] ?? null) ? strtolower(substr($d['r'], 0, 100)) : '';
$source = preg_replace('/^www\./', '', $source);
if ($source !== '' && !preg_match('/^[a-z0-9.\-]+\.[a-z]{2,}$/', $source)) {
    $source = '(autre)';
}
$evenement = in_array($d['e'] ?? '', STATS_EVENEMENTS, true) ? $d['e'] : '';
$ecran = in_array($d['l'] ?? '', STATS_ECRANS, true) ? $d['l'] : 'd';
$nouvelle = ($d['n'] ?? 0) === 1;

if (!is_dir(STATS_DOSSIER) && !mkdir(STATS_DOSSIER, 0750, true) && !is_dir(STATS_DOSSIER)) {
    fin(500);
}
$protection = dirname(STATS_DOSSIER) . '/.htaccess';
if (!is_file($protection)) {
    file_put_contents($protection, "Require all denied\n");
}

$fichier = STATS_DOSSIER . '/' . date('Y-m') . '.json';
$jour = date('Y-m-d');
// Premier enregistrement du mois : suppression des mois plus anciens que la durée de conservation.
if (!is_file($fichier)) {
    $limite = date('Y-m', strtotime('first day of -' . STATS_MOIS_CONSERVES . ' months'));
    foreach (glob(STATS_DOSSIER . '/*.json') ?: [] as $ancien) {
        $mois = basename($ancien, '.json');
        if (preg_match('/^\d{4}-\d{2}$/', $mois) && strcmp($mois, $limite) < 0) {
            @unlink($ancien);
        }
    }
}
$f = fopen($fichier, 'c+');
if (!$f) {
    fin(500);
}
flock($f, LOCK_EX);
$contenu = stream_get_contents($f);
$donnees = $contenu ? json_decode($contenu, true) : [];
if (!is_array($donnees)) {
    $donnees = [];
}
$j = $donnees[$jour] ?? ['vues' => 0, 'visites' => 0, 'pages' => [], 'sources' => [], 'ecrans' => [], 'evenements' => []];

function ajoute(array &$tableau, string $cle): void
{
    if (isset($tableau[$cle]) || count($tableau) < STATS_MAX_CLES) {
        $tableau[$cle] = ($tableau[$cle] ?? 0) + 1;
    }
}

if ($evenement === '') {
    $j['vues']++;
    ajoute($j['pages'], $page);
    ajoute($j['ecrans'], $ecran);
    if ($nouvelle) {
        $j['visites']++;
        ajoute($j['sources'], $source === '' ? '(accès direct)' : $source);
    }
} else {
    $j['evenements'][$evenement] = $j['evenements'][$evenement] ?? [];
    ajoute($j['evenements'][$evenement], $page);
}
$donnees[$jour] = $j;

ftruncate($f, 0);
rewind($f);
fwrite($f, json_encode($donnees, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
fflush($f);
flock($f, LOCK_UN);
fclose($f);
fin();
