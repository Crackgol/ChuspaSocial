# Recorridos de usuario académicos

## Introducción

Este documento describe cuatro recorridos de usuario (User Journeys) de ChuspaSocial, desde el objetivo inicial hasta el resultado esperado. Los recorridos se basan en las personas definidas en [Personas](../personas.md) y en las pantallas disponibles en la aplicación.

Las emociones representan expectativas y posibles percepciones del usuario durante cada etapa; las fricciones y oportunidades se plantean como aspectos que pueden afectar o mejorar la experiencia.

## 1. Estudiante nuevo que descubre publicaciones por etiquetas y cursos

**Persona relacionada:** Estudiante de segundo semestre. En este recorrido, se considera a un estudiante que utiliza ChuspaSocial por primera vez.

**Objetivo:** Encontrar publicaciones y novedades relacionadas con sus intereses y materias.

### Recorrido por fases

| Fase | Pantalla PHP | Acción del usuario | Emoción o expectativa |
| --- | --- | --- | --- |
| Descubrimiento | `index.php` | Ingresa al muro general y revisa las publicaciones disponibles. | Curiosidad por conocer qué contenido comparte la comunidad. |
| Exploración temática | `tag.php` | Selecciona una etiqueta y consulta las publicaciones asociadas. | Interés al encontrar contenido relacionado con un tema. |
| Consulta del curso | `course.php` | Accede al muro de una materia para revisar publicaciones y novedades del curso. | Confianza al encontrar información vinculada con su actividad académica. |

### Necesidades y expectativas

- Mantenerse informado sobre las publicaciones de sus materias.
- Encontrar novedades relacionadas con sus intereses.
- Consultar el contenido desde espacios organizados por etiquetas y cursos.

### Fricciones

- No encontrar publicaciones relacionadas con el tema que busca.
- No identificar fácilmente qué etiquetas o cursos contienen información relevante.

### Oportunidades

- Mejorar la claridad y visibilidad de las etiquetas.
- Facilitar el acceso a los muros de los cursos y a sus publicaciones.

**Resultado esperado:** El estudiante descubre publicaciones de interés y consulta novedades relacionadas con sus materias.

## 2. Estudiante que vende y compra un libro en el marketplace

**Personas relacionadas:** Vendedor de libros y Estudiante de segundo semestre.

**Objetivo:** Publicar un libro usado para ofrecerlo a otros estudiantes y encontrar libros relacionados con las materias que cursan.

### Recorrido por fases

| Fase | Pantalla PHP | Acción del usuario | Emoción o expectativa |
| --- | --- | --- | --- |
| Acceso al mercado | `marketplace.php` | Consulta los libros disponibles en el marketplace. | Expectativa de encontrar material académico útil. |
| Publicación | `listing_edit.php` | El vendedor registra título, autor, descripción y precio; puede asociar cursos, añadir fotografías y proporcionar un contacto externo. | Confianza al disponer de campos para describir el libro. |
| Búsqueda | `marketplace.php` | El comprador explora los anuncios y puede buscar por título o autor. | Interés y expectativa de encontrar el libro que necesita. |
| Evaluación | `listing.php` | Consulta los detalles del libro, el precio, el vendedor, las fotografías y los cursos asociados. | Mayor seguridad al revisar la información antes de contactar. |
| Contacto | `listing.php` | El comprador utiliza la opción de contacto disponible para comunicarse con el vendedor. | Expectativa de coordinar directamente la compra. |

### Necesidades y expectativas

- Publicar libros con información suficiente para los interesados.
- Encontrar libros relacionados con los cursos del estudiante.
- Consultar el precio y los datos disponibles del vendedor.
- Contactar directamente para coordinar la operación.

### Fricciones

- Encontrar anuncios con información o fotografías insuficientes.
- Tener que coordinar el contacto, la entrega y el pago fuera de la plataforma.

### Oportunidades

- Promover anuncios con descripciones completas y fotografías claras.
- Facilitar la búsqueda de libros por título, autor y cursos relacionados.

**Resultado esperado:** El vendedor publica el libro y el comprador interesado puede consultar sus detalles y contactar al vendedor.

**Restricción del producto:** De acuerdo con el [ADR 0004: No procesar pagos en línea](../adr/0004-no-procesar-pagos-en-linea.md), ChuspaSocial no procesa pagos. El contacto y la coordinación del pago se realizan fuera de la plataforma, entre las partes.

## 3. Docente que publica un anuncio oficial

**Persona relacionada:** Docente.

**Objetivo:** Comunicar información oficial y novedades a los estudiantes de una materia.

### Recorrido por fases

| Fase | Pantalla PHP | Acción del usuario | Emoción o expectativa |
| --- | --- | --- | --- |
| Acceso al curso | `course.php` | Ingresa al muro de la materia que imparte. | Expectativa de disponer de un espacio específico para comunicarse con sus estudiantes. |
| Preparación | `course.php` | Consulta las publicaciones del curso y utiliza el formulario de publicación si cuenta con el permiso correspondiente. | Confianza al encontrar el espacio de publicación; posible frustración si no tiene el permiso requerido. |
| Comunicación | `course.php` | Publica el anuncio para que los estudiantes puedan consultarlo en el muro del curso. | Satisfacción al disponer de un canal centralizado para compartir información. |

### Necesidades y expectativas

- Publicar anuncios oficiales en el espacio de la materia.
- Mantener informados a los estudiantes sobre novedades y actividades.
- Consultar publicaciones relacionadas con sus cursos.

### Fricciones

- No disponer del permiso necesario para publicar anuncios.
- Que los estudiantes no consulten el muro y no vean información importante.

### Oportunidades

- Hacer más visibles los anuncios importantes del curso.
- Facilitar que los estudiantes identifiquen las novedades publicadas.

**Resultado esperado:** El docente publica información oficial en el muro del curso, siempre que cuente con los permisos correspondientes.

## 4. Moderador que atiende un reporte

**Persona relacionada:** Administrador de Moodle, responsable de revisar reportes y gestionar la moderación.

**Objetivo:** Revisar contenido reportado por los usuarios y ocultarlo cuando corresponda.

### Recorrido por fases

| Fase | Pantalla PHP | Acción del usuario | Emoción o expectativa |
| --- | --- | --- | --- |
| Recepción | `moderation.php` | Accede al espacio de moderación para consultar los reportes disponibles. | Necesidad de identificar los casos que requieren atención. |
| Revisión | `moderation.php` | Examina el tipo de contenido reportado y el motivo registrado. | Concentración y expectativa de contar con información suficiente para evaluar el caso. |
| Resolución | `moderation.php` | Si corresponde y cuenta con el permiso de moderación, resuelve el reporte y oculta el contenido. | Alivio al poder atender el caso desde el espacio de moderación. |

### Necesidades y expectativas

- Consultar los reportes recibidos.
- Identificar el contenido reportado y el motivo.
- Resolver los casos y ocultar contenido cuando corresponda.
- Realizar estas acciones de acuerdo con los permisos asignados.

### Fricciones

- Recibir reportes con motivos poco claros.
- Tener varios reportes pendientes de revisión.
- No contar con el permiso necesario para aplicar acciones de moderación.

### Oportunidades

- Facilitar la priorización y revisión de los reportes.
- Presentar claramente el tipo de contenido y el motivo informado.
- Asegurar que los responsables dispongan de los permisos adecuados.

**Resultado esperado:** El moderador revisa el reporte y, cuando corresponde, lo resuelve y oculta el contenido reportado.

## Conclusión

Los cuatro recorridos muestran cómo los estudiantes descubren publicaciones y participan en el marketplace, cómo los docentes comunican anuncios oficiales y cómo los responsables de moderación atienden reportes.

La descripción de fases, pantallas, expectativas, fricciones y oportunidades permite relacionar las necesidades de las personas con las funcionalidades existentes de ChuspaSocial e identificar posibles mejoras en la experiencia de uso.
