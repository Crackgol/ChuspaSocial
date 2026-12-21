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

namespace local_persistent;

use advanced_testcase;
use core\persistent;
use stdClass;

class listing_course extends persistent {
    const TABLE = 'local_chuspasocial_lstcourse';

    protected static function define_properties(): array {
        return [
            'listingid' => [
                'type' => PARAM_INT,
                'default' => 0,
            ],
            'courseid' => [
                'type' => PARAM_INT,
                'default' => 0,
            ],
        ];
    }
}

/**
 * Pruebas para la clase persistente de vinculos entre publicaciones y cursos.
 *
 * @package local_chuspasocial
 * @category test
 * @copyright 2026 sis-inf
 * @license https://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 * @covers \core\persistent
 */
class listing_course_test extends advanced_testcase {

    protected function setUp(): void {
        parent::setUp();
        $this->resetAfterTest(true);
    }

    public function test_creacion_valida(): void {
        $record = new stdClass();
        $record->listingid = 10;
        $record->courseid = 20;

        $persistent = new listing_course(0, $record);

        $this->assertInstanceOf(persistent::class, $persistent);
        $this->assertEquals(10, $persistent->get('listingid'));
        $this->assertEquals(20, $persistent->get('courseid'));
    }

    public function test_valores_por_defecto(): void {
        $persistent = new listing_course(0);

        $this->assertEquals(0, $persistent->get('id'));
        $this->assertEquals(0, $persistent->get('listingid'));
        $this->assertEquals(0, $persistent->get('courseid'));
    }

    public function test_campo_invalido_lanza_excepcion(): void {
        $this->expectException(\coding_exception::class);

        $persistent = new listing_course(0);
        $persistent->get('campo_inexistente');
    }

    /**
     * Verifica que no se permita duplicar la relacion anuncio-curso.
     */
    public function test_no_permite_asociacion_duplicada(): void {
        global $DB;

        $record = new stdClass();
        $record->listingid = 10;
        $record->courseid = 20;

        // Crear la primera asociacion.
        $persistent = new listing_course(0, $record);
        $persistent->create();

        // Verificar que la primera asociacion se guardo.
        $this->assertEquals(
            1,
            $DB->count_records(
                'local_chuspasocial_lstcourse',
                ['listingid' => 10, 'courseid' => 20]
            )
        );

        // Intentar guardar la misma asociacion nuevamente.
        $this->expectException(\dml_write_exception::class);

        $duplicado = new listing_course(0, $record);
        $duplicado->create();
    }
}
