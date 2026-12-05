# Escenarios de Chaos Testing en Moodle (ChuspaSocial)

## Objetivo

Definir cómo debe responder ChuspaSocial (`local_chuspasocial`) cuando fallan
servicios de Moodle o la red del navegador. Cada escenario describe la
inyección del fallo, la degradación esperada y la recuperación.

## Escenario 1: Fallo de red al dar reacción o comentario (AJAX)

- **Inyección del fallo:** En DevTools > Network, activar "Offline" y reaccionar
  o comentar una publicación.
- **Degradación esperada:** La llamada `Ajax.call` falla; la reacción o el
  comentario no se guarda, se muestra un mensaje de error y la interfaz no queda
  en un estado intermedio (contador actualizado o comentario fantasma).
- **Recuperación:** Al volver la red, el usuario reintenta y la acción se
  registra una sola vez, sin duplicados.
- **Archivos:** `src/amd/src/reactions.js`, `src/amd/src/comments.js`,
  `src/classes/external/toggle_reaction.php`,
  `src/classes/external/add_comment.php`, `src/db/services.php`

## Escenario 2: Sesión expirada o `sesskey` vencido

- **Inyección del fallo:** Borrar la cookie `MoodleSession` (o esperar a que
  expire) y luego enviar una acción protegida, ya sea un formulario o una acción
  AJAX.
- **Degradación esperada:** `require_sesskey()` rechaza las acciones de página y
  Moodle rechaza las llamadas AJAX; no se modifica ningún dato y el usuario
  recibe un error de sesión, no una pantalla en blanco.
- **Recuperación:** El usuario inicia sesión o recarga la página para obtener un
  `sesskey` nuevo y repite la acción.
- **Archivos:** `src/listing.php`, `src/moderation.php`, `src/post_edit.php`,
  `src/db/services.php`

## Escenario 3: Reinicio breve de MariaDB

- **Inyección del fallo:** Detener y volver a iniciar MariaDB unos segundos
  mientras hay usuarios navegando.
- **Degradación esperada:** Las peticiones durante la caída fallan con un error
  de conexión; no quedan escrituras parciales.
- **Recuperación:** Cuando MariaDB vuelve, las siguientes peticiones funcionan
  sin reiniciar PHP ni el servidor web.
- **Archivos:** `src/classes/local/listing_service.php`, `src/listing.php`,
  `src/classes/external/get_posts.php`

## Escenario 4: `enablemarketplace` cambiado a mitad de sesión

- **Inyección del fallo:** Con un usuario en la página del mercado, desactivar
  `enablemarketplace` en la configuración del plugin.
- **Degradación esperada:** Las siguientes acciones del mercado se bloquean o
  redirigen sin errores fatales, y los enlaces del mercado dejan de mostrarse.
- **Recuperación:** Al reactivar la opción, el mercado vuelve a funcionar sin
  que el usuario cierre sesión.
- **Archivos:** `src/marketplace.php`, `src/listing.php`, `src/listing_edit.php`,
  `src/classes/local/listing_service.php`, `src/classes/local/hook_callbacks.php`

## Escenario 5: `amd/build/*.min.js` ausente con `cachejs=true`

- **Inyección del fallo:** Con `cachejs=true`, renombrar o eliminar
  `src/amd/build/comments.min.js` y recargar la página.
- **Degradación esperada:** El módulo no carga y la funcionalidad dinámica de
  comentarios falla, pero el contenido de la página sigue visible.
- **Recuperación:** Regenerar el build desde `src/amd/src/comments.js`
  (`grunt amd`), purgar las cachés de Moodle y recargar.
- **Archivos:** `src/amd/src/comments.js`, `src/amd/build/comments.min.js`
- **Variante:** `reactions.js` y `follow.js` existen en `src/amd/src/` pero no
  tienen su `.min.js` en `src/amd/build/`; es el mismo fallo, ya presente.

## Escenario 6: Subida de imagen corrupta

- **Inyección del fallo:** Subir un archivo con extensión de imagen (por ejemplo
  `.jpg`) cuyo contenido esté dañado.
- **Degradación esperada:** Se rechaza con un mensaje de validación; no se
  guarda el archivo ni se crea una publicación o un anuncio a medias.
- **Recuperación:** El usuario sube una imagen válida y la publicación se crea
  con normalidad.
- **Archivos:** `src/classes/form/post_form.php`,
  `src/classes/local/post_service.php`, `src/classes/form/listing_form.php`,
  `src/classes/local/listing_service.php`, `src/listing_edit.php`

## Escenario 7: Error del servidor al reportar una publicación

- **Inyección del fallo:** Simular un timeout o una respuesta 500 (por ejemplo
  con "Block request URL" en DevTools) al enviar un reporte.
- **Degradación esperada:** El reporte no se registra y la publicación no queda
  oculta por error; se informa al usuario.
- **Recuperación:** Al restablecerse el servicio, el usuario reenvía el reporte
  y se procesa una sola vez.
- **Archivos:** `src/amd/src/report.js`, `src/classes/external/report_item.php`,
  `src/moderation.php`, `src/classes/local/report_service.php`
  