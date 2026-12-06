# Benchmarking de plataformas sociales y LMS

## 1. Introducción

Este documento presenta un análisis comparativo de ChuspaSocial frente a distintas soluciones utilizadas para la comunicación, interacción y colaboración en comunidades educativas.

El análisis contempla las siguientes alternativas:

- Foros nativos de Moodle.
- Plugins sociales para Moodle.
- Grupos externos de WhatsApp, Telegram y Facebook.
- Plataformas open source Elgg y HumHub.

El objetivo es identificar las ventajas competitivas de ChuspaSocial, sus limitaciones actuales y las oportunidades de diferenciación para su evolución dentro de una institución universitaria.

## 2. Alcance y criterios de comparación

Se consideran cuatro criterios principales:

| Criterio | Descripción |
|---|---|
| Privacidad institucional | Capacidad de mantener la comunidad dentro de un entorno administrado por la institución y controlar el acceso a la información. |
| Integración por curso | Capacidad de relacionar las publicaciones y conversaciones con las materias y la matrícula de los estudiantes. |
| Moderación | Herramientas para gestionar permisos, revisar reportes y controlar contenido inapropiado. |
| Marketplace de libros | Capacidad de publicar, consultar y buscar libros académicos, facilitando el contacto entre compradores y vendedores. |

**Consideración metodológica:** La comparación es cualitativa y se basa en funcionalidades documentadas públicamente y en las capacidades identificadas en el repositorio de ChuspaSocial. No representa pruebas de rendimiento ni una evaluación exhaustiva de todas las extensiones disponibles.

## 3. Soluciones analizadas

### 3.1. Foros nativos de Moodle

Los foros son actividades integradas en Moodle que permiten crear discusiones, responder publicaciones y organizar la participación dentro de los cursos.

Entre sus características se encuentran:

- Integración directa con los cursos.
- Participación de usuarios matriculados.
- Configuración de grupos separados o visibles.
- Gestión de roles y permisos.
- Suscripción y seguimiento de discusiones.

**Ventajas:**
- Forman parte del entorno institucional Moodle.
- Aprovechan las cuentas y matrículas existentes.
- Permiten organizar discusiones académicas por curso.
- No requieren instalar una plataforma social independiente.

**Limitaciones frente a ChuspaSocial:**
- Su estructura se orienta principalmente a discusiones y actividades académicas.
- No ofrecen por sí solos un marketplace de libros integrado.
- No reúnen necesariamente en un único muro las publicaciones sociales, etiquetas, seguidores y anuncios de distintas materias.

### 3.2. Plugins sociales de Moodle

Los plugins sociales amplían las capacidades de Moodle mediante funcionalidades de interacción, perfiles, publicaciones y comunidades.

Sus características dependen del plugin instalado, su versión y su configuración.

**Ventajas:**
- Pueden ampliar las funciones sociales del LMS.
- Algunos ofrecen muros, perfiles o espacios de interacción.
- Pueden aprovechar la autenticación y los usuarios de Moodle.
- Se integran en el entorno administrado por la institución.

**Limitaciones frente a ChuspaSocial:**
- Las funcionalidades varían entre plugins.
- La integración con cursos y matrículas depende de cada implementación.
- La moderación y los permisos pueden requerir configuración adicional.
- No debe asumirse que todos incluyen un marketplace académico de libros.

ChuspaSocial busca reunir en un mismo plugin el muro social, las publicaciones por materia, las etiquetas, las notificaciones, la moderación y el marketplace de libros.

### 3.3. Grupos externos: WhatsApp, Telegram y Facebook

Los grupos externos permiten crear comunidades de comunicación sin necesidad de instalar un sistema dentro de Moodle.

**WhatsApp**

- Facilita la comunicación mediante grupos y comunidades.
- Permite administrar participantes y controlar algunas acciones de los miembros.
- Dispone de opciones para reportar contenido y gestionar miembros.

**Telegram**

- Ofrece grupos de gran tamaño.
- Permite definir administradores con permisos específicos.
- Incorpora temas, mensajes fijados, herramientas antispam y controles de participación.

**Facebook**

- Permite crear grupos públicos o privados.
- Incluye roles de administración y moderación.
- Dispone de herramientas para administrar publicaciones y participantes.

**Ventajas generales:**
- Son herramientas conocidas por muchos usuarios.
- Facilitan la comunicación rápida.
- Ofrecen aplicaciones móviles y notificaciones.
- Disponen de herramientas de administración y moderación.

**Limitaciones frente a ChuspaSocial:**
- La administración de los grupos depende de cada plataforma y sus responsables.
- No existe una relación nativa con la matrícula de Moodle.
- La identidad de los participantes no queda necesariamente vinculada a una cuenta institucional verificada.
- Las publicaciones académicas pueden quedar dispersas entre distintos grupos y conversaciones.
- No cuentan con un marketplace de libros vinculado automáticamente a las materias de Moodle.

### 3.4. Elgg

Elgg es una plataforma open source orientada a la creación de redes sociales y comunidades digitales.

Entre sus funcionalidades se encuentran:

- Perfiles de usuario.
- Grupos.
- Flujos de actividad.
- Mensajes y notificaciones.
- Plugins para ampliar funcionalidades.
- Controles de acceso a contenidos.

**Ventajas:**
- Permite construir comunidades sociales personalizadas.
- Ofrece controles de acceso granulares.
- Dispone de un sistema extensible mediante plugins.
- Puede instalarse y administrarse en infraestructura propia.

**Limitaciones frente a ChuspaSocial:**
- La integración con Moodle y sus matrículas requiere trabajo adicional.
- La organización por materias no está vinculada automáticamente a los cursos Moodle.
- El marketplace de libros necesitaría una extensión o desarrollo específico.
- La institución debe gestionar la instalación, configuración y mantenimiento de la plataforma.

### 3.5. HumHub

HumHub es una plataforma open source de red social e intranet que organiza la interacción mediante usuarios, espacios y contenidos.

Entre sus funcionalidades se encuentran:

- Perfiles de usuario.
- Espacios públicos o privados.
- Publicaciones, comentarios y reacciones.
- Roles y permisos.
- Notificaciones.
- Módulos para ampliar las capacidades de la plataforma.

**Ventajas:**
- Permite crear comunidades privadas o públicas.
- Dispone de espacios con miembros y permisos propios.
- Puede instalarse en infraestructura administrada por la institución.
- Cuenta con módulos para ampliar sus funcionalidades.

**Limitaciones frente a ChuspaSocial:**
- La relación entre espacios y matrículas Moodle requiere integración adicional.
- La administración de usuarios y cursos debe coordinarse con Moodle.
- El marketplace académico de libros no constituye una funcionalidad central del producto base.
- Requiere administrar una plataforma adicional.

## 4. Tabla comparativa

La siguiente tabla resume las diferencias desde la perspectiva de una institución universitaria.

| Solución | Privacidad institucional | Integración por curso | Moderación | Marketplace de libros |
|---|---|---|---|---|
| ChuspaSocial | Alta: utiliza cuentas institucionales de Moodle. | Alta: muro por materia y visibilidad según matrícula. | Reportes, permisos y ocultamiento de contenido. | Integrado: anuncios vinculados a materias y contacto con vendedores. |
| Foros nativos Moodle | Alta: funciona dentro del LMS institucional. | Alta: actividades asociadas a cursos y grupos. | Roles, permisos y gestión de discusiones. | No incluido de forma nativa. |
| Plugins sociales Moodle | Depende de la configuración y del plugin. | Variable según el plugin y su integración. | Variable según las funcionalidades disponibles. | Depende de extensiones o desarrollo adicional. |
| WhatsApp | Depende de la administración de grupos y de las políticas de la plataforma externa. | Manual: los grupos se organizan mediante invitaciones y administración de participantes. | Administradores, eliminación de mensajes y gestión de miembros. | No es una función académica integrada. |
| Telegram | Depende de la configuración de privacidad y del tipo de grupo. | Manual: requiere crear y administrar grupos por materia. | Permisos de administradores, antispam y controles de participación. | No es una función académica integrada. |
| Facebook Groups | Depende de la configuración pública o privada del grupo. | Manual: requiere administrar grupos y participantes. | Roles de administrador y moderador, y herramientas de gestión. | No está vinculado nativamente a la matrícula Moodle. |
| Elgg | Puede instalarse en infraestructura propia y configurar controles de acceso. | Requiere integración o configuración adicional con Moodle. | Permisos y funcionalidades ampliables mediante plugins. | Requiere plugin o desarrollo específico. |
| HumHub | Puede instalarse en infraestructura propia y crear redes privadas. | Requiere integrar los espacios con los cursos y matrículas Moodle. | Roles, permisos y administración de espacios. | Requiere módulos o desarrollo adicional. |

**Importante:** Una valoración alta de privacidad no significa que el sistema garantice por sí solo la seguridad de los datos. La configuración, el alojamiento, las políticas institucionales y la administración también influyen.

## 5. Ventajas estratégicas de ChuspaSocial

### 5.1. Identidad institucional

Una de las principales ventajas de ChuspaSocial es que utiliza el sistema de autenticación de Moodle.

Esto permite que:

- Los usuarios ingresen con sus cuentas institucionales.
- Las publicaciones estén asociadas a usuarios identificados dentro de la comunidad universitaria.
- La institución administre los permisos mediante las capacidades de Moodle.
- La interacción social ocurra dentro del entorno académico existente.

En comparación con los grupos externos, se reduce la dependencia de cuentas personales y de invitaciones manuales para identificar a los participantes de la comunidad.

La identidad institucional también facilita que las publicaciones y los anuncios estén vinculados a una comunidad universitaria concreta.

### 5.2. Aislamiento según matrícula Moodle

ChuspaSocial utiliza la información de matriculación de Moodle para relacionar a los estudiantes con los cursos correspondientes.

Esto permite:

- Mostrar el muro de una materia a sus participantes.
- Evitar que usuarios no matriculados accedan al contenido restringido de ese curso.
- Asociar anuncios de libros con una o varias materias.
- Mostrar libros disponibles relacionados con los cursos del usuario.

Esta característica representa una ventaja frente a los grupos externos, donde la incorporación y eliminación de participantes suele depender de la administración manual.

El aislamiento por matrícula debe entenderse como una ventaja de integración y control de acceso, siempre que las matrículas, permisos y reglas de visibilidad estén correctamente configurados.

### 5.3. Marketplace académico integrado

ChuspaSocial incorpora un espacio para publicar y consultar libros vinculados a materias.

Entre sus características se encuentran:

- Publicaciones con título, autor, descripción y precio.
- Fotografías del libro.
- Asociación con una o varias materias.
- Búsqueda por título o autor.
- Consulta de libros relacionados con los cursos del estudiante.
- Contacto con el vendedor mediante mensajería de Moodle.

Esta funcionalidad conecta el intercambio de material académico con la información de los cursos.

El marketplace facilita el contacto entre estudiantes, pero no procesa pagos en línea. La compra y el pago se acuerdan directamente entre las partes, conforme al ADR-004 del proyecto.

## 6. Oportunidades de diferenciación priorizadas

Las siguientes oportunidades se proponen considerando las ventajas actuales de ChuspaSocial y las capacidades que podrían fortalecer su posicionamiento.

| Prioridad | Oportunidad | Justificación | Impacto esperado |
|---|---|---|---|
| Alta | Fortalecer el aislamiento por matrícula Moodle. | Es una ventaja diferenciadora frente a grupos externos y comunidades independientes. | Mayor control de acceso y pertinencia del contenido académico. |
| Alta | Mejorar la visibilidad de anuncios oficiales. | Permite aprovechar la identidad institucional y los espacios por materia. | Comunicación académica más clara y centralizada. |
| Alta | Consolidar el marketplace vinculado a materias. | Diferencia a ChuspaSocial de los foros y grupos de comunicación general. | Facilita el intercambio de libros dentro de la comunidad universitaria. |
| Media | Ampliar las herramientas de moderación. | La gestión de reportes y permisos es importante para mantener una comunidad institucional. | Mayor capacidad de control y atención de contenido reportado. |
| Media | Mejorar las notificaciones y el descubrimiento de publicaciones. | Facilita que estudiantes y docentes encuentren información relevante. | Mayor participación y consulta de contenidos. |
| Media | Ampliar las opciones de búsqueda y filtrado. | Ayuda a localizar publicaciones, temas y libros académicos. | Mejor experiencia de navegación. |
| Baja | Incorporar indicadores de actividad social. | Permitiría comprender qué contenidos y espacios tienen mayor participación. | Información útil para futuras decisiones de producto. |

## 7. Conclusiones

El análisis muestra que ChuspaSocial compite en un espacio donde existen herramientas consolidadas para la comunicación y colaboración académica.

Los foros nativos de Moodle destacan por su integración directa con los cursos. Los plugins sociales pueden ampliar las capacidades del LMS, mientras que WhatsApp, Telegram y Facebook facilitan la comunicación mediante grupos externos. Por su parte, Elgg y HumHub permiten construir comunidades sociales personalizables y administradas en infraestructura propia.

La principal diferenciación de ChuspaSocial no consiste en reemplazar todas esas herramientas, sino en reunir funcionalidades sociales y académicas dentro de Moodle.

Sus ventajas estratégicas son:

1. Identidad institucional mediante las cuentas de Moodle.
2. Integración de publicaciones con los cursos y sus matrículas.
3. Organización de contenido mediante muros por materia y etiquetas.
4. Moderación integrada con permisos y reportes.
5. Marketplace de libros relacionado con las materias.

Para fortalecer su propuesta de valor, se recomienda priorizar el control de acceso basado en matrícula, la visibilidad de anuncios oficiales, la evolución del marketplace y las herramientas de moderación.

## 8. Fuentes de consulta

- [Moodle Docs: Groups](https://docs.moodle.org/405/en/Groups_course_settings)
- [Moodle Docs: Forum settings](https://docs.moodle.org/25/en/Forum_settings)
- [WhatsApp: Staying Safe](https://www.whatsapp.com/communities/learning/staying-safe)
- [Telegram FAQ](https://telegram.org/faq)
- [Meta: Facebook Groups](https://about.fb.com/news/2025/11/facebook-update-group-admins-flexibility-protecting-member-privacy/)
- [Elgg: Features](https://elgg.org/about.php)
- [Elgg Documentation](https://learn.elgg.org/en/stable/)
- [HumHub Documentation](https://docs.humhub.org/docs/about/humhub)
- [HumHub: Modules](https://www.humhub.com/modules/)
- [ChuspaSocial: README](../../README.md)
- [ChuspaSocial: Personas](../personas.md)
- [ChuspaSocial: Requerimientos](../requerimientos.md)
- [ADR-004: No procesar pagos en línea](../adr/0004-no-procesar-pagos-en-linea.md)
