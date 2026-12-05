-- =========================================================
-- Consulta DBA: crecimiento y retención de las tablas de ChuspaSocial
-- Apoya el monitoreo del crecimiento histórico de las tablas del plugin y la
-- planificación del archivado por gestión académica. Contiene tres consultas
-- independientes:
--   1. Filas por tabla (volumen actual y rango de fechas de los registros).
--   2. Distribución mensual del volumen: filas nuevas y acumuladas por mes y tabla.
--   3. Publicaciones y anuncios cerrados con más de 1 año, por gestión (año).
-- Solo devuelve conteos y fechas agregadas: no selecciona userid, reporterid,
-- correos, nombres, contenido de publicaciones, comentarios o anuncios, ni
-- contactos externos.
--
-- Tablas (nombres de src/db/install.xml). {tabla} es la sintaxis de Moodle para
-- el prefijo configurado de la instalación (por defecto mdl_), de modo que
-- {local_chuspasocial_post} equivale a mdl_local_chuspasocial_post:
--   local_chuspasocial_post, _comment, _reaction, _report, _listing, _follow
--   y _lstcourse (esta última no tiene fecha de creación).
--
-- Uso:
--   MariaDB / MySQL: mysql -u USUARIO -p BASE < retencion_y_crecimiento_tablas.sql
--   PostgreSQL:      psql -U USUARIO -d BASE -f retencion_y_crecimiento_tablas.sql
--   Fuera de Moodle reemplace {tabla} por el nombre con prefijo; por ejemplo,
--   {local_chuspasocial_post} por mdl_local_chuspasocial_post.
--   Requiere MariaDB 10.2 o superior, o PostgreSQL 9.x o superior (usa WITH y
--   funciones de ventana). Con un prefijo distinto de mdl_, ajuste solo los
--   nombres de tabla. Lectura únicamente: no modifica datos.
--
-- Compatibilidad:
--   * Como en resumen_actividad_mensual.sql, no se usan funciones de fecha propias
--     de un motor: el año y el mes se calculan con aritmética entera sobre la marca
--     de tiempo Unix (algoritmo "civil from days"). El resultado está en UTC.
--   * Los meses sin filas nuevas no aparecen; el acumulado de esos meses es el
--     del último mes anterior con filas.
-- =========================================================


-- =========================================================
-- CONSULTA 1: filas por tabla
-- =========================================================
-- Columnas:
--   tabla             nombre de la tabla sin prefijo
--   total_filas       filas actuales
--   primer_registro   marca de tiempo Unix del registro más antiguo (vacío si no hay
--                     fecha de creación o la tabla está vacía)
--   ultimo_registro   marca de tiempo Unix del registro más reciente
-- Para ver la fecha: en MariaDB FROM_UNIXTIME(valor); en PostgreSQL TO_TIMESTAMP(valor).
-- Uso: identifique qué tablas concentran el volumen y desde cuándo.

SELECT 'local_chuspasocial_post' AS tabla, COUNT(*) AS total_filas,
       MIN(timecreated) AS primer_registro, MAX(timecreated) AS ultimo_registro
FROM {local_chuspasocial_post}
UNION ALL
SELECT 'local_chuspasocial_comment', COUNT(*), MIN(timecreated), MAX(timecreated)
FROM {local_chuspasocial_comment}
UNION ALL
SELECT 'local_chuspasocial_reaction', COUNT(*), MIN(timecreated), MAX(timecreated)
FROM {local_chuspasocial_reaction}
UNION ALL
SELECT 'local_chuspasocial_report', COUNT(*), MIN(timecreated), MAX(timecreated)
FROM {local_chuspasocial_report}
UNION ALL
SELECT 'local_chuspasocial_listing', COUNT(*), MIN(timecreated), MAX(timecreated)
FROM {local_chuspasocial_listing}
UNION ALL
SELECT 'local_chuspasocial_follow', COUNT(*), MIN(timecreated), MAX(timecreated)
FROM {local_chuspasocial_follow}
UNION ALL
SELECT 'local_chuspasocial_lstcourse', COUNT(*), NULL, NULL
FROM {local_chuspasocial_lstcourse}
ORDER BY
    total_filas DESC;


-- =========================================================
-- CONSULTA 2: distribución mensual del volumen (nuevo y acumulado)
-- =========================================================
-- Columnas:
--   anio, mes          mes del calendario (UTC)
--   tabla              tabla de origen
--   filas_mes          filas creadas ese mes
--   filas_acumuladas   filas creadas hasta el final de ese mes (volumen acumulado)
-- Interpretación:
--   * Un filas_mes que crece mes a mes indica una tabla con crecimiento acelerado;
--     son las candidatas a particionado, índices o archivado.
--   * filas_acumuladas del último mes de cada tabla coincide con total_filas de la
--     consulta 1, salvo filas con fecha de creación 0 o vacía.
-- Para limitar el rango, agregue en la capa "eventos" un
--   WHERE timecreated >= <marca Unix>
-- (el acumulado entonces parte de ese punto).

WITH eventos AS (
    SELECT 'post' AS tabla, timecreated FROM {local_chuspasocial_post}
    UNION ALL
    SELECT 'comment', timecreated FROM {local_chuspasocial_comment}
    UNION ALL
    SELECT 'reaction', timecreated FROM {local_chuspasocial_reaction}
    UNION ALL
    SELECT 'report', timecreated FROM {local_chuspasocial_report}
    UNION ALL
    SELECT 'listing', timecreated FROM {local_chuspasocial_listing}
    UNION ALL
    SELECT 'follow', timecreated FROM {local_chuspasocial_follow}
),
-- Capa 0: días desde 0000-03-01 (días Unix + 719468).
dias AS (
    SELECT tabla, FLOOR(timecreated / 86400) + 719468 AS z FROM eventos
),
-- Capa 1: era (400 años) y día dentro de la era (doe).
eras AS (
    SELECT
        tabla,
        FLOOR(z / 146097) AS era,
        z - 146097 * FLOOR(z / 146097) AS doe
    FROM dias
),
-- Capa 2: año dentro de la era (yoe).
anios_era AS (
    SELECT
        tabla,
        era,
        doe,
        FLOOR((doe - FLOOR(doe / 1460) + FLOOR(doe / 36524) - FLOOR(doe / 146096)) / 365) AS yoe
    FROM eras
),
-- Capa 3: mes mp (0 = marzo ... 11 = febrero) y año base y0.
meses_mp AS (
    SELECT
        tabla,
        yoe + era * 400 AS y0,
        FLOOR((5 * (doe - (365 * yoe + FLOOR(yoe / 4) - FLOOR(yoe / 100))) + 2) / 153) AS mp
    FROM anios_era
),
-- Capa 4: año y mes (1 a 12) del calendario y filas por mes.
mensual AS (
    SELECT
        CAST(y0 + CASE WHEN mp >= 10 THEN 1 ELSE 0 END AS INTEGER) AS anio,
        CAST(CASE WHEN mp < 10 THEN mp + 3 ELSE mp - 9 END AS INTEGER) AS mes,
        tabla,
        COUNT(*) AS filas_mes
    FROM meses_mp
    GROUP BY
        y0 + CASE WHEN mp >= 10 THEN 1 ELSE 0 END,
        CASE WHEN mp < 10 THEN mp + 3 ELSE mp - 9 END,
        tabla
)
SELECT
    anio,
    mes,
    tabla,
    filas_mes,
    SUM(filas_mes) OVER (
        PARTITION BY tabla
        ORDER BY anio, mes
    ) AS filas_acumuladas
FROM
    mensual
ORDER BY
    anio ASC,
    mes ASC,
    tabla ASC;


-- =========================================================
-- CONSULTA 3: publicaciones y anuncios cerrados con más de 1 año
-- =========================================================
-- Candidatos a archivado, agrupados por gestión (año de creación).
-- Qué se considera "cerrado" (según src/db/install.xml):
--   * Publicaciones (local_chuspasocial_post): ocultas por moderación (hidden = 1),
--     porque la tabla no tiene un estado de cierre.
--   * Anuncios (local_chuspasocial_listing): status 'sold' (vendido) o 'retired'
--     (retirado).
-- "Más de 1 año": la última modificación (timemodified, que registra el cierre o la
-- ocultación) es anterior a la fecha de corte.
--
-- Fecha de corte: marca de tiempo Unix de "hoy menos 1 año". No existe una función
-- para obtener la hora actual que funcione igual en todos los motores, por eso se
-- define en la capa "parametros". Por defecto es 2025-12-04 00:00 UTC; actualícela
-- antes de ejecutar con una de estas dos líneas:
--   MariaDB:     SELECT UNIX_TIMESTAMP() - 31536000 AS corte
--   PostgreSQL:  SELECT CAST(EXTRACT(EPOCH FROM NOW()) AS BIGINT) - 31536000 AS corte
--
-- Columnas:
--   tipo                      publicacion o anuncio
--   estado                    oculta (publicaciones), sold o retired (anuncios)
--   gestion                   año de creación (UTC)
--   cerrados_mas_1_anio       filas que cumplen la condición
--   cierre_mas_antiguo        marca de tiempo Unix de la modificación más antigua
--   cierre_mas_reciente       marca de tiempo Unix de la modificación más reciente
-- Interpretación:
--   * Cada fila es un lote que se puede archivar o depurar junto, por gestión.
--   * Los anuncios vendidos o retirados y las publicaciones ocultas de gestiones
--     antiguas pueden archivarse sin afectar el muro activo.
--   * Si una gestión tiene muchos anuncios 'available' viejos, no aparecen aquí:
--     siguen activos y deben revisarse aparte.

WITH parametros AS (
    SELECT 1764806400 AS corte
),
cerrados AS (
    SELECT
        'publicacion' AS tipo,
        'oculta' AS estado,
        p.timecreated,
        p.timemodified
    FROM {local_chuspasocial_post} p
    CROSS JOIN parametros pa
    WHERE p.hidden = 1
      AND p.timemodified < pa.corte
    UNION ALL
    SELECT
        'anuncio',
        l.status,
        l.timecreated,
        l.timemodified
    FROM {local_chuspasocial_listing} l
    CROSS JOIN parametros pa
    WHERE l.status IN ('sold', 'retired')
      AND l.timemodified < pa.corte
),
-- Capa 0: días desde 0000-03-01 (días Unix + 719468).
dias AS (
    SELECT tipo, estado, timemodified, FLOOR(timecreated / 86400) + 719468 AS z FROM cerrados
),
-- Capa 1: era (400 años) y día dentro de la era (doe).
eras AS (
    SELECT
        tipo, estado, timemodified,
        FLOOR(z / 146097) AS era,
        z - 146097 * FLOOR(z / 146097) AS doe
    FROM dias
),
-- Capa 2: año dentro de la era (yoe).
anios_era AS (
    SELECT
        tipo, estado, timemodified, era, doe,
        FLOOR((doe - FLOOR(doe / 1460) + FLOOR(doe / 36524) - FLOOR(doe / 146096)) / 365) AS yoe
    FROM eras
),
-- Capa 3: mes mp (0 = marzo ... 11 = febrero) y año base y0.
meses_mp AS (
    SELECT
        tipo, estado, timemodified,
        yoe + era * 400 AS y0,
        FLOOR((5 * (doe - (365 * yoe + FLOOR(yoe / 4) - FLOOR(yoe / 100))) + 2) / 153) AS mp
    FROM anios_era
),
-- Capa 4: año del calendario (gestión).
gestiones AS (
    SELECT
        tipo,
        estado,
        timemodified,
        CAST(y0 + CASE WHEN mp >= 10 THEN 1 ELSE 0 END AS INTEGER) AS gestion
    FROM meses_mp
)
SELECT
    tipo,
    estado,
    gestion,
    COUNT(*) AS cerrados_mas_1_anio,
    MIN(timemodified) AS cierre_mas_antiguo,
    MAX(timemodified) AS cierre_mas_reciente
FROM
    gestiones
GROUP BY
    tipo,
    estado,
    gestion
ORDER BY
    gestion ASC,
    tipo ASC,
    estado ASC;

/*
=========================================
EJEMPLO DE RESULTADO (consulta 2)
=========================================
anio | mes | tabla   | filas_mes | filas_acumuladas
--------------------------------------------------
2026 | 3   | comment | 120       | 120
2026 | 3   | post    | 85        | 85
2026 | 4   | comment | 210       | 330
2026 | 4   | post    | 140       | 225

=========================================
EJEMPLO DE RESULTADO (consulta 3)
=========================================
tipo        | estado  | gestion | cerrados_mas_1_anio | cierre_mas_antiguo | cierre_mas_reciente
--------------------------------------------------------------------------------------------------
anuncio     | sold    | 2024    | 37                  | 1704067200         | 1730419200
anuncio     | retired | 2024    | 9                   | 1706745600         | 1727740800
publicacion | oculta  | 2024    | 14                  | 1709251200         | 1730419200
*/