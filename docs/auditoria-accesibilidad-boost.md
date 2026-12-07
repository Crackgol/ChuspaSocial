# Auditoría de accesibilidad WCAG 2.1 AA — ChuspaSocial (tema Boost)

> Issue: #1391 · Fecha: 2026-12-06 · Estado: borrador para revisión

## 1. Alcance y metodología

**Archivos auditados** (solo lectura, no se modificó ninguno):

- `src/templates/wall.mustache`
- `src/templates/post.mustache`
- `src/templates/comments.mustache`
- `src/templates/listing.mustache`
- `src/styles.css`

**Criterios:** WCAG 2.1 nivel AA.

**Método:**

1. Revisión estática del HTML generado por las plantillas Moustache y del CSS local.
2. Cálculo de contraste con la fórmula de luminancia relativa de WCAG 2.1.
3. Análisis de navegación por teclado y de lectura con lector de pantalla a partir de la estructura del código.

**Limitaciones:**

- No se revisó el JavaScript (`amd/`), por lo que el comportamiento dinámico (actualización de `aria-pressed`, contadores, carga de más publicaciones) se evalúa según lo que las plantillas permiten.
- Los colores de `badge-*` y `text-muted` los define el tema Boost de Moodle, no este repositorio. Los valores marcados **«Por verificar»** deben confirmarse con DevTools o con [WebAIM Contrast Checker](https://webaim.org/resources/contrastchecker/) en una instancia real.
- No se hicieron pruebas con NVDA, JAWS o VoiceOver.

**Severidad:** **Alta** = bloquea o confunde seriamente a usuarios de tecnologías de apoyo · **Media** = degrada la experiencia o incumple un criterio AA · **Baja** = mejora recomendada.

## 2. Resumen

| Archivo | Hallazgos | Severidad máxima |
|---|---|---|
| `wall.mustache` | 3 | Media |
| `post.mustache` | 8 | Alta |
| `comments.mustache` | 6 | Media |
| `listing.mustache` | 4 | Media |
| `src/styles.css` | 4 | Alta |

**Aspectos correctos encontrados:**

- Se usan elementos nativos (`<button>`, `<a>`, `<input>`), por lo que todo es operable con teclado sin `tabindex` artificial (2.1.1).
- El botón de reacción usa `aria-pressed`, el patrón correcto para un botón de alternancia (4.1.2).
- Los iconos decorativos tienen `alt=""` o `aria-hidden="true"`.
- Las etiquetas «Tags» y «Cursos» usan `sr-only` para dar contexto a lectores de pantalla.
- El anuncio oficial se distingue con texto («Anuncio oficial»), no solo con color (1.4.1).
- El orden de foco es lógico: reacción, reporte, edición y campo de comentario.

## 3. Verificación de contraste (1.4.3 y 1.4.11)

| Primer plano | Fondo | Ratio | Requerido | Resultado |
|---|---|---|---|---|
| `#1d2125` (texto del anuncio) | `#e7f1fa` (fondo del anuncio) | 14.2:1 | 4.5:1 | Pasa |
| `#0f6cbf` (primary) | `#ffffff` | 5.4:1 | 4.5:1 | Pasa |
| `#0f6cbf` (borde/enlaces) | `#e7f1fa` | 4.7:1 | 4.5:1 / 3:1 | Pasa |
| `#6c757d` (`text-muted` de Bootstrap) | `#ffffff` | 4.7:1 | 4.5:1 | Pasa |
| `#6c757d` (`text-muted`) | `#e7f1fa` (anuncio) | 4.1:1 | 4.5:1 | **Falla** |
| `#6c757d` (`text-muted`) | `#e9ecef` (`--gray-200` de Bootstrap) | 3.9:1 | 4.5:1 | **Falla** |
| `#ffffff` | `#17a2b8` (`badge-info` de Bootstrap) | 3.1:1 | 4.5:1 | **Falla (por verificar)** |
| `#ffffff` | `#28a745` (`badge-success` de Bootstrap) | 3.1:1 | 4.5:1 | **Falla (por verificar)** |

Moodle redefine los colores `info` y `success` en Boost, así que los dos últimos casos pueden cumplir en la instancia real. Hay que medirlos allí.

## 4. Hallazgos por archivo

### 4.1 `src/templates/wall.mustache`

#### W-01 · Carga de más publicaciones sin anuncio ni gestión de foco — Media
- **Ubicación:** botón `data-action="load-more"`.
- **Criterios:** 4.1.3 Mensajes de estado (AA), 2.4.3 Orden del foco (A).
- **Problema:** al pulsar «Cargar más» se añaden publicaciones, pero el lector de pantalla no recibe aviso. Si el botón desaparece al no haber más páginas, el foco se pierde y vuelve al inicio del documento.
- **Propuesta:** añadir una región de estado y, desde el JS, mover el foco a la primera publicación nueva.

```html
<!-- después -->
<div class="sr-only" role="status" data-region="wall-status"></div>
<!-- el JS escribe, por ejemplo: "5 publicaciones más cargadas" y enfoca el primer <article> nuevo (tabindex="-1") -->
```

#### W-02 · El muro no tiene encabezado propio (salto de jerarquía) — Media
- **Ubicación:** contenedor `<div class="local_chuspasocial_wall" data-region="wall">`.
- **Criterios:** 1.3.1 Información y relaciones (A), 2.4.6 Encabezados y etiquetas (AA).
- **Problema:** ni el muro ni las publicaciones tienen encabezado, y los comentarios usan `<h4>`. La estructura queda h1 (página) → h4, sin h2 ni h3. Ver también P-06 y C-01.
- **Propuesta:** `h2` oculto visualmente para el muro (nueva cadena de idioma `wall`).

```html
<!-- después -->
<div class="local_chuspasocial_wall" data-region="wall">
    <h2 class="sr-only">{{#str}} wall, local_chuspasocial {{/str}}</h2>
```

#### W-03 · `aria-label` redundante en «Cargar más» — Baja
- **Ubicación:** `aria-label="Cargar más"` junto al texto visible «Cargar más».
- **Criterio:** buena práctica de 4.1.2 (el nombre ya está en el contenido).
- **Problema:** es redundante y, además, el texto está escrito a mano en español, sin pasar por `{{#str}}`.
- **Propuesta:** quitar el `aria-label` y usar una cadena de idioma.

```html
<!-- antes -->
<button ... aria-label="Cargar más">Cargar más</button>
<!-- después -->
<button type="button" class="btn btn-secondary" data-action="load-more" data-page="{{nextpage}}">
    {{#str}} loadmore, local_chuspasocial {{/str}}
</button>
```

### 4.2 `src/templates/post.mustache`

#### P-01 · Imágenes de la publicación con el nombre de archivo como texto alternativo — Alta
- **Ubicación:** `<img src="{{url}}" ... alt="{{filename}}">` dentro de `post-images`.
- **Criterio:** 1.1.1 Contenido no textual (A).
- **Problema:** un lector de pantalla leerá algo como «IMG_2034.jpg», que no describe la imagen.
- **Propuesta:** guardar un texto alternativo al subir la imagen (campo `alttext`) y, si no existe, usar un texto genérico con contexto.

```html
<!-- antes -->
<img src="{{url}}" class="img-fluid rounded m-1" alt="{{filename}}" loading="lazy">
<!-- después -->
<img src="{{url}}" class="img-fluid rounded m-1" loading="lazy"
     alt="{{#alttext}}{{alttext}}{{/alttext}}{{^alttext}}{{#str}} postimage, local_chuspasocial, {{authorname}} {{/str}}{{/alttext}}">
```

#### P-02 · El `aria-label` del botón de reacción oculta el contador — Alta
- **Ubicación:** `<button data-action="toggle-reaction" aria-label="...">`.
- **Criterios:** 4.1.2 Nombre, función, valor (A), 1.3.1 (A), 4.1.3 (AA).
- **Problema:**
  - Cuando un botón tiene `aria-label`, el contenido interno deja de formar parte de su nombre. Quien usa lector de pantalla no oye cuántas reacciones hay.
  - Cuando el contador cambia por JS, tampoco se anuncia el cambio.
- **Propuesta:** quitar el `aria-label`, usar texto `sr-only` dentro del botón y una región de estado aparte para anunciar el cambio. Poner `aria-live` directamente en un botón es poco fiable.

```html
<!-- después -->
<button type="button" class="btn btn-link mt-2" data-action="toggle-reaction" data-postid="{{id}}"
        aria-pressed="{{#hasreacted}}true{{/hasreacted}}{{^hasreacted}}false{{/hasreacted}}">
    {{#pix}} i/star, core {{/pix}}
    <span class="sr-only">{{#str}} chuspasocial:react, local_chuspasocial {{/str}}</span>
    <span class="reaction-count" data-region="reaction-count">{{reactions}}</span>
    <span class="sr-only">{{#str}} reactions, local_chuspasocial {{/str}}</span>
</button>
<span class="sr-only" role="status" data-region="reaction-status"></span>
<!-- el JS escribe en reaction-status, p. ej. "Reacción registrada. 4 reacciones" -->
```

#### P-03 · Botones «Reportar» y «Editar» repetidos sin contexto — Media
- **Ubicación:** `data-action="report"` y enlace `{{editurl}}`.
- **Criterios:** 2.4.4 Propósito de los enlaces en contexto (A), 2.5.3 Etiqueta en el nombre (A).
- **Problema:** en un muro con muchas publicaciones, la lista de botones del lector de pantalla repite «Reportar, Reportar, Reportar…» sin indicar a qué publicación pertenece cada uno.
- **Propuesta:** incluir al autor en el nombre accesible, manteniendo el texto visible al inicio para cumplir 2.5.3.

```html
<!-- después -->
<button type="button" class="btn btn-link mt-2" data-action="report" data-postid="{{id}}"
        aria-label="{{#str}} reportpostby, local_chuspasocial, {{authorname}} {{/str}}">
    {{#str}} chuspasocial:report, local_chuspasocial {{/str}}
</button>
<!-- la cadena reportpostby debe empezar por la palabra visible: "Reportar publicación de {$a}" -->
```

Aplicar el mismo criterio al enlace de edición: «Editar publicación de {$a}».

#### P-04 · `text-muted` sobre el fondo del anuncio no alcanza el contraste mínimo — Media
- **Ubicación:** `<small class="text-muted">` (fecha y «editado») dentro de `.local-chuspasocial-announcement`.
- **Criterio:** 1.4.3 Contraste mínimo (AA).
- **Problema:** `#6c757d` sobre `#e7f1fa` da 4.1:1, y sobre `#e9ecef` da 3.9:1. Se necesita 4.5:1 para texto pequeño.
- **Propuesta:** oscurecer el texto secundario dentro de los anuncios (ver S-03).

#### P-05 · Contraste de las etiquetas `badge-info` — Media (por verificar)
- **Ubicación:** `<a href="{{url}}" class="badge badge-info mr-1">`.
- **Criterio:** 1.4.3 (AA).
- **Problema:** con los colores por defecto de Bootstrap, el texto blanco sobre `#17a2b8` da 3.1:1. El texto de un `badge` es pequeño, así que no aplica la excepción de texto grande.
- **Propuesta:** medir el color real del tema. Si no llega a 4.5:1, usar `badge-primary` (`#0f6cbf` con blanco da 5.4:1) o definir un color propio en `styles.css`.

#### P-06 · Las publicaciones no tienen encabezado ni nombre accesible — Media
- **Ubicación:** `<article class="card ... post-item">`.
- **Criterios:** 1.3.1 (A), 2.4.6 (AA).
- **Problema:** el nombre del autor es un `<div>`. Quien navega por encabezados no puede saltar de una publicación a otra, y cada `<article>` no tiene nombre.
- **Propuesta:** un `h3` oculto con autor y fecha, enlazado con `aria-labelledby`.

```html
<!-- después -->
<article class="card mb-3 post-item" data-postid="{{id}}" aria-labelledby="post-title-{{id}}">
    <div class="card-body">
        <h3 class="sr-only" id="post-title-{{id}}">{{#str}} postby, local_chuspasocial, {{authorname}} {{/str}}</h3>
```

#### P-07 · La fecha no usa `<time>` — Baja
- **Criterio:** buena práctica de 1.3.1.
- **Propuesta:** `<time datetime="{{#userdate}} {{timecreated}}, %Y-%m-%dT%H:%M {{/userdate}}">…</time>`.

#### P-08 · Contenido de usuario sin garantías de accesibilidad — Baja
- **Ubicación:** `{{{content}}}` (triple llave, HTML ya formateado).
- **Criterios:** 1.1.1 (A), 1.4.10 Reflow (AA).
- **Problema:** el HTML escrito por el usuario puede traer imágenes sin `alt`, tablas anchas o bloques `pre` que provoquen scroll horizontal en móvil.
- **Propuesta:** CSS defensivo (ver S-04) y exigir texto alternativo en el editor del formulario de publicación.

### 4.3 `src/templates/comments.mustache`

#### C-01 · `<h4>` con salto de niveles — Media
- **Ubicación:** `<h4 class="h6">`.
- **Criterios:** 1.3.1 (A), 2.4.6 (AA).
- **Problema:** se usa h4 sin h2 ni h3 previos (ver W-02 y P-06).
- **Propuesta:** con la jerarquía propuesta (h2 muro → h3 publicación), h4 queda correcto. Vincular además el título con la sección.

```html
<!-- después -->
<section class="mt-2" data-postid="{{postid}}" aria-labelledby="comments-title-{{postid}}">
    <h4 class="h6" id="comments-title-{{postid}}">{{#str}} comments, local_chuspasocial {{/str}}</h4>
```

#### C-02 · El campo de comentario no tiene etiqueta visible y su nombre accesible no coincide con el texto visible — Media
- **Ubicación:** `<input ... placeholder="{{#str}} writecomment ... {{/str}}" aria-label="{{#str}} addcomment ... {{/str}}">`.
- **Criterios:** 3.3.2 Etiquetas o instrucciones (A), 2.5.3 Etiqueta en el nombre (A).
- **Problema:**
  - El único texto visible es el `placeholder`, que desaparece al escribir.
  - Los dos textos son distintos («Escribe un comentario» frente a «Añadir comentario»). Quien usa dictado por voz, al decir el texto que ve, no activa el campo.
- **Propuesta:** un `<label>` real (puede ser `sr-only`) con el mismo texto que el placeholder.

```html
<!-- después -->
<label for="comment-input-{{postid}}" class="sr-only">{{#str}} writecomment, local_chuspasocial {{/str}}</label>
<input type="text" id="comment-input-{{postid}}" class="form-control" data-action="add-comment"
       placeholder="{{#str}} writecomment, local_chuspasocial {{/str}}">
```

#### C-03 · No hay botón para enviar el comentario — Media
- **Criterios:** 3.3.2 (A), 3.2.2 Al introducir datos (A).
- **Problema:** el campo no tiene botón de envío visible. El envío depende de una acción oculta (probablemente Enter) que nadie le indica al usuario, y en móvil es poco evidente.
- **Propuesta:** añadir un botón explícito. Requiere ajustar el JS (fuera del alcance de este issue).

```html
<!-- después -->
<div class="input-group">
    <input type="text" id="comment-input-{{postid}}" class="form-control" data-action="add-comment" ...>
    <div class="input-group-append">
        <button type="button" class="btn btn-primary" data-action="submit-comment" data-postid="{{postid}}">
            {{#str}} send, local_chuspasocial {{/str}}
        </button>
    </div>
</div>
```

#### C-04 · Los comentarios nuevos no se anuncian — Media
- **Criterio:** 4.1.3 Mensajes de estado (AA).
- **Problema:** al añadir un comentario, la lista cambia sin aviso al lector de pantalla.
- **Propuesta:** región de estado en la sección.

```html
<div class="sr-only" role="status" data-region="comment-status"></div>
<!-- el JS escribe "Comentario añadido" tras publicar -->
```

#### C-05 · `list-unstyled` puede eliminar la semántica de lista — Baja
- **Problema:** VoiceOver en Safari deja de anunciar como lista un `<ul>` con `list-style: none`.
- **Propuesta:** `<ul class="list-unstyled mb-2" role="list">`.

#### C-06 · Fecha y estado vacío con `text-muted` dentro de anuncios — Media
- Mismo problema que P-04, porque los comentarios se renderizan dentro del `<article>` del anuncio. Aplica la misma corrección (S-03).

### 4.4 `src/templates/listing.mustache`

#### L-01 · La foto del libro se trata como decorativa — Media
- **Ubicación:** `<img src="{{photourl}}" class="card-img-top" alt="">`.
- **Criterio:** 1.1.1 (A).
- **Problema:** en un mercado de libros usados, la foto aporta información (estado del ejemplar) que el título no incluye.
- **Propuesta:** dar un texto alternativo, aunque sea mínimo.

```html
<!-- después -->
<img src="{{photourl}}" class="card-img-top" alt="{{#str}} bookphoto, local_chuspasocial, {{title}} {{/str}}">
```

#### L-02 · Contraste de `badge-info` y `badge-success` — Media (por verificar)
- **Criterio:** 1.4.3 (AA).
- **Problema:** con los colores por defecto de Bootstrap fallan (ver sección 3). Hay que medir los colores reales del tema.
- **Propuesta:** si fallan, usar clases con color suficiente o definir colores propios con prefijo `local-chuspasocial-`. El estado «Disponible / Vendido» ya se comunica con texto, no solo con color (1.4.1 correcto).

#### L-03 · Cursos como insignias sueltas, sin lista — Baja
- **Criterio:** 1.3.1 (A).
- **Problema:** el lector de pantalla lee los cursos seguidos, sin separación («Cálculo I Física Básica I»).
- **Propuesta:** marcarlos como lista.

```html
<ul class="list-inline mb-0" role="list">
    {{#courses}}<li class="list-inline-item"><span class="badge badge-info">{{name}}</span></li>{{/courses}}
</ul>
```

#### L-04 · La tarjeta no tiene nombre accesible — Baja
- **Criterio:** 1.3.1 (A).
- **Propuesta:** `<article ... aria-labelledby="listing-title-{{id}}">` y `id="listing-title-{{id}}"` en el `<h3>`. El nivel `h3` es correcto si la página del mercado tiene un `h2` previo.

### 4.5 `src/styles.css`

#### S-01 · La regla de foco visible no se aplica a ningún elemento — Alta
- **Ubicación:** `.local-chuspasocial:focus-visible, button.local-chuspasocial:focus-visible, .btn.local-chuspasocial:focus-visible`.
- **Criterio:** 2.4.7 Foco visible (AA).
- **Problema:**
  - Ninguna plantilla usa la clase `local-chuspasocial`. Las plantillas usan `local_chuspasocial_wall`, `local-chuspasocial-announcement`, `btn`, `btn-link` y otras.
  - La regla de foco nunca se aplica, y los botones y enlaces dependen solo del foco por defecto de Boost.
  - Los selectores `.local-chuspasocial` y `.local-chuspasocial-announcement` son clases distintas.
- **Propuesta:** apuntar a los elementos reales.

```css
/* después */
.local_chuspasocial_wall .btn:focus-visible,
.local_chuspasocial_wall a:focus-visible,
.local_chuspasocial_wall input:focus-visible {
    outline: 3px solid var(--primary, #0f6cbf);
    outline-offset: 2px;
    box-shadow: 0 0 0 2px var(--white, #ffffff);
}
```

#### S-02 · Regla vacía y nombres de clase inconsistentes — Baja
- `.local-chuspasocial { }` está vacía.
- `local_chuspasocial_wall` (guion bajo) incumple la convención del propio archivo (prefijo `local-chuspasocial`).
- **Propuesta:** eliminar la regla vacía y unificar el prefijo.

#### S-03 · El color real del fondo del anuncio depende de variables del tema — Media (por verificar)
- **Ubicación:** `background-color: var(--gray-200, #e7f1fa)`.
- **Criterio:** 1.4.3 (AA).
- **Problema:** el valor `#e7f1fa` solo se usa si Boost no define `--gray-200`. Si lo define (`#e9ecef` en Bootstrap), el contraste del `text-muted` baja a 3.9:1. El texto principal sí pasa en ambos casos.
- **Propuesta:** oscurecer el texto secundario dentro del anuncio. `.text-muted` de Bootstrap usa `!important`, por eso hace falta aquí. `#495057` da 7.1:1 sobre `#e7f1fa` y 6.9:1 sobre `#e9ecef`.

```css
.local-chuspasocial-announcement .text-muted {
    color: var(--gray-700, #495057) !important;
}
```

#### S-04 · Sin reglas de reflow para contenido de usuario — Baja
- **Criterio:** 1.4.10 Reflow (AA).
- **Problema:** las plantillas usan clases responsivas de Bootstrap, pero `{{{content}}}` puede traer elementos anchos.
- **Propuesta:**

```css
.local_chuspasocial_wall .card-text { overflow-wrap: anywhere; }
.local_chuspasocial_wall .card-text img { max-width: 100%; height: auto; }
.local_chuspasocial_wall .card-text table { display: block; overflow-x: auto; }
```

## 5. Navegación por teclado

| Aspecto | Resultado |
|---|---|
| Todos los controles son elementos nativos y operables con Tab, Enter y Espacio | Correcto |
| Orden de foco: reacción → reporte → editar → campo de comentario → siguiente publicación | Correcto |
| Foco visible | Depende de Boost; la regla propia no se aplica (S-01) |
| Foco tras «Cargar más» | Se puede perder (W-01) |
| Envío del comentario | Sin botón explícito (C-03) |
| Atajos de teclado o trampas de foco | No se detectan en las plantillas |

## 6. Lectura de contadores dinámicos

| Elemento | Situación actual | Propuesta |
|---|---|---|
| Contador de reacciones | No se lee dentro del botón por el `aria-label`, y los cambios no se anuncian | P-02: texto `sr-only` y `role="status"` |
| Estado de la reacción | Correcto con `aria-pressed`, siempre que el JS lo actualice al pulsar | Verificar en el JS |
| Nuevos comentarios | No se anuncian | C-04 |
| Publicaciones cargadas | No se anuncian | W-01 |

## 7. Prioridad de correcciones

1. **Alta:** P-01 (alt de imágenes), P-02 (contador y botón de reacción), S-01 (foco visible).
2. **Media:** W-01, W-02, P-03, P-04, P-06, C-01 a C-04, L-01, S-03, P-05 y L-02 (previa verificación de colores).
3. **Baja:** W-03, P-07, P-08, C-05, L-03, L-04, S-02, S-04.

## 8. Observaciones adicionales (fuera de WCAG)

- Varios textos están escritos directamente en español en las plantillas («Aún no hay publicaciones», «Cargar más», «Anuncio oficial»). Conviene pasarlos a cadenas de idioma con `{{#str}}`, como el resto.
- Las propuestas con `{{#str}}` requieren nuevas cadenas en `lang/`. Esas cadenas y los cambios de JS quedan fuera del alcance de este issue, que solo documenta.
- WCAG 2.2 (criterio 2.5.8, tamaño mínimo del objetivo) recomendaría 24×24 px para las etiquetas enlazadas (`badge`), que son más pequeñas. Esto no es obligatorio en 2.1 AA.
