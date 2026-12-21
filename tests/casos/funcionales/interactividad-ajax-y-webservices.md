# Plan de pruebas manuales: interactividad AJAX (AMD) y servicios externos

Plugin `local_chuspasocial`. Planificación basada en el código vigente de `dev`:
`src/amd/src/*.js`, `src/db/services.php` y `src/classes/external/*.php`.
Para ejecutar este plan se creó el issue de ejecución independiente #1616.

## 1. Objetivo y alcance

**Objetivo:** verificar manualmente en el navegador, con DevTools abierto, que los módulos AMD
del plugin actualizan la página sin recargarla y que cada llamada a un servicio externo responde
como se espera, incluso ante entradas inválidas, errores de red y doble clic.

**Cubierto (funcionalidad y módulo AMD → servicio externo):**

| Funcionalidad | Módulo AMD | Servicio externo | Casos |
|---|---|---|---|
| Reaccionar a una publicación | `reactions.js` | `local_chuspasocial_toggle_reaction` | 01, 02, 03, 14, 15 |
| Comentar una publicación | `comments.js` | `local_chuspasocial_add_comment` | 04, 05, 06, 07 |
| Seguir o dejar de seguir (usuario o etiqueta) | `follow.js` | `local_chuspasocial_toggle_follow` | 08, 13 |
| Reportar una publicación | `report.js` | `local_chuspasocial_report_item` | 09, 10 |
| Paginar el muro sin recargar | `wall.js` | `local_chuspasocial_get_posts` | 11, 12 |

Pantallas donde aparecen estos controles: muro (`/local/chuspasocial/index.php`), muro por curso
(`/local/chuspasocial/course.php?id=<id>`), perfil (`profile.php`) y etiqueta (`tag.php`).

**Fuera de alcance:**
- `local_chuspasocial_get_listings` no tiene módulo AMD; el marketplace se prueba con Behat y con los casos de `marketplace.md`.
- Moderación, edición de publicaciones y listado de anuncios.
- Pruebas automatizadas (PHPUnit, Behat), rendimiento y pruebas de seguridad en profundidad.

## 2. Entorno y precondiciones

- Moodle 4.5 LTS local (PHP 8.1 a 8.3 con MariaDB o PostgreSQL), plugin enlazado en `moodle/local/chuspasocial`.
- Modo desarrollador activado (depuración DEVELOPER) y JS AMD compilado (`npx grunt amd` en la carpeta de Moodle), luego `php admin/cli/purge_caches.php`.
- Navegador con DevTools (pestañas Network y Console). Para el caso de red, la opción "Offline" de Network.
- Cuentas de prueba: `admin` (administrador), `teacher1` (docente) y dos estudiantes en cursos distintos: `student1` matriculado solo en "Curso AJAX" (`AJAX1`) y `student2` matriculado solo en "Curso AJAX 2" (`AJAX2`). `teacher1` está matriculado en ambos cursos. Acceso de invitado habilitado.
- Datos: `AJAX1` tiene al menos 45 publicaciones (para paginar) y una publicación "Post A" sin comentarios ni reacciones. `AJAX2` tiene al menos una publicación propia de `student2`. `teacher1` tiene un perfil visible para `student1`.
- Todas las llamadas AJAX van por `POST /lib/ajax/service.php?sesskey=...&info=<nombre_del_servicio>`. Moodle responde HTTP 200 con un arreglo JSON; si hay error, el elemento trae `"error":true` y `exception` (también con HTTP 200).
- Para comprobar que no hay recarga, en Console ejecutar `window.__sinrecarga = true` antes de actuar; debe seguir valiendo `true` después.

## 3. Casos de prueba

### SOC-AJAX-01 — Reaccionar a una publicación
- **Tipo:** Válido
- **Escenario:** un estudiante reacciona a una publicación por primera vez.
- **Datos de entrada:** usuario `student1`, "Post A" (contador de reacciones en 0).
- **Pasos de ejecución:**
  1. Iniciar sesión como `student1` y abrir `course.php?id=<id de AJAX1>` con DevTools en Network (filtro `toggle_reaction`).
  2. En Console ejecutar `window.__sinrecarga = true`.
  3. Hacer clic una vez en el botón de reacción de "Post A".
- **Resultado esperado:** una sola petición `info=local_chuspasocial_toggle_reaction` con HTTP 200 y cuerpo `[{"error":false,"data":{...,"reacted":true}}]`; el botón queda con `aria-pressed="true"`, el contador pasa de 0 a 1 y `window.__sinrecarga` sigue en `true`.

### SOC-AJAX-02 — Quitar la reacción
- **Tipo:** Válido
- **Escenario:** el mismo usuario quita su reacción.
- **Datos de entrada:** estado final de SOC-AJAX-01 (reacción activa, contador 1).
- **Pasos de ejecución:**
  1. Con la reacción activa, hacer clic de nuevo en el botón.
  2. Observar la respuesta en Network.
- **Resultado esperado:** HTTP 200 con `"reacted":false`; `aria-pressed="false"` y el contador vuelve a 0 (nunca queda negativo).

### SOC-AJAX-03 — Doble clic rápido en reaccionar
- **Tipo:** Borde
- **Escenario:** el usuario hace doble clic antes de que responda el servidor.
- **Datos de entrada:** `student1`, "Post A" sin reacción; throttling de red "Slow 3G" para ampliar la ventana.
- **Pasos de ejecución:**
  1. Activar "Slow 3G" en Network.
  2. Hacer doble clic muy rápido en el botón de reacción.
  3. Esperar a que termine la petición y desactivar el throttling.
- **Resultado esperado:** el botón queda deshabilitado mientras dura la petición, por lo que solo se envía una petición `toggle_reaction`; el estado final (`aria-pressed` y contador) coincide con un único cambio (contador 1) y no hay errores en Console.

### SOC-AJAX-04 — Agregar un comentario
- **Tipo:** Válido
- **Escenario:** comentar una publicación con Enter, sin recargar.
- **Datos de entrada:** `student1`, "Post A", texto `Gracias por compartir`.
- **Pasos de ejecución:**
  1. En Console ejecutar `window.__sinrecarga = true`.
  2. Escribir el texto en el campo de comentario de "Post A" y pulsar Enter.
  3. Revisar Network (filtro `add_comment`) y la lista de comentarios.
- **Resultado esperado:** una petición `local_chuspasocial_add_comment` con HTTP 200 y `error:false`; el comentario aparece al final de la lista con su fecha, el mensaje de "sin comentarios" (si existía) desaparece, el campo queda vacío y con foco, y `window.__sinrecarga` sigue en `true`.

### SOC-AJAX-05 — Comentario vacío o solo espacios
- **Tipo:** Inválido
- **Escenario:** intentar enviar un comentario sin contenido.
- **Datos de entrada:** campo vacío y luego tres espacios `"   "`.
- **Pasos de ejecución:**
  1. Con Network abierto (filtro `add_comment`), pulsar Enter con el campo vacío.
  2. Escribir tres espacios y pulsar Enter.
- **Resultado esperado:** no se envía ninguna petición `add_comment`, no se agrega ningún comentario a la lista y no aparece ningún error.

### SOC-AJAX-06 — Comentario con HTML y caracteres especiales
- **Tipo:** Borde
- **Escenario:** el contenido se muestra como texto, no como HTML.
- **Datos de entrada:** `<script>alert(1)</script> <b>Ñandú</b> & "comillas"`.
- **Pasos de ejecución:**
  1. Escribir el texto exacto en el campo de comentario de "Post A".
  2. Pulsar Enter y observar la lista.
  3. Recargar la página y volver a observar el comentario.
- **Resultado esperado:** no aparece ninguna alerta; el comentario se ve literalmente con las etiquetas como texto (sin negrita) tanto antes como después de recargar, y la petición responde HTTP 200 con `error:false`.

### SOC-AJAX-07 — Comentar sin conexión
- **Tipo:** Inválido
- **Escenario:** falla de red al enviar un comentario.
- **Datos de entrada:** texto `Comentario sin red`, Network en "Offline".
- **Pasos de ejecución:**
  1. Escribir el texto en el campo de comentario y activar "Offline" en Network.
  2. Pulsar Enter.
  3. Esperar unos 6 segundos y desactivar "Offline".
- **Resultado esperado:** aparece una alerta roja (`data-region="comment-error"`) con el mensaje de error de guardado de Moodle, que desaparece sola a los 5 segundos aproximadamente; el campo se vuelve a habilitar y conserva el texto escrito; no se agrega ningún comentario a la lista.

### SOC-AJAX-08 — Seguir y dejar de seguir
- **Tipo:** Válido
- **Escenario:** seguir y dejar de seguir a un usuario o etiqueta.
- **Datos de entrada:** `student1` en el perfil de `teacher1` (o en la página de la etiqueta), sin seguirlo aún.
- **Pasos de ejecución:**
  1. Abrir el perfil de `teacher1` con Network en filtro `toggle_follow`.
  2. Hacer clic en el botón de seguir.
  3. Hacer clic de nuevo en el mismo botón.
- **Resultado esperado:** primera petición HTTP 200 con `"action":"followed"`, el botón cambia a la cadena `following` y `aria-pressed="true"`; segunda petición con la acción contraria, el botón vuelve a la cadena `follow` y `aria-pressed="false"`; en ambos casos sin recargar la página.

### SOC-AJAX-09 — Reportar una publicación con motivo
- **Tipo:** Válido
- **Escenario:** enviar un reporte con motivo desde la ventana modal.
- **Datos de entrada:** `student1`, "Post A", motivo `Contenido ofensivo de prueba`.
- **Pasos de ejecución:**
  1. Hacer clic en el botón de reportar de "Post A"; se abre la ventana modal.
  2. Escribir el motivo en el área de texto.
  3. Pulsar el botón de enviar del modal (Network en filtro `report_item`).
- **Resultado esperado:** una petición `local_chuspasocial_report_item` con `itemid` igual al id de "Post A" y el motivo escrito, HTTP 200 y `"status":true`; el modal se cierra y aparece una notificación emergente con el texto de reporte enviado.

### SOC-AJAX-10 — Reportar sin motivo
- **Tipo:** Inválido
- **Escenario:** enviar el reporte con el motivo vacío.
- **Datos de entrada:** motivo vacío y luego `"   "` (solo espacios).
- **Pasos de ejecución:**
  1. Abrir el modal de reporte de "Post A".
  2. Pulsar el botón de enviar sin escribir nada.
  3. Escribir solo espacios y pulsar de nuevo.
- **Resultado esperado:** el modal permanece abierto, el área de texto recibe la clase `is-invalid` y el foco, y no se envía ninguna petición `report_item`.

### SOC-AJAX-11 — Cargar más publicaciones del muro
- **Tipo:** Válido
- **Escenario:** paginar el muro sin recargar la página.
- **Datos de entrada:** curso `AJAX1` con más de 40 publicaciones, `student1`.
- **Pasos de ejecución:**
  1. Abrir `course.php?id=<id de AJAX1>` con Network en filtro `get_posts` y ejecutar `window.__sinrecarga = true` en Console.
  2. Hacer clic en el botón "cargar más" (`data-action="load-more"`).
  3. Repetir el clic una segunda vez.
  4. Cerrar sesión, iniciar sesión como `student2` (matriculado solo en `AJAX2`) e intentar abrir `course.php?id=<id de AJAX1>`.
- **Resultado esperado:** cada clic envía `local_chuspasocial_get_posts` con `courseid`, `page` creciente y `perpage` igual a 20, HTTP 200; las publicaciones nuevas se insertan antes del botón, el foco pasa a la primera publicación nueva, `data-page` aumenta en 1 y `window.__sinrecarga` sigue en `true`.
 Además, `student2` no puede ver las publicaciones de `AJAX1` (se le niega el acceso) y no se envía ninguna petición `get_posts` con datos de ese curso.

### SOC-AJAX-12 — Última página del muro
- **Tipo:** Borde
- **Escenario:** pedir más publicaciones cuando ya no hay.
- **Datos de entrada:** curso `AJAX1` con todas las publicaciones ya cargadas.
- **Pasos de ejecución:**
  1. Cargar páginas con el botón hasta agotar las publicaciones.
  2. Hacer un último clic en el botón si todavía existe.
- **Resultado esperado:** la última petición `get_posts` devuelve `"posts":[]` con HTTP 200 y el botón de cargar más desaparece del DOM; no se muestran errores.

### SOC-AJAX-13 — Módulo AMD sin compilar en `amd/build/`
- **Tipo:** Inválido
- **Escenario:** verificar que el módulo `follow` no tiene versión compilada antes de ejecutar `grunt amd`, y comprobar su efecto.
- **Datos de entrada:** `src/amd/build/` del repositorio contiene `comments.min.js`, `reactions.min.js`, `report.min.js` y `wall.min.js`, pero no `follow.min.js`; usuario `student1`.
- **Pasos de ejecución:**
  1. Antes de compilar, listar la carpeta con `ls moodle/local/chuspasocial/amd/build/` y guardar la salida como evidencia: `follow.min.js` no debe aparecer.
  2. Ejecutar `php admin/cli/purge_caches.php`, abrir el perfil de `teacher1` con DevTools en Network (filtro `follow`) y hacer clic en el botón de seguir; revisar Network y Console.
  3. Solo después, ejecutar `npx grunt amd`, volver a listar `amd/build/` (ahora debe aparecer `follow.min.js`), purgar cachés, repetir el clic y comparar.
- **Resultado esperado:** antes de `grunt amd`, `follow.min.js` está ausente; el módulo no se carga (404 a `follow.min.js` o error de módulo en Console) y el clic no envía `toggle_follow`; esto se registra como bug. Después de `grunt amd`, el archivo existe y el botón funciona como en SOC-AJAX-08.

### SOC-AJAX-14 — Reaccionar sin conexión
- **Tipo:** Inválido
- **Escenario:** falla de red al reaccionar.
- **Datos de entrada:** `student1`, "Post A" sin reacción, Network en "Offline".
- **Pasos de ejecución:**
  1. Activar "Offline" en Network.
  2. Hacer clic en el botón de reacción.
  3. Cerrar el diálogo de error y desactivar "Offline".
- **Resultado esperado:** aparece el diálogo de error de Moodle (excepción de red), el botón vuelve a quedar habilitado, `aria-pressed` y el contador no cambian y, al volver la conexión, un nuevo clic funciona como en SOC-AJAX-01.

### SOC-AJAX-15 — Llamada al servicio con datos inválidos
- **Tipo:** Inválido
- **Escenario:** invocar el servicio con una publicación inexistente.
- **Datos de entrada:** `postid` igual a `99999999`.
- **Pasos de ejecución:**
  1. Iniciar sesión como `student1` y abrir cualquier página del plugin con Network en filtro `toggle_reaction`.
  2. En Console ejecutar: `require(['core/ajax'], (Ajax) => Ajax.call([{methodname: 'local_chuspasocial_toggle_reaction', args: {postid: 99999999}}])[0].then(console.log).catch(e => console.log('ERROR', e.errorcode, e.message)))`.
  3. Revisar el cuerpo de la respuesta en Network y el mensaje en Console.
- **Resultado esperado:** la petición responde HTTP 200 con `"error":true` y un objeto `exception`; la promesa se rechaza (se imprime `ERROR` en Console) y no se crea ninguna reacción en la publicación.

## 4. Plantilla de registro de resultados

Copiar esta tabla al informe de ejecución (`tests/reportes/ejecucion-interactividad-ajax-y-webservices.md`).

| ID | Resultado real | Estado (Pasa/Falla/Bloqueado) | Evidencia | Bug (#) |
|---|---|---|---|---|
| SOC-AJAX-01 | | | | |
| SOC-AJAX-02 | | | | |
| SOC-AJAX-03 | | | | |
| SOC-AJAX-04 | | | | |
| SOC-AJAX-05 | | | | |
| SOC-AJAX-06 | | | | |
| SOC-AJAX-07 | | | | |
| SOC-AJAX-08 | | | | |
| SOC-AJAX-09 | | | | |
| SOC-AJAX-10 | | | | |
| SOC-AJAX-11 | | | | |
| SOC-AJAX-12 | | | | |
| SOC-AJAX-13 | | | | |
| SOC-AJAX-14 | | | | |
| SOC-AJAX-15 | | | | |
