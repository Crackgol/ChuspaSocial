Guía de despliegue de Moodle con Docker

1. Objetivo

Esta guía explica cómo levantar, instalar, actualizar y reiniciar el entorno local de Moodle 4.5 utilizando Docker y el repositorio "moodle-docker".

Está dirigida a testers y administradores de sistemas que necesitan preparar un entorno de pruebas de ChuspaSocial.

La configuración utiliza los servicios de "moodle-docker", que gestiona los contenedores mediante Docker Compose.

2. Requisitos previos

Antes de iniciar, se necesita:

- Windows 10 u 11 con WSL2.
- Docker Desktop instalado y con el motor en ejecución.
- Git para Windows.
- Moodle 4.5 ("MOODLE_405_STABLE").
- Repositorio ChuspaSocial clonado.
- Repositorio "moodle-docker" clonado.

Comprueba que Docker funciona:

docker --version
docker compose version
docker run hello-world

3. Preparar el entorno

Clona "moodle-docker" y Moodle en la misma carpeta donde se encuentra ChuspaSocial:

cd <CARPETA_DE_TRABAJO>

git -c core.autocrlf=false clone https://github.com/moodlehq/moodle-docker.git

git -c core.autocrlf=false clone --branch MOODLE_405_STABLE --depth 1 https://github.com/moodle/moodle.git

La estructura debe quedar así:

<CARPETA_DE_TRABAJO>/
├── ChuspaSocial/
├── moodle-docker/
└── moodle/

4. Configurar el plugin

Entra en "moodle-docker" y crea el archivo "local.yml":

cd moodle-docker
nano local.yml

Incluye esta configuración:

services:
  webserver:
    volumes:
      - "<RUTA_REPO>/src:/var/www/html/local/chuspasocial"

Sustituye "<RUTA_REPO>" por la ruta absoluta de tu repositorio ChuspaSocial.

Por ejemplo:

services:
  webserver:
    volumes:
      - "C:/proyectos/ChuspaSocial/src:/var/www/html/local/chuspasocial"

5. Configurar las variables de entorno

Desde la carpeta "moodle-docker", ejecuta:

export MOODLE_DOCKER_WWWROOT=<RUTA_MOODLE>
export MOODLE_DOCKER_DB=pgsql

Sustituye "<RUTA_MOODLE>" por la ruta absoluta de la carpeta Moodle, utilizando barras "/".

Copia la plantilla de configuración:

cp config.docker-template.php "$MOODLE_DOCKER_WWWROOT/config.php"

Estas variables permanecen activas únicamente en la ventana actual de Git Bash. Si cierras la terminal, tendrás que configurarlas nuevamente.

6. Levantar los contenedores

Para iniciar el entorno en segundo plano:

bin/moodle-docker-compose up -d

Este comando utiliza el gestor Docker Compose proporcionado por "moodle-docker".

Espera a que la base de datos esté disponible:

bin/moodle-docker-wait-for-db

Comprueba que los contenedores estén funcionando:

docker ps

La primera ejecución puede tardar varios minutos porque Docker necesita descargar las imágenes.

7. Instalar o actualizar Moodle

Para realizar la instalación inicial de la base de datos de Moodle:

bin/moodle-docker-compose exec webserver php admin/cli/install_database.php --agree-license --fullname="ChuspaSocial Dev" --shortname="chuspa" --summary="Moodle de desarrollo" --adminpass="<CONTRASEÑA>" --adminemail="admin@example.com"

Sustituye "<CONTRASEÑA>" por una contraseña segura que cumpla los requisitos de Moodle.

Para actualizar Moodle y ejecutar las actualizaciones pendientes de los plugins, utiliza:

bin/moodle-docker-compose exec webserver php admin/cli/upgrade.php --non-interactive

Este comando debe ejecutarse después de los cambios que requieran una actualización de la base de datos.

8. Acceder desde el navegador

Una vez iniciados los contenedores y completada la instalación, abre:

http://localhost:8000

Inicia sesión con el usuario "admin" y la contraseña configurada durante la instalación.

Para comprobar ChuspaSocial, accede a:

http://localhost:8000/local/chuspasocial/index.php

También puedes comprobar su instalación desde:

Administración del sitio > Extensiones > Resumen de extensiones.

Busca "local_chuspasocial" y verifica que aparezca instalado.

9. Activar el modo desarrollador

Para facilitar las pruebas y la depuración, Moodle permite desactivar la caché de JavaScript y habilitar los mensajes de depuración.

Abre el archivo "config.php" de Moodle y añade estas líneas antes de la inclusión final de "lib/setup.php":

$CFG->debug = E_ALL;
$CFG->debugdisplay = 1;
$CFG->cachejs = false;
$CFG->cachetemplates = false;

Guarda los cambios.

Para aplicar los cambios y limpiar las cachés, ejecuta:

bin/moodle-docker-compose exec webserver php admin/cli/purge_caches.php

Con "cachejs = false", Moodle evita utilizar la caché de JavaScript, facilitando la detección de errores durante el desarrollo.

Importante: estas opciones son exclusivamente para desarrollo. No deben utilizarse en producción.

10. Consultar los logs de PHP

Cuando Moodle presenta errores, es importante revisar los registros del contenedor web.

Para consultar los últimos registros:

bin/moodle-docker-compose logs --tail=100 webserver

Para seguir los registros en tiempo real:

bin/moodle-docker-compose logs -f webserver

Estos registros permiten identificar errores de PHP y problemas durante la ejecución de Moodle.

Para detener la visualización en tiempo real, utiliza "Ctrl + C". Esto no detiene los contenedores.

11. Reiniciar el entorno

Para detener los contenedores sin eliminar los datos:

bin/moodle-docker-compose stop

Para iniciarlos nuevamente:

bin/moodle-docker-compose start

Si necesitas reiniciar los servicios sin detenerlos previamente:

bin/moodle-docker-compose restart

Estos procedimientos conservan los datos de Moodle y la base de datos.

12. Restablecer el entorno a un estado limpio

Cuando sea necesario repetir las pruebas desde cero, puedes eliminar los contenedores y los volúmenes asociados.

Ejecuta:

bin/moodle-docker-compose down -v

Advertencia: este comando elimina los volúmenes asociados al entorno, incluida la información persistente de la base de datos. Se perderán los datos de Moodle y será necesario repetir la instalación.

Después, vuelve a levantar los contenedores:

bin/moodle-docker-compose up -d

Espera a que la base de datos esté disponible:

bin/moodle-docker-wait-for-db

Finalmente, vuelve a ejecutar el procedimiento de instalación de Moodle del apartado 7.

13. Problemas frecuentes

Puerto ocupado

Síntoma: Moodle no se puede abrir en "http://localhost:8000".

Causa: otro programa está utilizando el puerto 8000.

Solución: selecciona otro puerto antes de levantar los contenedores:

export MOODLE_DOCKER_WEB_PORT=8080

Vuelve a ejecutar:

bin/moodle-docker-compose up -d

Accede ahora desde:

http://localhost:8080

Si cambias el puerto, asegúrate de que la configuración de Moodle y "MOODLE_DOCKER_WWWROOT" utilicen la dirección correspondiente.

Problemas de permisos de moodledata

Síntoma: Moodle muestra errores relacionados con la escritura en el directorio de datos.

Causa: el usuario o el contenedor no dispone de los permisos necesarios para escribir en "moodledata".

Solución:

1. Comprueba los registros del contenedor:

bin/moodle-docker-compose logs --tail=100 webserver

2. Comprueba que el contenedor tenga acceso al directorio de datos.
3. Revisa los permisos y propietarios de la carpeta en el entorno donde se ejecuta Docker.
4. Evita solucionar el problema asignando permisos indiscriminados como "777".

No elimines "moodledata" si necesitas conservar los archivos y datos de las pruebas.

Problemas con la caché de JavaScript

Síntoma: los cambios de JavaScript no aparecen en Moodle.

Causa: Moodle puede estar utilizando archivos JavaScript almacenados en caché.

Solución:

Comprueba que el modo desarrollador esté activado en "config.php":

$CFG->cachejs = false;
$CFG->cachetemplates = false;

Después limpia las cachés:

bin/moodle-docker-compose exec webserver php admin/cli/purge_caches.php

Si el problema continúa, revisa los registros del contenedor web.

Docker Desktop no está iniciado

Síntoma: aparece un error de conexión con Docker API.

Solución: abre Docker Desktop y espera a que indique "Engine running". Después vuelve a ejecutar los comandos.

Falta MOODLE_DOCKER_WWWROOT

Síntoma: los scripts indican que falta una variable de entorno.

Solución: vuelve a configurar las variables desde la carpeta "moodle-docker":

export MOODLE_DOCKER_WWWROOT=<RUTA_MOODLE>
export MOODLE_DOCKER_DB=pgsql

Los scripts muestran errores de caracteres de Windows

Síntoma: los scripts de "moodle-docker/bin/" muestran errores relacionados con "\r".

Causa: el repositorio se clonó con saltos de línea de Windows.

Solución: vuelve a clonar "moodle-docker" utilizando:

git -c core.autocrlf=false clone https://github.com/moodlehq/moodle-docker.git

14. Referencias

- "Moodle Docker" (https://github.com/moodlehq/moodle-docker)
- "Documentación oficial de Moodle" (https://docs.moodle.org/)
- "Docker Compose" (https://docs.docker.com/compose/)
- "Guía de entorno de desarrollo de ChuspaSocial" (entorno-desarrollo.md)
