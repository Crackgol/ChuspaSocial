# Plan de pruebas manuales de internacionalización ES/EN

## Objetivo y alcance

Verificar la localización en español (`es`) e inglés (`en`) de etiquetas, títulos de navegación, mensajes informativos y validaciones de ChuspaSocial.

| Pantalla | Ruta |
| --- | --- |
| Muro general | `/local/chuspasocial/index.php` |
| Marketplace | `/local/chuspasocial/marketplace.php` |
| Formulario de libros | `/local/chuspasocial/listing_edit.php` |
| Moderación | `/local/chuspasocial/moderation.php` |

Se incluyen estados vacíos, persistencia del idioma, claves sin resolver y permisos. Se excluyen otros idiomas, traducción de contenido de usuarios, rendimiento y modificaciones del código. Esta es una planificación, no una ejecución.

Referencia estática: `c1a27ccac4a391da2254f6a52f4fc73c6d8db96b` de `dev`. Ejecutar únicamente después de integrar el plan en `dev`, por una persona distinta del planificador.

## Entorno y precondiciones

- Moodle 4.5 LTS local, PHP 8.1–8.3 compatible y MariaDB o PostgreSQL compatible.
- Plugin instalado o vinculado en `moodle/local/chuspasocial` y marketplace habilitado.
- Modo de desarrollo o AMD compilado; navegador con consola; paquetes español e inglés instalados.
- Base de datos aislada, sin datos de producción; cursos sin idioma forzado.
- URL base de referencia: `http://localhost/moodle`.

Registrar sistema operativo, versiones de herramientas, Moodle, PHP, base de datos, navegador y SHA realmente probado. Desde la raíz de Moodle ejecutar `php admin/cli/purge_caches.php` antes de comenzar.

| Cuenta | Rol | Curso |
| --- | --- | --- |
| `admin` | Administrador | No aplica |
| `i18n_docente` | Docente editor | I18N-A |
| `i18n_estudiante_a` | Estudiante | I18N-A |
| `i18n_estudiante_b` | Estudiante | I18N-B |
| Invitado | Invitado | Sin matrícula |

Preparar una publicación «Publicación de prueba I18N», comentario «Comentario de prueba I18N», libro «Algebra I18N», autor «Autor de prueba», descripción «Libro para pruebas de idioma», precio `12.50`, asociado a I18N-A, y reporte abierto con motivo «Reporte de prueba I18N». Confirmar permisos de publicación, marketplace y moderación según el rol. Preparar una copia aislada sin publicaciones para estados vacíos.

Para cambiar idioma, iniciar sesión con la cuenta indicada, abrir perfil, Preferencias, Idioma preferido, seleccionar Español o English, guardar y volver a la pantalla. No sustituir la preferencia por parámetros URL. Las cadenas del núcleo se comparan con el paquete instalado; los datos de usuarios y el nombre ChuspaSocial no se traducen.

Pasa: coincide con lo esperado. Falla: diferencia reproducible. Bloqueado: una dependencia impide comprobar el resultado. Registrar errores de carga sin confundirlos con defectos de traducción.

Revisión estática: `src/lang/es/local_chuspasocial.php`, `src/lang/en/local_chuspasocial.php`, `src/index.php`, `src/marketplace.php`, `src/listing_edit.php`, `src/moderation.php` y formularios, permisos y plantillas relacionados. Se identificaron 118 claves en cada idioma con conjuntos iguales, pero esto no garantiza su uso correcto. Las plantillas contienen textos españoles directos para estado vacío, carga adicional y anuncio oficial; moderación presenta posibles tipos técnicos sin localizar. Son observaciones estáticas, no resultados de ejecución.

## Casos de prueba

### SOC-I18N-01 - Muro general en español

**Tipo:** Válido.

**Escenario:** Consultar el muro con publicaciones.

**Datos de entrada:** `i18n_estudiante_a`, `es`, Publicación de prueba I18N.

**Pasos:**

1. Iniciar sesión y guardar el idioma indicado.
2. Abrir `/local/chuspasocial/index.php`.
3. Revisar título, formulario, publicación y comentarios.

**Resultado esperado:**

- El título conserva ChuspaSocial.
- Las etiquetas visibles corresponden a Contenido de la publicación, Imágenes de la publicación, Publicar y Comentarios.
- El contenido de usuario no cambia y no aparecen claves sin resolver.

### SOC-I18N-02 - Muro general en inglés

**Tipo:** Válido.

**Escenario:** Consultar el muro con publicaciones.

**Datos de entrada:** `i18n_estudiante_a`, `en`, Publicación de prueba I18N.

**Pasos:**

1. Iniciar sesión y guardar el idioma indicado.
2. Abrir `/local/chuspasocial/index.php`.
3. Revisar título, formulario, publicación y comentarios.

**Resultado esperado:**

- El título conserva ChuspaSocial.
- Las etiquetas visibles corresponden a Post content, Post images, Publish y Comments.
- El contenido de usuario no cambia y no aparecen claves sin resolver.

### SOC-I18N-03 - Marketplace en español

**Tipo:** Válido.

**Escenario:** Consultar y buscar libros.

**Datos de entrada:** `i18n_estudiante_a`, `es`, Algebra I18N.

**Pasos:**

1. Guardar el idioma indicado.
2. Abrir `/local/chuspasocial/marketplace.php?tab=courses`.
3. Revisar navegación y tarjeta del libro.
4. Abrir búsqueda e introducir Algebra I18N.

**Resultado esperado:**

- Se muestran Buscar libros, Publicar libro y Disponible cuando corresponden.
- Marketplace conserva su nombre; pestañas del núcleo se localizan.
- Título y autor del libro permanecen iguales.

### SOC-I18N-04 - Marketplace en inglés

**Tipo:** Válido.

**Escenario:** Consultar y buscar libros.

**Datos de entrada:** `i18n_estudiante_a`, `en`, Algebra I18N.

**Pasos:**

1. Guardar el idioma indicado.
2. Abrir `/local/chuspasocial/marketplace.php?tab=courses`.
3. Revisar navegación y tarjeta del libro.
4. Abrir búsqueda e introducir Algebra I18N.

**Resultado esperado:**

- Se muestran Search books, Publish book y Available cuando corresponden.
- Marketplace conserva su nombre; pestañas del núcleo se localizan.
- Título y autor del libro permanecen iguales.

### SOC-I18N-05 - Formulario de libros en español

**Tipo:** Válido.

**Escenario:** Consultar el formulario de creación.

**Datos de entrada:** `i18n_estudiante_a`, `es`, Algebra I18N, Autor de prueba, `12.50`.

**Pasos:**

1. Guardar el idioma indicado.
2. Abrir `/local/chuspasocial/listing_edit.php?id=0`.
3. Revisar título, navegación y campos.
4. Introducir los datos indicados.
5. Cancelar sin guardar.

**Resultado esperado:**

- Título y etiquetas: Publicar libro; Título, Autor, Descripción, Precio y Contacto.
- Guardar y cancelar se localizan según Moodle.
- Cancelar devuelve al marketplace sin crear un libro.

### SOC-I18N-06 - Formulario de libros en inglés

**Tipo:** Válido.

**Escenario:** Consultar el formulario de creación.

**Datos de entrada:** `i18n_estudiante_a`, `en`, Algebra I18N, Autor de prueba, `12.50`.

**Pasos:**

1. Guardar el idioma indicado.
2. Abrir `/local/chuspasocial/listing_edit.php?id=0`.
3. Revisar título, navegación y campos.
4. Introducir los datos indicados.
5. Cancelar sin guardar.

**Resultado esperado:**

- Título y etiquetas: Publish book; Title, Author, Description, Price y Contact.
- Guardar y cancelar se localizan según Moodle.
- Cancelar devuelve al marketplace sin crear un libro.

### SOC-I18N-07 - Moderación en español

**Tipo:** Válido.

**Escenario:** Consultar reportes abiertos.

**Datos de entrada:** `admin`, `es`, Reporte de prueba I18N.

**Pasos:**

1. Iniciar sesión como administrador y guardar el idioma.
2. Abrir `/local/chuspasocial/moderation.php`.
3. Localizar el reporte y revisar títulos, encabezados y acciones sin ejecutarlas.

**Resultado esperado:**

- Se muestran Moderación, Reportes abiertos, Motivo del reporte, Ocultar contenido y Ver contenido reportado según las acciones disponibles.
- El motivo e identificador no cambian.

### SOC-I18N-08 - Moderación en inglés

**Tipo:** Válido.

**Escenario:** Consultar reportes abiertos.

**Datos de entrada:** `admin`, `en`, Reporte de prueba I18N.

**Pasos:**

1. Iniciar sesión como administrador y guardar el idioma.
2. Abrir `/local/chuspasocial/moderation.php`.
3. Localizar el reporte y revisar títulos, encabezados y acciones sin ejecutarlas.

**Resultado esperado:**

- Se muestran Moderation, Open reports, Report reason, Hide content y View reported content según las acciones disponibles.
- El motivo e identificador no cambian.

### SOC-I18N-09 - Cambio sucesivo de idioma

**Tipo:** Borde.

**Escenario:** Comprobar persistencia de la preferencia.

**Datos de entrada:** `admin`, secuencia `es`, `en`, `es`.

**Pasos:**

1. Guardar español y visitar las cuatro rutas del alcance (formulario con `id=0`).
2. Guardar inglés y repetir las visitas.
3. Cerrar sesión, volver a entrar y comprobar inglés.
4. Guardar español y repetir las visitas.

**Resultado esperado:**

- Las etiquetas corresponden a cada idioma sin residuos de caché.
- La preferencia persiste y los datos no cambian.

### SOC-I18N-10 - Claves sin resolver

**Tipo:** Borde.

**Escenario:** Buscar marcadores de traducción.

**Datos de entrada:** `admin`, `es` y `en`, patrón `[[clave]]`.

**Pasos:**

1. Guardar español y visitar las cuatro rutas.
2. En cada pantalla ejecutar en consola `document.body.innerText.match(/\[\[[^\]]+\]\]/g) || []`.
3. Revisar también títulos, ayudas y atributos accesibles.
4. Repetir en inglés y registrar ruta y clave de cada coincidencia.

**Resultado esperado:**

- No aparecen marcadores propios de la interfaz; la consulta devuelve un arreglo vacío con los datos de prueba.
- Distinguir contenido de usuario de errores de traducción.

### SOC-I18N-11 - Publicación vacía en español

**Tipo:** Inválido.

**Escenario:** Rechazar contenido vacío.

**Datos de entrada:** `i18n_estudiante_a`, `es`, cadena vacía y tres espacios.

**Pasos:**

1. Guardar el idioma indicado.
2. Abrir `/local/chuspasocial/index.php`.
3. Intentar publicar sin contenido.
4. Repetir con tres espacios y registrar mensajes.

**Resultado esperado:**

- No se crea publicación.
- Si se alcanza la validación del plugin, aparece «La publicación no puede estar vacía.».
- Si una validación previa impide alcanzarla, registrar el mensaje localizado y la limitación.

### SOC-I18N-12 - Publicación vacía en inglés

**Tipo:** Inválido.

**Escenario:** Rechazar contenido vacío.

**Datos de entrada:** `i18n_estudiante_a`, `en`, cadena vacía y tres espacios.

**Pasos:**

1. Guardar el idioma indicado.
2. Abrir `/local/chuspasocial/index.php`.
3. Intentar publicar sin contenido.
4. Repetir con tres espacios y registrar mensajes.

**Resultado esperado:**

- No se crea publicación.
- Si se alcanza la validación del plugin, aparece «The post cannot be empty.».
- Si una validación previa impide alcanzarla, registrar el mensaje localizado y la limitación.

### SOC-I18N-13 - Precio inválido en español

**Tipo:** Inválido.

**Escenario:** Rechazar precios fuera del formato admitido.

**Datos de entrada:** `i18n_estudiante_a`, `es`, título Algebra I18N, autor Autor de prueba; precios `-10`, `0`, `12,50`, `12.345`.

**Pasos:**

1. Guardar el idioma indicado.
2. Abrir `/local/chuspasocial/listing_edit.php?id=0`.
3. Completar campos obligatorios y probar cada precio por separado.
4. Intentar guardar y registrar el mensaje de cada intento.

**Resultado esperado:**

- Ningún precio inválido se guarda.
- Si se alcanza la validación del plugin, aparece «Introduce un precio válido.».
- Registrar cualquier validación previa y su idioma.

### SOC-I18N-14 - Precio inválido en inglés

**Tipo:** Inválido.

**Escenario:** Rechazar precios fuera del formato admitido.

**Datos de entrada:** `i18n_estudiante_a`, `en`, título Algebra I18N, autor Autor de prueba; precios `-10`, `0`, `12,50`, `12.345`.

**Pasos:**

1. Guardar el idioma indicado.
2. Abrir `/local/chuspasocial/listing_edit.php?id=0`.
3. Completar campos obligatorios y probar cada precio por separado.
4. Intentar guardar y registrar el mensaje de cada intento.

**Resultado esperado:**

- Ningún precio inválido se guarda.
- Si se alcanza la validación del plugin, aparece «Please enter a valid price.».
- Registrar cualquier validación previa y su idioma.

### SOC-I18N-15 - Longitud límite de publicación

**Tipo:** Borde.

**Escenario:** Verificar el límite en ambos idiomas.

**Datos de entrada:** `i18n_estudiante_a`, `es` y `en`, textos generados con `copy("A".repeat(2000))` y `copy("A".repeat(2001))` en consola compatible.

**Pasos:**

1. Guardar español y abrir el muro.
2. Pegar el texto de 2000 caracteres e intentar publicar.
3. Pegar el de 2001 e intentar publicar.
4. Registrar validación y repetir en inglés.

**Resultado esperado:**

- 2000 caracteres cumplen el límite; 2001 se rechazan.
- El mensaje de longitud máxima se localiza y el límite no cambia.

### SOC-I18N-16 - Estados vacíos y anuncio oficial

**Tipo:** Borde.

**Escenario:** Comprobar plantillas compartidas.

**Datos de entrada:** `i18n_estudiante_a`, `i18n_docente`, `es` y `en`, búsqueda ZZ-I18N-999999, anuncio Anuncio de prueba I18N.

**Pasos:**

1. En copia aislada sin publicaciones abrir el muro en español e inglés.
2. Buscar ZZ-I18N-999999 en marketplace en ambos idiomas.
3. Si el muro de curso permite anuncios, crear uno con el docente y visualizarlo en ambos idiomas.
4. Si existe un control de carga adicional accesible, revisar su texto y atributo accesible en ambos idiomas.

**Resultado esperado:**

- Estado vacío del muro localizado; marketplace muestra No hay libros disponibles. / No books available.
- Anuncio y carga adicional se localizan cuando son accesibles.
- La ruta inicial del muro no aporta todos los datos para mostrar carga adicional; marcar comprobaciones inaccesibles como bloqueadas, sin inventar resultados.

### SOC-I18N-17 - Estados y tipos de contenido

**Tipo:** Válido.

**Escenario:** Comprobar etiquetas dinámicas.

**Datos de entrada:** `admin`, `es` y `en`, libros de prueba disponibles y vendidos, reportes de prueba.

**Pasos:**

1. Preparar ambos estados de libro.
2. Guardar español y consultar marketplace y moderación.
3. Guardar inglés y repetir.
4. Comparar estados y tipos de contenido sin modificar reportes.

**Resultado esperado:**

- Disponible/Vendido y Available/Sold según idioma cuando sean visibles.
- Identificadores y datos de usuario no cambian.
- Registrar tipos técnicos post, comment o listing si aparecen y distinguir valores internos de etiquetas; documentar estados inaccesibles.

### SOC-I18N-18 - Acceso sin autorización

**Tipo:** Inválido.

**Escenario:** Comprobar permisos independientes del idioma.

**Datos de entrada:** `i18n_estudiante_b`, invitado, `es` y `en`.

**Pasos:**

1. Guardar español con estudiante B e intentar abrir `/local/chuspasocial/moderation.php`.
2. Guardar inglés y repetir.
3. Cerrar sesión y acceder como invitado.
4. Intentar abrir `/local/chuspasocial/index.php` y `/local/chuspasocial/marketplace.php` en ambos idiomas disponibles.

**Resultado esperado:**

- Estudiante sin permiso no accede a moderación.
- Invitado no adquiere permisos de usuario autenticado con configuración por defecto.
- Mensajes de acceso se localizan y no se exponen reportes ni acciones administrativas.

## Plantilla de registro de resultados

Completar únicamente durante la ejecución independiente. Adjuntar evidencia verificable por caso (captura, consola o HTTP), crear un issue por defecto confirmado y referenciarlo sin palabras clave de cierre.

| ID | Resultado real | Estado (Pasa/Falla/Bloqueado) | Evidencia | Bug (#) |
| --- | --- | --- | --- | --- |
| SOC-I18N-01 | | | | |
| SOC-I18N-02 | | | | |
| SOC-I18N-03 | | | | |
| SOC-I18N-04 | | | | |
| SOC-I18N-05 | | | | |
| SOC-I18N-06 | | | | |
| SOC-I18N-07 | | | | |
| SOC-I18N-08 | | | | |
| SOC-I18N-09 | | | | |
| SOC-I18N-10 | | | | |
| SOC-I18N-11 | | | | |
| SOC-I18N-12 | | | | |
| SOC-I18N-13 | | | | |
| SOC-I18N-14 | | | | |
| SOC-I18N-15 | | | | |
| SOC-I18N-16 | | | | |
| SOC-I18N-17 | | | | |
| SOC-I18N-18 | | | | |

Reporte: `tests/reportes/ejecucion-internacionalizacion-es-en.md`.

Evidencias: `tests/manuales/evidencias/internacionalizacion-es-en/`.

No se registran resultados reales porque las pruebas no han sido ejecutadas.
