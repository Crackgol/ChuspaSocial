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

namespace local_chuspasocial\local\persistent;

use core\persistent;

/**
 * Clase persistente para la relación entre anuncios de libros y materias.
 *
 * @package    local_chuspasocial
 * @copyright  2026 SIS-INF
 * @license    https://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 */
class listing_course extends persistent {
    /** Tabla de la base de datos. */
    const TABLE = 'local_chuspasocial_lstcourse';

    /**
     * Define las propiedades de esta clase persistente.
     *
     * @return array
     */
    protected static function define_properties(): array {
        return [
            'listingid' => [
                'type' => PARAM_INT,
                'default' => null,
            ],
            'courseid' => [
                'type' => PARAM_INT,
                'default' => null,
            ],
        ];
    }

    /**
     * Valida que el identificador del anuncio sea mayor que cero.
     *
     * @param int|null $value Identificador del anuncio.
     * @return bool|string
     */
    protected function validate_listingid($value) {
        if (empty($value) || $value <= 0) {
            return 'El identificador del anuncio debe ser mayor que cero.';
        }
        return true;
    }

    /**
     * Valida que el identificador de la materia sea mayor que cero y que el curso exista.
     *
     * @param int|null $value Identificador de la materia.
     * @return bool|\lang_string
     */
    protected function validate_courseid($value) {
        global $DB;

        if (empty($value) || $value <= 0 || !$DB->record_exists('course', ['id' => $value])) {
            return new \lang_string('invalidcourseid', 'error');
        }
        return true;
    }
}
