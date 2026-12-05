<?php
/**
 * Velora — réception du formulaire « Commander la vidéo de votre bien ».
 * Envoie la demande par e-mail, sans service tiers. Prévu pour un hébergement PHP (ex. Infomaniak).
 *
 * À CONFIGURER avant la mise en ligne :
 *   VELORA_DESTINATAIRE : l'adresse qui reçoit les demandes.
 *   VELORA_EXPEDITEUR   : une adresse du domaine du site (ex. site@votre-domaine.ch), sinon les e-mails
 *                         risquent d'être classés comme indésirables.
 */
const VELORA_DESTINATAIRE = '';
const VELORA_EXPEDITEUR = '';

const FORMULES = [
    'essentiel' => 'Essentiel, CHF 50.–',
    'complet'   => 'Complet, CHF 200.–',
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

if ($nom === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
    repondre(false, 422, $veutJson);
}
if (VELORA_DESTINATAIRE === '' || VELORA_EXPEDITEUR === '') {
    error_log('Velora contact.php : destinataire ou expéditeur non configuré.');
    repondre(false, 500, $veutJson);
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
