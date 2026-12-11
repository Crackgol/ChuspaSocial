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
 * Prueba de carga k6 para el muro paginado, el marketplace y sus búsquedas.
 *
 * Variables de entorno admitidas:
 * - BASE_URL: URL base del sitio Moodle, sin barra final (por defecto http://localhost).
 * - COOKIE: cabecera Cookie completa de una sesión válida. Tiene prioridad sobre SESSION_COOKIE.
 * - SESSION_COOKIE: valor de la cookie de sesión de Moodle.
 * - SESSION_COOKIE_NAME: nombre de la cookie de sesión (por defecto MoodleSession).
 * - SEARCH_TERM: término usado en la pestaña de búsqueda del marketplace.
 *
 * Ejemplo de ejecución:
 *   k6 run -e BASE_URL=https://moodle.example.com -e SESSION_COOKIE=<valor> \
 *     tests/performance/k6_muro_y_marketplace.js
 */

import http from 'k6/http';
import { check, group, sleep } from 'k6';

const BASE_URL = (__ENV.BASE_URL || 'http://localhost').replace(/\/+$/, '');
const SESSION_COOKIE_NAME = __ENV.SESSION_COOKIE_NAME || 'MoodleSession';
const SESSION_COOKIE = __ENV.SESSION_COOKIE || '';
const COOKIE = __ENV.COOKIE || (SESSION_COOKIE ? `${SESSION_COOKIE_NAME}=${SESSION_COOKIE}` : '');
const SEARCH_TERM = __ENV.SEARCH_TERM || 'matematicas';

export const options = {
    stages: [
        { duration: '1m', target: 20 },
        { duration: '3m', target: 50 },
        { duration: '1m', target: 50 },
        { duration: '1m', target: 0 },
    ],
    thresholds: {
        checks: ['rate>0.95'],
        http_req_failed: ['rate<0.01'],
        http_req_duration: ['p(95)<800'],
    },
};

/**
 * Construye los parámetros HTTP compartidos por todas las peticiones.
 *
 * La cookie de sesión se envía solo cuando se configuró por entorno, de modo
 * que el script no contiene credenciales fijas.
 *
 * @param {string} name Nombre usado para etiquetar la petición en las métricas.
 * @returns {Object} Parámetros válidos para http.get.
 */
function requestParams(name) {
    const headers = {};
    if (COOKIE) {
        headers.Cookie = COOKIE;
    }

    return {
        headers,
        tags: { name },
    };
}

/**
 * Comprueba que una respuesta haya sido exitosa.
 *
 * @param {Object} response Respuesta HTTP de k6.
 * @param {string} label Descripción legible de la petición.
 */
function checkOk(response, label) {
    check(response, {
        [`${label}: código 200`]: (r) => r.status === 200,
    });
}

export default function () {
    group('Muro principal', () => {
        checkOk(
            http.get(`${BASE_URL}/local/chuspasocial/index.php`, requestParams('muro')),
            'muro'
        );
    });

    group('Muro paginado', () => {
        checkOk(
            http.get(`${BASE_URL}/local/chuspasocial/index.php?page=1`, requestParams('muro_paginado')),
            'muro_paginado'
        );
    });

    group('Marketplace por cursos', () => {
        checkOk(
            http.get(
                `${BASE_URL}/local/chuspasocial/marketplace.php?tab=courses`,
                requestParams('marketplace_courses')
            ),
            'marketplace_courses'
        );
    });

    group('Marketplace búsqueda', () => {
        checkOk(
            http.get(
                `${BASE_URL}/local/chuspasocial/marketplace.php?tab=search&search=${encodeURIComponent(SEARCH_TERM)}`,
                requestParams('marketplace_search')
            ),
            'marketplace_search'
        );
    });

    sleep(1);
}
