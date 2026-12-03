# Auditoría de licencias de terceros — ChuspaSocial

**Fecha de revisión:** 3 de diciembre de 2026  
**Rama revisada:** `dev`  
**Alcance:** manifiesto Composer, licencia raíz, cabeceras representativas del código del plugin, plantillas, módulos AMD y recursos gráficos incluidos en `src/`.

> Este documento es una revisión técnica de cumplimiento y trazabilidad de licencias, no una opinión jurídica. La aprobación de redistribución corresponde a los responsables del proyecto y, si procede, al asesor jurídico de la institución.

## 1. Resumen ejecutivo

- La licencia del proyecto declarada en `LICENSE` y en `src/README.md` es **GNU GPL versión 3**.
- Los archivos PHP, plantillas Mustache y módulos AMD revisados contienen cabeceras de Moodle/GPL v3 o posterior.
- `composer.json` declara una dependencia de desarrollo directa: `moodlehq/moodle-cs: ^3.0`. No hay dependencias de producción en `require`.
- Las licencias publicadas para el árbol de herramientas de desarrollo consultado (GPL-2.0-or-later, LGPL-3.0-or-later, MIT y BSD-3-Clause) son compatibles con una distribución del proyecto bajo GPL-3.0-or-later, respetando los avisos y obligaciones de cada licencia.
- **Hallazgo que requiere corrección independiente:** el campo `license` de `composer.json` declara `MIT`, mientras que el archivo `LICENSE` y la documentación del plugin declaran GPL-3.0. Este manifiesto es inconsistente y debe corregirse en un issue separado; no se modifica aquí porque el issue #1431 permite crear únicamente este documento.
- No se encontró `composer.lock` en la rama revisada. Por tanto, no se puede certificar el conjunto exacto de versiones transitivas instaladas en un entorno; la lista siguiente refleja restricciones y metadatos públicos consultados, no un SBOM generado desde una instalación bloqueada.

## 2. Licencia del proyecto y relación con Moodle

### 2.1. Evidencia en el repositorio

| Archivo o metadato | Declaración observada | Evaluación |
| --- | --- | --- |
| `LICENSE` | GNU General Public License, versión 3 | Licencia principal del repositorio |
| `src/README.md` | GNU General Public License v3.0 | Coherente con LICENSE |
| `src/version.php` | GPL v3 o posterior | Coherente con LICENSE |
| `src/lib.php` | GPL v3 o posterior | Cabecera coherente |
| `src/classes/local/post_service.php` | GPL v3 o posterior | Cabecera coherente |
| `src/classes/external/get_posts.php` | GPL v3 o posterior | Cabecera coherente |
| `src/amd/src/wall.js` | GPL v3 o posterior | Cabecera coherente |
| `src/amd/src/comments.js` | GPL v3 o posterior | Cabecera coherente |
| `src/templates/post.mustache` | Cabecera GPL v3 o posterior | Coherente |
| `src/templates/comments.mustache` | Cabecera GPL v3 o posterior | Coherente |
| `composer.json` | MIT | **Inconsistencia: corregir en cambio separado** |

La política de contribución de Moodle indica que los archivos que implementan la interfaz entre Moodle core y el plugin deben estar bajo GNU GPL v3 o posterior. La documentación de Moodle también aclara que la licencia de cada plugin se declara individualmente; no se debe describir como una conversión automática de todos los plugins a GPL.

### 2.2. Por qué ChuspaSocial declara GPL-3.0 y otros proyectos SIS-INF pueden usar MIT

La licencia de cada repositorio debe corresponder a su propio código, dependencias y forma de integración. ChuspaSocial implementa un plugin Moodle que utiliza APIs, eventos, capacidades, persistencia, formularios, plantillas y servicios del LMS. Para los archivos que implementan la interfaz con Moodle, se debe respetar la política de licenciamiento de plugins de Moodle y la declaración GPL del proyecto.

Otros proyectos de SIS-INF que no implementan esa interfaz pueden escoger MIT si sus autores tienen los derechos necesarios y no incorporan componentes con obligaciones incompatibles. La licencia MIT no debe copiarse de un repositorio a otro sin revisar la arquitectura y las dependencias.

**Acción necesaria:** alinear el metadato `"license"` de `composer.json` con la licencia real del proyecto mediante un cambio separado, por ejemplo `GPL-3.0-or-later`, una vez que las personas mantenedoras confirmen la intención de licenciamiento.

## 3. Dependencias Composer

### 3.1. Dependencias declaradas en el repositorio

El manifiesto raíz contiene:

- `require`: `php >=8.1`.
- `require-dev`: `moodlehq/moodle-cs ^3.0`.
- No declara paquetes PHP de terceros en `require`.
- No se encontró un archivo `composer.lock` en la rama `dev`.

PHP es un requisito de plataforma, no una librería de terceros que se distribuya dentro del plugin. `moodlehq/moodle-cs` es una herramienta de calidad para desarrollo, no una dependencia de ejecución del plugin en Moodle.

### 3.2. Árbol de desarrollo y licencias publicadas

El paquete `moodlehq/moodle-cs` publica licencia **GPL-2.0-or-later** y requiere, entre otros, los siguientes paquetes:

| Paquete | Función | Licencia publicada | Relación con GPL-3.0-or-later |
| --- | --- | --- | --- |
| `moodlehq/moodle-cs` | Reglas de estilo Moodle para PHP_CodeSniffer | GPL-2.0-or-later | Compatible: permite elegir GPL v3 o posterior |
| `dealerdirect/phpcodesniffer-composer-installer` | Registra estándares de PHP_CodeSniffer instalados por Composer | MIT | Compatible; conservar aviso y licencia |
| `squizlabs/php_codesniffer` | Analiza estilo y convenciones del código | BSD-3-Clause | Compatible; conservar aviso y condiciones |
| `phpcsstandards/phpcsextra` | Reglas adicionales para PHP_CodeSniffer | LGPL-3.0-or-later | Compatible con GPL v3, sujeto a términos de LGPL |
| `phpcsstandards/phpcsutils` | Utilidades para estándares de PHP_CodeSniffer; dependencia transitiva de PHPCSExtra | LGPL-3.0-or-later | Compatible con GPL v3, sujeto a términos de LGPL |

Las versiones y metadatos se deben confirmar de nuevo al generar el lockfile o actualizar Composer. La restricción `^3.0` permite distintas versiones 3.x y no fija por sí sola la versión que se instala.

### 3.3. Dependencias de desarrollo de las dependencias

Los paquetes anteriores publican también dependencias para sus propias pruebas y desarrollo. Esas dependencias no se convierten automáticamente en dependencias de ChuspaSocial. Para una distribución reproducible se debe revisar el árbol realmente instalado con:

```bash
composer install
composer show --tree
composer licenses
```

Si se requiere una evidencia de versiones exactas, generar y revisar `composer.lock` en un cambio independiente y conservar el resultado de `composer licenses` como artefacto de auditoría.

### 3.4. Compatibilidad general

- **GPL-2.0-or-later:** compatible con GPL v3 porque el titular permite distribuir bajo una versión posterior de GPL.
- **LGPL-3.0-or-later:** basada en LGPL v3 y apta para combinarse con trabajos bajo GPL v3 según las condiciones de la licencia.
- **MIT y BSD-3-Clause:** licencias permisivas compatibles con GPL v3; se deben conservar avisos de copyright, condiciones y descargos correspondientes.

No se identificó, en las dependencias directas y transitivas documentadas en esta revisión, una licencia propietaria o una licencia GPL-2.0-only declarada que impida la distribución bajo GPL-3.0-or-later. Esta conclusión debe volver a comprobarse con el árbol exacto generado por Composer antes de cada release.

## 4. Revisión de código, plantillas y assets

### 4.1. PHP y JavaScript

Las cabeceras consultadas en archivos representativos de `src/` identifican la licencia GNU GPL v3 o posterior y remiten a los términos de Moodle. Entre los archivos revisados se encuentran:

- `src/version.php`
- `src/lib.php`
- `src/classes/local/post_service.php`
- `src/classes/external/get_posts.php`
- `src/amd/src/wall.js`
- `src/amd/src/comments.js`

La revisión de cabeceras es una comprobación de trazabilidad, no una prueba de autoría. Antes de distribuir una versión se debe verificar que todos los archivos de código fuente incorporados por nuevos contribuidores mantengan cabecera, atribución y licencia apropiadas.

### 4.2. Plantillas Mustache

Las plantillas revisadas, por ejemplo `src/templates/post.mustache` y `src/templates/comments.mustache`, contienen el bloque de licencia GPL v3 o posterior. Las plantillas son parte de la interfaz del plugin y deben conservar su aviso al modificarse.

### 4.3. Recursos gráficos y estilos

- `src/pix/icon.svg`: SVG local de icono. No contiene metadatos de licencia ni atribución dentro del propio archivo. Se debe confirmar que fue creado para ChuspaSocial o que su autor autorizó su redistribución bajo la licencia del proyecto.
- `src/styles.css`: contiene estilos locales; el fragmento revisado no presenta una cabecera de licencia. Se recomienda mantener la atribución del proyecto en el archivo o documentar su autoría en el repositorio.
- No se identificó en el árbol revisado un directorio `vendor/` ni una colección evidente de imágenes, fuentes o librerías frontend de terceros incluidas dentro de `src/`.
- Los módulos `src/amd/build/` son artefactos compilados asociados a los módulos AMD fuente. Debe comprobarse que el proceso de compilación no incruste código de terceros sin conservar sus avisos.

**No se debe asumir que un asset sin cabecera es automáticamente original o GPL.** Su procedencia debe ser confirmada por quien lo aportó.

## 5. Checklist legal antes de incorporar librerías externas

Antes de añadir una dependencia, imagen, icono, fuente, plantilla o fragmento de código:

- [ ] Registrar nombre, versión exacta, URL del proyecto y autor o titular.
- [ ] Identificar la licencia desde el repositorio oficial y, cuando corresponda, desde Packagist.
- [ ] Confirmar si es una dependencia de ejecución o solo de desarrollo.
- [ ] Comprobar compatibilidad con GPL-3.0-or-later; no asumir que todas las licencias open source son compatibles.
- [ ] Rechazar componentes con licencia propietaria, sin licencia identificable o GPL-2.0-only cuando no exista permiso adicional compatible.
- [ ] Revisar obligaciones de atribución, conservación de avisos, entrega de fuente, modificaciones y redistribución.
- [ ] Conservar los archivos LICENSE/COPYING y avisos de copyright de terceros cuando corresponda.
- [ ] Registrar licencias de assets gráficos, fuentes, iconos y plantillas, no solo paquetes Composer.
- [ ] Ejecutar `composer licenses` y revisar el árbol de dependencias después de cada cambio.
- [ ] Generar y revisar `composer.lock` para releases reproducibles.
- [ ] Revisar licencias de los paquetes transitivos y de las herramientas que empaquetan o generan artefactos.
- [ ] Confirmar que los archivos que implementan la interfaz de Moodle mantengan la licencia exigida por la política del proyecto.
- [ ] Obtener aprobación de mantenimiento para cualquier excepción o licencia dudosa antes de fusionar.

## 6. Hallazgos y acciones recomendadas

| Prioridad | Hallazgo | Acción |
| --- | --- | --- |
| Alta | `composer.json` declara MIT, mientras `LICENSE` y el plugin declaran GPL-3.0 | Abrir un issue separado para corregir el metadato Composer tras aprobación de mantenedores |
| Media | No hay `composer.lock` en la rama revisada | Generar lockfile si se desea reproducibilidad y auditoría exacta del árbol |
| Media | El SVG de `src/pix/icon.svg` no incluye atribución/licencia | Confirmar autoría o sustituir por asset con procedencia verificable |
| Baja | `src/styles.css` no muestra cabecera de licencia en el fragmento revisado | Añadir atribución o registrar claramente la autoría en un cambio posterior |
| Continua | Las dependencias transitivas pueden cambiar dentro de las restricciones semver | Ejecutar auditoría de licencias en cada actualización y antes de cada release |

**Resultado:** las licencias de los paquetes de desarrollo identificados son compatibles con GPL-3.0-or-later. La auditoría no debe marcarse como cumplimiento completamente cerrado hasta resolver la inconsistencia MIT/GPL del manifiesto Composer y confirmar la procedencia del icono SVG.

## 7. Fuentes consultadas

Consultadas el **3 de diciembre de 2026**:

1. Licencia del repositorio ChuspaSocial: `LICENSE` y `composer.json` de la rama `dev`.
2. Moodle — licencia y licenciamiento de plugins: <https://moodledev.io/general/license>
3. Moodle — checklist de contribución de plugins, apartado Licensing: <https://moodledev.io/general/community/plugincontribution/checklist>
4. Packagist — moodlehq/moodle-cs: <https://packagist.org/packages/moodlehq/moodle-cs>
5. Packagist — Composer Installer: <https://packagist.org/packages/dealerdirect/phpcodesniffer-composer-installer>
6. Packagist — PHP_CodeSniffer: <https://packagist.org/packages/squizlabs/php_codesniffer>
7. Packagist — PHPCSExtra: <https://packagist.org/packages/phpcsstandards/phpcsextra>
8. Packagist — PHPCSUtils: <https://packagist.org/packages/phpcsstandards/phpcsutils>
9. GNU — preguntas frecuentes sobre compatibilidad de licencias GPL: <https://www.gnu.org/licenses/gpl-faq.html>

## 8. Alcance y limitaciones de la auditoría

Esta revisión analiza el manifiesto y los archivos presentes en la rama `dev` en la fecha indicada, además de los metadatos públicos de los paquetes. No sustituye una revisión legal de todos los commits históricos, una verificación de autoría de cada recurso gráfico ni un análisis del árbol de dependencias instalado en producción. La ausencia de `composer.lock` impide declarar versiones transitivas exactas. Los hallazgos abiertos se indican expresamente para que no se interpreten como una certificación legal absoluta.
