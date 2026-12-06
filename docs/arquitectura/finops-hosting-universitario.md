# Estimación FinOps de hosting universitario para ChuspaSocial

> **Naturaleza de la estimación:** modelo preliminar de planificación, no cotización comercial ni benchmark de capacidad. Los importes están expresados en USD, antes de impuestos. Deben validarse con pruebas de carga, inventario de Moodle y cotizaciones de la región elegida.

## 1. Objetivo y alcance

Este documento dimensiona una instalación universitaria de Moodle 4.5 que incorpora el plugin local `local_chuspasocial`. Se comparan tres tamaños institucionales (500, 2.000 y 10.000 estudiantes) y dos modelos de infraestructura:

- **On-premise:** servidores y almacenamiento adquiridos por la universidad.
- **Nube pública:** máquinas virtuales, discos, almacenamiento de objetos, copias de seguridad y tráfico de red en AWS, Google Cloud o Microsoft Azure.

Los tamaños corresponden a la plataforma Moodle completa, no al consumo aislado del plugin. El costo incremental atribuible a ChuspaSocial dependerá de la infraestructura Moodle ya disponible, la actividad del muro y el volumen de imágenes.

## 2. Supuestos de dimensionamiento

Para convertir estudiantes registrados en capacidad técnica se adoptan estos supuestos iniciales:

- Entre el 5 % y el 10 % de estudiantes registrados pueden coincidir en hora pico.
- El muro carga publicaciones paginadas; el código del proyecto consulta lotes de 20 publicaciones en el módulo AMD del muro.
- Cada estudiante podría generar, como promedio de planificación, dos imágenes al mes.
- Tamaño medio de imagen aceptada: 1,5 MB antes de optimización.
- Retención operativa de referencia: 12 meses, sujeta a las reglas académicas y de protección de datos de la institución.
- Se reserva un margen aproximado de 2 veces para miniaturas, crecimiento, índices de archivos y espacio libre.
- La base de datos y `moodledata` deben permanecer respaldados de forma independiente. Las copias no se cuentan como espacio libre del volumen primario.

La concurrencia es una hipótesis de diseño, no una garantía de rendimiento. La capacidad final debe comprobarse con JMeter o una herramienta equivalente usando escenarios reales de login, Dashboard, muro, comentarios, reacciones y carga de imágenes.

## 3. Dimensionamiento inicial

| Estudiantes | Concurrencia de planificación | Servidores de aplicación | Base de datos | Volumen de BD inicial | Capacidad inicial de moodledata para archivos |
| ---: | ---: | --- | --- | ---: | ---: |
| 500 | 25–50 | 2 vCPU / 8 GB RAM | 2 vCPU / 8 GB RAM | 100 GB SSD | 100 GB |
| 2.000 | 100–200 | 4 vCPU / 16 GB RAM | 4 vCPU / 16 GB RAM | 250 GB SSD | 250 GB |
| 10.000 | 500–1.000 | 2 nodos de aplicación de 8 vCPU / 16 GB RAM cada uno | 8 vCPU / 32 GB RAM | 500 GB SSD | 1 TB |

**Notas de dimensionamiento:**

1. En 500 y 2.000 usuarios se plantea un nodo web y un nodo de base de datos separados para aislar la contención de CPU y memoria.
2. En 10.000 usuarios se plantean dos nodos web detrás de un balanceador y una base de datos dedicada. La base de datos debe evaluarse para alta disponibilidad y réplicas de lectura si las pruebas lo justifican.
3. Moodle 4.5 requiere PHP 8.1 como mínimo y admite bases de datos como PostgreSQL 13+, MySQL 8.0+ y MariaDB 10.6.7+. La universidad debe respetar los requisitos de la versión exacta de Moodle instalada.
4. Las cifras de volumen son presupuestos iniciales. No sustituyen el análisis de la base de datos Moodle existente ni del histórico real de `moodledata`.

### 3.1. Modelo de almacenamiento de imágenes

Fórmula de planificación:

`Estudiantes × 2 imágenes/mes × 1,5 MB × 12 meses × 2 de margen`

| Estudiantes | Imágenes teóricas por año | Espacio estimado con margen | Volumen recomendado |
| ---: | ---: | ---: | ---: |
| 500 | 12.000 | 36 GB | 100 GB |
| 2.000 | 48.000 | 144 GB | 250 GB |
| 10.000 | 240.000 | 720 GB | 1 TB |

El margen cubre crecimiento y espacio libre, pero no reemplaza las copias de seguridad. Si el uso real supera dos imágenes por estudiante al mes, se debe recalcular la proyección.

## 4. Comparación de costos mensuales

### 4.1. Nube pública

Presupuesto orientativo mensual para una arquitectura con cómputo web y de base de datos separados, discos persistentes, almacenamiento de archivos, copias de seguridad y una asignación moderada de tráfico de salida.

| Estudiantes | AWS estimado | Google Cloud estimado | Azure estimado |
| ---: | ---: | ---: | ---: |
| 500 | USD 180–300/mes | USD 160–290/mes | USD 180–320/mes |
| 2.000 | USD 350–600/mes | USD 320–580/mes | USD 350–630/mes |
| 10.000 | USD 900–1.600/mes | USD 800–1.500/mes | USD 900–1.700/mes |

Son bandas de presupuesto, no tarifas fijas ni equivalencias exactas de instancias. Se usa como referencia un mes de 730 horas y precios públicos de Linux bajo demanda consultados el 3 de diciembre de 2026. La región, descuentos por compromiso, familia de VM, IOPS, copias, solicitudes y salida de datos modifican el total.

**Referencias de cómputo para orientar el modelo:**

- AWS publica para la región US East (N. Virginia) valores de referencia de instancias T3 como t3.large (2 vCPU, 8 GiB) a USD 0,0835/h y t3.xlarge (4 vCPU, 16 GiB) a USD 0,1670/h. Son instancias burstable: no se debe asumir que una familia T3 es adecuada para CPU sostenida sin revisar créditos y métricas.
- Google Cloud publica e2-standard-2 (2 vCPU, 8 GiB) a aproximadamente USD 0,0670/h y e2-standard-4 (4 vCPU, 16 GiB) a USD 0,1340/h en su tabla de precios bajo demanda consultada.
- Azure dispone de familias Linux de propósito general y discos administrados; el costo definitivo debe obtenerse con su calculadora, seleccionando región, tipo de VM, sistema operativo, discos y disponibilidad.

### 4.1.1. Desglose presupuestario por componente

Para hacer visible de dónde proviene el total, se presenta una distribución orientativa entre cuatro componentes: cómputo (máquinas virtuales de aplicación y base de datos), almacenamiento (discos y archivos), backups (snapshots y copias independientes) y transferencia (salida de datos hacia Internet). Los importes son bandas de planificación en USD por mes, calculadas para un mes de 730 horas.

Los rangos por componente son una asignación presupuestaria de referencia que mantiene los totales de la tabla anterior; no constituyen cotizaciones separadas ni tarifas oficiales de cada SKU. El importe real debe obtenerse en la calculadora de cada proveedor con región, discos, retención, tráfico y arquitectura definidos.

| Proveedor | Estudiantes | Cómputo | Almacenamiento | Backups | Transferencia | Total mensual |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AWS | 500 | 110–180 | 25–40 | 15–25 | 30–55 | 180–300 |
| AWS | 2.000 | 220–360 | 45–75 | 30–55 | 55–110 | 350–600 |
| AWS | 10.000 | 550–950 | 120–220 | 80–150 | 150–280 | 900–1.600 |
| Google Cloud | 500 | 95–155 | 25–40 | 15–30 | 25–65 | 160–290 |
| Google Cloud | 2.000 | 190–330 | 45–80 | 30–60 | 55–110 | 320–580 |
| Google Cloud | 10.000 | 500–900 | 110–200 | 70–140 | 120–260 | 800–1.500 |
| Azure | 500 | 105–175 | 25–40 | 15–30 | 35–75 | 180–320 |
| Azure | 2.000 | 210–370 | 45–85 | 30–65 | 65–110 | 350–630 |
| Azure | 10.000 | 520–950 | 120–220 | 80–160 | 180–370 | 900–1.700 |

**Instancias de referencia para el componente de cómputo (Linux bajo demanda):**

- **AWS:** t3.large, 2 vCPU y 8 GiB RAM, USD 0,0835/h (aprox. USD 60,96 por 730 horas) en US East (N. Virginia). Es una instancia burstable; hay que vigilar créditos de CPU si la carga es sostenida. Fuente: <https://aws.amazon.com/ec2/instance-types/t3/>.
- **Google Cloud:** e2-standard-2, 2 vCPU y 8 GiB RAM, USD 0,06701142/h (aprox. USD 48,92 por 730 horas) en us-central1. Los discos persistentes y el tráfico se facturan por separado. Fuente: <https://cloud.google.com/products/compute/pricing/general-purpose>.
- **Microsoft Azure:** Standard_D2as_v5, 2 vCPU y 8 GiB RAM, como referencia de tamaño para una VM Linux de propósito general. Una tarifa pública indicativa consultada para East US es USD 0,086/h (aprox. USD 62,78 por 730 horas); debe verificarse en la calculadora oficial de Azure antes de presupuestar, porque la tarifa depende de región, contrato y fecha. Fuentes: <https://azure.microsoft.com/en-us/pricing/details/virtual-machines/linux/> y <https://www.economize.cloud/resources/azure/pricing/virtual-machine/d2asv5/>.

En los tres proveedores, el precio de la instancia no incluye necesariamente discos, almacenamiento de imágenes, snapshots/backups ni transferencia de salida. Esos conceptos se deben añadir por separado para evitar comparar únicamente el costo de CPU y memoria. En Azure, el disco administrado se factura aparte; en Google Cloud, Persistent Disk y snapshots también se cobran separadamente. Referencias: <https://azure.microsoft.com/en-us/pricing/details/managed-disks/> y <https://cloud.google.com/compute/disks-image-pricing>.

**Qué incluyen las bandas:** dos capas de cómputo (aplicación y base de datos), discos persistentes, almacenamiento de imágenes, copias básicas y una reserva limitada para tráfico de salida. No incluyen personal de operación, impuestos, soporte empresarial, CDN/WAF avanzado, replicación interregional ni una base de datos administrada multi-zona de alta disponibilidad. Una base de datos administrada o una arquitectura HA completa puede incrementar de forma material el presupuesto; debe cotizarse como escenario separado.

### 4.2. On-premise

El costo on-premise se presenta como costo total de propiedad mensual equivalente: inversión de hardware amortizada en 36 meses más energía, refrigeración, UPS, repuestos y operación básica. No incluye salarios completos del equipo de infraestructura, obra civil ni ampliaciones de conectividad del campus.

| Estudiantes | Inversión inicial de referencia | Amortización mensual (36 meses) | Operación y mantenimiento mensual | Costo mensual equivalente |
| ---: | ---: | ---: | ---: | ---: |
| 500 | USD 6.000–9.000 | USD 167–250 | USD 100–150 | USD 267–400 |
| 2.000 | USD 12.000–20.000 | USD 333–556 | USD 150–250 | USD 483–806 |
| 10.000 | USD 30.000–50.000 | USD 833–1.389 | USD 300–500 | USD 1.133–1.889 |

Los rangos contemplan servidor(es), memoria, SSD empresarial/RAID, UPS y almacenamiento de respaldo básico. Para 10.000 estudiantes se debe considerar redundancia de nodos y almacenamiento, no un único servidor de producción.

### 4.3. Lectura de la comparación

- **500 estudiantes:** la nube reduce la inversión inicial y facilita el arranque; on-premise puede ser competitivo si la universidad ya tiene personal, sala técnica, energía y capacidad libre.
- **2.000 estudiantes:** el costo mensual de nube y el costo total on-premise empiezan a acercarse. La decisión depende de la amortización, soporte, conectividad, picos académicos y disponibilidad exigida.
- **10.000 estudiantes:** la alta disponibilidad, operación 24/7, redundancia y respaldo son factores decisivos. El menor precio de una VM no equivale al costo de una plataforma resiliente.

No se recomienda elegir proveedor solo por el precio de CPU. Se debe comparar el costo total por mes, costo por estudiante activo, transferencia de datos, backups, observabilidad, soporte, recuperación ante desastres y capacidad del equipo institucional.

## 5. Controles FinOps y de capacidad

### 5.1. Imágenes y archivos en moodledata

- Establecer un límite inicial de **5 MB por imagen** y permitir solo formatos necesarios (JPEG, PNG y WebP), sujeto a validación de seguridad y usabilidad.
- Redimensionar imágenes grandes en el flujo de carga, con un máximo de referencia de 1.600 px en el lado mayor y compresión adecuada.
- Generar miniaturas para el muro y marketplace; evitar servir originales grandes en listados.
- Utilizar la File API de Moodle y sus áreas de archivos. No guardar archivos subidos directamente dentro del directorio público del plugin.
- Mantener `moodledata` fuera del directorio web y con permisos mínimos.
- Medir GB almacenados, crecimiento mensual, número de objetos, tamaño medio, archivos huérfanos y costo por GB.
- Aplicar una política de retención aprobada por la institución: al eliminar una publicación o anuncio se deben eliminar sus archivos asociados conforme a las reglas de Moodle; los contenidos académicos sujetos a retención no deben purgarse automáticamente.
- Separar backups de producción, cifrarlos y probar restauraciones.

### 5.2. Consultas del muro y base de datos

- Mantener paginación y un límite de publicaciones por petición; el módulo actual solicita 20 publicaciones por página.
- Medir latencia p50/p95/p99 de consultas del feed, comentarios, reacciones y búsquedas.
- Revisar índices con el plan de ejecución real, especialmente filtros por curso, usuario y fecha; no agregar índices sin verificar consultas y costo de escritura.
- Evitar N+1 queries al recuperar autor, etiquetas, comentarios y reacciones.
- Usar cachés de Moodle/MUC y Redis cuando el perfil de carga lo justifique.
- Registrar consultas lentas, conexiones activas, bloqueos, buffer/cache hit ratio y tamaño de tablas.
- Probar el Dashboard en hora pico: es una página de alta frecuencia de acceso y puede concentrar carga al inicio de clases.

### 5.3. Presupuestos, alertas y etiquetado

- Asignar etiquetas de costo por ambiente (dev, test, prod), institución, servicio y responsable.
- Definir presupuesto mensual por ambiente y alertas al 70 %, 85 % y 100 % del presupuesto.
- Revisar semanalmente CPU, RAM, disco, egress, almacenamiento y crecimiento de base de datos.
- Apagar entornos no productivos fuera del horario de uso cuando sea seguro hacerlo.
- Evaluar reservas o compromisos solo cuando exista un patrón de uso estable y una previsión confiable.
- Mantener un informe mensual de costo total, costo por estudiante activo, costo de archivos y costo de tráfico.
- Configurar cuotas y límites de gasto donde el proveedor lo permita; una alerta no sustituye un límite técnico.

## 6. Métricas para validar el dimensionamiento

Antes de pasar a producción, ejecutar pruebas con la concurrencia objetivo y medir:

| Área | Métrica | Criterio inicial de revisión |
| --- | --- | --- |
| Aplicación | CPU y memoria por nodo | Evitar saturación sostenida y swapping |
| Web | Latencia p95 del Dashboard y muro | Definir SLO institucional; investigar aumentos en hora pico |
| Base de datos | Conexiones, consultas lentas y locks | Sin crecimiento continuo de cola ni locks prolongados |
| Archivos | GB y objetos nuevos por mes | Comparar con la proyección de 72 MB por estudiante/año con margen |
| Red | Egreso mensual y picos | Medir tráfico de imágenes y descargas |
| Respaldo | Duración y restauración | Probar RPO/RTO institucionales, no solo verificar que el backup existe |

Los umbrales de aceptación definitivos deben acordarse con el administrador Moodle y el área de infraestructura.

## 7. Recomendación de arquitectura

- **Institución pequeña (500):** una VM de aplicación y otra de base de datos; almacenamiento persistente con backup independiente. La nube es una opción de bajo compromiso inicial si no existe infraestructura institucional disponible.
- **Institución mediana (2.000):** separar aplicación, base de datos y almacenamiento; automatizar backups, monitoreo y alertas. Comparar TCO de 36 meses con el costo de infraestructura ya instalada.
- **Institución grande (10.000):** balanceador, al menos dos nodos web, base de datos dimensionada mediante pruebas, almacenamiento compartido/compatible con File API, Redis/MUC y estrategia de alta disponibilidad y recuperación.

La recomendación final debe basarse en pruebas de carga y en el costo total de propiedad de la universidad. Las tablas anteriores son una línea base para iniciar ese proceso, no una promesa de usuarios concurrentes.

## 8. Fuentes y fecha de consulta

Consultadas el **3 de diciembre de 2026**:

1. AWS, tipos y precios de instancias T3: <https://aws.amazon.com/ec2/instance-types/t3/>
2. AWS, precios bajo demanda y servicios asociados: <https://aws.amazon.com/ec2/pricing/on-demand/>
3. AWS, precios de S3: <https://aws.amazon.com/s3/pricing/>
4. Google Cloud, máquinas de propósito general E2: <https://cloud.google.com/products/compute/pricing/general-purpose>
5. Google Cloud, precios de Cloud Storage: <https://cloud.google.com/storage/pricing>
6. Microsoft Azure, precios de máquinas virtuales Linux: <https://azure.microsoft.com/en-us/pricing/details/virtual-machines/linux/>
7. Microsoft Azure, precios de Blob Storage: <https://azure.microsoft.com/en-us/pricing/details/storage/blobs/>
8. Moodle 4.5, requisitos de servidor y base de datos: <https://moodledev.io/general/releases/4.5>

## 9. Limitaciones

Los precios cambian por región, moneda, sistema operativo, compromiso, disponibilidad, almacenamiento, transacciones y transferencia. Los precios de nube usados como referencia son de regiones públicas de Estados Unidos y no representan una cotización de una región local. Para contratar, volver a calcular con la región más cercana disponible y el consumo medido.

El documento no reemplaza una auditoría de infraestructura Moodle, una prueba de estrés, un análisis de seguridad ni una cotización del proveedor.
