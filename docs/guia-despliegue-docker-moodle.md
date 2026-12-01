# Guía de despliegue de Moodle con Docker

## 1. Objetivo

Esta guía explica cómo levantar, instalar, actualizar y reiniciar el entorno local de Moodle 4.5 utilizando Docker y el repositorio `moodle-docker`.

Está dirigida a testers y administradores de sistemas que necesitan preparar un entorno de pruebas de ChuspaSocial.

La configuración utiliza los servicios de `moodle-docker`, que gestiona los contenedores mediante Docker Compose.

## 2. Requisitos previos

Antes de iniciar, se necesita:

- Windows 10 u 11 con WSL2.
- Docker Desktop instalado y con el motor en ejecución.
- Git para Windows.
- Moodle 4.5 (`MOODLE_405_STABLE`).
- Repositorio ChuspaSocial clonado.
- Repositorio `moodle-docker` clonado.

Comprueba que Docker funciona:

```bash
docker --version
docker compose version
docker run hello-world
```

## 3. Preparar el entorno

Clona `moodle-docker` y Moodle en la misma carpeta donde se encuentra ChuspaSocial:

```bash
cd <CARPETA_DE_TRABAJO>

git -c core.autocrlf=false clone https://github.com/moodlehq/moodle-docker.git

git -c core.autocrlf=false clone --branch MOODLE_405_STABLE --depth 1 https://github.com/moodle/moodle.git
```

La estructura debe quedar así:

```text
<CARPETA_DE_TRABAJO>/
├── ChuspaSocial/
├── moodle-docker/
└── moodle/
```

## 4. Configurar el plugin

Entra en `moodle-docker` y crea el archivo `local.yml`:

```bash
cd moodle-docker
nano local.yml
```

Incluye esta configuración:

```yaml
services:
  webserver:
    volumes:
      - "<RUTA_REPO>/src:/var/www/html/local/chuspasocial"
```

Sustituye `<RUTA_REPO>` por la ruta absoluta de tu repositorio ChuspaSocial.

Por ejemplo:

```yaml
services:
  webserver:
    volumes:
      - "C:/proyectos/ChuspaSocial/src:/var/www/html/local/chuspasocial"
```

## 5. Configurar las variables de entorno

Desde la carpeta `moodle-docker`, ejecuta:

```bash
export MOODLE_DOCKER_WWWROOT=<RUTA_MOODLE>
export MOODLE_DOCKER_DB=pgsql
```

Sustituye `<RUTA_MOODLE>` por la ruta absoluta de la carpeta Moodle, utilizando barras `/`.

Copia la plantilla de configuración:

```bash
cp config.docker-template.php "$MOODLE_DOCKER_WWWROOT/config.php"
```

Estas variables permanecen activas únicamente en la ventana actual de Git Bash. Si cierras la terminal, tendrás que configurarlas nuevamente.

## 6. Levantar los contenedores

Para iniciar el entorno en segundo plano:

```bash
bin/moodle-docker-compose up -d
```

Este comando utiliza el gestor Docker Compose proporcionado por `moodle-docker`.

Espera a que la base de datos esté disponible:

```bash
bin/moodle-docker-wait-for-db
```

Comprueba que los contenedores estén funcionando:

```bash
docker ps
```

La primera ejecución puede tardar varios minutos porque Docker necesita descargar las imágenes.

## 7. Instalar o actualizar Moodle

Para realizar la instalación inicial de la base de datos de Moodle:

```bash
bin/moodle-docker-compose exec webserver php admin/cli/install_database.php --agree-license --fullname="ChuspaSocial Dev" --shortname="chuspa" --summary="Moodle de desarrollo" --adminpass="<CONTRASEÑA>" --adminemail="admin@example.com"
```

Sustituye `<CONTRASEÑA>` por una contraseña segura que cumpla los requisitos de Moodle.

Para actualizar Moodle y ejecutar las actualizaciones pendientes de los plugins, utiliza:

```bash
bin/moodle-docker-compose exec webserver php admin/cli/upgrade.php --non-interactive
```

Este comando debe ejecutarse después de los cambios que requieran una actualización de la base de datos.

## 8. Acceder desde el navegador

Una vez iniciados los contenedores y completada la instalación, abre:

```text
http://localhost:8000
```

Inicia sesión con el usuario `admin` y la contraseña configurada durante la instalación.

Para comprobar ChuspaSocial, accede a:

```text
http://localhost:8000/local/chuspasocial/index.php
```

También puedes comprobar su instalación desde:

Administración del sitio > Extensiones > Resumen de extensiones.

Busca `local_chuspasocial` y verifica que aparezca instalado.

## 9. Activar el modo desarrollador

Para facilitar las pruebas y la depuración, Moodle permite desactivar la caché de JavaScript y habilitar los mensajes de depuración.

Abre el archivo `config.php` de Moodle y añade estas líneas antes de la inclusión final de `lib/setup.php`:

```php
$CFG->debug = E_ALL;
$CFG->debugdisplay = 1;
$CFG->cachejs = false;
$CFG->cachetemplates = false;
```

Guarda los cambios.

Para aplicar los cambios y limpiar las cachés, ejecuta:

```bash
bin/moodle-docker-compose exec webserver php admin/cli/purge_caches.php
```

Con `cachejs = false`, Moodle evita utilizar la caché de JavaScript, facilitando la detección de errores durante el desarrollo.

**Importante:** estas opciones son exclusivamente para desarrollo. No deben utilizarse en producción.

## 10. Consultar los logs de PHP

Cuando Moodle presenta errores, es importante revisar los registros del contenedor web.

Para consultar los últimos registros:

```bash
bin/moodle-docker-compose logs --tail=100 webserver
```

Para seguir los registros en tiempo real:

```bash
bin/moodle-docker-compose logs -f webserver
```

Estos registros permiten identificar errores de PHP y problemas durante la ejecución de Moodle.

Para detener la visualización en tiempo real, utiliza `Ctrl + C`. Esto no detiene los contenedores.

## 11. Reiniciar el entorno

Para detener los contenedores sin eliminar los datos:

```bash
bin/moodle-docker-compose stop
```

Para iniciarlos nuevamente:

```bash
bin/moodle-docker-compose start
```

Si necesitas reiniciar los servicios sin detenerlos previamente:

```bash
bin/moodle-docker-compose restart
```

Estos procedimientos conservan los datos de Moodle y la base de datos.

## 12. Restablecer el entorno a un estado limpio

Cuando sea necesario repetir las pruebas desde cero, puedes eliminar los contenedores y los volúmenes asociados.

Ejecuta:

```bash
bin/moodle-docker-compose down -v
```

**Advertencia:** este comando elimina los volúmenes asociados al entorno, incluida la información persistente de la base de datos. Se perderán los datos de Moodle y será necesario repetir la instalación.

Después, vuelve a levantar los contenedores:

```bash
bin/moodle-docker-compose up -d
```

Espera a que la base de datos esté disponible:

```bash
bin/moodle-docker-wait-for-db
```

Finalmente, vuelve a ejecutar el procedimiento de instalación de Moodle del apartado 7.

## 13. Problemas frecuentes

### Puerto ocupado

**Síntoma:** Moodle no se puede abrir en `http://localhost:8000`.

**Causa:** otro programa está utilizando el puerto 8000.

**Solución:** selecciona otro puerto mediante la variable `MOODLE_DOCKER_WEB_PORT`.

Desde la carpeta `moodle-docker`, ejecuta:

```bash
export MOODLE_DOCKER_WEB_PORT=8080
```

La variable `MOODLE_DOCKER_WWWROOT` debe conservar la ruta absoluta de la carpeta Moodle. No debe utilizarse para configurar el puerto.

Si los contenedores ya estaban iniciados, recrea los servicios para aplicar la nueva configuración:

```bash
bin/moodle-docker-compose down
bin/moodle-docker-compose up -d
```

Espera a que la base de datos esté disponible:

```bash
bin/moodle-docker-wait-for-db
```

Accede ahora desde:

```text
http://localhost:8080
```

Si utilizas un puerto diferente, verifica que la dirección configurada para el sitio Moodle también corresponda al puerto seleccionado.

### Problemas de permisos de moodledata

**Síntoma:** Moodle muestra errores relacionados con la escritura en el directorio de datos.

**Causa:** el usuario que ejecuta el servidor web no dispone de los permisos necesarios para leer o escribir en `moodledata`.

En la imagen oficial `moodlehq/moodle-php-apache`, el directorio de datos se encuentra en `/var/www/moodledata` y pertenece al usuario `www-data`.

**Solución:**

1. Comprueba que los contenedores estén funcionando:

```bash
docker ps
```

2. Comprueba que el directorio exista y revisa sus permisos y propietario:

```bash
bin/moodle-docker-compose exec webserver ls -ld /var/www/moodledata
```

3. Comprueba la identidad del usuario del servidor web:

```bash
bin/moodle-docker-compose exec webserver id www-data
```

4. Si el directorio existe, corrige su propietario y grupo ejecutando el comando como administrador dentro del contenedor:

```bash
bin/moodle-docker-compose exec -u root webserver chown -R www-data:www-data /var/www/moodledata
```

5. Asegura que el propietario tenga permisos de lectura, escritura y acceso a los directorios:

```bash
bin/moodle-docker-compose exec -u root webserver chmod -R u+rwX /var/www/moodledata
```

6. Verifica nuevamente el propietario y los permisos:

```bash
bin/moodle-docker-compose exec webserver ls -ld /var/www/moodledata
```

El directorio debe pertenecer a `www-data` y permitir que el servidor web escriba en él.

**Importante:**

- No utilices permisos indiscriminados como `777`.
- No elimines `moodledata` si necesitas conservar los archivos y datos de las pruebas.
- No ejecutes los comandos de modificación de permisos sobre todo el directorio de Moodle; deben limitarse a `moodledata`.
- Si el directorio no existe, revisa primero la configuración de `dataroot` en `config.php` y el montaje de volúmenes antes de crearlo o modificarlo.

### Problemas con la caché de JavaScript

**Síntoma:** los cambios de JavaScript no aparecen en Moodle.

**Causa:** Moodle puede estar utilizando archivos JavaScript almacenados en caché.

**Solución:**

Comprueba que el modo desarrollador esté activado en `config.php`:

```php
$CFG->cachejs = false;
$CFG->cachetemplates = false;
```

Después limpia las cachés:

```bash
bin/moodle-docker-compose exec webserver php admin/cli/purge_caches.php
```

Si el problema continúa, revisa los registros del contenedor web.

### Docker Desktop no está iniciado

**Síntoma:** aparece un error de conexión con Docker API.

**Solución:** abre Docker Desktop y espera a que indique `Engine running`. Después vuelve a ejecutar los comandos.

### Falta MOODLE_DOCKER_WWWROOT

**Síntoma:** los scripts indican que falta una variable de entorno.

**Solución:** vuelve a configurar las variables desde la carpeta `moodle-docker`:

```bash
export MOODLE_DOCKER_WWWROOT=<RUTA_MOODLE>
export MOODLE_DOCKER_DB=pgsql
```

### Los scripts muestran errores de caracteres de Windows

**Síntoma:** los scripts de `moodle-docker/bin/` muestran errores relacionados con `\r`.

**Causa:** el repositorio se clonó con saltos de línea de Windows.

**Solución:** vuelve a clonar `moodle-docker` utilizando:

```bash
git -c core.autocrlf=false clone https://github.com/moodlehq/moodle-docker.git
```

## 14. Referencias

- [Moodle Docker](https://github.com/moodlehq/moodle-docker)
- [Documentación oficial de Moodle](https://docs.moodle.org/)
- [Docker Compose](https://docs.docker.com/compose/)
- Guía de entorno de desarrollo de ChuspaSocial (`entorno-desarrollo.md`)
