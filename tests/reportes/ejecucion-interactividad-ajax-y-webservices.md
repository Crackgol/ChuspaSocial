# Informe de Pruebas — Interactividad AJAX (AMD) y servicios externos (SOC-AJAX)

**Fecha:** 2026-12-24 (UTC)  
**Versión probada:** `local_chuspasocial` 0.1.0 (versión Moodle `2026111200`)  
**Hash de commit:** `c99ae3417f78b15c30df1b2d2eeea796887b7988` (`dev`)  
**Responsable QA:** Crackgol  
**Rama de ejecución:** `test/ejecucion-interactividad-ajax`  
**Plan ejecutado:** `tests/casos/funcionales/interactividad-ajax-y-webservices.md` (issue #1616)  
**Versión de Moodle:** 4.5.15 (Build: 20261005, versión 2024100715)  
**Versión del plugin:** `local_chuspasocial` release 0.1.0 / versiondb `2026111200`  
**Versión de PHP:** 8.2.12 (cli, ZTS VC++ 2019 x64)  
**Motor de base de datos:** MariaDB 10.11.19-MariaDB (puerto 3307, base `moodle_ajax_1616`, prefijo `mdl_`)  
**Navegador:** Google Chrome 159.0.8154.113 (headless, ventana 1366×900, controlado por CDP)  
**Sistema operativo:** Microsoft Windows 11 Home 10.0.26300 (XAMPP/Apache/Moodle/Chrome) + WSL2 Linux 6.18.58.1 (orquestación y captura)  
**URL local:** `http://localhost/moodle`  
**Idioma / depuración:** `lang=en`, `debug=32767`, `debugdisplay=1`  
**Entorno y precondiciones capturados:** [00-entorno.txt](../manuales/evidencias/interactividad-ajax-y-webservices/00-entorno.txt), [00-precondiciones.txt](../manuales/evidencias/interactividad-ajax-y-webservices/00-precondiciones.txt)

---

## Resumen ejecutivo

Se ejecutaron los 15 casos SOC-AJAX del plan de interactividad AJAX y webservices del plugin `local_chuspasocial` sobre el commit `c99ae3417f78b15c30df1b2d2eeea796887b7988` de `dev`, con Moodle 4.5.15 local, MariaDB 10.11 y Chrome 159 controlado en vivo mediante Playwright-core sobre CDP. Para cada caso se capturaron solicitudes/respuestas de red (`/lib/ajax/service.php`), consola, errores de página, estado del DOM, capturas y verificación en base de datos.

**Resultado global: 3 casos pasan, 11 fallan y 1 queda bloqueado.** Solo pasan SOC-AJAX-05, SOC-AJAX-10 y SOC-AJAX-15; además, SOC-AJAX-05 pasa de forma vacía porque `comments.js` no está inicializado (no existe manejador de Enter ni validación en cliente). Los fallos se concentran en cinco defectos de producto confirmados en navegador y una inconsistencia del propio plan:

1. Los módulos AMD `comments` y `reactions` no se inicializan en las páginas del muro (`index.php`, `course.php`, `tag.php`), por lo que reaccionar y comentar no disparan AJAX (SOC-AJAX-01, 02, 03, 04, 06, 07, 14).
2. `profile.php` lanza `Undefined property: stdClass::$format` en la línea 139 (SOC-AJAX-08, 13).
3. El perfil no renderiza botón `[data-action="toggle-follow"]` ni ninguna página inicializa `follow.js` (SOC-AJAX-08, 13).
4. `report.js` omite `itemtype` al llamar a `local_chuspasocial_report_item`; Moodle devuelve `invalidparameter` y no guarda el reporte (SOC-AJAX-09).
5. `course.php` no pasa `nextpage` a `wall.mustache` ni inicializa `wall.js`; no existe botón `load-more` ni paginación AJAX (SOC-AJAX-11 y SOC-AJAX-12 bloqueado).
6. La precondición de SOC-AJAX-13 (ausencia de `follow.min.js` antes de `grunt amd`) no se cumple en `dev`: el archivo ya está versionado desde el PR #1610. Aun así, el flujo de seguir no opera por los defectos 2 y 3.

## Métricas

| Métrica | Valor |
|---|---|
| Casos diseñados | 15 |
| Casos ejecutados | 15 (incluye 1 bloqueado durante la ejecución) |
| Casos pasados | 3 (SOC-AJAX-05, SOC-AJAX-10, SOC-AJAX-15) |
| Casos fallidos | 11 (SOC-AJAX-01, 02, 03, 04, 06, 07, 08, 09, 11, 13, 14) |
| Casos bloqueados | 1 (SOC-AJAX-12) |
| Bugs encontrados | 6 (#1652, #1653, #1654, #1655, #1656, #1657) |
| Bugs resueltos | 0 |
| Cobertura de código | No medida (fuera de alcance del plan manual) |

## Resultados por módulo

| Módulo | Casos | Pasaron | Fallaron | Bloqueados | Cobertura (casos ejecutados) |
|---|---|---|---|---|---|
| Reacciones (`reactions.js` → `toggle_reaction`) | 01, 02, 03, 14, 15 | 1 | 4 | 0 | 5/5 (100 %) |
| Comentarios (`comments.js` → `add_comment`) | 04, 05, 06, 07 | 1 | 3 | 0 | 4/4 (100 %) |
| Seguimiento (`follow.js` → `toggle_follow`) | 08, 13 | 0 | 2 | 0 | 2/2 (100 %) |
| Reportes (`report.js` → `report_item`) | 09, 10 | 1 | 1 | 0 | 2/2 (100 %) |
| Paginación del muro (`wall.js` → `get_posts`) | 11, 12 | 0 | 1 | 1 | 2/2 (100 %) |

## Tabla de resultados (formato de la sección 4 del plan)

| ID | Resultado real | Estado (Pasa/Falla/Bloqueado) | Evidencia | Bug (#) |
|---|---|---|---|---|
| SOC-AJAX-01 | En `course.php?id=2` como `student1`, el clic en `[data-action="toggle-reaction"]` de Post A no envió ninguna petición `toggle_reaction`; `aria-pressed` siguió en `false`, el contador en `0`, `window.__sinrecarga` en `true` y no se creó reacción en BD. `course.php` no inicializa ningún módulo AMD local. | Falla | [SOC-AJAX-01.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-01.txt), [SOC-AJAX-01.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-01.png) | #1652 |
| SOC-AJAX-02 | Segundo clic en el botón de Post A: 0 peticiones `toggle_reaction`; el botón permaneció `aria-pressed="false"` y contador `0`; `reactions.js` no está inicializado. | Falla | [SOC-AJAX-02.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-02.txt), [SOC-AJAX-02.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-02.png) | #1652 |
| SOC-AJAX-03 | Con throttling Slow 3G aproximado (latencia 400 ms, 400 kbps) y doble clic en reaccionar: 0 peticiones `toggle_reaction`, botón nunca deshabilitado (`disabledImmediately=false`, `disabledAfter=false`), estado final sin cambios (`false`/`0`). | Falla | [SOC-AJAX-03.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-03.txt), [SOC-AJAX-03.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-03.png) | #1652 |
| SOC-AJAX-04 | Texto `Gracias por compartir` + Enter en Post A: 0 peticiones `add_comment`; no se agregó comentario (0 en BD), la lista siguió con "No comments yet", el campo conservó el texto y el foco; `comments.js` no está cargado. | Falla | [SOC-AJAX-04.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-04.txt), [SOC-AJAX-04.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-04.png) | #1652 |
| SOC-AJAX-05 | Enter con campo vacío y con tres espacios: 0 peticiones `add_comment`, 0 comentarios, sin errores en consola ni página. Pasa de forma vacía porque `comments.js` no está inicializado (ver #1652); la validación en cliente de `comments.js` no llegó a ejecutarse. | Pasa | [SOC-AJAX-05.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-05.txt), [SOC-AJAX-05.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-05.png) | — (caveat #1652) |
| SOC-AJAX-06 | `<script>alert(1)</script> <b>Ñandú</b> & "comillas"` + Enter: 0 peticiones `add_comment`, sin diálogo `alert`, comentario no agregado ni antes ni después de recargar (0 en BD). `comments.js` no está cargado. | Falla | [SOC-AJAX-06.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-06.txt), [SOC-AJAX-06-antes-recarga.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-06-antes-recarga.png), [SOC-AJAX-06-despues-recarga.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-06-despues-recarga.png) | #1652 |
| SOC-AJAX-07 | `Comentario sin red` con Network Offline + Enter: 0 peticiones; `[data-region="comment-error"]` ausente a 1 s y 6 s; el campo nunca se deshabilitó; 0 comentarios en BD. `comments.js` no inicializado. | Falla | [SOC-AJAX-07.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-07.txt), [SOC-AJAX-07.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-07.png) | #1652 |
| SOC-AJAX-08 | `profile.php?id=3` como `student1` devuelve HTTP 200 con página de error Moodle `E_WARNING: Undefined property: stdClass::$format` en `profile.php:139`; 0 botones `[data-action="toggle-follow"]`, 0 módulos AMD locales, 0 peticiones `toggle_follow` y 0 filas en `local_chuspasocial_follow`. | Falla | [SOC-AJAX-08.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-08.txt), [SOC-AJAX-08.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-08.png) | #1653, #1654 |
| SOC-AJAX-09 | El modal se abrió y envió `local_chuspasocial_report_item` con `{"itemid":46,"reason":"Contenido ofensivo de prueba"}` sin `itemtype`; Moodle respondió HTTP 200 con `error:true`, `errorcode:"invalidparameter"` ("Missing required key in single structure: itemtype"); 0 reportes en BD, modal cerrado sin toast de éxito. | Falla | [SOC-AJAX-09.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-09.txt), [SOC-AJAX-09.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-09.png) | #1655 |
| SOC-AJAX-10 | Modal de reporte con motivo vacío y luego `"   "`: en ambos intentos el modal permanece abierto, el textarea recibe `is-invalid` y foco, y no se envía ninguna petición `report_item`. | Pasa | [SOC-AJAX-10.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-10.txt), [SOC-AJAX-10.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-10.png) | — |
| SOC-AJAX-11 | `course.php?id=2` como `student1`: 0 botones `[data-action="load-more"]`, 0 módulos AMD locales, 0 peticiones `get_posts`, solo 20 de 46 publicaciones visibles. `student2` (solo en AJAX2) fue redirigido a `enrol/index.php?id=2` con "You cannot enrol yourself in this course." y tampoco generó peticiones `get_posts`; la denegación de acceso funciona, pero la paginación AJAX no. | Falla | [SOC-AJAX-11.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-11.txt), [SOC-AJAX-11.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-11.png), [SOC-AJAX-11-student2.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-11-student2.png) | #1656 |
| SOC-AJAX-12 | No existe botón `load-more` en `course.php` (0 botones, 0 peticiones `get_posts`, 20 publicaciones mostradas de 46); no se puede avanzar páginas ni ejecutar el último clic. Bloqueado por el defecto de SOC-AJAX-11. | Bloqueado | [SOC-AJAX-12.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-12.txt), [SOC-AJAX-12.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-12.png) | #1656 |
| SOC-AJAX-13 | `follow.min.js` ya existe en `src/amd/build/` de `dev` (commit `c99ae34`, añadido en `dc638ee` / PR #1610), contradiciendo la precondición del plan. Antes de `grunt amd`, `profile.php?id=3` falló por `Undefined property: stdClass::$format`, mostró 0 botones de seguir y 0 módulos AMD, sin peticiones `toggle_follow`. El primer `npx grunt amd` falló por ESLint CRLF del checkout NTFS; se ejecutó `npx grunt amd --force` y `purge_caches.php`, tras lo cual `follow.min.js` se regeneró (1372 bytes, SHA-256 `e4091eaa...`) pero el perfil siguió mostrando el error fatal, 0 botones de seguir, 0 módulos AMD y ninguna petición `toggle_follow`. | Falla | [SOC-AJAX-13-build-antes.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-13-build-antes.txt), [SOC-AJAX-13-grunt-antes.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-13-grunt-antes.txt), [SOC-AJAX-13-build-despues.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-13-build-despues.txt), [SOC-AJAX-13-antes-grunt.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-13-antes-grunt.txt), [SOC-AJAX-13-antes-grunt.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-13-antes-grunt.png), [SOC-AJAX-13-despues-grunt.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-13-despues-grunt.txt), [SOC-AJAX-13-despues-grunt.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-13-despues-grunt.png) | #1657, #1653, #1654 |
| SOC-AJAX-14 | Offline + clic en reaccionar: 0 peticiones, 0 diálogos de error, estado `false`/`0` y botón habilitado; al volver Online un nuevo clic tampoco envió petición ni cambió el estado. `reactions.js` no inicializado. | Falla | [SOC-AJAX-14.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-14.txt), [SOC-AJAX-14-offline.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-14-offline.png), [SOC-AJAX-14-online.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-14-online.png) | #1652 |
| SOC-AJAX-15 | Llamada directa en Console a `local_chuspasocial_toggle_reaction` con `postid: 99999999`: HTTP 200 con `error:true`, `exception` (`errorcode:"invalidrecord"`, "Can't find data record in database table local_chuspasocial_post."); la promesa se rechaza e imprime `ERROR invalidrecord ...` en consola; 0 reacciones creadas para ese postid. | Pasa | [SOC-AJAX-15.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-15.txt), [SOC-AJAX-15.png](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-15.png) | — |

## Bugs críticos abiertos

| Issue | Descripción | Severidad |
|---|---|---|
| [#1652](https://github.com/sis-inf/ChuspaSocial/issues/1652) | Los módulos AMD `comments` y `reactions` no se inicializan en el muro (`index.php`, `course.php`, `tag.php`); reaccionar y comentar no envían peticiones AJAX. | Alta |
| [#1653](https://github.com/sis-inf/ChuspaSocial/issues/1653) | `profile.php:139` usa `$post->format` (columna inexistente) y lanza `Undefined property: stdClass::$format`. | Alta |
| [#1654](https://github.com/sis-inf/ChuspaSocial/issues/1654) | No se renderiza botón `toggle-follow` ni se inicializa `follow.js` en ninguna página; el flujo de seguir/dejar de seguir no está conectado. | Alta |
| [#1655](https://github.com/sis-inf/ChuspaSocial/issues/1655) | `report.js` no envía `itemtype` a `local_chuspasocial_report_item`; Moodle responde `invalidparameter` y no se guarda el reporte. | Alta |
| [#1656](https://github.com/sis-inf/ChuspaSocial/issues/1656) | `course.php` e `index.php` no pasan `nextpage` al muro ni inicializan `wall.js` para `course.php`; no existe botón `load-more` ni paginación AJAX. | Alta |
| [#1657](https://github.com/sis-inf/ChuspaSocial/issues/1657) | El plan SOC-AJAX-13 asume que `follow.min.js` no está compilado en `dev`, pero el archivo ya está versionado desde el PR #1610; la precondición no es reproducible. | Media |

## Observaciones y limitaciones de la ejecución

- La ejecución se hizo en un Moodle 4.5.15 limpio con base `moodle_ajax_1616` y datos creados para el plan: cursos `AJAX1` (id 2, 46 publicaciones) y `AJAX2` (id 3, 1 publicación), cuentas `teacher1`, `student1`, `student2` y publicación "Post A" (id 46, sin comentarios ni reacciones). Ver [00-precondiciones.txt](../manuales/evidencias/interactividad-ajax-y-webservices/00-precondiciones.txt).
- El navegador se controló con Playwright-core sobre CDP contra Chrome 159 real; las capturas de Network/Console y el estado DOM se registraron en cada archivo `SOC-AJAX-*.txt`. El modo Offline y el throttling Slow 3G se aplicaron mediante CDP (`Network.emulateNetworkConditions`, latencia 400 ms y 400 kbps como aproximación de Slow 3G).
- Las verificaciones en base de datos al final de cada caso consultaron `mdl_local_chuspasocial_reaction`, `comment`, `report` y `follow`; no se crearon reacciones, comentarios, reportes ni seguimientos durante los casos fallidos.
- En SOC-AJAX-05 el resultado esperado se cumple (no hay petición, comentario ni error), pero de forma vacía porque el módulo `comments.js` no está inicializado y no existe el listener de Enter; se documenta la salvedad para no interpretar el "Pasa" como validación del comportamiento de comentarios vacíos.
- En SOC-AJAX-11 la parte de acceso de `student2` se cumple: Moodle lo redirige a `enrol/index.php?id=2` con "You cannot enrol yourself in this course." y no muestra publicaciones de AJAX1 ni envía `get_posts`; el estado global del caso es Falla por la ausencia de paginación AJAX para `student1`.
- Para SOC-AJAX-13 el checkout de Moodle está en NTFS y `npx grunt amd` falló inicialmente en `eslint:amd` por 156 415 errores `linebreak-style` CRLF/LF; se ejecutó `npx grunt amd --force` con Node v22.11.0 (Moodle exige `>=22.11.0 <23`), que terminó con código 0 y advertencias del lint. Los archivos de `amd/build/` del plugin ya estaban presentes antes de compilar, incluido `follow.min.js` (`sha256 a2c3dd51...`, 1086 bytes; blob en git `3e8c238e...`); tras compilar, `follow.min.js` quedó en 1372 bytes (`sha256 e4091eaa...`) sin resolver el error de `profile.php` ni aparecer el botón de seguir. Ver [SOC-AJAX-13-grunt-antes.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-13-grunt-antes.txt), [SOC-AJAX-13-build-antes.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-13-build-antes.txt), [SOC-AJAX-13-build-despues.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-13-build-despues.txt) y [SOC-AJAX-13-despues-grunt.txt](../manuales/evidencias/interactividad-ajax-y-webservices/SOC-AJAX-13-despues-grunt.txt).

## Conclusión

La interactividad AJAX del plugin no funciona en el commit probado: de 15 casos, 11 fallan y 1 queda bloqueado, con 6 bugs abiertos. Las únicas funciones que responden satisfactoriamente son la validación de motivo vacío del modal de reporte (SOC-AJAX-10, lado cliente) y la llamada directa al servicio con postid inexistente (SOC-AJAX-15, lado servidor). Reacciones, comentarios y seguimiento no se inicializan en las páginas; el perfil además lanza un error fatal; el reporte omite un parámetro obligatorio; y la paginación AJAX del muro no está conectada. Se recomienda corregir los issues #1652 a #1656 (y actualizar el plan en #1657) antes de considerar la funcionalidad AJAX lista.

## ¿Listo para siguiente sprint?

- [ ] Sí
- [x] No — razón: 11 casos fallidos y 1 bloqueado por defectos confirmados en navegador; 6 bugs abiertos (#1652–#1657).
