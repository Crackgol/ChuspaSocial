<?php
// This file is part of Moodle - http://moodle.org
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
// along with Moodle.  If not, see <http://gnu.org>.

namespace local_chuspasocial\local;

/**
 * Pruebas unitarias para la notificación nuevofollower.
 *
 * @package    local_chuspasocial
 * @copyright  2026 sis-inf
 * @license    https://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 * @category   test
 * @covers     \local_chuspasocial\local\follow_service::follow_user
 */
class message_newfollower_test extends \advanced_testcase {

    protected function setUp(): void {
        $this->resetAfterTest(true);
    }

    public function test_newfollower_notifica_al_destinatario(): void {
        $generator = $this->getDataGenerator();
        $follower = $generator->create_user();
        $followed = $generator->create_user();
        $this->setUser($follower);
        $sink = $this->redirectMessages();

        follow_service::follow_user((int) $followed->id);

        $messages = $sink->get_messages();
        $sink->close();

        // Exactamente una notificacion, dirigida al usuario seguido.
        $this->assertCount(1, $messages);
        $this->assertEquals($followed->id, $messages[0]->useridto);
    }

    public function test_newfollower_no_notifica_al_autor(): void {
        $generator = $this->getDataGenerator();
        $follower = $generator->create_user();
        $followed = $generator->create_user();
        $this->setUser($follower);
        $sink = $this->redirectMessages();

        follow_service::follow_user((int) $followed->id);

        $messages = $sink->get_messages();
        $sink->close();

        // Ninguna notificacion le llega a quien sigue.
        foreach ($messages as $message) {
            $this->assertNotEquals($follower->id, $message->useridto);
        }
    }
}