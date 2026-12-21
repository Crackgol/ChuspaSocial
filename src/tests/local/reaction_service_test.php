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

namespace local_chuspasocial\local;

defined('MOODLE_INTERNAL') || die();

use advanced_testcase;

/**
 * Pruebas unitarias para el metodo toggle de reaction_service.
 *
 * @package    local_chuspasocial
 * @category   test
 * @copyright  2026 SIS-INF
 * @license    https://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 * @covers     \local_chuspasocial\local\reaction_service::toggle
 */
class reaction_service_test extends advanced_testcase {
    /**
     * Configuracion previa a cada test.
     */
    protected function setUp(): void {
        $this->resetAfterTest();
    }

    /**
     * Crea una publicacion de prueba directamente en la base de datos.
     *
     * @param int $userid Autor de la publicacion.
     * @param int $courseid Curso asociado (0 es el muro general).
     * @param int $hidden 1 si la publicacion esta oculta.
     * @return int Id de la publicacion.
     */
    protected function create_post(int $userid, int $courseid, int $hidden = 0): int {
        global $DB;

        return $DB->insert_record('local_chuspasocial_post', (object) [
            'userid' => $userid,
            'courseid' => $courseid,
            'type' => 'post',
            'content' => 'Publicacion de prueba',
            'contentformat' => FORMAT_HTML,
            'hidden' => $hidden,
            'timecreated' => time(),
            'timemodified' => time(),
        ]);
    }

    /**
     * Test: toggle crea la reaccion si el usuario aun no reacciono.
     */
    public function test_toggle_crea(): void {
        global $DB;

        $generator = $this->getDataGenerator();
        $course = $generator->create_course();
        $user = $generator->create_user();
        $generator->enrol_user($user->id, $course->id, 'student');
        $postid = $this->create_post($user->id, $course->id);

        $this->setUser($user);

        $result = reaction_service::toggle($postid);

        $this->assertTrue($result);
        $this->assertTrue($DB->record_exists('local_chuspasocial_reaction', [
            'postid' => $postid,
            'userid' => $user->id,
        ]));
    }

    /**
     * Test: toggle elimina la reaccion si el usuario ya habia reaccionado.
     */
    public function test_toggle_elimina(): void {
        global $DB;

        $generator = $this->getDataGenerator();
        $course = $generator->create_course();
        $user = $generator->create_user();
        $generator->enrol_user($user->id, $course->id, 'student');
        $postid = $this->create_post($user->id, $course->id);

        $this->setUser($user);

        reaction_service::toggle($postid);
        $result = reaction_service::toggle($postid);

        $this->assertFalse($result);
        $this->assertFalse($DB->record_exists('local_chuspasocial_reaction', [
            'postid' => $postid,
            'userid' => $user->id,
        ]));
    }

    /**
     * Test: toggle no deja una reaccion sobre una publicacion no visible (oculta).
     */
    public function test_toggle_no_visible(): void {
        global $DB;

        $generator = $this->getDataGenerator();
        $course = $generator->create_course();
        $user = $generator->create_user();
        $generator->enrol_user($user->id, $course->id, 'student');
        $postid = $this->create_post($user->id, $course->id, 1);

        $this->setUser($user);

        try {
            reaction_service::toggle($postid);
        } catch (\moodle_exception $e) {
            // Rechazar la operacion con una excepcion tambien es valido.
            $this->assertInstanceOf(\moodle_exception::class, $e);
        }

        $this->assertFalse($DB->record_exists('local_chuspasocial_reaction', [
            'postid' => $postid,
            'userid' => $user->id,
        ]));
    }

    /**
     * Tests reaction counts for multiple posts.
     *
     * @covers \local_chuspasocial\local\reaction_service::count_for_posts
     */
    public function test_count_for_posts_multiple_posts(): void {
        global $DB;

        $generator = $this->getDataGenerator();

        $author = $generator->create_user();
        $user1 = $generator->create_user();
        $user2 = $generator->create_user();

        $post1 = $this->create_post($author->id, 0);
        $post2 = $this->create_post($author->id, 0);
        $post3 = $this->create_post($author->id, 0);

        // One reaction for the first post.
        $DB->insert_record('local_chuspasocial_reaction', [
            'postid' => $post1,
            'userid' => $user1->id,
            'type' => 'like',
            'timecreated' => time(),
        ]);

        // Two reactions for the second post.
        foreach ([$user1->id, $user2->id] as $userid) {
            $DB->insert_record('local_chuspasocial_reaction', [
                'postid' => $post2,
                'userid' => $userid,
                'type' => 'like',
                'timecreated' => time(),
            ]);
        }

        // The third post has no reactions.
        $result = reaction_service::count_for_posts([
            $post1,
            $post2,
            $post3,
        ]);

        $this->assertEquals(1, $result[$post1]);
        $this->assertEquals(2, $result[$post2]);
        $this->assertEquals(0, $result[$post3]);
        $this->assertCount(3, $result);
    }

    /**
     * Tests reaction counts with an empty post list.
     *
     * @covers \local_chuspasocial\local\reaction_service::count_for_posts
     */
    public function test_count_for_posts_empty_list(): void {
        $result = reaction_service::count_for_posts([]);

        $this->assertSame([], $result);
    }
}