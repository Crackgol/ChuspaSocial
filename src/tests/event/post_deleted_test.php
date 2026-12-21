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

namespace local_chuspasocial\event;

defined('MOODLE_INTERNAL') || die();

use advanced_testcase;

/**
 * Pruebas unitarias para el evento post_deleted.
 *
 * @package    local_chuspasocial
 * @category   test
 * @copyright  2026 SIS-INF
 * @license    https://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 * @covers     \local_chuspasocial\event\post_deleted
 */
class post_deleted_test extends advanced_testcase {

    /**
     * Configuracion inicial antes de cada prueba.
     */
    protected function setUp(): void {
        $this->resetAfterTest();
    }

    /**
     * Test: Eliminar una publicacion dispara exactamente un evento post_deleted
     * con el objectid correcto.
     */
    public function test_se_dispara_evento_post_deleted(): void {
        global $DB;

        // Prevenir que el rollback deshaga los eventos.
        $this->preventResetByRollback();

        // Redirigir los eventos para poder capturarlos.
        $this->redirectEvents();

        // Crear un usuario de prueba.
        $user = $this->getDataGenerator()->create_user();
        $this->setUser($user);

        // Crear un post de prueba directamente en la base de datos.
        $postid = $DB->insert_record('local_chuspasocial_post', (object) [
            'userid' => $user->id,
            'courseid' => 0,
            'content' => 'Publicacion de prueba para eliminacion',
            'contentformat' => 1,
            'timemodified' => time(),
            'timecreated' => time(),
        ]);

        // Llamar al metodo delete_post del servicio.
        \local_chuspasocial\local\post_service::delete_post($postid);

        // Capturar los eventos disparados.
        $events = $this->getEvents();

        // Filtrar solo los eventos post_deleted.
        $postdeletedevents = array_filter($events, function($e) {
            return $e instanceof post_deleted;
        });

        // Verificar que se disparo exactamente un evento post_deleted.
        $this->assertCount(1, $postdeletedevents);

        // Obtener el primer evento.
        $event = reset($postdeletedevents);

        // Verificar que el objectid del evento coincide con el ID del post eliminado.
        $this->assertEquals($postid, $event->objectid);
    }

    /**
     * Test: Eliminar una publicacion inexistente lanza dml_missing_record_exception
     * y no dispara ningun evento post_deleted.
     */
    public function test_eliminar_post_inexistente_lanza_excepcion(): void {
        // Redirigir los eventos para poder comprobar que no se dispara ninguno.
        $this->redirectEvents();

        // Se espera la excepcion que lanza la capa de servicio al no encontrar la publicacion.
        $this->expectException(\dml_missing_record_exception::class);

        try {
            \local_chuspasocial\local\post_service::delete_post(999999);
        } catch (\dml_missing_record_exception $exception) {
            // La publicacion no existia, por lo que no debe dispararse el evento post_deleted.
            $this->assertEmpty($this->getEvents());
            throw $exception;
        }
    }
}
