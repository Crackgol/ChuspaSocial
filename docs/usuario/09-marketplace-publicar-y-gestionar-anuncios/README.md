# Capítulo 9. Marketplace: publicar y gestionar anuncios

## 1. Objetivo y requisitos previos

El Marketplace de ChuspaSocial permite publicar anuncios de libros, consultar ofertas y gestionar los anuncios propios.

Esta herramienta facilita que los estudiantes compartan información sobre libros de apoyo académico y contacten directamente con los vendedores.

### ¿Qué aprenderás?

- Acceder al Marketplace.
- Publicar un anuncio de un libro.
- Completar los datos solicitados.
- Consultar anuncios disponibles.
- Editar un anuncio publicado.
- Marcar un libro como vendido.
- Reconocer las limitaciones de gestión de los anuncios.

### Requisitos previos

- Tener una cuenta activa en Moodle.
- Haber iniciado sesión.
- Tener acceso a ChuspaSocial.
- Contar con los permisos necesarios para acceder al Marketplace.
- Tener habilitada la funcionalidad del Marketplace.

## 2. Procedimiento para publicar y gestionar anuncios

### 2.1. Acceder al Marketplace

1. Inicia sesión en Moodle.
2. Ingresa a ChuspaSocial.
3. Accede a la sección Marketplace.
4. Identifica las pestañas Mis cursos y Buscar.
5. Presiona Publicar libro para registrar un nuevo anuncio.

La sección Mis cursos permite consultar anuncios disponibles relacionados con los cursos del usuario. La pestaña Buscar permite localizar anuncios mediante una búsqueda.

### 2.2. Completar el formulario de publicación

El formulario de publicación contiene los siguientes campos:

- **Título:** nombre del libro.
- **Autor:** autor de la obra.
- **Descripción:** información sobre el contenido del libro.
- **Precio:** importe solicitado por el vendedor.
- **Cursos:** cursos con los que se relaciona el anuncio.
- **Fotos:** imágenes del libro.
- **Contacto:** información para comunicarse con el vendedor.

![Formulario de publicación de un libro](./01-formulario-publicar.png)

**Consideraciones del formulario:**

- El título, el autor y el precio son campos obligatorios según las reglas del formulario.
- El precio debe ser un número positivo y admite hasta dos decimales.
- Se pueden adjuntar hasta tres imágenes.
- Los formatos de imagen admitidos son JPG, PNG y WEBP.
- El selector de cursos permite seleccionar varios cursos.
- En la interfaz probada, el campo de contacto aparece señalado como obligatorio; sin embargo, la validación revisada en el código no contiene una regla que lo haga obligatorio.

No se encontró un campo para indicar el estado o la condición física del libro.

### 2.3. Publicar el anuncio

1. Completa los campos del formulario.
2. Selecciona los cursos relacionados, si corresponde.
3. Adjunta las fotografías permitidas.
4. Revisa la información introducida.
5. Presiona el botón para guardar o publicar.
6. Comprueba que la plataforma redirija al anuncio creado.

El anuncio publicado puede consultarse desde el Marketplace.

### 2.4. Consultar anuncios disponibles

1. Ingresa al Marketplace.
2. Accede a la pestaña Buscar.
3. Introduce el título o el autor del libro.
4. Ejecuta la búsqueda.
5. Selecciona el anuncio para consultar sus detalles.

![Anuncio disponible de Introducción a la programación](./02-anuncio-disponible.png)

En la ficha del anuncio se puede consultar información como el título, autor, precio, descripción y contacto del vendedor.

### 2.5. Editar un anuncio

Los anuncios que todavía están disponibles pueden editarse desde su ficha, siempre que el usuario tenga permisos para gestionarlos.

1. Busca el anuncio que deseas modificar.
2. Abre su ficha.
3. Presiona Editar.
4. Modifica los campos necesarios.
5. Guarda los cambios.
6. Comprueba que la información actualizada aparezca en el anuncio.

Durante las pruebas se modificó el precio de un anuncio de 80 a 65. La plataforma guardó correctamente el cambio.

**Importante:** en la interfaz probada, el botón Editar ya no aparece cuando el anuncio está marcado como vendido.

### 2.6. Marcar un anuncio como vendido

Cuando un libro ya fue vendido, el propietario puede utilizar la opción Marcar como vendido, disponible en la ficha del anuncio mientras este no tenga ese estado.

1. Abre la ficha del anuncio.
2. Localiza la opción Marcar como vendido.
3. Presiona el botón.
4. Comprueba el mensaje de confirmación.
5. Verifica que el anuncio aparezca con el estado vendido.

![Anuncio marcado como vendido](./03-vendido.png)

Durante las pruebas se observaron los siguientes comportamientos:

- El anuncio vendido deja de aparecer en la pestaña Mis cursos.
- El anuncio continúa apareciendo en la pestaña Buscar.
- En los resultados de búsqueda se identifica su estado como vendido.
- El botón Editar deja de aparecer en la ficha del anuncio vendido.

Marcar como vendido no equivale a eliminar el anuncio.

### 2.7. Contacto y pago

El Marketplace permite mostrar información de contacto del vendedor para que los interesados puedan comunicarse directamente.

El contacto mostrado es externo a la institución. La plataforma no realiza el cobro ni procesa pagos en línea dentro del flujo de publicación revisado.

Por ello, el comprador y el vendedor deben acordar directamente las condiciones de pago y entrega.

### 2.8. Limitaciones encontradas

Durante la revisión del código y las pruebas funcionales se identificaron las siguientes limitaciones:

- No se encontró un campo para registrar la condición física del libro.
- No se encontró un botón visible para eliminar el anuncio en la ficha probada.
- Los anuncios vendidos continúan apareciendo en Buscar.
- La edición no está disponible desde la interfaz para los anuncios marcados como vendidos.
- No se encontró una opción para volver a cambiar un anuncio vendido a disponible en la interfaz revisada.

El servicio interno contempla una operación de eliminación, pero no se identificó un control visible para ejecutarla desde la ficha probada.

## 3. Ejemplos de uso

### Ejemplo 1. Publicar y marcar un libro como vendido

#### Situación

Un estudiante desea ofrecer un libro de apoyo de Álgebra Lineal y posteriormente registrar que ya fue vendido.

#### Datos utilizados

- Título: ALGEBRA LINEAL.
- Autor: JUAN PEREZ.
- Descripción: Libro de apoyo para estudiantes universitarios. Incluye ejercicios de matrices, determinantes y sistemas de ecuaciones.
- Precio: 50,00.
- Contacto: dato de prueba utilizado durante la verificación.

#### Procedimiento realizado

1. Se ingresó al Marketplace.
2. Se seleccionó Publicar libro.
3. Se completaron los datos del anuncio.
4. Se guardó la publicación.
5. Se abrió la ficha del libro.
6. Se seleccionó Marcar como vendido.
7. Se comprobó el estado del anuncio.

#### Resultado observado

La plataforma mostró el mensaje de actualización y el anuncio quedó marcado como vendido.

Posteriormente se comprobó que:

- El anuncio dejó de aparecer en Mis cursos.
- El anuncio continuó apareciendo en Buscar.
- La ficha mostró el estado vendido.
- El botón Editar ya no apareció.

### Ejemplo 2. Editar el precio de un anuncio disponible

#### Situación

Un estudiante publicó un libro de Introducción a la programación por un precio de 80 y decidió reducirlo a 65.

#### Datos utilizados

- Título: Introducción a la programación.
- Autor: Carlos Mendoza.
- Descripción: Libro de apoyo para aprender fundamentos de programación y resolución de problemas.
- Precio inicial: 80.
- Precio actualizado: 65.
- Contacto: dato ficticio de prueba.

#### Procedimiento realizado

1. Se publicó el anuncio con los datos indicados.
2. Se buscó Introducción a la programación en el Marketplace.
3. Se abrió la ficha del anuncio.
4. Se seleccionó Editar.
5. Se modificó el precio de 80 a 65.
6. Se guardaron los cambios.
7. Se comprobó el precio actualizado.

#### Resultado observado

La plataforma guardó correctamente la modificación y el anuncio mostró el nuevo precio de 65.

Esto permitió verificar que la edición funciona para un anuncio disponible.

## 4. Errores frecuentes y recomendaciones

| Problema | Posible causa | Recomendación |
| --- | --- | --- |
| No aparece Publicar libro | El usuario no tiene el permiso necesario o el Marketplace está deshabilitado | Consultar al administrador de Moodle. |
| No se puede guardar el precio | El precio no cumple el formato permitido o es igual a cero | Introducir un importe positivo con hasta dos decimales. |
| No se pueden adjuntar fotografías | El formato no está permitido o se superó el máximo de archivos | Utilizar JPG, PNG o WEBP y adjuntar como máximo tres imágenes. |
| No aparecen anuncios en Mis cursos | No existen anuncios disponibles vinculados con los cursos del usuario | Consultar la pestaña Buscar. |
| No aparece Editar | El anuncio está vendido o el usuario no tiene permisos para gestionarlo | Verificar el estado y los permisos del anuncio. |
| El anuncio vendido sigue apareciendo en Buscar | La búsqueda también muestra anuncios vendidos | Comprobar el estado indicado en la ficha. |
| No se encuentra una opción para eliminar | La interfaz revisada no muestra un botón de eliminación | Consultar al administrador o moderador. |

### Recomendaciones generales

- Verifica los datos antes de publicar.
- Utiliza descripciones claras y precisas.
- Adjunta fotografías que permitan reconocer el libro.
- Comprueba el precio antes de guardar.
- Mantén actualizada la información de contacto.
- Marca como vendido el anuncio cuando corresponda.
- Acuerda directamente con el comprador las condiciones de pago y entrega.
- No publiques información personal innecesaria.

### Limitaciones de la verificación

Las pruebas funcionales se realizaron en el entorno local ChuspaSocial instalado sobre Moodle 4.5.17.

Se revisaron los archivos `src/listing_edit.php`, `src/classes/form/listing_form.php` y `src/classes/local/listing_service.php`, además de las interfaces del Marketplace y las fichas de los anuncios.

Se verificaron la publicación, la edición de un anuncio disponible y el marcado como vendido. También se comprobó que los anuncios vendidos continúan apareciendo en Buscar y que la interfaz no muestra la opción Editar para ellos.

No se verificó una operación de eliminación desde la interfaz ni una función para reactivar anuncios vendidos.

## 5. Navegación

- [Índice general de la guía de usuario](../README.md).
- [Capítulo 8. Marketplace: buscar y comprar libros](../08-marketplace-buscar-y-comprar-libros/README.md).
- [Capítulo 10. Reportar contenido inapropiado](../10-reportar-contenido-inapropiado/README.md).
