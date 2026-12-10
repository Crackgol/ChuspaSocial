# Compatibilidad de ChuspaSocial con la Moodle App

Esta guía describe qué necesita `local_chuspasocial` para integrarse en la aplicación móvil oficial de Moodle.

**Estado actual:** el plugin no tiene soporte móvil. No existen `db/mobile.php` ni `classes/output/mobile.php`, y ninguna función de `src/db/services.php` está habilitada para el servicio móvil.

> Este documento se basa en la lectura del código de `dev` (commit `ab2b5eb`) y en la documentación oficial. Los ejemplos son un esquema de partida: no se han ejecutado en un sitio Moodle ni en la app.

## Arquitectura de plugins en la Moodle App

La app no muestra las páginas PHP del plugin. Un plugin declara en qué zonas de la app aparece, y entrega plantillas hechas con componentes Ionic y Angular.

| Pieza | Función |
| --- | --- |
| `db/mobile.php` | Declara los manejadores (*handlers*), su delegado, su método y las cadenas de idioma |
| `classes/output/mobile.php` | Métodos que devuelven plantillas, datos y JavaScript |
| `templates/mobileapp/` | Plantillas Mustache que generan HTML de Ionic y Angular |
| `db/services.php` | Funciones externas que la app puede llamar |

Flujo básico:

1. Al iniciar sesión, la app consulta qué plugins del sitio tienen soporte móvil.
2. Cuando el usuario abre la opción del plugin, la app pide el contenido mediante `tool_mobile_get_content`.
3. El método de `classes/output/mobile.php` devuelve `templates`, `javascript` y `otherdata`.
4. Las acciones de la plantilla llaman a las funciones externas del plugin.

### Delegados recomendados

| Delegado | Uso en ChuspaSocial |
| --- | --- |
| `CoreMainMenuDelegate` | Muro general, dentro del menú «Más» |
| `CoreCourseOptionsDelegate` | Muro de cada curso |
| `CoreUserDelegate` | Opción en el perfil, en una fase posterior |

### Requisitos del sitio

Un administrador debe activar los servicios web para dispositivos móviles en *Administración del sitio > Características avanzadas*.

## Webservices existentes y su reutilización

La app solo puede usar una función si su declaración incluye el servicio móvil oficial:

```php
'services' => [MOODLE_OFFICIAL_MOBILE_SERVICE],
```

Hoy **ninguna** de las seis la incluye. `'ajax' => true` sirve para las llamadas desde la web, no para la app. La lógica de las clases de `src/classes/external/` se puede reutilizar una vez añadida esa clave y actualizada la versión del plugin.

| Función `local_chuspasocial_…` | Clase | Capacidad | Reutilización y límites |
| --- | --- | --- | --- |
| `get_posts` | `get_posts` | `view` | Muro general (`courseid = 0`) y de curso. No devuelve el total ni indica si hay más páginas |
| `get_listings` | `get_listings` | `view` | Mercado de libros con búsqueda, categoría y paginación. No devuelve imágenes |
| `toggle_reaction` | `toggle_reaction` | `react` | Solo funciona `like`; `celebrate` e `insightful` devuelven error |
| `add_comment` | `add_comment` | `comment` | Permite comentar, pero no hay función para listar comentarios |
| `report_item` | `report_item` | `report` | Reporta publicaciones, comentarios y anuncios |
| `toggle_follow` | `toggle_follow` | `follow` | Seguir usuarios es viable. Para etiquetas, `get_posts` no entrega su `id`. No se puede consultar el estado inicial |

### Funciones que faltan

Para igualar la versión web se necesitan, como mínimo:

- Listar comentarios de una publicación.
- Crear, editar y eliminar publicaciones, incluidas las imágenes.
- Crear y editar anuncios del mercado.
- Consultar a quién y qué etiquetas sigue el usuario.

## Esquema de ejemplo

### `src/db/mobile.php`

```php
<?php
defined('MOODLE_INTERNAL') || die();

$addons = [
    'local_chuspasocial' => [
        'handlers' => [
            'generalwall' => [
                'delegate' => 'CoreMainMenuDelegate',
                'method' => 'mobile_wall_view',
                'displaydata' => [
                    'title' => 'pluginname',
                    'icon' => 'fas-comments',
                ],
            ],
            'coursewall' => [
                'delegate' => 'CoreCourseOptionsDelegate',
                'method' => 'mobile_wall_view',
                'displaydata' => [
                    'title' => 'pluginname',
                ],
            ],
        ],
        'lang' => [
            ['pluginname', 'local_chuspasocial'],
        ],
    ],
];
```

### `src/classes/output/mobile.php`

```php
<?php
namespace local_chuspasocial\output;

use local_chuspasocial\external\get_posts;

class mobile {
    public static function mobile_wall_view(array $args): array {
        global $OUTPUT;

        // Sin courseid se muestra el muro general. get_posts valida los permisos.
        $courseid = (int) ($args['courseid'] ?? 0);
        $data = get_posts::execute($courseid);

        return [
            'templates' => [
                [
                    'id' => 'main',
                    'html' => $OUTPUT->render_from_template('local_chuspasocial/mobileapp/wall', []),
                ],
            ],
            'javascript' => '',
            'otherdata' => [
                'posts' => json_encode($data['posts']),
            ],
        ];
    }
}
```

### `src/templates/mobileapp/wall.mustache`

El contenido de los usuarios se pasa por `otherdata` y no se inserta en el texto de la plantilla, para que Angular no lo interprete como código.

```html
{{=<% %>=}}
<ion-list>
    <ion-card *ngFor="let post of CONTENT_OTHERDATA.posts">
        <ion-item>
            <ion-label>{{ post.authorfullname }}</ion-label>
        </ion-item>
        <ion-card-content>
            <core-format-text [text]="post.content"></core-format-text>
        </ion-card-content>
        <ion-button core-site-plugins-call-ws
                name="local_chuspasocial_toggle_reaction"
                [params]="{postid: post.id}"
                refreshOnSuccess="true">
            <ion-icon name="fas-thumbs-up" slot="start"></ion-icon>
            {{ post.reactions }}
        </ion-button>
    </ion-card>
</ion-list>
```

## Limitaciones conocidas

### De la plataforma

- Un plugin solo puede ampliar las zonas de la app que ofrecen un delegado.
- Las plantillas usan Ionic, no Bootstrap. Las plantillas, los estilos y los módulos AMD de la web no se reutilizan directamente.
- Cambiar `db/mobile.php` o los servicios requiere actualizar la versión, purgar cachés y volver a iniciar sesión en la app.

### Del plugin

- El muro general filtra las publicaciones ocultas después de paginar. Una página puede traer menos elementos de lo pedido, o ninguno, aunque existan más.
- `get_listings` exige la capacidad `view`, no `viewmarketplace`. Conviene confirmar si es intencional.
- Las URL de imágenes se generan con `moodle_url::make_pluginfile_url`. Hay que comprobar que se carguen en la app con la sesión por token.
- Las URL de etiquetas apuntan a páginas web (`tag.php`).
- El plugin declara compatibilidad con Moodle 4.5; otras versiones no están declaradas.
- No hay funcionamiento sin conexión.

## Plan por fases

| Fase | Objetivo | Tareas | Criterio de salida |
| --- | --- | --- | --- |
| 0. Preparación | Habilitar la API | Añadir `services` a las funciones, subir la versión y activar el acceso móvil en un sitio de pruebas | Las funciones responden con un token del servicio móvil |
| 1. Lectura | Ver muros | `db/mobile.php`, clase móvil, plantilla del muro y paginación | El muro general y el de curso se ven en la app |
| 2. Interacción | Participar | Reaccionar, reportar, seguir usuarios y listar y crear comentarios | Las acciones se reflejan también en la web |
| 3. Contenido | Publicar y mercado | Funciones nuevas para publicaciones y anuncios, y vista del mercado | Paridad en las tareas principales |
| 4. Mejoras | Experiencia | Evaluar uso sin conexión y notificaciones en el teléfono | Decisión documentada para cada una |

Cada tarea debe tener su propio issue y su propio PR.

## Checklist de pruebas

### Configuración

- [ ] El sitio usa Moodle 4.5 y tiene activados los servicios móviles.
- [ ] La opción del plugin aparece en la app después de volver a iniciar sesión.
- [ ] Las seis funciones están en el servicio móvil.

### Permisos

- [ ] Un estudiante ve el muro general y los de sus cursos.
- [ ] Un usuario no accede a muros de cursos sin autorización.
- [ ] Las publicaciones ocultas no se muestran ni admiten comentarios o reacciones.

### Funcionalidad

- [ ] La paginación no omite ni repite publicaciones.
- [ ] La reacción `like` se activa y se desactiva.
- [ ] Un comentario creado en la app aparece en la web.
- [ ] El reporte llega a moderación.
- [ ] Los errores se muestran con un mensaje comprensible.

### Presentación

- [ ] Se prueba en Android y en iOS.
- [ ] Se prueba en español y en inglés.
- [ ] El texto con `{{ }}` o HTML se muestra sin ejecutarse.
- [ ] Las imágenes cargan y no desbordan la pantalla.
- [ ] La interfaz funciona en modo claro y oscuro.

## Referencias

- [Guía de desarrollo de plugins para la Moodle App](https://moodledev.io/general/app/development/plugins-development-guide)
- [Referencia de la API de plugins de la app](https://moodledev.io/general/app/development/plugins-development-guide/api-reference)
- [Servicios web móviles en Moodle 4.5](https://docs.moodle.org/405/en/Mobile_web_services)
