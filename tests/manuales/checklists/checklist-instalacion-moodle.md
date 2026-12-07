# Checklist de instalación, actualización y tablas XMLDB en Moodle

## Objetivo y alcance

Verificar la instalación limpia, actualización histórica, esquema XMLDB, capacidades, desinstalación y reinstalación de `local_chuspasocial` en Moodle 4.5 LTS. Se cubren `moodle/local/chuspasocial`, Administración del sitio > Notificaciones (`/admin/index.php`), Vista general de plugins (`/admin/plugins.php`), Definir roles (`/admin/roles/manage.php`), editor XMLDB (`/admin/tool/xmldb/index.php`) y los comandos CLI de instalación/actualización y purga. Se comprueba el registro del plugin y su esquema, no la totalidad de las funciones del muro, marketplace, moderación, rendimiento, seguridad ni internacionalización.

Base de planificación: `520896ebcd499336ba9858876585e2d913c33d5c`. Referencias: `src/version.php`, `src/db/install.xml`, `src/db/upgrade.php`, `src/db/access.php` y `README.md`. Componente `local_chuspasocial`, versión `2026111200`, release `0.1.0`, madurez alfa, requiere Moodle `2024100700`, soporta `[405, 405]`. No existen rutinas propias `db/install.php` ni `db/uninstall.php`; se evalúa el mecanismo estándar de Moodle.

## Entorno y precondiciones

- Moodle 4.5 LTS local, PHP 8.1–8.3, MariaDB o PostgreSQL; ejecutar en ambos motores y registrar resultados separados. Registrar SO, versión de Moodle, PHP, motor, Git, Composer y Node, y SHA completo probado.
- PHP con `max_input_vars >= 5000`, extensiones requeridas por README (incluidas intl, mbstring, XML, zip, gd, curl, sodium y mysqli o pgsql); Composer 2, Node 20 y dependencias de Moodle instaladas mediante `composer install`.
- Usar instalaciones desechables independientes, bases `moodle_ins_web`, `moodle_ins_cli`, `moodle_ins_old_a`, `moodle_ins_old_b` y directorios de datos separados fuera de la raíz web. URL de ejemplo `http://localhost/moodle`; ajustar puerto y ruta a cada instancia. Prefijo de ejemplo `mdl_`; sustituir por el real de `config.php` en todas las consultas.
- Repositorio y Moodle en carpetas hermanas; enlazar `ChuspaSocial/src` a `moodle/local/chuspasocial` o copiarlo completo. Usar copias o worktrees independientes para versiones históricas; nunca cambiar el checkout que sirve otra instancia.
- Activar modo desarrollador (`debug`, `debugdisplay`, `cachejs=false`, `cachetemplates=false`) o compilar AMD según README: `npm install` y `npx grunt amd --root=local/chuspasocial` desde Moodle. Ejecutar `php admin/cli/purge_caches.php` después de cambios.
- Crear cuentas ficticias `admin`, `docente_ins` (editingteacher), `estudiante_a`, `estudiante_b` e invitado de Moodle. Crear cursos `INS-A` e `INS-B`; docente en A, estudiante A en A y estudiante B en B. Usar roles estándar sin overrides; registrar IDs reales. No incluir contraseñas en evidencias.
- Antes de cada caso destructivo tomar snapshot de base, moodledata y código; comprobar que la instancia es de laboratorio. No usar datos institucionales. Restaurar snapshot si falla una actualización; no alterar manualmente versiones registradas ni eliminar tablas para simular migraciones.
- Ejecutar todos los IDs, incluyendo Windows y Linux en sus respectivos entornos. Si falta un entorno o una precondición, registrar Bloqueado y motivo; no declarar Pasa sin evidencia. Abrir un bug por cada fallo confirmado y enlazarlo sin palabra clave de cierre. Guardar capturas y salidas reales por ID y motor, sin secretos. La ejecución corresponde a otra persona tras fusionar este plan en dev.

### Consultas comunes

Ejecutar consultas de solo lectura con el cliente del motor, salvo los datos sintéticos explícitos de los casos. Para MariaDB usar `table_schema = DATABASE()` y para PostgreSQL `table_schema = current_schema()` (ajustar si el esquema real es otro). Los ejemplos siguientes usan el prefijo `mdl_`.

```sql
SELECT table_name FROM information_schema.tables
WHERE table_schema = DATABASE()
AND table_name LIKE 'mdl!_local!_chuspasocial!_%' ESCAPE '!'
ORDER BY table_name;
SELECT name, value FROM mdl_config_plugins
WHERE plugin = 'local_chuspasocial' AND name = 'version';
SELECT name, captype, contextlevel FROM mdl_capabilities
WHERE component = 'local_chuspasocial' ORDER BY name;
```

En PostgreSQL sustituir `DATABASE()` por `current_schema()`. Para columnas consultar `information_schema.columns` filtrando esquema y tabla, con `column_name, data_type, is_nullable, column_default, character_maximum_length, numeric_precision, numeric_scale`. Para índices usar `SHOW INDEX FROM mdl_local_chuspasocial_listing` (MariaDB; repetir por tabla) o `pg_indexes` filtrando `schemaname = current_schema()` y `tablename`. Comparar columnas y unicidad, no nombres físicos generados ni tamaños de enteros específicos de cada motor. Las claves foráneas XMLDB pueden no materializarse como restricciones SQL físicas.

### Inventario esperado del esquema

Los tipos, longitudes, nulabilidad y valores predeterminados se extraen de `install.xml`. `—` indica que no se declara valor o longitud; todos los ID primarios son secuenciales. Comparar también contra el XML del SHA ejecutado y registrar cualquier cambio posterior a la base de planificación.

#### `local_chuspasocial_reaction`

| Campo | Tipo | Longitud | NOT NULL | Default |
| --- | --- | --- | --- | --- |
| `id` | int | 10 | true | — |
| `postid` | int | 10 | true | 0 |
| `userid` | int | 10 | true | 0 |
| `type` | char | 20 | true | like |
| `timecreated` | int | 10 | true | 0 |

Claves: primary (id); foreign (postid) → local_chuspasocial_post(id); foreign (userid) → user(id).

Índices explícitos: (postid, userid) único.

#### `local_chuspasocial_comment`

| Campo | Tipo | Longitud | NOT NULL | Default |
| --- | --- | --- | --- | --- |
| `id` | int | 10 | true | — |
| `postid` | int | 10 | true | 0 |
| `userid` | int | 10 | true | 0 |
| `content` | text | — | true | — |
| `contentformat` | int | 2 | true | 0 |
| `timecreated` | int | 10 | true | 0 |
| `timemodified` | int | 10 | true | 0 |
| `hidden` | int | 1 | true | 0 |

Claves: primary (id); foreign (postid) → local_chuspasocial_post(id); foreign (userid) → user(id).

Índices explícitos: ninguno.

#### `local_chuspasocial_post`

| Campo | Tipo | Longitud | NOT NULL | Default |
| --- | --- | --- | --- | --- |
| `id` | int | 10 | true | — |
| `userid` | int | 10 | true | 0 |
| `courseid` | int | 10 | true | 0 |
| `type` | char | 20 | true | post |
| `content` | text | — | true | — |
| `contentformat` | int | 2 | true | 0 |
| `hidden` | int | 1 | true | 0 |
| `timecreated` | int | 10 | true | 0 |
| `timemodified` | int | 10 | true | 0 |

Claves: primary (id); foreign (userid) → user(id).

Índices explícitos: (courseid, timecreated) no único.

#### `local_chuspasocial_lstcourse`

| Campo | Tipo | Longitud | NOT NULL | Default |
| --- | --- | --- | --- | --- |
| `id` | int | 10 | true | — |
| `listingid` | int | 10 | true | 0 |
| `courseid` | int | 10 | true | 0 |

Claves: primary (id).

Índices explícitos: (listingid, courseid) único; (courseid) no único.

#### `local_chuspasocial_report`

| Campo | Tipo | Longitud | NOT NULL | Default |
| --- | --- | --- | --- | --- |
| `id` | int | 10 | true | — |
| `itemtype` | char | 20 | true | — |
| `itemid` | int | 10 | true | — |
| `reporterid` | int | 10 | true | — |
| `reason` | text | — | true | — |
| `status` | char | 20 | true | open |
| `resolvedby` | int | 10 | false | — |
| `timecreated` | int | 10 | true | — |
| `timeresolved` | int | 10 | false | — |

Claves: primary (id).

Índices explícitos: (status) no único; (itemtype, itemid) no único.

#### `local_chuspasocial_listing`

| Campo | Tipo | Longitud | NOT NULL | Default |
| --- | --- | --- | --- | --- |
| `id` | int | 10 | true | — |
| `userid` | int | 10 | true | 0 |
| `title` | char | 255 | true | — |
| `author` | char | 255 | true | — |
| `description` | text | — | false | — |
| `descriptionformat` | int | 4 | true | 1 |
| `price` | number | 10,2 | true | 0 |
| `externalcontact` | char | 255 | false | — |
| `category` | char | 100 | false | — |
| `status` | char | 20 | true | available |
| `timecreated` | int | 10 | true | 0 |
| `timemodified` | int | 10 | true | 0 |
| `hidden` | int | 1 | true | 0 |

Claves: primary (id).

Índices explícitos: (status, timecreated) no único; (userid) no único.

#### `local_chuspasocial_follow`

| Campo | Tipo | Longitud | NOT NULL | Default |
| --- | --- | --- | --- | --- |
| `id` | int | 10 | true | — |
| `userid` | int | 10 | true | — |
| `itemtype` | char | 10 | true | — |
| `itemid` | int | 10 | true | — |
| `timecreated` | int | 10 | true | — |

Claves: primary (id).

Índices explícitos: (userid, itemtype, itemid) único; (itemtype, itemid) no único.

### Capacidades esperadas

Prefijo `local/chuspasocial:`; contexto sistema = 10, curso = 50. Los arquetipos son los declarados en access.php, no una garantía de permisos efectivos en instalaciones personalizadas.

| Capacidad | Tipo | Contexto | Arquetipos CAP_ALLOW |
| --- | --- | --- | --- |
| report | write | 10 | user |
| postannouncement | write | 50 | editingteacher, manager |
| view | read | 10 | user |
| follow | write | 10 | user |
| comment | write | 10 | user, student, teacher, editingteacher |
| react | write | 10 | user, student, teacher, editingteacher |
| viewmarketplace | read | 10 | user |
| createlisting | write | 10 | user |
| post | write | 10 | user, student, teacher, editingteacher |
| moderate | write | 10 | manager |

## Casos de prueba

### SOC-CHK-INS-01 — Requisitos del entorno

**Tipo:** Válido

**Escenario:** Requisitos del entorno en el entorno de laboratorio indicado.

**Datos de entrada:** `php -v`, `php -m`, `php -i`, `composer -V`, `node -v`, `git rev-parse HEAD`; `SELECT VERSION();`.

**Pasos de ejecución:**

1. Ejecutar los comandos y guardar salidas.
2. Comprobar versión Moodle en Administración del sitio > Notificaciones y requisitos PHP en Entorno.
3. Verificar directorios y conexión al motor.

**Resultado esperado:** Moodle 4.5, PHP 8.1–8.3, motor MariaDB/PostgreSQL y requisitos satisfechos; SHA registrado.

### SOC-CHK-INS-02 — Enlace simbólico Linux

**Tipo:** Válido

**Escenario:** Enlace simbólico Linux en el entorno de laboratorio indicado.

**Datos de entrada:** Desde Moodle: `ln -s "$(pwd)/../ChuspaSocial/src" local/chuspasocial`; `readlink -f local/chuspasocial`.

**Pasos de ejecución:**

1. Comprobar que el destino no existe y que el repositorio tiene el SHA objetivo.
2. Crear enlace y comprobar `test -f local/chuspasocial/version.php`.
3. Comparar `sha256sum local/chuspasocial/version.php ../ChuspaSocial/src/version.php`.

**Resultado esperado:** Enlace resuelve a src y ambos hashes coinciden; no se copia una carpeta src anidada.

### SOC-CHK-INS-03 — Junction Windows

**Tipo:** Válido

**Escenario:** Junction Windows en el entorno de laboratorio indicado.

**Datos de entrada:** Desde Moodle: `New-Item -ItemType Junction -Path local\chuspasocial -Target (Resolve-Path ..\ChuspaSocial\src).Path`.

**Pasos de ejecución:**

1. Comprobar ausencia del destino.
2. Crear junction y ejecutar `Get-Item local\chuspasocial
3. Format-List LinkType,Target`.
4. Comparar `Get-FileHash local\chuspasocial\version.php` con el archivo original.

**Resultado esperado:** Junction apunta a src; version.php accesible y hashes iguales.

### SOC-CHK-INS-04 — Instalación mediante copia

**Tipo:** Válido

**Escenario:** Instalación mediante copia en el entorno de laboratorio indicado.

**Datos de entrada:** Desde Moodle en Linux: `cp -a ../ChuspaSocial/src local/chuspasocial`; Windows: `Copy-Item ..\ChuspaSocial\src local\chuspasocial -Recurse`.

**Pasos de ejecución:**

1. Usar instancia sin plugin ni destino previo.
2. Copiar y verificar version.php, db/install.xml y db/access.php directamente bajo el destino.
3. Comparar archivos con `git diff --no-index ../ChuspaSocial/src local/chuspasocial`.

**Resultado esperado:** Copia completa, sin diferencias ni carpeta src anidada; no se requiere enlace.

### SOC-CHK-INS-05 — Instalación web

**Tipo:** Válido

**Escenario:** Instalación web en el entorno de laboratorio indicado.

**Datos de entrada:** Instancia `moodle_ins_web`, Moodle instalado sin plugin, código objetivo enlazado o copiado, cuenta admin.

**Pasos de ejecución:**

1. Abrir `/admin/index.php` como admin.
2. Confirmar detección de ChuspaSocial y continuar la actualización de base de datos.
3. Abrir `/admin/plugins.php` y ejecutar consultas comunes.

**Resultado esperado:** Instalación finaliza sin excepción, plugin registrado con versión 2026111200 y siete tablas.

### SOC-CHK-INS-06 — Instalación CLI

**Tipo:** Válido

**Escenario:** Instalación CLI en el entorno de laboratorio indicado.

**Datos de entrada:** Instancia `moodle_ins_cli` sin plugin registrado, código objetivo presente; `php admin/cli/upgrade.php --non-interactive`.

**Pasos de ejecución:**

1. Desde raíz Moodle ejecutar comando y guardar salida y código de retorno.
2. Ejecutar `php admin/cli/purge_caches.php`.
3. Consultar versión y tablas.

**Resultado esperado:** Código de retorno 0, versión 2026111200 y siete tablas; sin errores DDL.

### SOC-CHK-INS-07 — Creación de las siete tablas

**Tipo:** Válido

**Escenario:** Creación de las siete tablas en el entorno de laboratorio indicado.

**Datos de entrada:** Consulta de tablas de la sección común; instalaciones web y CLI.

**Pasos de ejecución:**

1. Ejecutar consulta en cada instalación y motor.
2. Comparar conjunto exacto con inventario.
3. Consultar `SELECT COUNT(*)` en cada tabla antes de cargar fixtures.

**Resultado esperado:** Existen exactamente las siete tablas declaradas, sin tablas adicionales con el prefijo del plugin; registrar conteos iniciales.

### SOC-CHK-INS-08 — Campos XMLDB

**Tipo:** Válido

**Escenario:** Campos XMLDB en el entorno de laboratorio indicado.

**Datos de entrada:** Inventario de campos y consulta de information_schema.columns.

**Pasos de ejecución:**

1. Obtener metadatos de las siete tablas.
2. Comparar nombres, tipos equivalentes, longitudes, nulabilidad, defaults y secuencias con el inventario.
3. Revisar especialmente category, hidden, price y resolvedby/timeresolved.

**Resultado esperado:** Todos los campos coinciden semánticamente; category admite NULL, hidden tiene default 0, price tiene precisión 10 y escala 2.

### SOC-CHK-INS-09 — Claves e índices XMLDB

**Tipo:** Válido

**Escenario:** Claves e índices XMLDB en el entorno de laboratorio indicado.

**Datos de entrada:** Inventario; SHOW INDEX o pg_indexes; editor XMLDB.

**Pasos de ejecución:**

1. Inspeccionar claves e índices de cada tabla.
2. Comparar las siete primarias y los índices explícitos por columnas y unicidad.
3. Revisar las cinco referencias foráneas declaradas en XMLDB sin exigir restricciones físicas.

**Resultado esperado:** Primarias e índices coinciden con el XML; registrar diferencias reales y distinguir representación propia del motor.

### SOC-CHK-INS-10 — Duplicados en índices únicos

**Tipo:** Inválido

**Escenario:** Duplicados en índices únicos en el entorno de laboratorio indicado.

**Datos de entrada:** IDs reales U=estudiante_a, P=publicación de prueba, L=anuncio de prueba, C=INS-A, V=estudiante_b; pares (P,U), (L,C), triple (U,user,V).

**Pasos de ejecución:**

1. En una copia desechable crear publicación y anuncio de prueba o usar fixtures del caso 16.
2. Insertar una reacción con postid=P, userid=U, type=like, timecreated=1700000000; repetir el mismo par.
3. Insertar vínculo listingid=L, courseid=C y repetir; insertar follow userid=U,itemtype=user,itemid=V,timecreated=1700000000 y repetir. Usar INSERT sin id, una transacción independiente por intento y rollback tras error.
4. Consultar COUNT(*) por cada combinación y restaurar snapshot.

**Resultado esperado:** Cada segundo INSERT es rechazado por unicidad y queda una sola fila por combinación antes de restaurar; guardar error real del motor.

### SOC-CHK-INS-11 — Registro de capacidades

**Tipo:** Válido

**Escenario:** Registro de capacidades en el entorno de laboratorio indicado.

**Datos de entrada:** Consulta de capacidades y tabla de diez capacidades esperadas.

**Pasos de ejecución:**

1. Ejecutar consulta tras instalación limpia.
2. Comparar nombre, tipo y contexto de cada capacidad.
3. En Definir roles revisar permisos declarados para arquetipos estándar.

**Resultado esperado:** Diez capacidades registradas, nueve de sistema y una de curso; permisos coinciden con access.php en roles estándar.

### SOC-CHK-INS-12 — Permisos de docente y estudiantes

**Tipo:** Válido

**Escenario:** Permisos de docente y estudiantes en el entorno de laboratorio indicado.

**Datos de entrada:** Cuentas docente_ins, estudiante_a y estudiante_b; cursos INS-A e INS-B.

**Pasos de ejecución:**

1. En Definir roles comprobar permisos del rol usuario autenticado y profesor editor.
2. Usar Comprobar permisos en contexto sistema y curso A/B para las cuentas.
3. Verificar postannouncement del docente en A y ausencia en estudiantes, y moderate no concedida a estos usuarios.

**Resultado esperado:** Usuarios autenticados tienen view/post según rol estándar; docente editor puede anunciar en A, estudiantes no; no tienen moderate por defecto.

### SOC-CHK-INS-13 — Permisos de invitado

**Tipo:** Inválido

**Escenario:** Permisos de invitado en el entorno de laboratorio indicado.

**Datos de entrada:** Cuenta invitado estándar, sin overrides; capacidad local/chuspasocial:post y moderate.

**Pasos de ejecución:**

1. Comprobar permisos efectivos del invitado en contexto sistema.
2. Revisar también view y createlisting.
3. Intentar abrir `/local/chuspasocial/index.php` como invitado y registrar respuesta.

**Resultado esperado:** No se conceden las capacidades indicadas; acceso protegido rechazado o redirigido, sin creación de datos.

### SOC-CHK-INS-14 — Migración category

**Tipo:** Válido

**Escenario:** Migración category en el entorno de laboratorio indicado.

**Datos de entrada:** Origen `921bdf7` versión 2026101800; destino SHA objetivo versión 2026111200; instancia moodle_ins_old_a.

**Pasos de ejecución:**

1. Instalar origen limpio con sus siete tablas y comprobar versión registrada y ausencia de category.
2. Crear fixture de anuncio del caso 16 y guardar snapshot.
3. Sustituir código por destino sin desinstalar y ejecutar upgrade CLI y purga.
4. Consultar category y versión registrada.

**Resultado esperado:** category CHAR(100) nullable existe una vez; anuncio previo conserva datos y category es NULL; versión final 2026111200. También se aplican los dos hidden.

### SOC-CHK-INS-15 — Migración hidden

**Tipo:** Válido

**Escenario:** Migración hidden en el entorno de laboratorio indicado.

**Datos de entrada:** Origen `3bc76d0` versión 2026111100; destino SHA objetivo; instancia moodle_ins_old_b.

**Pasos de ejecución:**

1. Instalar origen y comprobar category presente y hidden ausente en comment y listing.
2. Crear fixtures del caso 16 y snapshot.
3. Sustituir código sin desinstalar y ejecutar upgrade CLI y purga.
4. Consultar columnas hidden y filas previas.

**Resultado esperado:** Ambos hidden existen una vez, NOT NULL y default 0; filas anteriores tienen 0, category se conserva y versión final 2026111200.

### SOC-CHK-INS-16 — Conservación de datos durante actualización

**Tipo:** Borde

**Escenario:** Conservación de datos durante actualización en el entorno de laboratorio indicado.

**Datos de entrada:** En cada origen usar IDs reales U y P; texto `INS-POST-16`, comentario `INS-COMMENT-16`, título `INS-LIBRO-16`, autor `Autor QA`, precio 12.50, timestamp 1700000000.

**Pasos de ejecución:**

1. Antes de los casos 14 y 15 insertar fixtures con SQL indicado abajo en la base aislada; guardar IDs y exportar filas.
2. En origen B asignar category=QA; en A no incluir columna inexistente.
3. Ejecutar actualización correspondiente y volver a consultar las mismas filas por ID.
4. Comparar todos los valores previos y los nuevos campos; guardar conteos y evidencia.

**Resultado esperado:** IDs, textos, precio y relaciones se conservan; category queda NULL en A y QA en B; hidden=0 en ambos. No se pierden filas ni se duplican.

#### Fixtures SQL para los casos 14–16

Sustituir U por el ID real del estudiante y P por el ID generado por el primer INSERT (consultarlo por contenido y userid). Ejecutar solo en la base de laboratorio histórica, una vez por origen. Registrar también el ID del anuncio. No insertar columnas aún inexistentes.

```sql
INSERT INTO mdl_local_chuspasocial_post
(userid, courseid, type, content, contentformat, hidden, timecreated, timemodified)
VALUES (U, 0, 'post', 'INS-POST-16', 0, 0, 1700000000, 1700000000);
INSERT INTO mdl_local_chuspasocial_comment
(postid, userid, content, contentformat, timecreated, timemodified)
VALUES (P, U, 'INS-COMMENT-16', 0, 1700000000, 1700000000);
INSERT INTO mdl_local_chuspasocial_listing
(userid, title, author, price, status, timecreated, timemodified)
VALUES (U, 'INS-LIBRO-16', 'Autor QA', 12.50, 'available', 1700000000, 1700000000);
```

En origen B actualizar únicamente el anuncio de prueba con `UPDATE mdl_local_chuspasocial_listing SET category = 'QA' WHERE id = L;` (L es su ID real). Guardar `SELECT *` de las tres filas antes y después. Para el caso 10 en versión actual pueden reutilizarse estas inserciones porque hidden tiene default 0. Restaurar snapshots al finalizar.

### SOC-CHK-INS-17 — Actualización repetida sin cambios

**Tipo:** Borde

**Escenario:** Actualización repetida sin cambios en el entorno de laboratorio indicado.

**Datos de entrada:** Instancia ya actualizada a 2026111200; `php admin/cli/upgrade.php --non-interactive`.

**Pasos de ejecución:**

1. Guardar metadatos y conteos de las siete tablas.
2. Ejecutar upgrade dos veces, guardando códigos de salida.
3. Comparar versión, metadatos y conteos.

**Resultado esperado:** No hay migraciones pendientes ni duplicación de campos; versión y datos permanecen iguales, retorno 0.

### SOC-CHK-INS-18 — Ubicación incorrecta

**Tipo:** Inválido

**Escenario:** Ubicación incorrecta en el entorno de laboratorio indicado.

**Datos de entrada:** Instancia limpia sin plugin; copia en `moodle/local/chuspasocial/src/` en lugar de raíz esperada.

**Pasos de ejecución:**

1. Crear solo la estructura incorrecta en laboratorio.
2. Comprobar ausencia de `local/chuspasocial/version.php` y abrir Notificaciones.
3. Registrar respuesta y consultar registro y tablas.
4. Retirar la copia incorrecta y restaurar snapshot.

**Resultado esperado:** Moodle no instala correctamente el componente desde la ubicación errónea; no queda registrado como instalación exitosa ni crea las siete tablas. Registrar diagnóstico real.

### SOC-CHK-INS-19 — Desinstalación limpia

**Tipo:** Válido

**Escenario:** Desinstalación limpia en el entorno de laboratorio indicado.

**Datos de entrada:** Instancia desechable actualizada, admin, snapshot; `/admin/plugins.php`.

**Pasos de ejecución:**

1. Registrar tablas, capacidades, versión, usuarios y cursos de control.
2. En Vista general de plugins seleccionar Desinstalar ChuspaSocial y confirmar.
3. Retirar únicamente copia o enlace del plugin (sin borrar el repositorio destino); purgar cachés.
4. Consultar tablas, capacidades, config_plugins y verificar usuarios/cursos de control.

**Resultado esperado:** No quedan tablas del plugin, capacidades ni configuración propia; usuarios y cursos del núcleo permanecen. No hay reinstalación pendiente tras retirar código.

### SOC-CHK-INS-20 — Reinstalación después de desinstalar

**Tipo:** Borde

**Escenario:** Reinstalación después de desinstalar en el entorno de laboratorio indicado.

**Datos de entrada:** Instancia del caso 19; código del SHA objetivo y upgrade CLI.

**Pasos de ejecución:**

1. Confirmar ausencia de tablas y registro del plugin.
2. Volver a enlazar o copiar código y ejecutar upgrade CLI y purga.
3. Repetir consultas de casos 07, 08 y 11.
4. Buscar fixtures INS-POST-16 e INS-LIBRO-16 si existían antes de desinstalar.

**Resultado esperado:** Se recrean siete tablas y diez capacidades, versión 2026111200; fixtures eliminados no reaparecen; sin errores de tablas existentes.

## Plantilla de registro de resultados

Copiar una tabla por motor y entorno. Dejar resultados vacíos hasta la ejecución real.

| ID | Resultado real | Estado (Pasa/Falla/Bloqueado) | Evidencia | Bug (#) |
| --- | --- | --- | --- | --- |
| SOC-CHK-INS-01 | | | | |
| SOC-CHK-INS-02 | | | | |
| SOC-CHK-INS-03 | | | | |
| SOC-CHK-INS-04 | | | | |
| SOC-CHK-INS-05 | | | | |
| SOC-CHK-INS-06 | | | | |
| SOC-CHK-INS-07 | | | | |
| SOC-CHK-INS-08 | | | | |
| SOC-CHK-INS-09 | | | | |
| SOC-CHK-INS-10 | | | | |
| SOC-CHK-INS-11 | | | | |
| SOC-CHK-INS-12 | | | | |
| SOC-CHK-INS-13 | | | | |
| SOC-CHK-INS-14 | | | | |
| SOC-CHK-INS-15 | | | | |
| SOC-CHK-INS-16 | | | | |
| SOC-CHK-INS-17 | | | | |
| SOC-CHK-INS-18 | | | | |
| SOC-CHK-INS-19 | | | | |
| SOC-CHK-INS-20 | | | | |
