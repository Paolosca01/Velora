<?php
/**
 * Velora — réception du formulaire « Commander la vidéo de votre bien ».
 * Envoie la demande par e-mail, sans service tiers. Prévu pour un hébergement PHP (ex. Infomaniak).
 *
 * À CONFIGURER avant la mise en ligne (aucun mot de passe ici : seulement deux adresses e-mail) :
 *   VELORA_DESTINATAIRE : l'adresse qui reçoit les demandes.
 *   VELORA_EXPEDITEUR   : une adresse du domaine du site (ex. site@velora-studio.ch), créée chez l'hébergeur,
 *                         sinon les e-mails risquent d'être classés comme indésirables.
 * Tant qu'une valeur contient « À COMPLÉTER », le formulaire répond par un message d'erreur.
 */
const VELORA_DESTINATAIRE = '[E-MAIL DE RÉCEPTION À COMPLÉTER]';
const VELORA_EXPEDITEUR = '[ADRESSE D’ENVOI DU DOMAINE À COMPLÉTER]';

// Anti-spam : au plus ENVOIS_PAR_HEURE demandes par connexion, et ENVOIS_MAX_HEURE au total.
const ENVOIS_PAR_HEURE = 5;
const ENVOIS_MAX_HEURE = 40;
const LIENS_MAX = 6; // un message avec plus de liens est traité comme indésirable
const DOSSIER_DONNEES = __DIR__ . '/donnees';

const FORMULES = [
    'essentiel' => 'Essentiel, dès CHF 50.–',
    'complet'   => 'Complet, dès CHF 200.–',
    'plusieurs' => 'Plusieurs biens par mois',
    'indecis'   => 'Je ne sais pas encore',
];

$veutJson = stripos($_SERVER['HTTP_ACCEPT'] ?? '', 'application/json') !== false;

function repondre(bool $ok, int $code, bool $json): void
{
    http_response_code($code);
    if ($json) {
        header('Content-Type: application/json; charset=utf-8');
        header('Cache-Control: no-store');
        echo json_encode(['ok' => $ok]);
    } else {
        // Sans JavaScript : redirection vers une page de confirmation ou retour au formulaire.
        header('Location: ' . ($ok ? 'merci/' : './#commander'), true, 303);
    }
    exit;
}

function champ(string $nom, int $max): string
{
    $v = isset($_POST[$nom]) && is_string($_POST[$nom]) ? trim($_POST[$nom]) : '';
    $v = str_replace("\0", '', $v);
    return mb_substr($v, 0, $max);
}

function uneLigne(string $v): string
{
    return trim(preg_replace('/[\r\n\t]+/', ' ', $v));
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    repondre(false, 405, $veutJson);
}

// Anti-spam sans captcha : champ piège invisible et délai minimal de remplissage.
$piege = champ('site_web', 200);
$horodatage = champ('t', 20);
$tropRapide = ctype_digit($horodatage) && (time() * 1000 - (int) $horodatage) < 3000;
if ($piege !== '' || $tropRapide) {
    repondre(true, 200, $veutJson); // On ne signale rien au robot.
}

$nom       = uneLigne(champ('nom', 120));
$agence    = uneLigne(champ('agence', 120));
$email     = uneLigne(champ('email', 160));
$telephone = uneLigne(champ('telephone', 40));
$lien      = uneLigne(champ('lien', 500));
$formule   = champ('formule', 20);
$message   = champ('message', 4000);

if ($nom === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || mb_strlen($nom) < 2) {
    repondre(false, 422, $veutJson);
}
if (!filter_var(VELORA_DESTINATAIRE, FILTER_VALIDATE_EMAIL) || !filter_var(VELORA_EXPEDITEUR, FILTER_VALIDATE_EMAIL)) {
    error_log('Velora contact.php : destinataire ou expéditeur non configuré.');
    repondre(false, 500, $veutJson);
}

// Message rempli de liens : typique des robots. On ne signale rien.
if (preg_match_all('#(https?://|www\.)#i', $message . ' ' . $nom . ' ' . $agence) > LIENS_MAX) {
    repondre(true, 200, $veutJson);
}

/**
 * Limite d'envois. L'adresse IP n'est jamais stockée : seulement une empreinte HMAC avec une clé
 * secrète propre au site, gardée une heure. Renvoie false si la limite est atteinte.
 */
function limiteEnvois(): bool
{
    if (!is_dir(DOSSIER_DONNEES) && !mkdir(DOSSIER_DONNEES, 0750, true) && !is_dir(DOSSIER_DONNEES)) {
        return true; // en cas de problème de stockage, on ne bloque pas les vraies demandes
    }
    if (!is_file(DOSSIER_DONNEES . '/.htaccess')) {
        file_put_contents(DOSSIER_DONNEES . '/.htaccess', "Require all denied\n");
    }
    $fichierCle = DOSSIER_DONNEES . '/cle-anti-spam.txt';
    if (!is_file($fichierCle)) {
        file_put_contents($fichierCle, bin2hex(random_bytes(32)), LOCK_EX);
    }
    $cle = trim((string) file_get_contents($fichierCle));
    $empreinte = substr(hash_hmac('sha256', $_SERVER['REMOTE_ADDR'] ?? '', $cle), 0, 32);

    $f = fopen(DOSSIER_DONNEES . '/envois.json', 'c+');
    if (!$f) {
        return true;
    }
    flock($f, LOCK_EX);
    $envois = json_decode((string) stream_get_contents($f), true);
    $envois = is_array($envois) ? $envois : [];
    $maintenant = time();
    $total = 0;
    foreach ($envois as $k => $liste) {
        $envois[$k] = array_values(array_filter((array) $liste, fn($t) => is_int($t) && $t > $maintenant - 3600));
        if (!$envois[$k]) {
            unset($envois[$k]);
        } else {
            $total += count($envois[$k]);
        }
    }
    $autorise = count($envois[$empreinte] ?? []) < ENVOIS_PAR_HEURE && $total < ENVOIS_MAX_HEURE;
    if ($autorise) {
        $envois[$empreinte][] = $maintenant;
    }
    ftruncate($f, 0);
    rewind($f);
    fwrite($f, json_encode($envois));
    fflush($f);
    flock($f, LOCK_UN);
    fclose($f);
    return $autorise;
}

if (!limiteEnvois()) {
    repondre(false, 429, $veutJson);
}

$libelleFormule = FORMULES[$formule] ?? 'Non précisée';
$corps = "Nouvelle demande depuis le site Velora\n\n"
    . "Nom : {$nom}\n"
    . 'Agence : ' . ($agence !== '' ? $agence : '—') . "\n"
    . "E-mail : {$email}\n"
    . 'Téléphone : ' . ($telephone !== '' ? $telephone : '—') . "\n"
    . 'Lien de l’annonce ou des photos : ' . ($lien !== '' ? $lien : '—') . "\n"
    . "Formule souhaitée : {$libelleFormule}\n\n"
    . "Message :\n" . ($message !== '' ? $message : '—') . "\n";

$sujet = '=?UTF-8?B?' . base64_encode('Demande Velora : ' . $nom) . '?=';
$entetes = [
    'From' => 'Velora <' . VELORA_EXPEDITEUR . '>',
    'Reply-To' => $email,
    'MIME-Version' => '1.0',
    'Content-Type' => 'text/plain; charset=UTF-8',
    'Content-Transfer-Encoding' => '8bit',
];

$envoye = mail(VELORA_DESTINATAIRE, $sujet, $corps, $entetes, '-f' . VELORA_EXPEDITEUR);
repondre($envoye, $envoye ? 200 : 500, $veutJson);
