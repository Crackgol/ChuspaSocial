<?php
// This file is part of Moodle - https://moodle.org/
//
// Moodle is free software: you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation, either version 3 of the License, or
// (at your option) any later version.
//
// Moodle is distributed in the hope that it will be useful,
// but WITHOUT ANY WARRANTY; without even the implied warranty of
// MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
// GNU General Public License for more details.
//
// You should have received a copy of the GNU General Public License
// along with Moodle.  If not, see <https://www.gnu.org/licenses/>.

/**
 * Script CLI que genera datos de prueba para local_chuspasocial.
 *
 * Crea de forma idempotente cursos, cuentas, publicaciones, comentarios,
 * reacciones y anuncios de marketplace usando los servicios del plugin.
 *
 * @package    local_chuspasocial
 * @copyright  2026 sis-inf
 * @license    https://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 */

define('CLI_SCRIPT', true);

// El script puede vivir en el repositorio o dentro de local/chuspasocial/scripts.
// phpcs:disable moodle.Files.MoodleInternal.MoodleInternalGlobalState
if (PHP_SAPI !== 'cli' || isset($_SERVER['REMOTE_ADDR'])) {
    http_response_code(403);
    exit(1);
}

define('LOCAL_CHUSPASOCIAL_SEED_PREFIX', '[seed-chuspasocial]');
define('LOCAL_CHUSPASOCIAL_SEED_PASSWORD', 'ChuspaSeed2026!');
define('LOCAL_CHUSPASOCIAL_SEED_COMPONENT', 'local_chuspasocial');
define('LOCAL_CHUSPASOCIAL_SEED_ITEMTYPE', 'local_chuspasocial_post');

/**
 * Muestra la ayuda del script.
 *
 * No depende de Moodle para que `--help` funcione fuera de una instalacion.
 *
 * @return void
 */
function local_chuspasocial_seed_print_help(): void {
    fwrite(STDOUT, "Genera datos de prueba idempotentes para el plugin ChuspaSocial.

Crea 2 cursos, 1 docente, 3 estudiantes matriculados, 30 publicaciones con
tags, comentarios, reacciones y 15 anuncios de marketplace. Usar solamente
en sitios de desarrollo: los registros se crean de verdad.

Uso:
  php scripts/seed_datos_prueba_moodle.php [--help]

Opciones:
  -h, --help    Muestra esta ayuda.

Contrasena de las cuentas de prueba: " . LOCAL_CHUSPASOCIAL_SEED_PASSWORD . "\n");
}

foreach ($argv as $argumento) {
    if ($argumento === '-h' || $argumento === '--help') {
        local_chuspasocial_seed_print_help();
        exit(0);
    }
}

$configcandidates = [
    __DIR__ . '/../../moodle/config.php',
    __DIR__ . '/../../../config.php',
    getcwd() . '/config.php',
];
$configfile = null;
foreach ($configcandidates as $candidate) {
    if (is_readable($candidate)) {
        $configfile = $candidate;
        break;
    }
}

if ($configfile === null) {
    fwrite(STDERR, "ERROR: No se encontro el archivo config.php de Moodle.\n");
    fwrite(STDERR, "Ejecuta el script desde ChuspaSocial con Moodle en la carpeta hermana.\n");
    exit(1);
}

require($configfile);
// phpcs:enable moodle.Files.MoodleInternal.MoodleInternalGlobalState

require_once($CFG->libdir . '/clilib.php');
require_once($CFG->dirroot . '/user/lib.php');
require_once($CFG->dirroot . '/course/lib.php');

use local_chuspasocial\local\comment_service;
use local_chuspasocial\local\listing_service;
use local_chuspasocial\local\post_service;
use local_chuspasocial\local\reaction_service;

/**
 * Devuelve un usuario existente o lo crea si no existe.
 *
 * @param string $username Nombre de usuario.
 * @param string $firstname Nombre.
 * @param string $lastname Apellido.
 * @param string $email Correo electronico.
 * @return stdClass Registro del usuario.
 */
function local_chuspasocial_seed_get_user(
    string $username,
    string $firstname,
    string $lastname,
    string $email
): stdClass {
    global $DB, $CFG;

    $user = $DB->get_record('user', ['username' => $username, 'deleted' => 0]);
    if ($user) {
        return $user;
    }

    $newuser = (object) [
        'username' => $username,
        'password' => LOCAL_CHUSPASOCIAL_SEED_PASSWORD,
        'firstname' => $firstname,
        'lastname' => $lastname,
        'email' => $email,
        'auth' => 'manual',
        'confirmed' => 1,
        'mnethostid' => $CFG->mnet_localhost_id,
        'lang' => 'es',
        'city' => 'La Paz',
        'country' => 'BO',
        'timezone' => '99',
    ];

    $userid = user_create_user($newuser, true, false);

    return $DB->get_record('user', ['id' => $userid], '*', MUST_EXIST);
}

/**
 * Devuelve un curso existente o lo crea si no existe.
 *
 * @param string $idnumber Numero de identificacion del curso.
 * @param string $shortname Nombre corto.
 * @param string $fullname Nombre completo.
 * @param string $summary Resumen del curso.
 * @return stdClass Registro del curso.
 */
function local_chuspasocial_seed_get_course(
    string $idnumber,
    string $shortname,
    string $fullname,
    string $summary
): stdClass {
    global $DB;

    $course = $DB->get_record('course', ['idnumber' => $idnumber]);
    if (!$course) {
        $course = $DB->get_record('course', ['shortname' => $shortname]);
    }

    if ($course) {
        return $course;
    }

    return create_course((object) [
        'fullname' => $fullname,
        'shortname' => $shortname,
        'idnumber' => $idnumber,
        'category' => core_course_category::get_default()->id,
        'summary' => $summary,
        'summaryformat' => FORMAT_HTML,
        'format' => 'topics',
        'visible' => 1,
        'lang' => 'es',
    ]);
}

/**
 * Matricula un usuario en un curso con el rol indicado.
 *
 * @param stdClass $course Curso.
 * @param stdClass $user Usuario.
 * @param string $roleshortname Nombre corto del rol.
 * @return void
 */
function local_chuspasocial_seed_enrol(stdClass $course, stdClass $user, string $roleshortname): void {
    global $DB;

    $roleid = (int) $DB->get_field('role', 'id', ['shortname' => $roleshortname], MUST_EXIST);
    $plugin = enrol_get_plugin('manual');

    if (!$plugin || !enrol_is_enabled('manual')) {
        cli_error('La matriculacion manual no esta habilitada en este sitio.');
    }

    $plugin->add_instance($course);

    if (!enrol_try_internal_enrol((int) $course->id, (int) $user->id, $roleid)) {
        cli_error("No se pudo matricular a {$user->username} en el curso {$course->shortname}.");
    }
}

/**
 * Establece el usuario actual para usar las capacidades de los servicios.
 *
 * @param stdClass $user Usuario.
 * @return void
 */
function local_chuspasocial_seed_use_user(stdClass $user): void {
    \core\session\manager::set_user($user);
}

/**
 * Comprueba si una publicacion ya tiene exactamente las etiquetas indicadas.
 *
 * @param int $postid ID de la publicacion.
 * @param array $expected Etiquetas esperadas.
 * @return bool true si las etiquetas coinciden.
 */
function local_chuspasocial_seed_tags_match(int $postid, array $expected): bool {
    $current = array_values(\core_tag_tag::get_item_tags_array(
        LOCAL_CHUSPASOCIAL_SEED_COMPONENT,
        LOCAL_CHUSPASOCIAL_SEED_ITEMTYPE,
        $postid
    ));

    sort($current);
    sort($expected);

    return $current === $expected;
}

/**
 * Muestra el resumen final con las cuentas y los datos creados.
 *
 * @param stdClass $coursea Primer curso.
 * @param stdClass $courseb Segundo curso.
 * @param array $users Cuentas de prueba.
 * @param array $stats Contadores de datos creados.
 * @return void
 */
function local_chuspasocial_seed_print_summary(
    stdClass $coursea,
    stdClass $courseb,
    array $users,
    array $stats
): void {
    cli_writeln('');
    cli_writeln('=== Resumen de datos de prueba ===');
    cli_writeln('Contrasena de todas las cuentas: ' . LOCAL_CHUSPASOCIAL_SEED_PASSWORD);
    cli_writeln('');
    cli_writeln('Cursos:');
    cli_writeln("  - {$coursea->fullname} (id {$coursea->id}, shortname {$coursea->shortname})");
    cli_writeln("  - {$courseb->fullname} (id {$courseb->id}, shortname {$courseb->shortname})");
    cli_writeln('');
    cli_writeln('Cuentas de prueba:');
    cli_writeln("  - Docente: {$users['docente']->username} (editingteacher en ambos cursos)");
    cli_writeln("  - Estudiante 1: {$users['estudiante1']->username} (student en el curso A)");
    cli_writeln("  - Estudiante 2: {$users['estudiante2']->username} (student en el curso B)");
    cli_writeln("  - Estudiante 3: {$users['estudiante3']->username} (student en ambos cursos)");
    cli_writeln('');
    cli_writeln('Datos generados:');
    cli_writeln(
        "  - Publicaciones: {$stats['poststotal']} " .
        "(nuevas: {$stats['postscreated']}, existentes: {$stats['postsexisting']})"
    );
    cli_writeln(
        "  - Comentarios: {$stats['commentstotal']} " .
        "(nuevos: {$stats['commentscreated']}, existentes: {$stats['commentsexisting']})"
    );
    cli_writeln(
        "  - Reacciones: {$stats['reactionstotal']} " .
        "(nuevas: {$stats['reactionscreated']}, existentes: {$stats['reactionsexisting']})"
    );
    cli_writeln(
        "  - Anuncios de marketplace: {$stats['listingstotal']} " .
        "(nuevos: {$stats['listingscreated']}, existentes: {$stats['listingsexisting']})"
    );
    cli_writeln('');
}

[$options, $unrecognized] = cli_get_params(
    [
        'help' => false,
    ],
    [
        'h' => 'help',
    ]
);

if ($unrecognized) {
    $unrecognized = implode("\n  ", $unrecognized);
    cli_error(get_string('cliunknowoption', 'admin', $unrecognized));
}

if ($options['help']) {
    local_chuspasocial_seed_print_help();
    exit(0);
}

$admin = get_admin();
if (!$admin) {
    cli_error('No se encontro un usuario administrador en este sitio.');
}
local_chuspasocial_seed_use_user($admin);

cli_writeln('Generando datos de prueba para local_chuspasocial...');

$users = [
    'docente' => local_chuspasocial_seed_get_user(
        'chuspasocial_seed_docente',
        'Docente',
        'Semilla',
        'docente.semilla@example.com'
    ),
    'estudiante1' => local_chuspasocial_seed_get_user(
        'chuspasocial_seed_estudiante1',
        'Estudiante',
        'Semilla Uno',
        'estudiante1.semilla@example.com'
    ),
    'estudiante2' => local_chuspasocial_seed_get_user(
        'chuspasocial_seed_estudiante2',
        'Estudiante',
        'Semilla Dos',
        'estudiante2.semilla@example.com'
    ),
    'estudiante3' => local_chuspasocial_seed_get_user(
        'chuspasocial_seed_estudiante3',
        'Estudiante',
        'Semilla Tres',
        'estudiante3.semilla@example.com'
    ),
];
cli_writeln('Cuentas de prueba verificadas.');

$coursea = local_chuspasocial_seed_get_course(
    'CHUSPASOCIAL-SEED-A',
    'CHUSPASOCIAL-SEED-A',
    'ChuspaSocial Seed - Curso A',
    'Curso de prueba para el aislamiento de publicaciones.'
);
$courseb = local_chuspasocial_seed_get_course(
    'CHUSPASOCIAL-SEED-B',
    'CHUSPASOCIAL-SEED-B',
    'ChuspaSocial Seed - Curso B',
    'Segundo curso de prueba para el aislamiento de publicaciones.'
);
cli_writeln('Cursos de prueba verificados.');

local_chuspasocial_seed_enrol($coursea, $users['docente'], 'editingteacher');
local_chuspasocial_seed_enrol($courseb, $users['docente'], 'editingteacher');
local_chuspasocial_seed_enrol($coursea, $users['estudiante1'], 'student');
local_chuspasocial_seed_enrol($courseb, $users['estudiante2'], 'student');
local_chuspasocial_seed_enrol($coursea, $users['estudiante3'], 'student');
local_chuspasocial_seed_enrol($courseb, $users['estudiante3'], 'student');
cli_writeln('Matriculas verificadas.');

if (!get_config('local_chuspasocial', 'enablemarketplace')) {
    set_config('enablemarketplace', 1, 'local_chuspasocial');
    cli_writeln('Marketplace habilitado para crear los anuncios de prueba.');
}

$members = [
    0 => array_values($users),
    (int) $coursea->id => [
        $users['docente'],
        $users['estudiante1'],
        $users['estudiante3'],
    ],
    (int) $courseb->id => [
        $users['docente'],
        $users['estudiante2'],
        $users['estudiante3'],
    ],
];

$groups = [
    [
        'courseid' => 0,
        'label' => 'muro general',
        'count' => 10,
        'authors' => $members[0],
    ],
    [
        'courseid' => (int) $coursea->id,
        'label' => 'curso A',
        'count' => 10,
        'authors' => $members[(int) $coursea->id],
    ],
    [
        'courseid' => (int) $courseb->id,
        'label' => 'curso B',
        'count' => 10,
        'authors' => $members[(int) $courseb->id],
    ],
];

$tagsets = [
    ['libros', 'apuntes'],
    ['matematica', 'calculo'],
    ['fisica', 'ciencia'],
    ['programacion', 'tecnologia'],
    ['examen', 'dudas'],
    ['marketplace', 'venta'],
];

$stats = [
    'poststotal' => 0,
    'postscreated' => 0,
    'postsexisting' => 0,
    'commentstotal' => 0,
    'commentscreated' => 0,
    'commentsexisting' => 0,
    'reactionstotal' => 0,
    'reactionscreated' => 0,
    'reactionsexisting' => 0,
    'listingstotal' => 0,
    'listingscreated' => 0,
    'listingsexisting' => 0,
];

$postnumber = 0;

foreach ($groups as $group) {
    for ($index = 0; $index < $group['count']; $index++) {
        $postnumber++;
        $author = $group['authors'][$index % count($group['authors'])];
        $content = LOCAL_CHUSPASOCIAL_SEED_PREFIX .
            " Publicacion de prueba #{$postnumber} ({$group['label']}).";

        $existing = $DB->get_record('local_chuspasocial_post', [
            'courseid' => $group['courseid'],
            'content' => $content,
        ]);

        if ($existing) {
            $postid = (int) $existing->id;
            $author = $DB->get_record('user', ['id' => $existing->userid], '*', MUST_EXIST);
            $stats['postsexisting']++;
        } else {
            local_chuspasocial_seed_use_user($author);
            $post = post_service::create_post((int) $group['courseid'], $content, FORMAT_HTML);
            $postid = (int) $post->get('id');
            $stats['postscreated']++;
        }

        $stats['poststotal']++;

        $tags = $tagsets[($postnumber - 1) % count($tagsets)];
        if (!local_chuspasocial_seed_tags_match($postid, $tags)) {
            local_chuspasocial_seed_use_user($author);
            post_service::update_post($postid, $content, FORMAT_HTML, $tags);
        }

        $commenters = $members[$group['courseid']];

        for ($commentindex = 1; $commentindex <= 2; $commentindex++) {
            $commentcontent = LOCAL_CHUSPASOCIAL_SEED_PREFIX .
                " Comentario {$commentindex} de la publicacion #{$postnumber}.";
            $stats['commentstotal']++;

            $commentexists = $DB->record_exists('local_chuspasocial_comment', [
                'postid' => $postid,
                'content' => $commentcontent,
            ]);
            if ($commentexists) {
                $stats['commentsexisting']++;
                continue;
            }

            $commenter = $commenters[($index + $commentindex) % count($commenters)];
            local_chuspasocial_seed_use_user($commenter);
            comment_service::add_comment($postid, $commentcontent);
            $stats['commentscreated']++;
        }

        foreach ($commenters as $reactor) {
            local_chuspasocial_seed_use_user($reactor);
            $reacted = reaction_service::has_reacted_many([$postid]);
            $stats['reactionstotal']++;

            if (!empty($reacted[$postid])) {
                $stats['reactionsexisting']++;
                continue;
            }

            reaction_service::toggle($postid);
            $stats['reactionscreated']++;
        }
    }
}

cli_writeln('Publicaciones, comentarios y reacciones verificados.');

$listingauthors = array_values($users);
for ($index = 1; $index <= 15; $index++) {
    $title = LOCAL_CHUSPASOCIAL_SEED_PREFIX . " Libro de prueba #{$index}";
    $existing = $DB->get_record('local_chuspasocial_listing', ['title' => $title]);

    if ($existing) {
        $listingid = (int) $existing->id;
        $stats['listingsexisting']++;
    } else {
        $author = $listingauthors[($index - 1) % count($listingauthors)];
        local_chuspasocial_seed_use_user($author);

        $listing = listing_service::create_listing((object) [
            'title' => $title,
            'author' => "Autor de prueba {$index}",
            'description' => "<p>Anuncio de prueba #{$index} generado por el seeder.</p>",
            'descriptionformat' => FORMAT_HTML,
            'price' => 20 + $index,
            'externalcontact' => "semilla{$index}@example.com",
        ]);
        $listingid = (int) $listing->get('id');
        $stats['listingscreated']++;
    }

    $stats['listingstotal']++;
    $courseids = [((($index % 2) === 1) ? (int) $coursea->id : (int) $courseb->id)];
    if (($index % 5) === 0) {
        $courseids = [(int) $coursea->id, (int) $courseb->id];
    }
    listing_service::set_courses($listingid, $courseids);
}

cli_writeln('Anuncios de marketplace verificados.');
local_chuspasocial_seed_print_summary($coursea, $courseb, $users, $stats);
exit(0);
