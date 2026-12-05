# Suite manual de smoke test de ChuspaSocial

## 1. Objetivo y alcance

Comprobar rápidamente que ChuspaSocial puede instalarse o actualizarse
en Moodle 4.5 LTS y que sus funcionalidades críticas responden
sin errores de PHP ni de JavaScript.

La duración objetivo es de 10 minutos con el entorno preparado.
Los casos tienen una duración estimada de 9 minutos en total,
con 1 minuto adicional de margen.

### Funcionalidades cubiertas

- Instalación o actualización desde `/admin/index.php`.
- Carga del muro general en `/local/chuspasocial/index.php`.
- Creación de una publicación en el muro general.
- Creación y validación de comentarios.
- Adición y retirada de una reacción de tipo Me gusta.
- Apertura de `/local/chuspasocial/marketplace.php`.
- Búsqueda vacía y normalización de parámetros del marketplace.
- Comprobación de errores PHP, HTTP y JavaScript.

### Fuera del alcance

- Pruebas exhaustivas de rendimiento y seguridad.
- Moderación y resolución de reportes.
- Creación, edición y eliminación de anuncios del marketplace.
- Notificaciones de calificaciones.
- Seguimiento de usuarios y etiquetas.
- Pruebas automatizadas de PHPUnit y Behat.
- Compatibilidad con versiones de Moodle distintas de 4.5.

### Base de la planificación

La planificación se fundamenta en la revisión estática de `dev`,
en el commit:

`c1a27ccac4a391da2254f6a52f4fc73c6d8db96b`

Archivos principales revisados:

- `src/version.php`.
- `src/db/install.xml`.
- `src/index.php`.
- `src/marketplace.php`.

También se revisaron los servicios de publicaciones, comentarios,
reacciones y la configuración del marketplace.

La versión del plugin en la base revisada es `2026111200`,
con release `0.1.0` y componente `local_chuspasocial`.

Esta planificación no constituye un informe de ejecución.

## 2. Entorno y precondiciones

### Entorno requerido

| Componente | Requisito |
| --- | --- |
| Moodle | 4.5 LTS |
| PHP | 8.1, 8.2 o 8.3 |
| Base de datos | MariaDB o PostgreSQL compatible con Moodle 4.5 |
| Servidor | Entorno local operativo |
| Navegador | Firefox, Chrome o Edge |
| Plugin | `moodle/local/chuspasocial` |
| JavaScript | Modo desarrollador o AMD compilado |
| Idioma | Español |
| PHP max_input_vars | 5000 o superior |

El directorio `src` del repositorio debe estar enlazado al directorio
`local/chuspasocial` de Moodle.

La URL base de referencia es `http://localhost/moodle`.
Si el entorno utiliza otra URL, sustituir únicamente esa base.

### Cuentas de prueba

| Usuario | Rol | Curso |
| --- | --- | --- |
| `admin` | Administrador | Sistema |
| `smoke_docente` | Docente | SMOKE-A y SMOKE-B |
| `smoke_estudiante1` | Estudiante | SMOKE-A |
| `smoke_estudiante2` | Estudiante | SMOKE-B |
| `guest` | Invitado | Sin matrícula |

Los cursos deben existir antes de iniciar la suite.

Las contraseñas serán configuradas localmente por el ejecutor
y no deberán incluirse en las evidencias.

### Preparación

1. Obtener la rama `dev` que contenga esta planificación.
2. Registrar el commit exacto que será probado.
3. Preparar Moodle 4.5 con una base de datos de pruebas.
4. Enlazar el plugin sin modificar su código ni su versión.
5. Preparar las cuentas y matrículas indicadas.
6. Comprobar que los estudiantes tengan los permisos necesarios
   para visualizar, publicar, comentar y reaccionar.
7. Mantener habilitada la configuración `enablemarketplace`.
8. Activar la depuración de Moodle en modo desarrollador.
9. Verificar la disponibilidad de los módulos JavaScript AMD.
10. Abrir las herramientas de desarrollo del navegador,
    especialmente las pestañas Consola y Red.

Comandos de referencia para registrar el entorno:

```bash
git rev-parse HEAD
php -v
php -i
```

Para MariaDB:

```bash
mariadb --version
```

Para PostgreSQL:

```bash
psql --version
```

Desde el directorio raíz de Moodle, limpiar la caché si corresponde:

```bash
php admin/cli/purge_caches.php
```

Registrar también el sistema operativo, versión de Moodle,
servidor web y versión del navegador.

Utilizar una instalación limpia del plugin o una instalación
con una versión anterior que permita una actualización real.

Si el plugin ya tiene instalada la misma versión, no considerar
la ausencia de actualizaciones como evidencia de una instalación nueva.

La preparación del entorno y la creación de issues de bugs
no forman parte del objetivo temporal de 10 minutos.

### Reglas de ejecución

- Ejecutar los casos en el orden indicado.
- Utilizar datos ficticios y una base de datos de pruebas.
- Limpiar la consola antes de cada caso.
- Revisar las solicitudes HTTP relacionadas con el plugin.
- No considerar un HTTP 200 como éxito si la respuesta contiene
  una excepción de Moodle o un error AJAX.
- Registrar el resultado real de cada caso.
- No modificar el código para conseguir que una prueba pase.
- Si falla una precondición, marcar los casos dependientes
  como Bloqueado e indicar la causa.
- Continuar con los casos independientes cuando sea posible.

Estados permitidos:

- Pasa: se cumplen todos los resultados esperados.
- Falla: existe una diferencia verificable respecto al resultado esperado.
- Bloqueado: una dependencia impide ejecutar o completar el caso.

## 3. Casos de prueba

### SOC-SMK-01: Instalación o actualización del plugin

**Tipo:** Válido.

**Tiempo estimado:** 2 minutos.

**Escenario:** Moodle detecta e instala o actualiza ChuspaSocial.

**Datos de entrada:**

- Usuario: `admin`.
- Componente: `local_chuspasocial`.
- Ruta: `/admin/index.php`.
- Versión de referencia: `2026111200`.
- Release de referencia: `0.1.0`.

**Pasos de ejecución:**

1. Iniciar sesión como administrador.
2. Abrir `http://localhost/moodle/admin/index.php`.
3. Confirmar la instalación o actualización detectada por Moodle.
4. Completar los pasos de configuración solicitados.
5. Consultar la información del plugin instalado.
6. Comprobar la existencia de las tablas declaradas en `install.xml`
   mediante el gestor de base de datos preparado.

**Resultado esperado:**

Moodle completa la instalación o actualización sin excepciones PHP
ni errores de base de datos.

El componente aparece instalado con la versión correspondiente
al commit probado.

Deben existir las siguientes tablas, con el prefijo configurado
en la instalación de Moodle:

- `local_chuspasocial_post`.
- `local_chuspasocial_comment`.
- `local_chuspasocial_reaction`.
- `local_chuspasocial_listing`.
- `local_chuspasocial_lstcourse`.
- `local_chuspasocial_report`.
- `local_chuspasocial_follow`.

No deben existir errores JavaScript atribuibles al plugin.

**Evidencia requerida:** captura de instalación y versión instalada,
junto con la comprobación de las tablas.

### SOC-SMK-02: Carga del muro general

**Tipo:** Válido.

**Tiempo estimado:** 1 minuto.

**Escenario:** Un estudiante autorizado abre el muro general.

**Datos de entrada:**

- Usuario: `smoke_estudiante1`.
- Curso: `SMOKE-A`.
- Ruta: `/local/chuspasocial/index.php?page=0`.

**Pasos de ejecución:**

1. Iniciar sesión como `smoke_estudiante1`.
2. Limpiar la consola del navegador.
3. Abrir la ruta indicada.
4. Comprobar el encabezado y el formulario de publicación.
5. Revisar la consola y la respuesta HTTP del documento.

**Resultado esperado:**

El muro responde con HTTP 200 y presenta su contenido
o un estado vacío válido.

El formulario está disponible para el usuario autorizado.

No aparecen excepciones PHP ni errores JavaScript relacionados
con los módulos AMD del plugin.

**Evidencia requerida:** captura del muro y estado HTTP.

### SOC-SMK-03: Crear una publicación

**Tipo:** Válido.

**Tiempo estimado:** 1 minuto.

**Escenario:** Un estudiante crea una publicación en el muro general.

**Datos de entrada:**

- Usuario: `smoke_estudiante1`.
- Contenido: `SOC-SMK-03 Publicacion de prueba`.
- Curso asociado esperado: `0`.
- Tipo esperado: `post`.
- Archivos adjuntos: ninguno.

**Pasos de ejecución:**

1. Abrir `/local/chuspasocial/index.php`.
2. Escribir exactamente el contenido indicado.
3. Pulsar Publicar una sola vez.
4. Esperar la redirección al muro.
5. Verificar que la publicación aparezca.
6. Actualizar la página y comprobar que no se duplique.

**Resultado esperado:**

Se crea una sola publicación con el contenido indicado,
asociada al usuario y al muro general.

La publicación permanece visible después de actualizar la página.

La redirección no genera errores PHP ni JavaScript.

**Evidencia requerida:** captura de la publicación y respuesta HTTP.

### SOC-SMK-04: Crear un comentario

**Tipo:** Válido.

**Tiempo estimado:** 1 minuto.

**Escenario:** Otro estudiante comenta una publicación general.

**Datos de entrada:**

- Usuario: `smoke_estudiante2`.
- Curso: `SMOKE-B`.
- Publicación: `SOC-SMK-03 Publicacion de prueba`.
- Comentario: `SOC-SMK-04 Comentario de prueba`.

**Pasos de ejecución:**

1. Iniciar sesión como `smoke_estudiante2`.
2. Abrir `/local/chuspasocial/index.php`.
3. Localizar la publicación creada en SOC-SMK-03.
4. Localizar el campo Escribir un comentario.
5. Escribir el comentario indicado y pulsar Enter.
6. Comprobar su aparición y revisar la respuesta AJAX.

**Resultado esperado:**

El estudiante puede visualizar la publicación general
aunque pertenezca a otro curso.

El comentario se guarda una sola vez y aparece asociado
a la publicación y al usuario correctos.

La respuesta AJAX no contiene excepciones.

**Evidencia requerida:** captura del comentario y respuesta AJAX.

### SOC-SMK-05: Agregar una reacción

**Tipo:** Válido.

**Tiempo estimado:** 1 minuto.

**Escenario:** Un estudiante agrega una reacción Me gusta.

**Datos de entrada:**

- Usuario: `smoke_estudiante2`.
- Publicación: `SOC-SMK-03 Publicacion de prueba`.
- Tipo de reacción: `like`.
- Cantidad inicial esperada: 0.

**Pasos de ejecución:**

1. Localizar la publicación de SOC-SMK-03.
2. Comprobar que no tenga una reacción previa del usuario.
3. Pulsar Me gusta una sola vez.
4. Revisar el contador y el estado del botón.
5. Revisar la respuesta AJAX y la consola.

**Resultado esperado:**

La reacción se agrega correctamente.

El contador aumenta de 0 a 1 y el usuario queda identificado
como autor de la reacción.

No se generan reacciones duplicadas ni errores JavaScript.

**Evidencia requerida:** captura del contador y respuesta AJAX.

### SOC-SMK-06: Retirar una reacción existente

**Tipo:** Borde.

**Tiempo estimado:** 30 segundos.

**Escenario:** El usuario vuelve a pulsar el botón de reacción.

**Datos de entrada:**

- Usuario: `smoke_estudiante2`.
- Publicación: `SOC-SMK-03 Publicacion de prueba`.
- Reacción previa: `like`.
- Cantidad inicial esperada: 1.

**Pasos de ejecución:**

1. Localizar la publicación utilizada en SOC-SMK-05.
2. Pulsar nuevamente el botón de reacción.
3. Comprobar el contador y el estado del botón.

**Resultado esperado:**

La reacción existente se elimina y el contador vuelve a 0.

No se crea una segunda reacción para el mismo usuario.

La operación no genera errores PHP ni JavaScript.

**Evidencia requerida:** captura del contador actualizado.

### SOC-SMK-07: Rechazar un comentario vacío

**Tipo:** Inválido.

**Tiempo estimado:** 30 segundos.

**Escenario:** El estudiante intenta enviar un comentario sin contenido.

**Datos de entrada:**

- Usuario: `smoke_estudiante2`.
- Publicación: `SOC-SMK-03 Publicacion de prueba`.
- Contenido: cadena vacía o tres espacios ASCII.

**Pasos de ejecución:**

1. Localizar el campo de comentarios de la publicación.
2. Dejar vacío el campo o introducir tres espacios.
3. Pulsar Enter para intentar enviar el comentario.
4. Comprobar que no aparezca un comentario adicional.

**Resultado esperado:**

El sistema impide guardar el comentario vacío.

El formulario puede impedir el envío o el servicio puede devolver
una validación controlada de contenido vacío.

El comentario válido de SOC-SMK-04 permanece sin cambios.

No aparecen excepciones PHP sin controlar ni errores JavaScript.

**Evidencia requerida:** captura del rechazo o del formulario
sin envío y de la lista de comentarios sin cambios.

### SOC-SMK-08: Abrir el marketplace

**Tipo:** Válido.

**Tiempo estimado:** 1 minuto.

**Escenario:** Un estudiante abre el marketplace habilitado.

**Datos de entrada:**

- Usuario: `smoke_estudiante2`.
- Configuración `enablemarketplace`: 1.
- Ruta: `/local/chuspasocial/marketplace.php`.
- Pestaña predeterminada: `courses`.

**Pasos de ejecución:**

1. Mantener la sesión del estudiante.
2. Limpiar la consola del navegador.
3. Abrir la ruta indicada.
4. Comprobar el encabezado y las pestañas disponibles.
5. Revisar la respuesta HTTP y la consola.

**Resultado esperado:**

El marketplace responde con HTTP 200.

Se muestran las pestañas de cursos y búsqueda.

La página presenta anuncios correspondientes a los cursos
matriculados o el mensaje `No hay libros disponibles.`

No aparecen errores PHP ni errores de consola JavaScript.

**Evidencia requerida:** captura del marketplace y estado HTTP.

### SOC-SMK-09: Búsqueda vacía en el marketplace

**Tipo:** Borde.

**Tiempo estimado:** 30 segundos.

**Escenario:** El usuario abre la búsqueda sin introducir texto.

**Datos de entrada:**

- Usuario: `smoke_estudiante2`.
- Parámetro `tab`: `search`.
- Parámetro `search`: cadena vacía.
- Parámetro `page`: 0.

**Pasos de ejecución:**

1. Abrir la siguiente ruta:

   `/local/chuspasocial/marketplace.php?tab=search&search=&page=0`

2. Comprobar que la pestaña de búsqueda esté activa.
3. Revisar el formulario y el mensaje informativo.

**Resultado esperado:**

La página responde con HTTP 200.

Se muestra el formulario y el mensaje `Buscar libros`.

No se presentan resultados de una búsqueda vacía.

No aparecen errores PHP ni JavaScript.

**Evidencia requerida:** captura de la búsqueda vacía.

### SOC-SMK-10: Parámetros inválidos del marketplace

**Tipo:** Inválido.

**Tiempo estimado:** 30 segundos.

**Escenario:** El usuario solicita una pestaña inexistente
y una página negativa.

**Datos de entrada:**

- Usuario: `smoke_estudiante2`.
- Parámetro `tab`: `invalid`.
- Parámetro `page`: -1.

**Pasos de ejecución:**

1. Abrir la siguiente ruta:

   `/local/chuspasocial/marketplace.php?tab=invalid&page=-1`

2. Comprobar la pestaña seleccionada.
3. Revisar el contenido, la paginación y la respuesta HTTP.

**Resultado esperado:**

El sistema utiliza internamente la pestaña `courses`
y normaliza la página negativa a 0.

La respuesta es HTTP 200 y corresponde a la primera página
de los cursos matriculados.

No es obligatorio que cambie la URL visible del navegador.

No aparecen excepciones PHP ni errores JavaScript.

**Evidencia requerida:** captura de la pestaña y respuesta HTTP.

### Dependencias y posibles bloqueos

SOC-SMK-01 es una precondición para los demás casos.

SOC-SMK-03 depende de SOC-SMK-02.

SOC-SMK-04, SOC-SMK-05 y SOC-SMK-07 requieren la publicación
creada en SOC-SMK-03.

SOC-SMK-06 requiere la reacción creada en SOC-SMK-05.

Los casos del marketplace pueden continuar aunque falle el muro,
si la instalación y los permisos correspondientes son correctos.

Durante la revisión de `src/index.php` se observó que
`post_exporter` recibe únicamente `context` y `author`
como datos relacionados.

El método `define_related()` de `post_exporter.php` exige también
`reactions` de tipo entero y `hasreacted` de tipo booleano.

La llamada del muro general no proporciona estos dos valores
en el commit revisado.

Esta discrepancia constituye un posible bloqueo de SOC-SMK-02
y SOC-SMK-03 cuando existan publicaciones visibles en el muro.

La ejecución independiente deberá comprobar si se produce
una excepción por datos relacionados faltantes.

La revisión estática no sustituye la evidencia de ejecución
del commit que finalmente sea probado.

Si se confirma una excepción, registrar el caso afectado como Falla
y los casos dependientes que no puedan ejecutarse como Bloqueado.

No se debe corregir el exportador dentro de esta suite.

Los módulos `comments.js` y `reactions.js` disponen de métodos
`init()` para registrar los eventos de teclado y clic.

En los archivos del muro general y las plantillas consultadas
no se localizaron llamadas explícitas a estos métodos.

Durante SOC-SMK-04 y SOC-SMK-05 se deberá comprobar que
los controles respondan sin inicialización manual desde la consola.

Si los controles no responden, registrar el resultado real
y comprobar si se genera la solicitud AJAX correspondiente.

Los servicios AJAX identificados son:

- `local_chuspasocial_add_comment`.
- `local_chuspasocial_toggle_reaction`.

La ausencia de una solicitud AJAX debe documentarse como evidencia
si impide completar una operación válida.

## 4. Plantilla de registro de resultados

Copiar la siguiente tabla en el informe de ejecución.
Completar una fila por cada ID de la suite.

| ID | Resultado real | Estado (Pasa/Falla/Bloqueado) | Evidencia | Bug (#) |
| --- | --- | --- | --- | --- |
| | | | | |

El informe debe registrar el sistema operativo, las versiones
de las herramientas y el commit SHA exacto probado.

Las evidencias deben corresponder a resultados reales y guardarse
en `tests/manuales/evidencias/smoke-suite/`.

Por cada fallo confirmado se debe abrir un issue de tipo bug
y enlazar su número en la columna correspondiente.

No utilizar palabras clave de cierre al referenciar los bugs.

La ejecución debe ser realizada por una persona distinta
al autor de esta planificación y únicamente después de que
este archivo haya sido fusionado en `dev`.
