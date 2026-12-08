# Runbook operativo de ChuspaSocial en Moodle

## 1. Objetivo y alcance

Este documento describe los procedimientos operativos para instalar, actualizar, mantener y recuperar el plugin `local_chuspasocial` en una instalación Moodle de producción.

Está dirigido a administradores de Moodle y personal responsable de la operación de la plataforma.

Los procedimientos contemplan:

- Instalación del plugin mediante archivo ZIP.
- Verificación de requisitos y configuración.
- Ejecución del cron de Moodle.
- Purga de cachés.
- Respaldo de base de datos, `moodledata` y archivos del plugin.
- Actualización del plugin.
- Desactivación de emergencia del marketplace.
- Diagnóstico de errores JavaScript y AMD.
- Recuperación y rollback.
- Verificaciones posteriores a los cambios.

**Importante:** los comandos utilizan rutas de ejemplo. Deben adaptarse a la instalación real del servidor antes de ejecutarlos.

## 2. Información general del plugin

| Elemento | Valor |
|---|---|
| Nombre del componente | `local_chuspasocial` |
| Tipo de plugin | Plugin local de Moodle |
| Directorio de instalación | `local/chuspasocial` |
| Directorio fuente del repositorio | `src/` |
| Versión de Moodle documentada | 4.5 LTS |
| Versión de PHP documentada | 8.1, 8.2 u 8.3 |
| Versión de lanzamiento documentada | 0.1.0 |
| Moneda predeterminada del marketplace | BOB |

El plugin utiliza funcionalidades de Moodle como mensajería, etiquetas, tareas programadas y almacenamiento de archivos.

## 3. Requisitos y comprobaciones previas

Antes de realizar operaciones en producción, verificar los siguientes requisitos.

### 3.1. Versiones del entorno

La guía de despliegue del proyecto documenta los siguientes requisitos:

| Componente | Versión requerida |
|---|---|
| Moodle | 4.5 LTS |
| PHP | 8.1, 8.2 u 8.3 |
| Base de datos | Compatible con Moodle 4.5 |

Para consultar la versión de PHP:

```bash
php -v
```

La versión de Moodle puede consultarse desde:

**Administración del sitio → Notificaciones**.

### 3.2. Permisos y directorios

Comprobar que el directorio de datos de Moodle esté fuera del directorio público y que el usuario del servidor web tenga permisos de escritura.

Ejemplo:

```bash
ls -ld /var/www/moodledata
sudo -u www-data test -w /var/www/moodledata && echo "moodledata con escritura para www-data"
```

También se debe verificar que el usuario del servidor web tenga acceso al directorio del plugin.

### 3.3. Configuración de funcionalidades requeridas

ChuspaSocial utiliza la mensajería de Moodle y el sistema de etiquetas.

Consultar sus valores desde la raíz de Moodle:

```bash
php admin/cli/cfg.php --name=messaging
php admin/cli/cfg.php --name=usetags
```

Ambos ajustes deben estar habilitados.

Si se encuentran desactivados, se pueden habilitar desde la consola:

```bash
php admin/cli/cfg.php --name=messaging --set=1
php admin/cli/cfg.php --name=usetags --set=1
```

También pueden configurarse desde la Administración del sitio.

## 4. Instalación mediante archivo ZIP

### 4.1. Obtener el paquete

1. Acceder a la sección Releases del repositorio ChuspaSocial.
2. Descargar el archivo `local_chuspasocial.zip` correspondiente a la versión que se desea instalar.
3. Comprobar que el archivo descargado corresponda al plugin y no a un ZIP genérico con una estructura de directorios incorrecta.

### 4.2. Instalar desde Moodle

1. Iniciar sesión con una cuenta de Administrador del sitio.
2. Acceder a **Administración del sitio → Plugins → Instalar plugins**.
3. Localizar la sección **Cargar un archivo ZIP**.
4. Seleccionar `local_chuspasocial.zip`.
5. En el tipo de plugin, seleccionar **Local plugin (local)**.
6. Pulsar **Instalar plugin desde archivo ZIP**.
7. Revisar la verificación de requisitos y compatibilidad.
8. Continuar con el procedimiento de instalación.
9. Cuando Moodle solicite actualizar la base de datos, seleccionar **Actualizar base de datos de Moodle ahora**.

### 4.3. Verificar la instalación

Comprobar que:

- Moodle reconoce el componente `local_chuspasocial`.
- El plugin aparece en la vista general de plugins.
- No se presentan errores durante la actualización de la base de datos.
- La instalación no presenta advertencias de permisos o requisitos.
- El acceso al plugin está disponible para los usuarios autorizados.

## 5. Configuración y mantenimiento rutinario

### 5.1. Configuración del plugin

Los ajustes se encuentran en:

**Administración del sitio → Plugins → Plugins locales → ChuspaSocial**.

Los parámetros documentados son:

| Ajuste | Variable | Valor predeterminado |
|---|---|---|
| Habilitar marketplace | `enablemarketplace` | `1` |
| Longitud máxima de publicación | `maxpostlength` | `2000` |
| Máximo de imágenes por publicación | `maxpostimages` | `4` |
| Publicaciones por página | `postsperpage` | `20` |
| Moneda | `currency` | `BOB` |

Después de modificar los valores, pulsar **Guardar cambios**.

### 5.2. Ejecución del cron de Moodle

ChuspaSocial utiliza tareas programadas de Moodle para notificaciones y procesos en segundo plano.

El cron debe ejecutarse cada minuto.

Editar el crontab del usuario del servidor web:

```bash
sudo crontab -u www-data -e
```

Agregar la siguiente entrada, ajustando la ruta a la instalación:

```bash
* * * * * /usr/bin/php /var/www/moodle/admin/cli/cron.php > /dev/null
```

Para comprobar que Moodle está ejecutando las tareas:

1. Acceder a **Administración del sitio → Servidor → Tareas → Tareas programadas**.
2. Revisar la columna de última ejecución.
3. Confirmar que las tareas presentan ejecuciones recientes.
4. Revisar **Administración del sitio → Notificaciones** si aparecen advertencias relacionadas con el cron.

Si el cron no se ejecuta durante un período prolongado, revisar el crontab, la ruta de PHP y los permisos del usuario que ejecuta el proceso.

### 5.3. Purga de cachés

Después de una actualización o modificación que afecte los archivos del plugin, se recomienda purgar las cachés de Moodle.

Desde la raíz de la instalación:

```bash
php admin/cli/purge_caches.php
```

También se puede realizar desde la interfaz de administración de Moodle.

Después de la purga, volver a cargar la página y comprobar que el plugin funciona correctamente.

## 6. Procedimiento de respaldo

Antes de actualizar, modificar o realizar operaciones de recuperación, generar un respaldo.

El respaldo debe incluir:

1. Base de datos de Moodle.
2. Directorio `moodledata`.
3. Directorio del plugin `local/chuspasocial`.
4. Archivo de configuración de Moodle, cuando corresponda a la política de respaldo del servidor.

**La base de datos y `moodledata` deben respaldarse de forma coordinada**, preferentemente durante una ventana de mantenimiento, para evitar inconsistencias entre los registros y los archivos almacenados.

### 6.1. Activar el modo mantenimiento

Desde la raíz de Moodle:

```bash
php admin/cli/maintenance.php --enable
```

### 6.2. Respaldar la base de datos

El comando depende del motor de base de datos utilizado.

Ejemplo para MariaDB o MySQL:

```bash
mysqldump -u USUARIO -p NOMBRE_BASE_DATOS > respaldo-moodle.sql
```

El administrador debe sustituir los valores de ejemplo por las credenciales y el nombre de la base de datos correspondientes.

### 6.3. Respaldar moodledata

Ejemplo:

```bash
tar -czf respaldo-moodledata.tar.gz /var/www/moodledata
```

### 6.4. Respaldar el plugin

```bash
cp -a /var/www/moodle/local/chuspasocial /root/respaldo-chuspasocial
```

### 6.5. Verificar los respaldos

Antes de continuar:

- Confirmar que el archivo de respaldo de la base de datos existe.
- Comprobar que el archivo comprimido de `moodledata` se generó correctamente.
- Verificar que la copia del plugin contiene sus archivos.
- Guardar los respaldos en una ubicación protegida y con acceso restringido.
- Registrar la fecha, hora y versión del plugin respaldado.

No continuar con una actualización si los respaldos no se han completado correctamente.

## 7. Actualización del plugin

Este procedimiento permite actualizar `local_chuspasocial` a una nueva versión.

### 7.1. Preparación

1. Informar a los usuarios sobre la ventana de mantenimiento.
2. Confirmar que existe un respaldo válido.
3. Descargar el nuevo archivo `local_chuspasocial.zip` desde Releases.
4. Verificar que la versión descargada sea la que se desea instalar.

### 7.2. Activar mantenimiento

Desde la raíz de Moodle:

```bash
php admin/cli/maintenance.php --enable
```

### 7.3. Reemplazar los archivos del plugin

Si se realiza la actualización manual desde el servidor, se debe reemplazar el directorio anterior y no copiar la nueva versión encima de los archivos existentes.

Ejemplo:

```bash
rm -rf /var/www/moodle/local/chuspasocial
```

Descomprimir el nuevo paquete:

```bash
unzip local_chuspasocial.zip -d /var/www/moodle/local/
```

El resultado esperado debe contener:

```text
/var/www/moodle/local/chuspasocial/version.php
```

Restablecer los permisos correspondientes:

```bash
chown -R www-data:www-data /var/www/moodle/local/chuspasocial
```

Los comandos deben ejecutarse únicamente después de confirmar las rutas y el respaldo.

### 7.4. Ejecutar la actualización de Moodle

Desde la raíz de Moodle:

```bash
sudo -u www-data php admin/cli/upgrade.php --non-interactive
```

Este comando ejecuta las actualizaciones de la base de datos requeridas por Moodle y los plugins instalados.

Comprobar que el proceso finalice correctamente y que no se presenten excepciones.

Como alternativa, el administrador puede acceder a:

**Administración del sitio → Notificaciones**.

Moodle detectará la nueva versión y permitirá ejecutar la actualización desde la interfaz.

### 7.5. Purgar cachés y finalizar

Una vez completada la actualización:

```bash
php admin/cli/purge_caches.php
php admin/cli/maintenance.php --disable
```

No desactivar el modo mantenimiento si la actualización terminó con errores o existen verificaciones pendientes.

## 8. Desactivación de emergencia del marketplace

Si se detecta un incidente relacionado con el marketplace, el administrador puede desactivar temporalmente esta funcionalidad sin desinstalar el plugin.

### 8.1. Desactivar desde la administración de Moodle

1. Iniciar sesión como Administrador del sitio.
2. Acceder a **Administración del sitio → Plugins → Plugins locales → ChuspaSocial**.
3. Localizar el ajuste **Habilitar marketplace**.
4. Desmarcar la opción.
5. Pulsar **Guardar cambios**.

El ajuste corresponde a:

```text
local_chuspasocial/enablemarketplace
```

Su valor predeterminado es `1` (habilitado). Al desactivarlo, el valor debe quedar en `0`.

### 8.2. Verificar la desactivación

Después de guardar:

- Comprobar que el marketplace ya no esté disponible para los usuarios.
- Confirmar que las demás funcionalidades del plugin continúen funcionando.
- Registrar el motivo de la desactivación.
- Informar a los responsables de la plataforma.
- Investigar el incidente antes de volver a habilitar la funcionalidad.

La desactivación del marketplace no equivale a desinstalar ChuspaSocial ni a eliminar sus datos.

### 8.3. Reactivación

Cuando el incidente haya sido resuelto:

1. Acceder nuevamente a los ajustes de ChuspaSocial.
2. Activar **Habilitar marketplace**.
3. Guardar los cambios.
4. Comprobar el acceso al marketplace.
5. Registrar la fecha y el resultado de la reactivación.

## 9. Diagnóstico de errores JavaScript y AMD

ChuspaSocial utiliza recursos JavaScript y módulos AMD integrados con Moodle.

Cuando una pantalla del plugin presenta errores de interacción, carga incompleta o componentes que no responden, realizar las siguientes comprobaciones.

### 9.1. Revisar la consola del navegador

1. Abrir la página donde se presenta el problema.
2. Abrir las herramientas de desarrollador del navegador.
3. Seleccionar la pestaña **Console**.
4. Recargar la página.
5. Identificar errores JavaScript, módulos no encontrados o fallos de carga.

Registrar el mensaje de error y la URL de la página afectada.

### 9.2. Revisar los recursos de red

En la pestaña **Network**:

- Comprobar si los archivos JavaScript se cargan correctamente.
- Identificar respuestas HTTP de error.
- Verificar si existen archivos AMD que no se encuentran disponibles.
- Revisar si el navegador está utilizando recursos antiguos almacenados en caché.

### 9.3. Purgar las cachés de Moodle

Ejecutar:

```bash
php admin/cli/purge_caches.php
```

Volver a cargar la página y comprobar si el error persiste.

### 9.4. Revisar los archivos y permisos

Comprobar:

- Que los archivos del plugin estén presentes.
- Que los recursos JavaScript correspondan a la versión instalada.
- Que el usuario del servidor web tenga permisos de lectura.
- Que no existan archivos incompletos después de una actualización.

### 9.5. Consultar los registros

Revisar los registros de Moodle y los registros del servidor web o PHP según la configuración del entorno.

En Moodle, consultar:

**Administración del sitio → Informes → Registros**.

No realizar cambios directos en producción sobre los módulos AMD o los archivos JavaScript sin identificar previamente la causa del problema.

## 10. Recuperación y rollback

El rollback se utiliza cuando una actualización provoca errores que impiden el funcionamiento esperado del plugin o de la plataforma.

### 10.1. Activar mantenimiento

```bash
php admin/cli/maintenance.php --enable
```

### 10.2. Restaurar los archivos del plugin

Retirar la versión problemática y restaurar la copia anterior:

```bash
rm -rf /var/www/moodle/local/chuspasocial
cp -a /root/respaldo-chuspasocial /var/www/moodle/local/chuspasocial
```

Verificar que los permisos sean correctos para el usuario del servidor web.

### 10.3. Restaurar la base de datos y moodledata

Si la actualización modificó estructuras o datos y es necesario volver al estado anterior, restaurar conjuntamente:

- La base de datos respaldada.
- El directorio `moodledata` respaldado.

La restauración debe corresponder al mismo punto temporal del respaldo original.

Ejemplo para MariaDB o MySQL:

```bash
mysql -u USUARIO -p NOMBRE_BASE_DATOS < respaldo-moodle.sql
```

La restauración de `moodledata` debe realizarse utilizando el respaldo correspondiente y respetando la ubicación y los permisos originales.

**Advertencia:** restaurar la base de datos y `moodledata` reemplaza el estado actual de Moodle por el estado respaldado. Puede perderse información generada después del respaldo. Se debe contar con autorización y evaluar el impacto antes de continuar.

### 10.4. Purgar cachés

```bash
php admin/cli/purge_caches.php
```

### 10.5. Verificar la recuperación

Antes de desactivar el mantenimiento:

- Confirmar que Moodle inicia correctamente.
- Comprobar que el plugin aparece instalado.
- Revisar que las funciones principales estén disponibles.
- Verificar los registros para detectar errores.
- Confirmar que los archivos y datos restaurados correspondan al mismo respaldo.

Si la recuperación es satisfactoria:

```bash
php admin/cli/maintenance.php --disable
```

Registrar el incidente, la causa identificada y las acciones realizadas.

## 11. Checklist posterior a una actualización

Después de instalar o actualizar ChuspaSocial, completar las siguientes verificaciones:

### Instalación y versión

- [ ] El plugin `local_chuspasocial` aparece en la vista general de plugins.
- [ ] La versión instalada corresponde al paquete esperado.
- [ ] Moodle no muestra actualizaciones pendientes.
- [ ] La actualización de la base de datos finalizó sin errores.

### Configuración

- [ ] Los ajustes del plugin están disponibles.
- [ ] El estado del marketplace corresponde a la configuración esperada.
- [ ] La mensajería de Moodle está habilitada.
- [ ] El sistema de etiquetas está habilitado.

### Operación

- [ ] El cron de Moodle presenta ejecuciones recientes.
- [ ] Las cachés fueron purgadas.
- [ ] El muro social carga correctamente.
- [ ] Las publicaciones y sus recursos multimedia se visualizan correctamente.
- [ ] La mensajería funciona según los permisos configurados.
- [ ] El marketplace responde de acuerdo con su configuración.

### Recursos y registros

- [ ] No se observan errores JavaScript en la consola del navegador.
- [ ] No se identifican errores de carga de módulos AMD.
- [ ] Los registros de Moodle no muestran errores nuevos relacionados con el plugin.
- [ ] Los permisos de archivos y directorios son correctos.

### Cierre de mantenimiento

- [ ] Se verificó que Moodle funciona correctamente.
- [ ] Se desactivó el modo mantenimiento.
- [ ] Se informó a los responsables de la plataforma que el mantenimiento finalizó.
- [ ] Se registraron la versión instalada, la fecha y las observaciones.

## 12. Registro de incidentes y cambios

Para facilitar el seguimiento operativo, registrar cada actualización, incidente o recuperación con la siguiente información:

| Campo | Descripción |
|---|---|
| Fecha y hora | Momento en que se realizó la operación. |
| Responsable | Administrador que ejecutó el procedimiento. |
| Versión anterior | Versión del plugin antes del cambio. |
| Versión nueva | Versión instalada después del cambio. |
| Tipo de operación | Instalación, actualización, mantenimiento o rollback. |
| Resultado | Correcto, fallido o pendiente. |
| Incidentes | Errores detectados durante el procedimiento. |
| Acciones realizadas | Medidas aplicadas para resolverlos. |

Este registro permite mantener un historial de cambios y facilita el diagnóstico de problemas posteriores.

---
