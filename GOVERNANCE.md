# Gobernanza de ChuspaSocial

## 1. Propósito y alcance

Este documento describe cómo se toman decisiones, cómo se revisan las contribuciones y cómo se mantiene la compatibilidad de ChuspaSocial con Moodle.

ChuspaSocial es un plugin local de Moodle (local_chuspasocial) que integra un muro académico y un marketplace de libros. La gobernanza se aplica al código, la documentación, las pruebas, los procesos de contribución y las publicaciones del proyecto.

Este documento complementa [CONTRIBUTING.md](CONTRIBUTING.md), el archivo [.github/CODEOWNERS](.github/CODEOWNERS) y los registros de decisión de [docs/adr/](docs/adr/).

## 2. Principios de gobernanza

Las decisiones del proyecto deben seguir estos principios:

- **Transparencia:** las propuestas y decisiones técnicas se discuten en issues y pull requests, salvo información sensible.
- **Trazabilidad:** cada cambio debe relacionarse con un issue, una revisión y los commits correspondientes.
- **Calidad:** los cambios deben respetar las convenciones de Moodle y contar con pruebas adecuadas a su alcance.
- **Seguridad y privacidad:** se deben proteger los datos académicos y personales y atender los reportes de seguridad por canales privados.
- **Compatibilidad:** las versiones soportadas deben declararse explícitamente y comprobarse en entornos de prueba.
- **Responsabilidad compartida:** las contribuciones son bienvenidas, pero la aprobación y publicación corresponden a personas con permisos de mantenimiento.

## 3. Roles y responsabilidades

Los roles describen responsabilidades; no conceden permisos automáticamente. Los permisos efectivos son los configurados en GitHub y en la plataforma institucional.

### Contribuidores

- Proponen mejoras, correcciones, documentación y pruebas mediante issues y pull requests.
- Siguen el flujo de trabajo y las convenciones de [CONTRIBUTING.md](CONTRIBUTING.md).
- Mantienen cada contribución dentro del alcance de su issue.
- Responden a las observaciones de revisión y no fusionan sus propios cambios salvo autorización explícita.

### Revisores

- Evalúan la corrección técnica, el alcance, la legibilidad, las pruebas y la compatibilidad con Moodle.
- Comprueban que el pull request cierre o referencie el issue correspondiente.
- Solicitan cambios concretos y respetuosos cuando sea necesario.
- No aprueban cambios en los que tengan un conflicto de interés sin comunicarlo.

### Mantenedores

- Priorizan el trabajo y aclaran el alcance de los issues.
- Revisan y aprueban pull requests, resuelven bloqueos y coordinan las publicaciones.
- Aseguran que las decisiones arquitectónicas relevantes queden registradas.
- Supervisan la compatibilidad, la seguridad y la calidad de las versiones.
- Pueden cerrar propuestas que estén fuera del alcance, duplicadas o que no cumplan los criterios acordados, explicando el motivo.

### Responsables institucionales o del repositorio

La organización propietaria y las personas con permisos administrativos definen los permisos, las reglas de protección de ramas, los responsables oficiales y las decisiones institucionales. El archivo [CODEOWNERS](.github/CODEOWNERS) identifica actualmente equipos de revisión; sus comentarios indican que algunos nombres de equipo son marcadores pendientes de ajuste institucional.

## 4. Flujo de decisiones y contribuciones

1. **Propuesta:** una necesidad se registra mediante un issue con contexto, alcance y criterios de aceptación.
2. **Análisis:** contribuidores, revisores y mantenedores comentan alternativas, riesgos y dependencias.
3. **Implementación:** el trabajo aprobado se realiza en una rama independiente creada desde `dev`, conforme a [CONTRIBUTING.md](CONTRIBUTING.md). No se debe trabajar directamente sobre `main` ni `dev`.
4. **Pull request:** cada contribución debe abrir un pull request dirigido a `dev` e incluir la referencia obligatoria al issue mediante la expresión `Closes #N`, reemplazando `N` por el número correspondiente.
5. **Revisión y CI:** todo pull request requiere al menos una revisión y debe completar satisfactoriamente las verificaciones de Integración Continua (CI) antes de poder integrarse. Las observaciones solicitadas deben resolverse y verificarse antes del merge.
6. **Integración:** únicamente una persona autorizada debe realizar el merge, una vez cumplidas la revisión obligatoria y la aprobación del CI. Está prohibido hacer push directo a `main` o `dev`; los cambios deben ingresar mediante pull requests.
7. **Seguimiento:** los cambios relevantes se reflejan en la documentación, pruebas y notas de versión que correspondan.

Cuando no exista consenso, las personas mantenedoras decidirán después de considerar los argumentos técnicos y el impacto para el proyecto. Las decisiones que afecten la arquitectura, seguridad, datos, dependencias o compatibilidad deben dejar una justificación verificable.

## 5. Registros de decisiones arquitectónicas (ADR)

Las decisiones arquitectónicas significativas deben documentarse en [docs/adr/](docs/adr/), utilizando la plantilla [0000-plantilla.md](docs/adr/0000-plantilla.md) y siguiendo las instrucciones de [docs/adr/README.md](docs/adr/README.md).

Se debe considerar un ADR, entre otros casos, cuando una decisión:

- Cambie la arquitectura, la persistencia o el modelo de datos.
- Introduzca, retire o sustituya una dependencia importante.
- Modifique la integración con APIs, eventos, hooks o servicios de Moodle.
- Afecte la seguridad, privacidad, escalabilidad o compatibilidad.
- Revierta o sustituya una decisión arquitectónica anterior.

Cada ADR debe indicar contexto, decisión, alternativas consideradas, consecuencias y estado. Los estados recomendados son **Propuesto**, **Aceptado**, **Rechazado**, **Obsoleto** o **Reemplazado**. Un ADR aceptado no se elimina cuando cambia la decisión: se actualiza su estado y se enlaza el ADR que lo reemplaza.

Las correcciones editoriales menores no requieren un ADR.

## 6. Política de compatibilidad con Moodle

### 6.1 Versión base declarada

La rama de desarrollo consultada declara en src/version.php:

- Requisito mínimo de Moodle: 2024100700.
- Rango de versiones soportadas: [405, 405].
- Componente: local_chuspasocial.

Por tanto, la compatibilidad declarada actualmente corresponde a **Moodle 4.5.x**. No se debe afirmar compatibilidad con otra rama hasta que el código, las pruebas y los metadatos del plugin la respalden.

### 6.2 Mantenimiento de Moodle 4.5 LTS

Moodle 4.5 es una versión LTS publicada el 7 de octubre de 2024. Según el calendario oficial de Moodle, el soporte general terminó el 6 de octubre de 2025 y el soporte de seguridad está previsto hasta el 4 de octubre de 2027.

Mientras ChuspaSocial declare soporte para Moodle 4.5:

- Se debe probar contra la última actualización de seguridad disponible de la rama 4.5.x.
- Se deben corregir los defectos reproducibles del plugin que afecten a esa versión, priorizando los problemas de seguridad y pérdida de datos.
- No se debe confundir el soporte de seguridad de Moodle con la disponibilidad de correcciones generales del núcleo.
- Se deben revisar periódicamente los avisos de seguridad y las notas de actualización de Moodle.

Fuente oficial: <https://moodledev.io/general/releases>

### 6.3 Evaluación de nuevas versiones LTS

La aparición de una nueva versión LTS no amplía automáticamente el rango soportado por ChuspaSocial. La incorporación de una rama nueva requiere:

1. Revisar cambios incompatibles en APIs, eventos, hooks, formularios, persistencia, Mustache, AMD y servicios web utilizados por el plugin.
2. Ejecutar las pruebas unitarias y de integración disponibles en la nueva rama.
3. Verificar instalación limpia, actualización desde una instalación existente y operaciones principales del muro y marketplace.
4. Resolver defectos bloqueantes y documentar las limitaciones conocidas.
5. Actualizar $plugin->requires y $plugin->supported en src/version.php mediante un issue y pull request específicos.
6. Registrar en la documentación y notas de versión la nueva matriz de compatibilidad.

Moodle 5.3 fue publicada como LTS el 5 de octubre de 2026. Su incorporación debe tratarse como una evaluación futura: **no forma parte del rango de compatibilidad declarado hasta completar las verificaciones anteriores**.

### 6.4 Matriz de compatibilidad

La matriz mínima que debe mantenerse actualizada es:

| Rama de Moodle | Estado para ChuspaSocial | Requisito |
| --- | --- | --- |
| 4.5.x | Soportada según metadatos actuales | Probar la última actualización disponible |
| 5.3.x LTS | Pendiente de evaluación | Pruebas completas y actualización explícita de metadatos |
| Otras ramas | No declaradas como soportadas | Evaluación y aprobación antes de anunciarlas |

La matriz describe la declaración del proyecto, no una garantía de que cada combinación haya sido probada en todos los entornos institucionales.

## 7. Calidad, seguridad y publicaciones

- Todo pull request debe dirigirse a `dev` e incluir la referencia obligatoria `Closes #N`, de acuerdo con [CONTRIBUTING.md](CONTRIBUTING.md).
- Está prohibido realizar push directo a las ramas protegidas `main` y `dev`; las contribuciones deben enviarse mediante ramas de trabajo y pull requests.
- Cada pull request requiere al menos una revisión y la aprobación satisfactoria del CI antes del merge.
- Las observaciones de revisión deben resolverse antes de solicitar la integración del cambio.
- Los cambios de base de datos requieren especial atención a instalación, actualización y conservación de datos.
- No se deben incluir credenciales, datos personales ni información sensible en commits, issues o registros públicos.
- Los problemas de seguridad no deben divulgarse públicamente antes de que las personas responsables puedan evaluarlos y coordinar una corrección.
- Las publicaciones deben identificar la versión del plugin, la versión de Moodle objetivo y los cambios relevantes.

## 8. Cambios a esta política

Cualquier persona puede proponer cambios mediante un issue o pull request. Las modificaciones que alteren responsabilidades, permisos, flujo de aprobación, política de ADR o matriz de compatibilidad requieren revisión de las personas mantenedoras. Si el cambio representa una decisión arquitectónica, también debe registrarse en un ADR.

## 9. Referencias

- [Contribuir a ChuspaSocial](CONTRIBUTING.md)
- [Responsables por rutas (CODEOWNERS)](.github/CODEOWNERS)
- [Registro de decisiones arquitectónicas](docs/adr/README.md)
- [Versiones y calendario oficial de Moodle](<https://moodledev.io/general/releases>)
- [Documentación para desarrolladores de Moodle 4.5](<https://moodledev.io/docs/4.5>)
