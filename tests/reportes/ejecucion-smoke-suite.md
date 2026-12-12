# Ejecución de la suite manual de smoke test

## Datos generales

- Issue de ejecución: #1453.
- Issue de planificación: #1364.
- Rama: `test/ejecucion-smoke-suite`.
- Fecha de ejecución: 2026-12-11.
- Commit probado: `4ccd2d8258e2a13d3731bde0bda933066fd301b4`.

## Entorno de pruebas

- Sistema operativo: Linux Mint 22.3.
- Moodle: 4.5.14+ (Build 20260928).
- PHP: 8.3.6.
- MariaDB: 10.11.14.
- Firefox: 159.0.
- Servidor: PHP integrado.
- URL local: `http://localhost:8001`.
- Idioma: español.
- Plugin: `local_chuspasocial`.
- Versión: 2026111200.
- Release: 0.1.0.
- max_input_vars: 5000 en CLI.
- Marketplace habilitado.
- Depuración de desarrollador habilitada para las pruebas funcionales.

## Preparación

Se preparó una instalación independiente de Moodle con una base de
datos exclusiva para esta ejecución.

El plugin se instaló desde una copia física del contenido de Git
correspondiente al commit probado, evitando problemas de resolución
de rutas mediante enlaces simbólicos.

Se utilizaron los cursos SMOKE-A y SMOKE-B y las cuentas de prueba
definidas en la planificación.

Se identificaron cuatro módulos AMD compilados rastreados en Git.
No se incorporaron archivos compilados adicionales al código probado.

## Resultados de ejecución

| ID | Resultado real | Estado (Pasa/Falla/Bloqueado) | Evidencia | Bug (#) |
| --- | --- | --- | --- | --- |
| SOC-SMK-01 | Instalación exitosa, versión correcta y siete tablas creadas. Ver limitación. | Pasa | [Entorno][e01a], [Resultado][e01b], [Registros][e01c] | — |
| SOC-SMK-02 | El muro vacío muestra el formulario y devuelve HTTP 200. | Pasa | [Muro][e02a], [HTTP][e02b] | — |
| SOC-SMK-03 | Se guarda una publicación, pero el muro genera una excepción de post_exporter. | Falla | [Error][e03a], [Registros][e03b] | #1612 |
| SOC-SMK-04 | No se puede acceder al comentario por la excepción del muro. | Bloqueado | [Bloqueo][eb] | #1612 |
| SOC-SMK-05 | No se puede acceder al control de reacciones. | Bloqueado | [Bloqueo][eb] | #1612 |
| SOC-SMK-06 | No se puede retirar una reacción porque no fue posible agregarla. | Bloqueado | [Bloqueo][eb] | #1612 |
| SOC-SMK-07 | No se puede acceder al formulario de comentarios. | Bloqueado | [Bloqueo][eb] | #1612 |
| SOC-SMK-08 | Marketplace accesible, pestañas visibles y estado vacío válido. HTTP 200. | Pasa | [Marketplace][e08] | — |
| SOC-SMK-09 | Se muestra el formulario de búsqueda vacío sin resultados. HTTP 200. | Pasa | [Búsqueda][e09] | — |
| SOC-SMK-10 | La pestaña inválida retorna a Mis cursos sin excepciones. HTTP 200. | Pasa | [Parámetros][e10] | — |

## Fallo confirmado

### SOC-SMK-03

La publicación de prueba se registró correctamente en la base de datos.

- ID de publicación: 1.
- ID de usuario: 4.
- Curso asociado: 0.
- Tipo: post.
- Registros encontrados: 1.

Sin embargo, al cargar el muro general se produce una excepción de
codificación por datos relacionados faltantes en post_exporter.

El problema también se reprodujo al ingresar con el segundo estudiante.

Bug reportado: [#1612](https://github.com/sis-inf/ChuspaSocial/issues/1612).

Los casos SOC-SMK-04 a SOC-SMK-07 quedaron bloqueados por este defecto.

## Observaciones y limitaciones

- SOC-SMK-01: se verificó la instalación efectiva y las siete tablas.
  No se conservó evidencia de la consola durante la instalación.
  El estado favorable corresponde a las comprobaciones realizadas.
- SOC-SMK-02: se observaron mensajes informativos y una advertencia
  de TinyMCE, sin errores JavaScript del plugin visibles.
- SOC-SMK-08 a SOC-SMK-10: el ejecutor confirmó HTTP 200 y ausencia
  de errores en la consola. Las capturas registran el resultado visual.
- SOC-SMK-10: la revisión del código del commit confirma que las
  pestañas inválidas se sustituyen por courses y las páginas negativas
  se normalizan mediante max(0, page). No se inspeccionó la variable
  interna durante la ejecución.
- Las capturas de excepciones fueron recortadas para proteger los
  datos de sesión.
- No se modificó el código fuente ni la planificación.

## Resumen

| Estado | Cantidad |
| --- | ---: |
| Pasa, con las limitaciones indicadas | 5 |
| Falla | 1 |
| Bloqueado | 4 |
| Total | 10 |

## Evidencias generales

- [Versiones del entorno][entorno].
- [Precondiciones de ejecución][precondiciones].

[entorno]: ../manuales/evidencias/smoke-suite/00-entorno.txt
[precondiciones]: ../manuales/evidencias/smoke-suite/00-precondiciones.txt
[e01a]: ../manuales/evidencias/smoke-suite/SOC-SMK-01-entorno.png
[e01b]: ../manuales/evidencias/smoke-suite/SOC-SMK-01-resultado.png
[e01c]: ../manuales/evidencias/smoke-suite/SOC-SMK-01-registros.txt
[e02a]: ../manuales/evidencias/smoke-suite/SOC-SMK-02-muro.png
[e02b]: ../manuales/evidencias/smoke-suite/SOC-SMK-02-http.png
[e03a]: ../manuales/evidencias/smoke-suite/SOC-SMK-03-error.png
[e03b]: ../manuales/evidencias/smoke-suite/SOC-SMK-03-registros.txt
[eb]: ../manuales/evidencias/smoke-suite/SOC-SMK-04-07-bloqueo.png
[e08]: ../manuales/evidencias/smoke-suite/SOC-SMK-08.png
[e09]: ../manuales/evidencias/smoke-suite/SOC-SMK-09.png
[e10]: ../manuales/evidencias/smoke-suite/SOC-SMK-10.png
