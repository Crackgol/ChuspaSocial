
# Plan de pruebas manuales: muro por curso y aislamiento de matrícula

## 1. Objetivo y alcance

### Objetivo

Verificar manualmente el funcionamiento del muro privado por curso de ChuspaSocial, comprobando que el acceso y la publicación de contenido respeten la matrícula activa y los permisos definidos en Moodle.

También se verificará la disponibilidad de la publicación de anuncios oficiales para docentes autorizados, su identificación visual y el orden cronológico de las publicaciones.

### Alcance

Esta planificación cubre las siguientes funcionalidades:

| Funcionalidad | Archivo o pantalla relacionada |
| --- | --- |
| Acceso al muro de una materia | `src/course.php` |
| Validación de matrícula activa | `src/course.php` |
| Creación de publicaciones por curso | `src/course.php` y `src/classes/local/post_service.php` |
| Verificación de permisos de publicación | `src/db/access.php` |
| Permiso para publicar anuncios oficiales | `src/classes/local/post_service.php` |
| Formulario de publicación y casilla de anuncio | `src/classes/form/post_form.php` |
| Visualización de publicaciones y anuncios | `src/templates/post.mustache` |
| Orden cronológico del muro | `src/classes/local/post_service.php` |

Ruta de acceso al muro:

`http://localhost/moodle/local/chuspasocial/course.php?id=ID_CURSO`

El valor `ID_CURSO` debe sustituirse por el identificador real de la materia, obtenido de la URL de Moodle.

### Fuera del alcance

Esta suite no contempla:

- Pruebas del muro general.
- Pruebas de comentarios y reacciones.
- Pruebas del marketplace.
- Pruebas de seguimiento de usuarios y etiquetas.
- Pruebas automatizadas PHPUnit.
- Modificaciones del código fuente del plugin.
- Pruebas de rendimiento y carga.

---

## 2. Entorno y precondiciones

### 2.1. Entorno requerido

| Elemento | Configuración |
| --- | --- |
| Plataforma | Moodle 4.5 LTS |
| Instalación | Local |
| PHP | Versión 8.1 a 8.3 |
| Base de datos | MariaDB o PostgreSQL |
| Plugin | ChuspaSocial |
| Ruta del plugin | `moodle/local/chuspasocial` |
| JavaScript | Modo desarrollador o archivos AMD compilados |
| Navegador | Navegador web compatible con Moodle |

### 2.2. Cuentas de prueba

Se necesitan las siguientes cuentas:

| Cuenta | Rol | Matrícula |
| --- | --- | --- |
| admin_muro | Administrador | Acceso administrativo |
| docente_muro | Docente con edición | Curso A y Curso B |
| estudiante_a | Estudiante | Curso A |
| estudiante_b | Estudiante | Curso B |
| invitado_muro | Invitado | Sin matrícula activa |

Los nombres anteriores son identificadores propuestos para crear las cuentas de prueba, no usuarios que se hayan comprobado como existentes.

### 2.3. Cursos de prueba

Crear o seleccionar dos cursos independientes:

| Curso | Nombre corto | Matrícula |
| --- | --- | --- |
| Curso A | SOC-CRS-A | estudiante_a y docente_muro |
| Curso B | SOC-CRS-B | estudiante_b y docente_muro |

Registrar los identificadores reales de ambos cursos:

- ID del Curso A: sustituir por el ID obtenido en Moodle.
- ID del Curso B: sustituir por el ID obtenido en Moodle.

### 2.4. Precondiciones generales

1. Moodle 4.5 LTS debe estar instalado y funcionando.
2. ChuspaSocial debe estar instalado y disponible en `moodle/local/chuspasocial`.
3. El plugin debe encontrarse actualizado en la versión que se va a probar.
4. Las cuentas de prueba deben estar creadas y activas.
5. Los cursos A y B deben estar disponibles.
6. Las matrículas deben encontrarse activas.
7. El docente debe disponer de la capacidad `local/chuspasocial:postannouncement`.
8. Los estudiantes deben disponer de la capacidad `local/chuspasocial:post`, según los permisos definidos en el plugin.
9. El invitado debe tener una sesión de invitado de Moodle para comprobar el acceso.
10. Se debe disponer de acceso al navegador y, cuando sea necesario, a la base de datos para verificar los registros.

---

## 3. Casos de prueba

### SOC-CRS-01. Acceso de estudiante matriculado al muro del curso

**Tipo:** Válido

**Escenario:** Un estudiante con matrícula activa intenta acceder al muro de su materia.

**Datos de entrada:**

- Usuario: `estudiante_a`.
- Rol: `student`.
- Curso: `SOC-CRS-A`.
- URL: `/local/chuspasocial/course.php?id=ID_CURSO_A`.

**Pasos de ejecución:**

1. Iniciar sesión en Moodle con `estudiante_a`.
2. Comprobar que el usuario está matriculado activamente en el Curso A.
3. Abrir la URL del muro del Curso A.
4. Revisar que se muestra el nombre del curso.
5. Comprobar que se visualiza el muro y el formulario de publicación, si tiene la capacidad correspondiente.

**Resultado esperado verificable:**

- Moodle permite acceder al muro del curso.
- Se muestra el nombre de la materia.
- Se muestran las publicaciones correspondientes al curso.
- El formulario de publicación aparece si el usuario tiene `local/chuspasocial:post`.

### SOC-CRS-02. Bloqueo de estudiante no matriculado mediante URL directa

**Tipo:** Inválido

**Escenario:** Un estudiante intenta acceder directamente al muro de una materia donde no tiene matrícula activa.

**Datos de entrada:**

- Usuario: `estudiante_a`.
- Rol: `student`.
- Curso solicitado: `SOC-CRS-B`.
- URL: `/local/chuspasocial/course.php?id=ID_CURSO_B`.

**Pasos de ejecución:**

1. Iniciar sesión con `estudiante_a`.
2. Confirmar que únicamente tiene matrícula activa en el Curso A.
3. Copiar la URL del muro del Curso B.
4. Pegar directamente la URL en el navegador.
5. Intentar acceder al contenido.

**Resultado esperado verificable:**

- Moodle rechaza el acceso al muro del Curso B.
- Se produce el bloqueo por matrícula no activa.
- No se muestran las publicaciones privadas del Curso B.
- No se permite utilizar el formulario para publicar en ese curso.

### SOC-CRS-03. Bloqueo de acceso para invitado

**Tipo:** Inválido

**Escenario:** Un usuario con sesión de invitado intenta acceder al muro privado de una materia.

**Datos de entrada:**

- Usuario: `invitado_muro`.
- Rol: Invitado.
- Curso: `SOC-CRS-A`.
- URL: `/local/chuspasocial/course.php?id=ID_CURSO_A`.

**Pasos de ejecución:**

1. Cerrar la sesión del usuario anterior.
2. Iniciar sesión como invitado en Moodle.
3. Abrir directamente la URL del Curso A.
4. Intentar visualizar las publicaciones.

**Resultado esperado verificable:**

- No se permite acceder al contenido privado del curso.
- No se muestran las publicaciones.
- Se solicita autenticación o se rechaza el acceso por falta de matrícula activa.

### SOC-CRS-04. Publicación de un mensaje dentro del curso correspondiente

**Tipo:** Válido

**Escenario:** Un estudiante matriculado publica un mensaje en el muro de su materia.

**Datos de entrada:**

- Usuario: `estudiante_a`.
- Curso: `SOC-CRS-A`.
- Contenido: `Prueba SOC-CRS-04: material de estudio de la materia.`
- Formato: texto del editor de Moodle.

**Pasos de ejecución:**

1. Iniciar sesión con `estudiante_a`.
2. Acceder al muro del Curso A.
3. Escribir exactamente el contenido indicado.
4. Seleccionar el botón de publicación.
5. Esperar la actualización o redirección de la página.
6. Comprobar que el mensaje aparece en el muro.

**Resultado esperado verificable:**

- La publicación se guarda correctamente.
- El contenido coincide con el texto enviado.
- La publicación queda asociada al Curso A.
- La publicación aparece en el muro del Curso A.

### SOC-CRS-05. Aislamiento de publicaciones entre cursos

**Tipo:** Válido

**Escenario:** Un estudiante del Curso B verifica que no puede visualizar una publicación perteneciente al Curso A.

**Datos de entrada:**

- Autor: `estudiante_a`.
- Lector: `estudiante_b`.
- Curso de origen: `SOC-CRS-A`.
- Curso de destino: `SOC-CRS-B`.
- Texto de identificación: `Prueba SOC-CRS-04: material de estudio de la materia.`

**Pasos de ejecución:**

1. Confirmar que la publicación del SOC-CRS-04 existe en el Curso A.
2. Cerrar la sesión de `estudiante_a`.
3. Iniciar sesión con `estudiante_b`.
4. Acceder al muro del Curso B.
5. Buscar el texto exacto de la publicación del Curso A.
6. Comprobar que no aparece en el muro del Curso B.

**Resultado esperado verificable:**

- El estudiante B visualiza las publicaciones del Curso B.
- No aparece la publicación creada en el Curso A.
- Las publicaciones mantienen su asociación con el curso correspondiente.

### SOC-CRS-06. Verificación del formulario de publicación para estudiantes

**Tipo:** Válido

**Escenario:** Un estudiante matriculado comprueba las opciones disponibles en el formulario.

**Datos de entrada:**

- Usuario: `estudiante_a`.
- Curso: `SOC-CRS-A`.
- Capacidad: `local/chuspasocial:post`.
- Capacidad de anuncios: `local/chuspasocial:postannouncement`.

**Pasos de ejecución:**

1. Iniciar sesión como `estudiante_a`.
2. Acceder al muro del Curso A.
3. Localizar el formulario de publicación.
4. Revisar sus campos y opciones.
5. Comprobar si aparece la casilla para marcar una publicación como anuncio oficial.

**Resultado esperado verificable:**

- Si tiene permiso de publicación, se muestra el formulario.
- No aparece la casilla de anuncio oficial para el estudiante.
- El estudiante puede crear publicaciones normales, siempre que tenga permiso.

### SOC-CRS-07. Disponibilidad de la opción de anuncio oficial para docentes

**Tipo:** Válido

**Escenario:** Un docente autorizado comprueba que dispone de la opción para publicar anuncios oficiales.

**Datos de entrada:**

- Usuario: `docente_muro`.
- Rol: `editingteacher`.
- Curso: `SOC-CRS-A`.
- Capacidad: `local/chuspasocial:postannouncement`.

**Pasos de ejecución:**

1. Iniciar sesión como `docente_muro`.
2. Acceder al muro del Curso A.
3. Localizar el formulario de publicación.
4. Comprobar que aparece la opción de marcar la publicación como anuncio oficial.
5. Verificar que el docente puede seleccionar dicha opción.

**Resultado esperado verificable:**

- El docente dispone del formulario de publicación.
- Se muestra la casilla de anuncio oficial.
- La capacidad `local/chuspasocial:postannouncement` está permitida para el docente.

### SOC-CRS-08. Bloqueo de anuncio oficial para estudiantes

**Tipo:** Inválido

**Escenario:** Un estudiante intenta utilizar la funcionalidad de anuncio oficial.

**Datos de entrada:**

- Usuario: `estudiante_a`.
- Rol: `student`.
- Curso: `SOC-CRS-A`.
- Capacidad: `local/chuspasocial:postannouncement`.
- Contenido: `Prueba SOC-CRS-08: intento de anuncio oficial.`

**Pasos de ejecución:**

1. Iniciar sesión como `estudiante_a`.
2. Abrir el muro del Curso A.
3. Revisar el formulario de publicación.
4. Comprobar que no existe la casilla de anuncio oficial.
5. Intentar acceder a la funcionalidad mediante una manipulación del formulario, si se dispone de un mecanismo de envío verificable.
6. Comprobar que no se crea una publicación de tipo anuncio oficial.

**Resultado esperado verificable:**

- El estudiante no dispone de la casilla de anuncio oficial.
- La capacidad no está concedida al rol estudiante.
- No puede crear anuncios oficiales mediante la interfaz o una solicitud manipulada.

### SOC-CRS-09. Publicación de anuncio oficial por docente autorizado

**Tipo:** Válido

**Escenario:** Un docente autorizado publica un mensaje marcado como anuncio oficial.

**Datos de entrada:**

- Usuario: `docente_muro`.
- Curso: `SOC-CRS-A`.
- Contenido: `Prueba SOC-CRS-09: anuncio oficial de la materia.`
- Campo `announcement`: seleccionado.
- Tipo esperado: `announcement`.

**Pasos de ejecución:**

1. Iniciar sesión como `docente_muro`.
2. Abrir el muro del Curso A.
3. Escribir el contenido indicado.
4. Marcar la casilla de anuncio oficial.
5. Publicar el mensaje.
6. Revisar la publicación generada.
7. Comprobar si aparece el texto `Anuncio oficial` y el icono de megáfono.
8. Cuando se disponga de acceso de consulta a la base de datos, verificar el campo `type` del registro creado.

**Resultado esperado verificable:**

- La publicación se guarda en el Curso A.
- El registro tiene `type = announcement`.
- La tarjeta muestra el texto `Anuncio oficial`.
- La publicación se distingue visualmente de una publicación normal.

**Observación de implementación:**

En la revisión de `dev`, `src/course.php` no transmite `$data->announcement` a `post_service::create_post()`, y este último establece `TYPE_POST`. Por tanto, este caso debe comprobar especialmente si la funcionalidad funciona realmente. Si se guarda como publicación normal, registrar el caso como Falla y documentar la evidencia.

### SOC-CRS-10. Orden cronológico de publicaciones

**Tipo:** Válido

**Escenario:** Se comprueba que las publicaciones más recientes aparecen primero.

**Datos de entrada:**

- Usuario: `docente_muro`.
- Curso: `SOC-CRS-A`.
- Primera publicación: `Prueba SOC-CRS-10-A: publicación anterior.`
- Segunda publicación: `Prueba SOC-CRS-10-B: publicación posterior.`

**Pasos de ejecución:**

1. Iniciar sesión como `docente_muro`.
2. Acceder al muro del Curso A.
3. Publicar el texto `Prueba SOC-CRS-10-A: publicación anterior.`
4. Esperar a que finalice la publicación.
5. Publicar el texto `Prueba SOC-CRS-10-B: publicación posterior.`
6. Recargar el muro.
7. Comparar la posición de ambas publicaciones.

**Resultado esperado verificable:**

- La segunda publicación aparece antes que la primera.
- El orden corresponde a `timecreated DESC`.
- Cuando las fechas coinciden, se utiliza el identificador `id DESC` como segundo criterio.

### SOC-CRS-11. Validación de contenido vacío

**Tipo:** Borde

**Escenario:** Un estudiante intenta publicar un mensaje sin contenido.

**Datos de entrada:**

- Usuario: `estudiante_a`.
- Curso: `SOC-CRS-A`.
- Contenido: cadena vacía `""`.
- Alternativa de prueba: contenido compuesto por espacios `"   "`.

**Pasos de ejecución:**

1. Iniciar sesión como `estudiante_a`.
2. Abrir el muro del Curso A.
3. Dejar vacío el editor de contenido.
4. Intentar publicar.
5. Repetir la prueba introduciendo únicamente espacios.
6. Comprobar el resultado de la validación.

**Resultado esperado verificable:**

- Moodle impide guardar publicaciones sin contenido.
- Se muestra el mensaje de validación correspondiente.
- No se crea un nuevo registro de publicación.

### SOC-CRS-12. Navegación entre páginas del muro

**Tipo:** Borde

**Escenario:** Se comprueba la paginación cuando el curso tiene más de 20 publicaciones visibles.

**Datos de entrada:**

- Usuario: `docente_muro`.
- Curso: `SOC-CRS-A`.
- Publicaciones visibles: 21 o más.
- Parámetro inicial: `page=0`.
- Parámetro siguiente: `page=1`.

**Pasos de ejecución:**

1. Preparar al menos 21 publicaciones visibles en el Curso A.
2. Iniciar sesión con `docente_muro`.
3. Acceder al muro del Curso A.
4. Comprobar las publicaciones de la primera página.
5. Seleccionar la opción para avanzar a la página siguiente.
6. Comprobar que se muestran las publicaciones restantes.
7. Verificar que se puede regresar a la página anterior.

**Resultado esperado verificable:**

- La primera página muestra como máximo 20 publicaciones.
- La página siguiente permite consultar las publicaciones restantes.
- La navegación entre páginas funciona correctamente.
- Las publicaciones mantienen el orden cronológico descendente.

---

## 4. Plantilla de registro de resultados

La siguiente tabla debe utilizarse durante la ejecución real de los casos de prueba.

No se deben marcar pruebas como aprobadas sin haberlas ejecutado y obtenido evidencia.

| ID | Resultado real | Estado (Pasa/Falla/Bloqueado) | Evidencia | Bug (#) |
| --- | --- | --- | --- | --- |
| SOC-CRS-01 | | | | |
| SOC-CRS-02 | | | | |
| SOC-CRS-03 | | | | |
| SOC-CRS-04 | | | | |
| SOC-CRS-05 | | | | |
| SOC-CRS-06 | | | | |
| SOC-CRS-07 | | | | |
| SOC-CRS-08 | | | | |
| SOC-CRS-09 | | | | |
| SOC-CRS-10 | | | | |
| SOC-CRS-11 | | | | |
| SOC-CRS-12 | | | | |
