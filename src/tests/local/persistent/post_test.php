<?php
// This file is part of Moodle - https://moodle.org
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

namespace local_chuspasocial\local\persistent;

defined('MOODLE_INTERNAL') || die();

use advanced_testcase;
use local_chuspasocial\local\persistent\post;

/**
 * Pruebas unitarias para la clase persistente post.
 *
 * @package    local_chuspasocial
 * @category   test
 * @copyright  2026 SIS-INF
 * @license    https://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 * @covers     \local_chuspasocial\local\persistent\post
 */
class post_test extends advanced_testcase {

    /**
     * Configuracion inicial antes de cada prueba.
     */
    protected function setUp(): void {
        $this->resetAfterTest();
    }

    /**
     * Test 1: Creacion valida pasando el objeto de datos en el segundo argumento ($record).
     */
    public function test_creacion_valida(): void {
        $record = new \stdClass();
        $record->userid = 1;
        $record->content = 'Publicación de prueba en el muro';
        $record->contentformat = 1;

        // Se pasa 0 como primer argumento ($id) y $record como el segundo argumento
        $post = new post(0, $record);

        $this->assertInstanceOf(post::class, $post);
        $this->assertEquals('Publicación de prueba en el muro', $post->get('content'));
    }

    /**
     * Test 2: Verificacion de valores por defecto al instanciar sin registro.
     */
    public function test_valores_por_defecto(): void {
        $post = new post(0);

        // En persistent, el id por defecto antes de guardar es 0
        $this->assertEquals(0, $post->get('id'));
    }

    /**
     * Test 3: Validacion al intentar obtener un campo invalido.
     */
    public function test_campo_invalido_lanza_excepcion(): void {
        $this->expectException(\coding_exception::class);

        $post = new post(0);
        $post->get('campo_inexistente_que_no_existe');
    }

    /**
     * Test 4: Guardar el post en la base de datos y recuperarlo por su id.
     */
    public function test_guardar_y_recuperar_post(): void {
        $record = new \stdClass();
        $record->userid = 2;
        $record->content = 'Publicación guardada en la base de datos';
        $record->contentformat = 1;

        $post = new post(0, $record);
        $post->create();

        $this->assertGreaterThan(0, $post->get('id'));

        $retrieved = new post($post->get('id'));

        $this->assertEquals(2, $retrieved->get('userid'));
        $this->assertEquals('Publicación guardada en la base de datos', $retrieved->get('content'));
    }
}
