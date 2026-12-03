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
 * Verifica la paridad de claves de idioma entre es y en para local_chuspasocial.
 *
 * Uso: php scripts/verificar_claves_idioma.php
 *
 * Devuelve 0 si las claves de es y en coinciden y todas las llamadas
 * get_string() del componente tienen definicion; devuelve 1 en caso contrario.
 *
 * @package    local_chuspasocial
 * @copyright  2026 sis-inf
 * @license    http://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 */

// phpcs:disable moodle.Files.MoodleInternal.MoodleInternalGlobalState
// Los archivos de idioma terminan la ejecucion si no esta definida.
define('MOODLE_INTERNAL', true);

if (PHP_SAPI !== 'cli') {
    fwrite(STDERR, "Este script solo se ejecuta desde la linea de comandos.\n");
    exit(1);
}

/** Componente cuyas cadenas se verifican. */
const COMPONENTE = 'local_chuspasocial';

/** Idiomas que deben tener las mismas claves. */
const IDIOMAS = ['es', 'en'];

$raiz = dirname(__DIR__);
$dirsrc = $raiz . DIRECTORY_SEPARATOR . 'src';

/**
 * Carga el arreglo $string de un archivo de idioma.
 *
 * @param string $archivo Ruta del archivo de idioma.
 * @return array<string, string> Claves y textos definidos.
 */
function cargar_cadenas(string $archivo): array {
    $string = [];
    include($archivo);
    return $string;
}

/**
 * Devuelve la ruta relativa a la raiz del repositorio.
 *
 * @param string $ruta Ruta absoluta.
 * @param string $raiz Raiz del repositorio.
 * @return string Ruta relativa con separadores '/'.
 */
function ruta_relativa(string $ruta, string $raiz): string {
    return str_replace(DIRECTORY_SEPARATOR, '/', substr($ruta, strlen($raiz) + 1));
}

$errores = [];
$cadenas = [];

foreach (IDIOMAS as $idioma) {
    $archivo = $dirsrc . DIRECTORY_SEPARATOR . 'lang' . DIRECTORY_SEPARATOR . $idioma .
        DIRECTORY_SEPARATOR . COMPONENTE . '.php';
    if (!is_file($archivo)) {
        fwrite(STDERR, 'No se encontro el archivo de idioma: ' . ruta_relativa($archivo, $raiz) . "\n");
        exit(1);
    }
    $cadenas[$idioma] = ['archivo' => ruta_relativa($archivo, $raiz), 'claves' => cargar_cadenas($archivo)];
}

// Claves definidas en un idioma y ausentes en el otro.
foreach (IDIOMAS as $idioma) {
    foreach (IDIOMAS as $otro) {
        if ($idioma === $otro) {
            continue;
        }
        $faltantes = array_diff_key($cadenas[$idioma]['claves'], $cadenas[$otro]['claves']);
        foreach (array_keys($faltantes) as $clave) {
            $errores[] = $cadenas[$otro]['archivo'] . ": falta la clave '{$clave}' (definida en {$idioma})";
        }
    }
}

// Llamadas a get_string() y lang_string del componente.
$patron = '/(?:\bget_string|\bnew\s+lang_string)\s*\(\s*([\'"])([^\'"]+)\1\s*,\s*([\'"])' .
    preg_quote(COMPONENTE, '/') . '\3/';
$usadas = [];
$iterador = new RecursiveIteratorIterator(new RecursiveDirectoryIterator($dirsrc, FilesystemIterator::SKIP_DOTS));

foreach ($iterador as $archivo) {
    if (!$archivo->isFile() || $archivo->getExtension() !== 'php') {
        continue;
    }
    $ruta = ruta_relativa($archivo->getPathname(), $raiz);
    if (strpos($ruta, 'src/lang/') === 0) {
        continue;
    }
    $contenido = file_get_contents($archivo->getPathname());
    if (!preg_match_all($patron, $contenido, $coincidencias, PREG_OFFSET_CAPTURE)) {
        continue;
    }
    foreach ($coincidencias[2] as [$clave, $posicion]) {
        $usadas[$clave] = true;
        $linea = substr_count($contenido, "\n", 0, $posicion) + 1;
        foreach (IDIOMAS as $idioma) {
            if (!array_key_exists($clave, $cadenas[$idioma]['claves'])) {
                $errores[] = "{$ruta}:{$linea}: la clave '{$clave}' no esta definida en " .
                    $cadenas[$idioma]['archivo'];
            }
        }
    }
}

// Claves definidas que no aparecen en ninguna llamada. Moodle usa muchas de forma
// implicita (pluginname, capacidades, privacidad), por eso solo se informan.
$huerfanas = array_diff_key($cadenas[IDIOMAS[0]]['claves'] + $cadenas[IDIOMAS[1]]['claves'], $usadas);
ksort($huerfanas);
if ($huerfanas) {
    echo 'Aviso: ' . count($huerfanas) . " claves definidas sin llamada directa en src/:\n";
    foreach (array_keys($huerfanas) as $clave) {
        echo "  - {$clave}\n";
    }
    echo "\n";
}

if ($errores) {
    echo 'Error: ' . count($errores) . " problemas de claves de idioma:\n";
    foreach ($errores as $error) {
        echo "  - {$error}\n";
    }
    exit(1);
}

echo 'OK: ' . count($cadenas[IDIOMAS[0]]['claves']) . " claves con paridad completa entre es y en.\n";
exit(0);
