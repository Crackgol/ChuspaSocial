# Revisión de privacidad: cumplimiento Privacy API / GDPR

**Fecha:** 2026-12-10
**Rama:** `security/review-privacy-gdpr`
**Issue:** #1390
**Alcance:** `src/classes/privacy/provider.php`, `src/tests/privacy/provider_test.php` y `src/db/install.xml`
**Método:** inventario de tablas y campos de `install.xml`, contraste con la declaración de metadatos, exportación, borrado por contexto, borrado por usuario y obtención de usuarios del provider, y revisión de la cobertura actual de `provider_test.php`.

## Resumen ejecutivo

El provider implementa los tres contratos necesarios de la Privacy API de Moodle
(`metadata\provider`, `request\plugin\provider` y `request\core_userlist_provider`),
y cubre las entidades principales de ChuspaSocial. Sin embargo, **no cubre el 100 %
de las tablas ni de los campos de `install.xml`**.

- Tablas declaradas en `install.xml`: **7**.
- Tablas descritas en `get_metadata()`: **6**; falta `local_chuspasocial_lstcourse`.
- Tablas con datos personales directos (`userid` o equivalente): **6**.
- Tablas consideradas en exportación: **6** de forma directa; los vínculos de
  `local_chuspasocial_lstcourse` no se exportan.
- Tablas consideradas en borrado por usuario: **6** de forma directa;
  `local_chuspasocial_lstcourse` solo se borra como dependencia del anuncio.
- Campos de tabla no declarados en `get_metadata()`: **6** (`post.contentformat`,
  `comment.contentformat`, `comment.hidden`, `listing.descriptionformat`,
  `listing.hidden` y los campos de `lstcourse`).
- Brechas concretas de exportación o borrado: **5** (detalladas en
  [Brechas identificadas](#brechas-identificadas)).
- Cobertura de pruebas del provider: **2 pruebas**, ambas centradas únicamente en
  publicaciones (`local_chuspasocial_post`).

No existe una tabla de notificaciones en `install.xml`. Las notificaciones del
plugin se envían mediante la API de mensajería de Moodle (`src/db/messages.php`),
cuyos datos gestiona el subsistema `core_message`, no una tabla local. Por eso no
hay una tabla de notificaciones que auditar en este issue.

## Fuentes revisadas

| Archivo | Líneas | Uso |
| --- | ---: | --- |
| `src/db/install.xml` | 1-146 | Fuente de verdad del esquema y de los campos. |
| `src/classes/privacy/provider.php` | 1-815 | Provider de privacidad. |
| `src/tests/privacy/provider_test.php` | 1-114 | Pruebas actuales del provider. |
| `src/lang/en/local_chuspasocial.php` | 111-123 | Identificadores de idioma de metadatos. |
| `src/db/messages.php` | 1-45 | Proveedores de mensajería (notificaciones). |

## Inventario de tablas y campos

Las tablas y columnas se obtuvieron directamente de `src/db/install.xml`. La
columna `id` se excluye de la comparación de metadatos porque Moodle la trata como
identificador interno de la tabla, no como dato personal que deba describirse.

| Tabla | Campos de `install.xml` | Campos personales o asociados a un usuario |
| --- | --- | --- |
| `local_chuspasocial_reaction` | `id`, `postid`, `userid`, `type`, `timecreated` | `postid`, `userid`, `type`, `timecreated` |
| `local_chuspasocial_comment` | `id`, `postid`, `userid`, `content`, `contentformat`, `timecreated`, `timemodified`, `hidden` | `postid`, `userid`, `content`, `contentformat`, `timecreated`, `timemodified`, `hidden` |
| `local_chuspasocial_post` | `id`, `userid`, `courseid`, `type`, `content`, `contentformat`, `hidden`, `timecreated`, `timemodified` | `userid`, `courseid`, `type`, `content`, `contentformat`, `hidden`, `timecreated`, `timemodified` |
| `local_chuspasocial_lstcourse` | `id`, `listingid`, `courseid` | `listingid` (relación con un anuncio propiedad de un usuario), `courseid` |
| `local_chuspasocial_report` | `id`, `itemtype`, `itemid`, `reporterid`, `reason`, `status`, `resolvedby`, `timecreated`, `timeresolved` | `itemtype`, `itemid`, `reporterid`, `reason`, `status`, `resolvedby`, `timecreated`, `timeresolved` |
| `local_chuspasocial_listing` | `id`, `userid`, `title`, `author`, `description`, `descriptionformat`, `price`, `externalcontact`, `category`, `status`, `timecreated`, `timemodified`, `hidden` | `userid`, `title`, `author`, `description`, `descriptionformat`, `price`, `externalcontact`, `category`, `status`, `timecreated`, `timemodified`, `hidden` |
| `local_chuspasocial_follow` | `id`, `userid`, `itemtype`, `itemid`, `timecreated` | `userid`, `itemtype`, `itemid`, `timecreated` |

## Contraste con `get_metadata()`

`get_metadata()` está en `provider.php`, líneas 39-100. Declara las tablas
`post`, `comment`, `reaction`, `report`, `follow` y `listing`, y añade enlaces a
los subsistemas `core_tag` y `core_files`.

| Tabla | ¿Declarada? | Campos declarados | Campos de `install.xml` no declarados |
| --- | --- | --- | --- |
| `local_chuspasocial_post` | Sí (líneas 40-48) | `userid`, `courseid`, `type`, `content`, `hidden`, `timecreated`, `timemodified` | `contentformat` |
| `local_chuspasocial_comment` | Sí (líneas 50-56) | `postid`, `userid`, `content`, `timecreated`, `timemodified` | `contentformat`, `hidden` |
| `local_chuspasocial_reaction` | Sí (líneas 58-63) | `postid`, `userid`, `type`, `timecreated` | Ninguno |
| `local_chuspasocial_report` | Sí (líneas 65-74) | `itemtype`, `itemid`, `reporterid`, `reason`, `status`, `resolvedby`, `timecreated`, `timeresolved` | Ninguno |
| `local_chuspasocial_follow` | Sí (líneas 76-81) | `userid`, `itemtype`, `itemid`, `timecreated` | Ninguno |
| `local_chuspasocial_listing` | Sí (líneas 83-94) | `userid`, `title`, `author`, `description`, `price`, `externalcontact`, `category`, `status`, `timecreated`, `timemodified` | `descriptionformat`, `hidden` |
| `local_chuspasocial_lstcourse` | **No** | — | `listingid`, `courseid` |

### Identificadores de idioma de metadatos

`get_metadata()` usa 46 identificadores `privacy:metadata:*`. En
`src/lang/en/local_chuspasocial.php` solo existen correctamente las descripciones
de cuatro tablas:

- `privacy:metadata:local_chuspasocial_post`
- `privacy:metadata:local_chuspasocial_comment`
- `privacy:metadata:local_chuspasocial_reaction`
- `privacy:metadata:local_chuspasocial_report`

El resto no está definido en el archivo de idioma:

- Faltan las descripciones de tabla de `local_chuspasocial_follow` y
  `local_chuspasocial_listing`.
- Faltan los identificadores de los subsistemas `core_tag` y `core_files`.
- Todos los identificadores de campo usan prefijos cortos en el provider
  (`privacy:metadata:post:userid`, `privacy:metadata:comment:content`,
  `privacy:metadata:listing:price`, etc.), pero el archivo de idioma define
  identificadores con el nombre completo de la tabla
  (`privacy:metadata:local_chuspasocial_post:userid`, etc.) o no los define.
- En total, **42 de los 46 identificadores usados por `get_metadata()` no tienen
  traducción definida**.

Esto no implica por sí solo una pérdida de datos, pero impide que la pantalla de
privacidad muestre correctamente qué datos se almacenan y qué finalidad tienen,
por lo que debe corregirse como parte del cumplimiento de la Privacy API.

## Exportación de datos

`export_user_data()` está en `provider.php`, líneas 237-391. Exporta datos en
contextos de curso y de sistema. La siguiente tabla resume qué se exporta y qué
queda fuera.

| Tabla | Exportación actual | ¿Completa respecto de los campos personales? | Observaciones |
| --- | --- | --- | --- |
| `local_chuspasocial_post` | Publicaciones del usuario, con contenido formateado, visibilidad, fechas, archivos y etiquetas (líneas 260-284). | Parcial | No exporta `contentformat` como tal, pero el contenido ya se exporta formateado. |
| `local_chuspasocial_comment` | Comentarios del usuario en publicaciones del contexto (líneas 287-302). | Parcial | No exporta `hidden`. |
| `local_chuspasocial_reaction` | Reacciones del usuario en publicaciones del contexto (líneas 305-319). | Sí | Exporta `postid`, `type` y `timecreated`; el `userid` es el usuario solicitado. |
| `local_chuspasocial_report` | Reportes realizados por el usuario sobre publicaciones, comentarios y anuncios (líneas 322-356). | Parcial | No exporta los reportes en los que el usuario figura como `resolvedby`, aunque `get_contexts_for_userid()` sí incluye esos contextos. Tampoco exporta el campo `resolvedby`. |
| `local_chuspasocial_follow` | Seguimientos realizados por el usuario (líneas 360-367). | Parcial | No exporta los seguidores del usuario (`itemtype = 'user' AND itemid = userid`), aunque `get_contexts_for_userid()` y `get_users_in_context()` sí los consideran. |
| `local_chuspasocial_listing` | Anuncios del usuario, con título, autor, descripción, precio, contacto, estado, fechas y fotos (líneas 370-388). | Parcial | No exporta `category` ni `hidden`. |
| `local_chuspasocial_lstcourse` | No se exporta. | No aplica directamente | No tiene `userid`; son vínculos entre un anuncio y cursos. Si se considera parte de los datos del anuncio, faltaría incluir los cursos vinculados en la exportación del anuncio. |

### Brechas de exportación

1. **Reportes resueltos por el usuario.** `get_contexts_for_userid()` devuelve
   contextos cuando `local_chuspasocial_report.resolvedby = $userid` (líneas 136-144
   y 194-207), pero `export_user_data()` solo consulta `reporterid = $userid`
   (líneas 322-345). Un moderador recibiría un contexto con datos, pero su
   intervención como resolutor no aparecería en la exportación.
2. **Seguidores del usuario.** Se exportan los seguimientos que hace el usuario,
   pero no las filas en las que otros usuarios lo siguen. Esa relación también se
   usa para determinar contextos (líneas 188-190) y usuarios (líneas 662-666).
3. **Campos de anuncios.** `category` está declarado en los metadatos y existe en
   `install.xml`, pero no se exporta. `hidden` tampoco se exporta ni se declara.
4. **Vínculos anuncio-curso.** `local_chuspasocial_lstcourse` no se incluye en la
   exportación del anuncio. No contiene un identificador de usuario directo, pero
   forma parte de la información asociada al anuncio.

## Borrado de datos

### Borrado por contexto

`delete_data_for_all_users_in_context()` está en `provider.php`, líneas 404-465.

| Contexto | Tablas y datos borrados | Cobertura |
| --- | --- | --- |
| Curso | Etiquetas de publicaciones, reportes sobre publicaciones y comentarios, reacciones, comentarios, publicaciones, archivos de publicaciones y vínculos `lstcourse` del curso. | Correcta para los datos del curso. |
| Sistema | Publicaciones, comentarios, reacciones, reportes, seguimientos, vínculos `lstcourse`, anuncios y archivos de publicaciones. | **Incompleta:** no borra el área de archivos `photos` de los anuncios. |

La omisión de `photos` es concreta: el borrado por usuario y por lista de usuarios
sí elimina esa área (líneas 578-581 y 789-792), pero el borrado de todo el contexto
de sistema elimina las filas de `local_chuspasocial_listing` sin borrar sus fotos
(líneas 453-458). Los archivos quedarían huérfanos en el almacenamiento.

### Borrado por usuario

`delete_data_for_user()` está en `provider.php`, líneas 480-600.

| Tabla | Tratamiento | Cobertura |
| --- | --- | --- |
| `local_chuspasocial_post` | Elimina publicaciones del usuario, sus etiquetas, archivos, reacciones y comentarios asociados y reportes sobre ellas. | Correcta. |
| `local_chuspasocial_comment` | Elimina comentarios del usuario y comentarios de otros en publicaciones del usuario. | Correcta. |
| `local_chuspasocial_reaction` | Elimina reacciones del usuario y reacciones de otros en publicaciones del usuario. | Correcta. |
| `local_chuspasocial_report` | Elimina reportes realizados por el usuario y reportes sobre su contenido. | **Incompleta:** no elimina ni anonimiza `resolvedby` cuando el usuario es el resolutor. |
| `local_chuspasocial_follow` | Elimina los seguimientos del usuario y los seguimientos que otros hacen de él. | Correcta. |
| `local_chuspasocial_listing` | Elimina anuncios del usuario, sus fotos, vínculos `lstcourse` y reportes sobre ellos. | Correcta. |
| `local_chuspasocial_lstcourse` | Se elimina al borrar los anuncios del usuario. | Correcta como dependencia. |

### Borrado por lista de usuarios

`delete_data_for_users()` está en `provider.php`, líneas 686-814. Replica el
tratamiento de `delete_data_for_user()` para varios usuarios y mantiene la misma
brecha: no trata `resolvedby` cuando los usuarios de la lista son resolutores de
reportes.

## Obtención de usuarios del contexto

`get_users_in_context()` está en `provider.php`, líneas 613-676.

| Contexto | Usuarios incluidos | Cobertura |
| --- | --- | --- |
| Curso | Autores de publicaciones, comentarios y reacciones; reportantes de publicaciones y comentarios. | **Incompleta:** no incluye a los usuarios que resolvieron reportes (`resolvedby`). |
| Sistema | Los mismos roles del muro general, más seguidores, seguidos, propietarios de anuncios y reportantes de anuncios. | **Incompleta:** no incluye a los usuarios que resolvieron reportes de publicaciones, comentarios o anuncios. |

Esta omisión es relevante porque `get_contexts_for_userid()` sí considera
`resolvedby` para decidir si un usuario tiene datos en un contexto. Si un usuario
solo aparece como resolutor, el flujo de descubrimiento masivo no lo encontrará,
y una exportación o borrado por lista de usuarios podría no alcanzarlo.

## Brechas identificadas

| ID | Tipo | Brecha | Evidencia | Prioridad |
| --- | --- | --- | --- | --- |
| G1 | Metadatos | `local_chuspasocial_lstcourse` no está declarada en `get_metadata()`. | `provider.php:40-94`; `install.xml:71-84` | Media |
| G2 | Metadatos | Faltan campos: `post.contentformat`, `comment.contentformat`, `comment.hidden`, `listing.descriptionformat`, `listing.hidden`. | `provider.php:40-94`; `install.xml:27-70,105-128` | Media |
| G3 | Metadatos / i18n | 42 de 46 identificadores `privacy:metadata:*` no tienen cadena de idioma; los prefijos del provider no coinciden con los del archivo de idioma. | `provider.php:40-97`; `lang/en/local_chuspasocial.php:111-123` | Alta |
| G4 | Exportación | No se exportan los reportes donde el usuario es `resolvedby`, aunque sus contextos sí se devuelven. | `provider.php:136-144,194-207,322-356` | Alta |
| G5 | Exportación | No se exportan los seguidores del usuario; solo los seguimientos que él realiza. | `provider.php:188-190,360-367` | Media |
| G6 | Exportación | No se exportan `listing.category` ni `listing.hidden`; tampoco los vínculos `lstcourse` del anuncio. | `provider.php:370-388`; `install.xml:105-128` | Media |
| G7 | Descubrimiento de usuarios | `get_users_in_context()` no incluye usuarios con `resolvedby` en reportes de curso ni de sistema. | `provider.php:613-676` | Alta |
| G8 | Borrado | `delete_data_for_user()` y `delete_data_for_users()` no eliminan ni anonimizan `resolvedby` cuando el usuario es resolutor. | `provider.php:522-551,729-758` | Alta |
| G9 | Borrado | El borrado de todo el contexto de sistema no elimina el área de archivos `photos` de los anuncios. | `provider.php:453-458` comparado con `provider.php:578-581,789-792` | Alta |
| G10 | Pruebas | `provider_test.php` solo cubre exportación y borrado de publicaciones; no cubre metadatos, contextos, lista de usuarios, borrado por contexto ni las demás tablas. | `provider_test.php:52-113` | Alta |

## Notificaciones

`src/db/install.xml` no define ninguna tabla de notificaciones. El plugin declara
cuatro proveedores de mensajes en `src/db/messages.php`
(`gradepublished`, `newfollower`, `newcomment` y `newreport`) y los envía mediante
la API de mensajería de Moodle. Esos datos son gestionados por `core_message`, que
tiene su propio provider de privacidad; no hay una tabla local que deba declararse
en `get_metadata()`.

Observación separada: `src/tests/local/notification_persistent_test.php` hace
referencia a `local_chuspasocial\local\persistent\notification` y a
`notification::TABLE`, pero no existe esa clase ni esa tabla en el plugin. Esto
queda fuera del alcance de este issue, porque no se refiere a una tabla de
`install.xml`, pero conviene tratarlo en un issue independiente para evitar una
prueba rota o un falso positivo de cobertura.

## Checklist de verificación con PHPUnit

La suite actual solo contiene dos pruebas en `provider_test.php`:

- `test_export_user_data()` (líneas 52-81): exporta una publicación y comprueba
  el contenido exportado.
- `test_delete_data_for_user()` (líneas 86-113): borra una publicación de un
  usuario y comprueba que ya no existe.

Checklist mínima para considerar cubierta la Privacy API:

- [ ] `test_get_metadata` comprueba que las 7 tablas de `install.xml` están
  declaradas, que los campos personales están presentes y que no se declaran
  campos inexistentes.
- [ ] `test_get_metadata_language_strings` comprueba que todos los identificadores
  `privacy:metadata:*` usados por el provider existen en `lang/en` y `lang/es`.
- [ ] `test_get_contexts_for_userid` cubre publicaciones, comentarios, reacciones,
  reportes, seguimientos y anuncios, tanto en contexto de curso como de sistema.
- [ ] `test_get_contexts_for_userid_as_report_resolver` cubre a un usuario que solo
  aparece como `resolvedby`.
- [ ] `test_export_user_data` cubre cada tabla con datos personales y verifica los
  campos exportados, incluyendo etiquetas y archivos.
- [ ] `test_export_user_data_as_report_resolver` verifica la exportación de
  reportes resueltos.
- [ ] `test_export_user_data_followers` verifica que se exportan los seguidores
  del usuario.
- [ ] `test_export_listing_data` verifica `category`, fotos y vínculos
  `lstcourse` del anuncio.
- [ ] `test_delete_data_for_all_users_in_context` cubre un curso y el contexto de
  sistema; en sistema comprueba también que no quedan archivos en el área
  `photos`.
- [ ] `test_delete_data_for_user` cubre todas las tablas, no solo publicaciones.
- [ ] `test_delete_data_for_user_as_report_resolver` verifica que no queda
  `resolvedby` apuntando al usuario borrado.
- [ ] `test_get_users_in_context` verifica autores, reportantes, seguidores,
  propietarios de anuncios y resolutores.
- [ ] `test_delete_data_for_users` cubre el borrado de varios usuarios y la
  limpieza de `resolvedby`.
- [ ] `test_delete_data_for_users` y `test_delete_data_for_user` verifican que no
  quedan archivos huérfanos en `post`, `postimage` ni `photos`.
- [ ] La suite existente sigue pasando sin advertencias.

Comandos de referencia, ejecutados desde la raíz de una instalación de Moodle con
el plugin en `local/chuspasocial`:

```bash
php admin/tool/phpunit/cli/init.php
vendor/bin/phpunit --testsuite local_chuspasocial_testsuite --filter provider_test
vendor/bin/phpunit local/chuspasocial/tests/privacy/provider_test.php
```

También se recomienda ejecutar la validación de privacidad de
`moodle-plugin-ci`, que comprueba los contratos y las cadenas de metadatos:

```bash
moodle-plugin-ci privacy
```

## Recomendaciones

1. Corregir las cadenas de idioma de metadatos y unificar los prefijos usados por
   `get_metadata()` con los definidos en `lang/en` y `lang/es`.
2. Añadir `local_chuspasocial_lstcourse` a la revisión de metadatos o documentar
   formalmente por qué no se considera una tabla con datos personales.
3. Completar los campos declarados que faltan (`contentformat`, `hidden`,
   `descriptionformat`) y decidir si los campos técnicos deben describirse.
4. Exportar los reportes resueltos por el usuario y los seguidores del usuario.
5. Incluir a los resolutores de reportes en `get_users_in_context()`.
6. Borrar o anonimizar `resolvedby` en los borrados por usuario y por lista de
   usuarios.
7. Borrar el área de archivos `photos` en el borrado de todo el contexto de
   sistema.
8. Ampliar `provider_test.php` con la checklist anterior antes de cerrar el
   cumplimiento de la Privacy API.

## Conclusión

El provider está bien encaminado y cubre las entidades principales, pero **no puede
considerarse un cumplimiento completo del 100 %** mientras existan las brechas
G1-G10. Las más relevantes para una solicitud de acceso o supresión son la falta
de exportación y borrado de `resolvedby`, la falta de exportación de seguidores y
la omisión de las fotos de anuncios en el borrado de todo el contexto de sistema.
Este documento deja constancia de las brechas y de la checklist de pruebas
necesaria; la corrección del código debe abordarse en issues independientes para
no mezclar esta auditoría con cambios funcionales.
