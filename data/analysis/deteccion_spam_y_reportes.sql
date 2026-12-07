-- =========================================================
-- Consulta para apoyar la moderación académica: detección de picos de reportes
-- Agrega los reportes de contenido (local_chuspasocial_report) por curso,
-- motivo, estado y semana, y señala los cursos y semanas con una acumulación
-- anormal de reportes. Contiene dos consultas independientes:
--   1. Reportes agregados por curso, motivo, estado y semana.
--   2. Detección de picos: semanas con más reportes de lo habitual en un curso.
-- Solo devuelve conteos y tasas agregadas: no expone reporterid, resolvedby,
-- itemid, el texto del motivo ni otros datos personales.
--
-- Tablas (nombres de src/db/install.xml; {tabla} es la sintaxis de Moodle
-- para el prefijo, por ejemplo mdl_):
--   local_chuspasocial_report  (itemtype, itemid, reason, status, timecreated)
--   local_chuspasocial_post    (id, courseid)
--   local_chuspasocial_comment (id, postid)
--   course                     (id, shortname), tabla del núcleo de Moodle.
--
-- Cómo se obtiene el curso de un reporte (la tabla de reportes no tiene courseid):
--   * itemtype = 'post':    curso de la publicación (post.courseid).
--   * itemtype = 'comment': curso de la publicación comentada (via comment.postid).
--   * itemtype = 'listing': los anuncios pueden estar ligados a varias materias
--     (local_chuspasocial_lstcourse); para no contar un mismo reporte varias
--     veces, se agrupan sin curso.
--   courseid = 0 es el muro general; courseid vacío (NULL) son los anuncios y los
--   contenidos que ya no existen.
--
-- Motivo: el campo reason es texto libre escrito por el usuario y podría contener
-- datos personales, por eso nunca se muestra. Se clasifica en una categoría fija
-- según palabras clave: spam, ofensivo, inapropiado u otro.
--
-- Estado: la columna status es CHAR(20) en install.xml (VARCHAR(20) en MariaDB y
-- en PostgreSQL), no un entero. install.xml y docs/modelo-datos.md definen los
-- valores de texto open, resolved y dismissed, pero el servicio de reportes
-- guarda códigos numéricos (0 a 3), que quedan almacenados como texto ('0' a '3').
-- Por eso todas las comparaciones usan literales de texto entre comillas. No
-- compare con números (status = 0): PostgreSQL falla con "operator does not
-- exist: character varying = integer" y MariaDB convierte ambos lados a número,
-- de modo que cualquier texto ('open', 'resolved'...) valdría 0 y se contaría
-- como pendiente. La consulta acepta ambos formatos y los normaliza:
--   pendiente  = 'open' o '0'
--   resuelto   = 'resolved', '1' (revisado) o '3' (con acción)
--   descartado = 'dismissed' o '2'
--
-- Semana: FLOOR(timecreated / 604800) cuenta semanas completas desde el 1 de
-- enero de 1970 (UTC), igual que publicaciones_por_materia.sql. Cada semana
-- empieza en jueves. Para obtener la fecha de inicio: semana_unix * 604800
-- (marca de tiempo Unix, UTC).
--
-- Filtros de fecha (opcionales): quite el comentario de las dos líneas
-- "AND r.timecreated" de la sección WHERE de cada consulta y use marcas de
-- tiempo Unix en UTC. Ejemplo para el 1 de septiembre al 1 de diciembre de 2026:
--   AND r.timecreated >= 1788220800   -- 2026-09-01 00:00:00 UTC (incluido)
--   AND r.timecreated <  1796083200   -- 2026-12-01 00:00:00 UTC (excluido)
-- Para otras fechas:  SELECT UNIX_TIMESTAMP('2026-09-01')           (MariaDB)
--                     SELECT EXTRACT(EPOCH FROM TIMESTAMP '2026-09-01')  (PostgreSQL)
-- La fecha del filtro también limita la ventana de comparación de la consulta 2:
-- las semanas previas fuera del rango cuentan como 0 reportes.
--
-- Uso:
--   MariaDB / MySQL: mysql -u USUARIO -p BASE < deteccion_spam_y_reportes.sql
--   PostgreSQL:      psql -U USUARIO -d BASE -f deteccion_spam_y_reportes.sql
--   Ambos motores: reemplace {tabla} por el nombre con prefijo (por ejemplo,
--   {local_chuspasocial_report} por mdl_local_chuspasocial_report) si ejecuta la
--   consulta fuera de Moodle.
--   Requiere MariaDB 10.2 o superior, o PostgreSQL 9.x o superior (usa WITH).
-- =========================================================


-- =========================================================
-- CONSULTA 1: reportes por curso, motivo, estado y semana
-- =========================================================
-- Columnas:
--   courseid, materia  curso (0 = muro general; vacío = sin curso)
--   motivo             categoría del motivo (spam, ofensivo, inapropiado, otro)
--   estado             pendiente, resuelto o descartado
--   semana_unix        semana (ver nota de semana)
--   total_reportes     reportes del grupo
--   tasa_del_curso     fracción de los reportes del curso en esa semana que
--                      representa este grupo (de 0 a 1)

WITH base AS (
    SELECT
        CASE r.itemtype
            WHEN 'post' THEN p.courseid
            WHEN 'comment' THEN pc.courseid
            ELSE NULL
        END AS courseid,
        CASE
            WHEN LOWER(r.reason) LIKE '%spam%'
              OR LOWER(r.reason) LIKE '%publicidad%'
              OR LOWER(r.reason) LIKE '%propaganda%' THEN 'spam'
            WHEN LOWER(r.reason) LIKE '%ofens%'
              OR LOWER(r.reason) LIKE '%insult%'
              OR LOWER(r.reason) LIKE '%acoso%'
              OR LOWER(r.reason) LIKE '%odio%' THEN 'ofensivo'
            WHEN LOWER(r.reason) LIKE '%inapropiad%'
              OR LOWER(r.reason) LIKE '%violen%'
              OR LOWER(r.reason) LIKE '%sexual%' THEN 'inapropiado'
            ELSE 'otro'
        END AS motivo,
        CASE
            WHEN r.status IN ('open', '0') THEN 'pendiente'
            WHEN r.status IN ('resolved', '1', '3') THEN 'resuelto'
            WHEN r.status IN ('dismissed', '2') THEN 'descartado'
            ELSE 'desconocido'
        END AS estado,
        FLOOR(r.timecreated / 604800) AS semana_unix
    FROM
        {local_chuspasocial_report} r
    LEFT JOIN
        {local_chuspasocial_post} p
        ON r.itemtype = 'post' AND p.id = r.itemid
    LEFT JOIN
        {local_chuspasocial_comment} cm
        ON r.itemtype = 'comment' AND cm.id = r.itemid
    LEFT JOIN
        {local_chuspasocial_post} pc
        ON pc.id = cm.postid
    WHERE
        1 = 1
        -- AND r.timecreated >= 1788220800
        -- AND r.timecreated <  1796083200
),
grupos AS (
    SELECT
        courseid,
        motivo,
        estado,
        semana_unix,
        COUNT(*) AS total_reportes
    FROM
        base
    GROUP BY
        courseid,
        motivo,
        estado,
        semana_unix
)
SELECT
    g.courseid,
    CASE
        WHEN g.courseid IS NULL THEN 'Sin curso (anuncios o contenido eliminado)'
        WHEN g.courseid = 0 THEN 'Muro general'
        ELSE c.shortname
    END AS materia,
    g.motivo,
    g.estado,
    g.semana_unix,
    g.total_reportes,
    CAST(g.total_reportes * 1.0 / SUM(g.total_reportes) OVER (
        PARTITION BY g.courseid, g.semana_unix
    ) AS DECIMAL(10, 4)) AS tasa_del_curso
FROM
    grupos g
LEFT JOIN
    {course} c ON c.id = g.courseid
ORDER BY
    g.semana_unix DESC,
    g.total_reportes DESC,
    g.courseid,
    g.motivo,
    g.estado;


-- =========================================================
-- CONSULTA 2: detección de picos de reportes por curso y semana
-- =========================================================
-- Compara los reportes de cada curso y semana con el promedio de sus 4 semanas
-- anteriores (las semanas sin reportes cuentan como 0).
-- Una semana es un pico (es_pico = 1) si cumple las dos condiciones:
--   * tiene al menos 3 reportes (el mínimo evita marcar cursos con poca actividad), y
--   * tiene al menos el doble del promedio de las 4 semanas anteriores.
-- Para cambiar la sensibilidad, edite los números 3 y 2 en la columna es_pico.
--
-- Columnas:
--   total_reportes      reportes del curso en la semana
--   pendientes          de ellos, los que siguen sin revisar
--   tasa_pendientes     pendientes / total_reportes (de 0 a 1)
--   promedio_previo_4s  promedio semanal de las 4 semanas anteriores
--   veces_el_promedio   total_reportes / promedio_previo_4s (vacío si el
--                       promedio es 0, es decir, si no hubo reportes antes)
--   es_pico             1 si es un pico, 0 si no
--
-- Interpretación:
--   * es_pico = 1 con tasa_pendientes alta: acumulación de reportes sin atender;
--     conviene priorizar la moderación de ese curso.
--   * es_pico = 1 con tasa_pendientes baja: hubo un pico, pero ya se atendió.
--   * veces_el_promedio vacío y es_pico = 1: el curso no tenía reportes en las
--     4 semanas anteriores y recibió 3 o más de golpe.
--   * Con muy pocos reportes por semana, un solo reporte cambia mucho las tasas;
--     evite sacar conclusiones con totales menores a 3.
--   * Para ver solo los picos, quite el comentario de la línea
--     "-- WHERE es_pico = 1" del SELECT final. El filtro se aplica sobre la
--     capa "resultado", donde es_pico ya es una columna: en el mismo SELECT que
--     calcula el alias no podría usarse en el WHERE.

WITH base AS (
    SELECT
        CASE r.itemtype
            WHEN 'post' THEN p.courseid
            WHEN 'comment' THEN pc.courseid
            ELSE NULL
        END AS courseid,
        CASE WHEN r.status IN ('open', '0') THEN 1 ELSE 0 END AS pendiente,
        FLOOR(r.timecreated / 604800) AS semana_unix
    FROM
        {local_chuspasocial_report} r
    LEFT JOIN
        {local_chuspasocial_post} p
        ON r.itemtype = 'post' AND p.id = r.itemid
    LEFT JOIN
        {local_chuspasocial_comment} cm
        ON r.itemtype = 'comment' AND cm.id = r.itemid
    LEFT JOIN
        {local_chuspasocial_post} pc
        ON pc.id = cm.postid
    WHERE
        1 = 1
        -- AND r.timecreated >= 1788220800
        -- AND r.timecreated <  1796083200
),
semanal AS (
    SELECT
        courseid,
        semana_unix,
        COUNT(*) AS total_reportes,
        SUM(pendiente) AS pendientes
    FROM
        base
    GROUP BY
        courseid,
        semana_unix
),
comparado AS (
    SELECT
        s.courseid,
        s.semana_unix,
        s.total_reportes,
        s.pendientes,
        COALESCE(SUM(h.total_reportes), 0) / 4.0 AS promedio_previo_4s
    FROM
        semanal s
    LEFT JOIN
        semanal h
        ON (h.courseid = s.courseid OR (h.courseid IS NULL AND s.courseid IS NULL))
        AND h.semana_unix BETWEEN s.semana_unix - 4 AND s.semana_unix - 1
    GROUP BY
        s.courseid,
        s.semana_unix,
        s.total_reportes,
        s.pendientes
),
resultado AS (
SELECT
    k.courseid,
    CASE
        WHEN k.courseid IS NULL THEN 'Sin curso (anuncios o contenido eliminado)'
        WHEN k.courseid = 0 THEN 'Muro general'
        ELSE c.shortname
    END AS materia,
    k.semana_unix,
    k.total_reportes,
    k.pendientes,
    CAST(k.pendientes * 1.0 / k.total_reportes AS DECIMAL(10, 4)) AS tasa_pendientes,
    CAST(k.promedio_previo_4s AS DECIMAL(10, 2)) AS promedio_previo_4s,
    CASE
        WHEN k.promedio_previo_4s = 0 THEN NULL
        ELSE CAST(k.total_reportes / k.promedio_previo_4s AS DECIMAL(10, 2))
    END AS veces_el_promedio,
    CASE
        WHEN k.total_reportes >= 3 AND k.total_reportes >= 2 * k.promedio_previo_4s THEN 1
        ELSE 0
    END AS es_pico
FROM
    comparado k
LEFT JOIN
    {course} c ON c.id = k.courseid
)
SELECT
    courseid,
    materia,
    semana_unix,
    total_reportes,
    pendientes,
    tasa_pendientes,
    promedio_previo_4s,
    veces_el_promedio,
    es_pico
FROM
    resultado
-- WHERE es_pico = 1
ORDER BY
    es_pico DESC,
    semana_unix DESC,
    total_reportes DESC;

/*
=========================================
EJEMPLO DE RESULTADO (consulta 2)
=========================================
courseid | materia      | semana_unix | total_reportes | pendientes | tasa_pendientes | promedio_previo_4s | veces_el_promedio | es_pico
-------------------------------------------------------------------------------------------------------------------------------------
2        | INF-111      | 2962        | 9              | 7          | 0.7778          | 2.00               | 4.50              | 1
0        | Muro general | 2962        | 4              | 1          | 0.2500          | 0.00               |                   | 1
5        | MAT-115      | 2962        | 2              | 0          | 0.0000          | 1.75               | 1.14              | 0
(2962 = semana del 8 de oct 2026)
*/