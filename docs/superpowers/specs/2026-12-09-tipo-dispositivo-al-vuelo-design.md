# Crear tipo de dispositivo desde el desplegable del catálogo

Fecha: 2026-12-09 · Tamaño: cambio pequeño · Módulo: `inventario`

## Para qué

En «Nuevo modelo de catálogo» el tipo de dispositivo solo ofrece los 5 tipos fijos
(`TIPOS`). Hay que poder registrar tipos nuevos (Impresora, UPS, Diadema…) desde el mismo
desplegable, y que después aparezcan solos donde se elige o se filtra un tipo.

## Causa raíz (por qué hoy no se puede)

El servidor ya acepta tipos nuevos desde el 2026-09-15 (`1b57b6b`): `CatalogoModeloForm`
hereda `_NuevoTipoMixin`, que añade el campo `nuevo_tipo` y lo guarda como
`tipo_dispositivo`. Pero `crear_catalogo` y `editar_catalogo` renderizan
`inventario/form.html`, **la plantilla del activo**, que pinta los campos uno por uno por
nombre y nunca pinta `nuevo_tipo` (ni `especificaciones_json`). La función existe y es
invisible. Además:

1. El desplegable del catálogo solo lista `TIPOS` + el tipo actual: un tipo creado antes no
   vuelve a aparecer, y la segunda impresora obliga a reescribirlo («Impresora» vs
   «Impresoras»).
2. Los filtros de los listados de activos y de catálogo pasan `TIPOS` a la plantilla: un tipo
   nuevo no se puede filtrar.
3. `_normalizar_nuevo_tipo` usa `.title()`: «UPS» queda «Ups».

## Enfoques considerados

- **A. Crear al vuelo (elegido por el usuario).** El tipo sigue siendo texto libre en
  `tipo_dispositivo`; el desplegable gana la opción «+ Crear tipo nuevo…» y la lista de tipos
  se arma con los fijos más los que ya están en uso. Sin migración.
- **B. Tabla de tipos administrable.** Pantalla para crear/renombrar/fusionar tipos y FK desde
  catálogo y activo. Descartado: migración de datos en producción y bastante más trabajo
  para una necesidad que A cubre.

## Diseño

1. **Una sola fuente de tipos**: `inventario.models.tipos_disponibles()` devuelve `TIPOS` más
   los valores distintos ya guardados en `CatalogoModelo` y `Activo`, ordenados por nombre
   visible. La usan `ActivoForm`, `CatalogoModeloForm` y los filtros de
   `views/activos.py` y `views/catalogo.py` (hoy cada uno arma su lista).
2. **Plantilla propia del catálogo**: `inventario/catalogo_form.html`, con tipo, marca,
   modelo y especificaciones. `crear_catalogo` y `editar_catalogo` dejan de usar
   `form.html`.
3. **Desplegable**: última opción «+ Crear tipo nuevo…». Al elegirla aparece la casilla
   `nuevo_tipo` debajo (oculta mientras tanto). Si el formulario vuelve con error y
   `nuevo_tipo` traía valor, la casilla vuelve visible y con el texto. El JS va en un
   archivo estático propio (sin CDN, regla B8) y sin `onclick` en línea.
4. **Sin duplicados**: al guardar, el texto escrito se compara sin mayúsculas, sin tildes y
   sin espacios repetidos contra los tipos existentes (clave y nombre visible). Si
   coincide, se usa el existente: «portatil» → `portatil`, «impresora» → «Impresora» si
   ya existe.
5. **Normalización**: quitar espacios sobrantes; si todo viene en minúscula, mayúscula
   inicial («impresora» → «Impresora»); si no, se respeta tal cual («UPS» queda «UPS»).
   Máximo 50 caracteres (el del campo), con mensaje claro si se pasa.
6. **Permisos y seguridad**: sin cambios; las dos vistas siguen con
   `requiere_permiso("inventario", "escritura")`. El tipo se pinta siempre con el
   autoescape de Django.

## Lo que no se hace (no-objetivos)

- Renombrar, fusionar o borrar tipos (eso es el enfoque B).
- La opción «+ Crear tipo nuevo…» en el formulario de **activo**: ahí el tipo nuevo se ve en
  cuanto existe en el catálogo, que es el flujo habitual. Llamada mía; se puede añadir.
- La importación por Excel (`TIPOS_VALIDOS`) sigue igual: ya deja pasar texto libre.

## Cómo se prueba (TDD)

- `GET` de nuevo y de editar catálogo: la página pinta `nuevo_tipo`, `especificaciones_json`
  y la opción «+ Crear tipo nuevo…».
- `POST` con tipo nuevo crea el modelo con ese tipo; el siguiente `GET` lo ofrece en el
  desplegable y en el filtro del listado de catálogo y de activos.
- Duplicados: «impresora» con «Impresora» existente usa el existente; «Portátil» usa
  `portatil`.
- «UPS» se guarda «UPS»; más de 50 caracteres da error de formulario, no 500.
- Rechazo sin permiso de escritura (302 / 403 con HTMX) sigue igual.

## Revisión al terminar

Sobre el diff, antes del PR: `/code-review` y `/security-review` (pedidos por el usuario).
Cadena habitual después: suite verde → PR → CI verde → merge → despliegue → documentación,
cada paso con autorización explícita.
