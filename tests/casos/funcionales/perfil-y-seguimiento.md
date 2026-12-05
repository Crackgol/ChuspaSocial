# Plan de pruebas manuales: perfiles sociales y seguimiento entre usuarios

## 1. Objetivo y alcance

### 1.1. Objetivo

Definir los casos de prueba manuales necesarios para verificar el funcionamiento de los perfiles sociales y el seguimiento entre usuarios del plugin `local_chuspasocial` de Moodle.

Las pruebas permitirán comprobar la visualización de perfiles, los contadores de seguidores y usuarios seguidos, la consulta de publicaciones, las operaciones de seguimiento y cancelación, las validaciones de seguridad y la persistencia de los datos después de recargar la página.

### 1.2. Archivos revisados

La planificación se elaboró tomando como referencia los siguientes archivos de la rama `dev`:

- `src/profile.php`
- `src/classes/local/follow_service.php`
- `src/classes/external/toggle_follow.php`
- `src/amd/src/follow.js`

### 1.3. Funcionalidades incluidas

- Visualización del perfil propio y de otros usuarios.
- Visualización de nombre, fotografía y contadores.
- Consulta de las listas de seguidores y usuarios seguidos.
- Seguimiento y cancelación del seguimiento de usuarios.
- Prevención del auto-seguimiento.
- Prevención de registros duplicados.
- Validación de usuarios inexistentes, eliminados o suspendidos.
- Consulta de publicaciones visibles según los cursos del usuario que visita el perfil.
- Persistencia de los seguimientos después de recargar la página.
- Respuesta de la operación AJAX y actualización del texto del botón.
- Envío de notificaciones al recibir un nuevo seguidor.

### 1.4. Fuera del alcance

No se incluyen pruebas de:

- Creación, edición o eliminación de publicaciones.
- Seguimiento de etiquetas (`tag`).
- Pruebas automatizadas de carga, rendimiento o estrés.
- Pruebas de otras funcionalidades del plugin que no estén relacionadas con perfiles y seguimiento.
- Verificación de la actualización automática del contador mediante AJAX, ya que el archivo `follow.js` revisado no implementa directamente esa actualización.

## 2. Entorno y precondiciones

### 2.1. Entorno requerido

- Plataforma: Moodle 4.5 LTS.
- PHP: versión 8.1, 8.2 u 8.3.
- Base de datos: MariaDB o PostgreSQL.
- Ubicación del plugin: `moodle/local/chuspasocial`.
- Navegador: versión actualizada de Chrome, Firefox o equivalente.
- JavaScript: modo desarrollador habilitado o archivos AMD compilados.
- Plugin `local_chuspasocial` instalado y habilitado.
- Conexión a la base de datos operativa.

### 2.2. Cuentas de prueba

Se deben disponer de las siguientes cuentas:

| Usuario | Nombre de usuario propuesto | Función |
|---|---|---|
| Administrador | `admin_soc` | Administrar y verificar el entorno. |
| Docente | `docente_soc` | Consultar perfiles y realizar pruebas. |
| Estudiante 1 | `estudiante_soc1` | Realizar operaciones de seguimiento. |
| Estudiante 2 | `estudiante_soc2` | Recibir seguimientos y consultar perfiles. |
| Invitado | Cuenta de acceso de invitado | Comprobar las restricciones de acceso. |

Los nombres indicados son identificadores propuestos para las cuentas de prueba. Deben crearse en el entorno antes de ejecutar los casos.

### 2.3. Datos de prueba

Preparar los siguientes datos:

- Crear dos cursos con nombres cortos `CURSO_SOC_A` y `CURSO_SOC_B`.
- Inscribir a `estudiante_soc1` en `CURSO_SOC_A`.
- Inscribir a `estudiante_soc2` en `CURSO_SOC_B`.
- Registrar los ID reales de los usuarios y cursos después de crearlos en Moodle.
- Comprobar que las cuentas utilizadas para consultar perfiles tengan la capacidad `local/chuspasocial:view`.
- Comprobar que las cuentas utilizadas para seguir usuarios tengan la capacidad `local/chuspasocial:follow`.
- Disponer de publicaciones de prueba para `estudiante_soc2`: una publicación general con `courseid = 0`, una publicación del curso A y otra del curso B.
- Preparar una cuenta de usuario eliminada y otra suspendida para las pruebas de validación, cuando sea posible en el entorno.
- Registrar los ID reales de las publicaciones, usuarios y cursos utilizados.

### 2.4. Consideraciones previas

- Los usuarios deben estar creados antes de ejecutar las pruebas.
- El seguimiento se realiza entre cuentas diferentes.
- Para comprobar la persistencia, se debe recargar la página después de cada operación.
- Las pruebas de notificaciones requieren que el sistema de mensajería de Moodle esté correctamente configurado.
- Para verificar los registros de seguimiento se puede consultar la tabla `local_chuspasocial_follow` mediante las herramientas administrativas autorizadas del entorno.
- Los ID de usuarios son generados por Moodle; por ello deben anotarse durante la preparación y utilizarse en las URL y solicitudes correspondientes.

## 3. Casos de prueba

### SOC-PROF-01. Visualización del perfil propio

**Tipo:** Válido.

**Escenario:** Un estudiante consulta su propio perfil.

**Datos de prueba:**
- Usuario autenticado: `estudiante_soc1`.
- ID: ID real asignado por Moodle a `estudiante_soc1`.
- Ruta: `/local/chuspasocial/profile.php?id=ID_ESTUDIANTE_SOC1`.

**Pasos:**
1. Iniciar sesión en Moodle con `estudiante_soc1`.
2. Abrir la ruta del perfil utilizando su ID real.
3. Observar la información presentada.
4. Comprobar el nombre, la fotografía y los contadores de seguidores y seguidos.

**Resultado esperado:**
El sistema muestra el perfil correspondiente al usuario autenticado, su nombre, fotografía y los contadores de seguidores y usuarios seguidos.

### SOC-PROF-02. Visualización del perfil de otro usuario

**Tipo:** Válido.

**Escenario:** Un estudiante consulta el perfil de otro estudiante.

**Datos de prueba:**
- Usuario autenticado: `estudiante_soc1`.
- Usuario consultado: `estudiante_soc2`.
- Ruta: `/local/chuspasocial/profile.php?id=ID_ESTUDIANTE_SOC2`.

**Pasos:**
1. Iniciar sesión con `estudiante_soc1`.
2. Abrir la ruta del perfil de `estudiante_soc2`.
3. Observar el nombre y la fotografía.
4. Verificar que los contadores correspondan al usuario consultado.

**Resultado esperado:**
Se muestra la información del perfil de `estudiante_soc2`, sin presentar los datos personales de `estudiante_soc1` como si fueran los del perfil consultado.

### SOC-PROF-03. Seguir a otro usuario

**Tipo:** Válido.

**Escenario:** Un estudiante comienza a seguir a otro usuario.

**Datos de prueba:**
- Usuario autenticado: `estudiante_soc1`.
- Usuario objetivo: `estudiante_soc2`.
- Componente: `user`.
- Parámetro `itemid`: ID real de `estudiante_soc2`.
- Solicitud AJAX: `local_chuspasocial_toggle_follow`.

**Pasos:**
1. Iniciar sesión con `estudiante_soc1`.
2. Abrir el perfil de `estudiante_soc2`.
3. Pulsar el botón de seguimiento.
4. Esperar la respuesta de la solicitud AJAX.
5. Comprobar el texto y el estado del botón.
6. Verificar que se registre el seguimiento en `local_chuspasocial_follow`.

**Resultado esperado:**
La operación se realiza correctamente, la respuesta contiene `status = true` y `action = followed`, el botón cambia al texto de seguimiento correspondiente y se registra un único seguimiento entre ambos usuarios.

### SOC-PROF-04. Dejar de seguir a un usuario

**Tipo:** Válido.

**Escenario:** Un estudiante cancela un seguimiento existente.

**Datos de prueba:**
- Usuario autenticado: `estudiante_soc1`.
- Usuario objetivo: `estudiante_soc2`.
- Seguimiento previamente registrado entre ambos usuarios.

**Pasos:**
1. Iniciar sesión con `estudiante_soc1`.
2. Abrir el perfil de `estudiante_soc2`.
3. Comprobar que el botón indique que ya existe un seguimiento.
4. Pulsar el botón para dejar de seguir.
5. Esperar la respuesta AJAX.
6. Verificar el registro en la tabla `local_chuspasocial_follow`.

**Resultado esperado:**
La respuesta contiene `status = true` y `action = unfollowed`. El botón cambia al texto «Seguir» y el registro correspondiente al seguimiento deja de existir.

### SOC-PROF-05. Intentar seguirse a sí mismo

**Tipo:** Inválido.

**Escenario:** Un usuario intenta realizar un seguimiento de su propia cuenta.

**Datos de prueba:**
- Usuario autenticado: `estudiante_soc1`.
- `component`: `user`.
- `itemid`: ID real de `estudiante_soc1`.

**Pasos:**
1. Iniciar sesión con `estudiante_soc1`.
2. Identificar su propio ID de usuario.
3. Intentar ejecutar la operación `local_chuspasocial_toggle_follow` con `component = user` y `itemid` igual al ID propio.
4. Observar la respuesta del sistema.
5. Verificar que no se cree un registro de seguimiento propio.

**Resultado esperado:**
La operación es rechazada con una excepción que impide el auto-seguimiento. No se crea ningún registro en `local_chuspasocial_follow` para el seguimiento propio.

### SOC-PROF-06. Consultar un ID de usuario inexistente

**Tipo:** Inválido.

**Escenario:** Se intenta abrir el perfil de un usuario que no existe.

**Datos de prueba:**
- Usuario autenticado: `estudiante_soc1`.
- ID de prueba inexistente: `999999999`.
- Ruta: `/local/chuspasocial/profile.php?id=999999999`.

**Pasos:**
1. Iniciar sesión con `estudiante_soc1`.
2. Introducir la ruta indicada en el navegador.
3. Observar la respuesta de Moodle.

**Resultado esperado:**
Moodle no muestra un perfil inexistente y genera un error porque la búsqueda del usuario utiliza `MUST_EXIST`.

### SOC-PROF-07. Visualización de publicaciones del usuario

**Tipo:** Válido.

**Escenario:** Un estudiante consulta las publicaciones visibles de otro usuario.

**Datos de prueba:**
- Usuario autenticado: `estudiante_soc1`.
- Usuario consultado: `estudiante_soc2`.
- Publicaciones de `estudiante_soc2`:
  - Una publicación general con `courseid = 0`.
  - Una publicación asociada a `CURSO_SOC_A`.
  - Una publicación asociada a `CURSO_SOC_B`.
- Todas las publicaciones deben tener `hidden = 0`.

**Pasos:**
1. Iniciar sesión con `estudiante_soc1`.
2. Comprobar que está inscrito en `CURSO_SOC_A` y no en `CURSO_SOC_B`.
3. Abrir el perfil de `estudiante_soc2`.
4. Revisar las publicaciones mostradas.
5. Comparar las publicaciones visibles con los cursos en los que está inscrito el usuario que consulta el perfil.

**Resultado esperado:**
Se muestra la publicación general y la publicación de `CURSO_SOC_A`. No se muestra la publicación de `CURSO_SOC_B`, porque el usuario que consulta el perfil no está inscrito en ese curso.

### SOC-PROF-08. Persistencia del seguimiento después de recargar

**Tipo:** Válido.

**Escenario:** Se comprueba que el seguimiento permanece registrado después de actualizar la página.

**Datos de prueba:**
- Usuario autenticado: `estudiante_soc1`.
- Usuario seguido: `estudiante_soc2`.
- Seguimiento registrado mediante el botón de seguimiento.

**Pasos:**
1. Iniciar sesión con `estudiante_soc1`.
2. Abrir el perfil de `estudiante_soc2`.
3. Seguir al usuario.
4. Recargar la página del perfil.
5. Comprobar el contador de seguidores.
6. Consultar la lista de seguidores de `estudiante_soc2`.

**Resultado esperado:**
El registro de seguimiento permanece en la base de datos y `estudiante_soc1` aparece en la lista de seguidores de `estudiante_soc2`. El contador refleja el registro existente.

### SOC-PROF-09. Evitar registros duplicados de seguimiento

**Tipo:** Borde.

**Escenario:** Se intenta seguir dos veces al mismo usuario.

**Datos de prueba:**
- Usuario autenticado: `estudiante_soc1`.
- Usuario objetivo: `estudiante_soc2`.
- `component = user`.
- `itemid = ID_ESTUDIANTE_SOC2`.

**Pasos:**
1. Iniciar sesión con `estudiante_soc1`.
2. Ejecutar una operación de seguimiento de `estudiante_soc2`.
3. Comprobar que el seguimiento se haya registrado.
4. Volver a ejecutar la operación de seguimiento desde el servicio `follow_user()` sin eliminar previamente el registro.
5. Consultar los registros existentes para ambos usuarios.

**Resultado esperado:**
El servicio no inserta un segundo registro idéntico. Debe existir un único registro de seguimiento entre `estudiante_soc1` y `estudiante_soc2`.

### SOC-PROF-10. Consultar la lista de seguidores

**Tipo:** Válido.

**Escenario:** Se consulta la lista de usuarios que siguen a un estudiante.

**Datos de prueba:**
- Usuario consultado: `estudiante_soc2`.
- Usuario seguidor: `estudiante_soc1`.
- Parámetro: `list = followers`.
- Ruta: `/local/chuspasocial/profile.php?id=ID_ESTUDIANTE_SOC2&list=followers`.

**Pasos:**
1. Registrar previamente el seguimiento de `estudiante_soc1` hacia `estudiante_soc2`.
2. Iniciar sesión con una cuenta que tenga permiso para consultar el perfil.
3. Abrir la ruta indicada.
4. Revisar los usuarios mostrados en la lista.

**Resultado esperado:**
Se muestra la lista de seguidores de `estudiante_soc2`, incluyendo a `estudiante_soc1` si el seguimiento está registrado y su cuenta no está eliminada.

### SOC-PROF-11. Consultar la lista de usuarios seguidos

**Tipo:** Válido.

**Escenario:** Se consulta a qué usuarios sigue un estudiante.

**Datos de prueba:**
- Usuario consultado: `estudiante_soc1`.
- Usuario seguido: `estudiante_soc2`.
- Parámetro: `list = following`.
- Ruta: `/local/chuspasocial/profile.php?id=ID_ESTUDIANTE_SOC1&list=following`.

**Pasos:**
1. Registrar el seguimiento de `estudiante_soc1` hacia `estudiante_soc2`.
2. Iniciar sesión con una cuenta que tenga permiso para consultar el perfil.
3. Abrir la ruta indicada.
4. Revisar la lista de usuarios seguidos.

**Resultado esperado:**
La lista muestra a `estudiante_soc2`, siempre que su cuenta no esté eliminada.

### SOC-PROF-12. Validar usuario eliminado o suspendido al seguir

**Tipo:** Inválido.

**Escenario:** Se intenta seguir a una cuenta que no está habilitada para recibir seguimientos.

**Datos de prueba:**
- Usuario autenticado: `estudiante_soc1`.
- Usuario objetivo eliminado: cuenta de prueba eliminada.
- Usuario objetivo suspendido: cuenta de prueba suspendida.
- `component = user`.
- `itemid`: ID real de cada cuenta de prueba.

**Pasos:**
1. Iniciar sesión con `estudiante_soc1`.
2. Ejecutar la operación de seguimiento utilizando el ID de la cuenta eliminada.
3. Comprobar que Moodle rechace la operación.
4. Repetir la prueba utilizando el ID de la cuenta suspendida.
5. Verificar que no se creen registros de seguimiento.

**Resultado esperado:**
La operación no se completa para ninguno de los dos usuarios. La validación de `toggle_follow.php` exige que el usuario objetivo tenga `deleted = 0` y `suspended = 0`.

### SOC-PROF-13. Verificar la actualización del botón después de seguir o dejar de seguir

**Tipo:** Válido.

**Escenario:** Se comprueba el cambio visual del botón después de una operación AJAX.

**Datos de prueba:**
- Usuario autenticado: `estudiante_soc1`.
- Usuario objetivo: `estudiante_soc2`.
- Acción: `toggle-follow`.
- Componente: `user`.
- ID del elemento: ID real de `estudiante_soc2`.

**Pasos:**
1. Iniciar sesión con `estudiante_soc1`.
2. Abrir el perfil de `estudiante_soc2`.
3. Pulsar el botón de seguimiento.
4. Observar el texto del botón y su estado.
5. Volver a pulsar el botón para cancelar el seguimiento.
6. Observar nuevamente el texto y el estado.

**Resultado esperado:**
Después de seguir, el botón indica el estado de seguimiento y `aria-pressed` tiene el valor `true`. Después de dejar de seguir, el texto vuelve a «Seguir» y `aria-pressed` tiene el valor `false`. El botón vuelve a habilitarse después de cada operación.

### SOC-PROF-14. Verificar el acceso de un usuario invitado

**Tipo:** Inválido.

**Escenario:** Un visitante sin una sesión de usuario autenticada intenta acceder a un perfil.

**Datos de prueba:**
- Usuario: visitante no autenticado.
- Ruta: `/local/chuspasocial/profile.php?id=ID_ESTUDIANTE_SOC2`.

**Pasos:**
1. Cerrar la sesión de Moodle.
2. Abrir una ventana privada del navegador.
3. Introducir la ruta del perfil.
4. Observar la respuesta de Moodle.

**Resultado esperado:**
La página exige autenticación mediante `require_login()`. El visitante no autenticado debe ser dirigido al proceso de inicio de sesión o recibir la respuesta de acceso correspondiente de Moodle.

## 4. Plantilla de registro de resultados

Completar esta tabla durante la ejecución de las pruebas manuales. No registrar resultados como aprobados sin haber ejecutado el caso y obtenido evidencia.

| ID | Resultado real | Estado (Pasa/Falla/Bloqueado) | Evidencia | Bug (#) |
| --- | --- | --- | --- | --- |
| SOC-PROF-01 | | | | |
| SOC-PROF-02 | | | | |
| SOC-PROF-03 | | | | |
| SOC-PROF-04 | | | | |
| SOC-PROF-05 | | | | |
| SOC-PROF-06 | | | | |
| SOC-PROF-07 | | | | |
| SOC-PROF-08 | | | | |
| SOC-PROF-09 | | | | |
| SOC-PROF-10 | | | | |
| SOC-PROF-11 | | | | |
| SOC-PROF-12 | | | | |
| SOC-PROF-13 | | | | |
| SOC-PROF-14 | | | | |

**Nota:** La ejecución de estos casos debe realizarse después de que el documento de planificación sea fusionado en `dev` y por una persona distinta al autor de la planificación.
