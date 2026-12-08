# Capítulo 10. Cómo reportar contenido inapropiado

## 1. Objetivo y requisitos previos

ChuspaSocial dispone de una herramienta de reporte destinada a comunicar a los moderadores la existencia de contenido inapropiado dentro de la plataforma.

Esta herramienta contribuye a mantener un ambiente académico respetuoso y permite comunicar situaciones que puedan afectar la convivencia entre los usuarios.

### ¿Qué aprenderás?

- Identificar contenido que debe ser reportado.
- Localizar la opción de reporte.
- Escribir un motivo claro y adecuado.
- Reconocer los mensajes de confirmación y error.
- Utilizar responsablemente el sistema de reportes.

### Requisitos previos

- Tener una cuenta activa en Moodle.
- Haber iniciado sesión.
- Tener acceso a ChuspaSocial.
- Contar con los permisos necesarios para reportar contenido.
- Tener acceso al contenido que se desea reportar.

## 2. Procedimiento para reportar contenido

### 2.1. Identificar contenido inapropiado

Se puede considerar inapropiado el contenido que perjudique la convivencia o no respete las normas de la comunidad académica.

Algunos ejemplos son:

- Spam: publicidad repetitiva o mensajes sin relación con las actividades académicas.
- Ofensas: mensajes insultantes o irrespetuosos dirigidos a otros usuarios.
- Contenido inapropiado: publicaciones que incumplen las normas de convivencia.
- Anuncios engañosos: información comercial falsa o que pueda perjudicar a otros usuarios.

Antes de reportar, verifica que exista un motivo válido.

### 2.2. Localizar una publicación

1. Inicia sesión en Moodle.
2. Ingresa a ChuspaSocial.
3. Accede al muro de la materia correspondiente.
4. Localiza la publicación que deseas reportar.
5. Identifica el botón Reportar contenido (Report content).

![Opción de reporte ubicada debajo de una publicación](./01-opcion-reportar.png)

La opción de reporte se encuentra debajo del contenido de la publicación, junto a las demás opciones de interacción.

### 2.3. Abrir el formulario de reporte

1. Presiona Reportar contenido (Report content).
2. Identifica la ventana titulada Reportar (Report).
3. Localiza el campo Motivo del reporte (Report reason).

![Formulario de reporte con el campo del motivo y los botones de cancelación y confirmación](./02-formulario-reporte.png)

El formulario contiene un campo de texto para describir el motivo y dos botones: Cancelar (Cancel) y Reportar (Report).

> Nota de verificación: durante las pruebas en Moodle 4.5, el botón del muro de curso no abrió el formulario automáticamente. La captura se obtuvo mediante una inicialización manual del módulo JavaScript con fines de diagnóstico.

### 2.4. Escribir el motivo

Describe claramente por qué consideras que el contenido debe ser revisado.

Un motivo adecuado debe:

- Explicar el problema de manera concreta.
- Mantener un lenguaje respetuoso.
- Identificar la conducta inapropiada.
- Evitar información personal innecesaria.
- Evitar acusaciones sin fundamento.

No se permite enviar un motivo vacío.

### 2.5. Enviar el reporte

1. Revisa el motivo introducido.
2. Presiona el botón Reportar (Report).
3. Espera la respuesta de la plataforma.

El comportamiento previsto es que el formulario se cierre y aparezca el mensaje Reporte enviado.

Esta confirmación indica que la solicitud fue procesada correctamente, pero no significa que el contenido haya sido eliminado inmediatamente.

Durante las pruebas realizadas, el envío presentó un error de parámetros y no fue posible verificar una confirmación exitosa.

### 2.6. Reportar comentarios y anuncios

El servicio de reportes contempla los siguientes tipos de contenido:

- Publicaciones.
- Comentarios.
- Anuncios del marketplace.

Sin embargo, en la versión revisada no se encontraron controles de reporte disponibles para comentarios y anuncios.

Por este motivo, no se ha podido verificar el procedimiento desde sus respectivas interfaces.

Si encuentras contenido inapropiado que no dispone de una opción de reporte, comunícate con un moderador o administrador de la plataforma.

### 2.7. Confidencialidad del reporte

La información proporcionada en un reporte está destinada a su revisión por parte de los responsables de moderación.

El sistema registra el identificador del usuario que realiza el reporte, el contenido reportado y el motivo correspondiente.

Por lo tanto, un reporte no debe considerarse completamente anónimo.

Evita incluir contraseñas, datos bancarios, números de identificación u otra información personal innecesaria.

## 3. Ejemplos de uso

### Ejemplo 1. Reportar una publicación por spam

#### Situación

Un usuario publica publicidad de productos que no tienen relación con las actividades de la materia.

#### Publicación de prueba

PUBLICACIÓN DE PRUEBA:

Publicidad repetitiva de productos que no tienen relación con la materia.

#### Motivo introducido

Esta publicación contiene publicidad repetitiva de productos que no tienen relación con la materia.

#### Procedimiento realizado

1. Se ingresó al muro de PROGRAMACION 1.
2. Se localizó la publicación de prueba.
3. Se identificó el botón Report content.
4. Se abrió el formulario mediante la inicialización manual del módulo.
5. Se introdujo el motivo del reporte.
6. Se presionó el botón Report.

#### Resultado observado

La plataforma mostró el siguiente error:

- Código: invalidparameter.
- Mensaje: Invalid parameter value detected.

![Mensaje de error mostrado después de intentar enviar el reporte](./03-error-envio-reporte.png)

La captura muestra que Moodle detectó un parámetro inválido durante el procesamiento de la solicitud.

No se obtuvo una confirmación exitosa del envío.

### Ejemplo 2. Reportar una publicación ofensiva

#### Situación propuesta

Un usuario publica mensajes irrespetuosos dirigidos a otros integrantes de la comunidad académica.

#### Motivo propuesto

La publicación contiene expresiones ofensivas hacia otros estudiantes y afecta la convivencia dentro de la materia.

#### Procedimiento previsto

1. Ingresa al muro correspondiente.
2. Localiza la publicación ofensiva.
3. Presiona Reportar contenido.
4. Introduce el motivo del reporte.
5. Presiona Reportar.
6. Comprueba si aparece el mensaje Reporte enviado.

#### Resultado esperado

La solicitud debería registrarse para su posterior revisión por parte de los moderadores.

#### Estado de verificación

Este ejemplo es ilustrativo y permanece pendiente de ejecución completa debido a los problemas funcionales encontrados durante la primera prueba.

No representa un reporte enviado exitosamente.

## 4. Errores frecuentes y recomendaciones

| Problema | Posible causa | Recomendación |
| --- | --- | --- |
| El botón de reporte no aparece | Falta de permisos o control no disponible | Verifica tu acceso y consulta al administrador. |
| El botón no responde | El módulo de reporte no se inicializa correctamente | Informa del problema al administrador de la plataforma. |
| El motivo está vacío | No se introdujo una descripción válida | Escribe un motivo claro antes de continuar. |
| Aparece invalidparameter | La solicitud contiene parámetros inválidos o incompletos | Comunica el error al responsable técnico. |
| El contenido ya fue reportado | Existe un reporte previo del mismo usuario | Evita repetir reportes sobre el mismo contenido. |
| No aparece una confirmación | La solicitud no se procesó correctamente | No des por enviado el reporte y consulta al administrador. |

### Recomendaciones generales

- Reporta únicamente contenido que incumpla las normas de convivencia.
- Utiliza motivos claros, específicos y respetuosos.
- No utilices los reportes como mecanismo de represalia.
- No compartas información personal innecesaria.
- Evita realizar reportes duplicados.
- Comprueba que aparezca una confirmación antes de considerar enviado un reporte.
- Permite que los moderadores evalúen el contenido reportado.

### Limitaciones de la verificación

Las pruebas se realizaron en Moodle 4.5.15+, PHP 8.3.36 y MySQL 8.4.3, utilizando el código de la rama dev correspondiente al commit ba00ece.

Se verificaron la existencia del botón de reporte, la estructura del formulario y el error producido durante el envío.

La confirmación exitosa, el segundo ejemplo completo y los controles de reporte de comentarios y anuncios quedan pendientes de verificación funcional.

## 5. Navegación

- Capítulo anterior: Marketplace, publicar y gestionar anuncios (pendiente de publicación).
- Índice general de la guía de usuario (pendiente de publicación).
- Capítulo siguiente: Guía del moderador (pendiente de publicación).
- [Consultar documentación de usuario disponible](../).

Los enlaces individuales se incorporarán cuando los capítulos correspondientes y el índice general estén disponibles en la rama `dev`.
