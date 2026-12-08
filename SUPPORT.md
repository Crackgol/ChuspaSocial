# Soporte de ChuspaSocial

Esta guía explica cómo solicitar ayuda sobre la instalación, configuración y uso del plugin `local_chuspasocial`, y qué información incluir para facilitar el diagnóstico.

## 1. Antes de solicitar soporte

Antes de enviar una consulta, revisa los siguientes recursos:

- [Documentación para usuarios](docs/usuario/): instrucciones y orientación sobre el uso de ChuspaSocial.
- [Guía de despliegue](docs/despliegue.md): requisitos, instalación, configuración y actualización del plugin.
- [Política de seguridad](security/SECURITY.md): procedimiento para comunicar vulnerabilidades de forma privada.

## 2. Versiones soportadas

La atención de soporte se limita a instalaciones que utilicen las siguientes versiones:

| Componente | Versiones soportadas |
|---|---|
| Moodle | 4.5 LTS (rama `MOODLE_405_STABLE`, incluidas las actualizaciones 4.5.x) |
| PHP | 8.1, 8.2 y 8.3 |

No se garantiza soporte para otras versiones de Moodle o PHP. Para facilitar el diagnóstico, utiliza la última versión disponible del plugin compatible con Moodle 4.5 LTS.

## 3. ¿Qué tipo de consulta tienes?

### Consultas de instalación, configuración o uso

Utiliza esta guía para solicitar orientación sobre:

- Instalación o actualización del plugin.
- Configuración de sus funcionalidades.
- Uso de publicaciones, notificaciones y Marketplace.
- Dudas sobre el comportamiento esperado de alguna funcionalidad.

### Reportes de errores

Si identificas un comportamiento incorrecto o un fallo reproducible del plugin, utiliza la plantilla **Reporte de error** disponible en la sección Issues del repositorio.

No mezcles una solicitud general de ayuda con un reporte de error. Si durante el diagnóstico se identifica un defecto reproducible, debe comunicarse mediante esa plantilla.

### Vulnerabilidades de seguridad

No publiques vulnerabilidades en Issues, foros ni canales públicos.

Sigue exclusivamente el procedimiento indicado en [security/SECURITY.md](security/SECURITY.md), mediante GitHub Private Vulnerability Reporting.

## 4. Información necesaria para el diagnóstico

Al solicitar soporte sobre una instalación de Moodle, incluye como mínimo:

| Dato | Información que debes proporcionar |
|---|---|
| Versión de Moodle | Versión exacta, por ejemplo, 4.5.x. |
| Versión de PHP | Versión exacta utilizada por el servidor. |
| Motor de base de datos | Nombre y versión del motor, por ejemplo, MariaDB, MySQL o PostgreSQL. No adjuntes volcados de la base de datos. |
| Registros de PHP | Mensajes de error relevantes, con información sensible eliminada. |
| Estado de `amd/build/` | Indica si los archivos JavaScript compilados existen y están actualizados, o si la carpeta presenta algún problema. |
| Descripción del problema | Explica qué intentabas hacer, qué ocurrió y qué resultado esperabas. |
| Pasos para reproducirlo | Describe los pasos necesarios para observar el problema, cuando sea posible. |

También puedes indicar si el problema comenzó después de una instalación, actualización o cambio de configuración.

## 5. Protección de datos y privacidad

**No adjuntes ni publiques información sensible al solicitar soporte.**

En particular:

- No compartas volcados de bases de datos ni copias completas de la base de datos de Moodle.
- No compartas nombres, correos electrónicos, identificadores, calificaciones, mensajes ni otros datos personales de estudiantes.
- No publiques contraseñas, tokens, claves privadas, cookies de sesión ni credenciales de acceso.
- No adjuntes registros completos sin revisarlos previamente.

Si necesitas compartir registros de PHP o capturas de pantalla, elimina o sustituye previamente cualquier dato personal, credencial, dirección privada o información que permita identificar a usuarios.

Proporciona únicamente la información técnica mínima necesaria para comprender el problema.

## 6. Cómo facilitar una respuesta

Para que el equipo pueda comprender mejor tu consulta:

1. Revisa primero la documentación relacionada.
2. Indica las versiones exactas de Moodle, PHP y del motor de base de datos.
3. Describe el problema de forma clara y concreta.
4. Incluye mensajes de error relevantes, previamente anonimizados.
5. Explica los pasos para reproducir el comportamiento, si corresponde.

El equipo podrá solicitar información técnica adicional cuando sea necesaria, siempre evitando la exposición de datos personales o información confidencial.