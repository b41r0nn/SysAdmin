# Tipos en Soporte y Reportes, campos largos en la importación (v1.15.2)

Fecha: 2026-12-09 · Estado: aprobado («continúa», tras el diseño propuesto en el chat)

## Por qué

v1.15 y v1.15.1 dejaron crear tipos de dispositivo desde el catálogo y desde el
Excel. Quedaron tres cabos sueltos:

1. **Reportes**: el resumen por tipo del PDF y del Excel de inventario recorre
   solo los 5 tipos fijos. En producción 14 activos (8 Diademas, 2 «Teclado y
   Mouse», Mouse, Cámara Web, Micrófono, Teléfono IP) salen en el detalle pero
   no en el resumen, y las casillas de filtro por tipo están escritas a mano.
2. **Soporte**: el formulario público «reportar una falla» solo ofrece los 5
   fijos; el ticket tiene `choices=TIPOS`.
3. **Importación Excel**: una marca/modelo de más de 100 caracteres o un serial
   de más de 150 pasa la vista previa y, al confirmar, PostgreSQL lanza
   `DataError`, que no se atrapa → error 500.
4. **`resolver_tipo("")`** consulta la base dos veces en cada envío de
   formulario sin tipo nuevo (antes de v1.15 eran 0).

## Metas

- Los reportes PDF/Excel de inventario resumen **todos** los tipos en uso y se
  pueden filtrar por cualquiera; un filtro incluye las variantes de escritura
  (`variantes_de_tipo`).
- El desplegable público de Soporte lista `tipos_disponibles()`; el ticket
  muestra el nombre legible con `_ver_tipo`.
- Ninguna fila del Excel con un texto más largo que su columna llega a
  confirmarse: sale como error en la vista previa. `DataError` al confirmar se
  cuenta como fila con error, nunca como 500.
- `resolver_tipo` con texto vacío no consulta la base.

## No metas

- El formulario público de Soporte **no** crea tipos nuevos (decisión mía: es
  un formulario sin cuenta; abrirlo permitiría ensuciar la lista de tipos).
- No se toca el panel de Reportes (`_build_activos_resumen`): ya cuenta los
  tipos creados.
- Las secciones de campos del exportador (`data-tipos`) siguen ligadas a los 5
  fijos; un tipo creado solo muestra las secciones comunes.

## Enfoques

- **Elegido**: reusar los helpers de `inventario.models` (`tipos_disponibles`,
  `variantes_de_tipo`, `clave_tipo`, `_ver_tipo`) en un helper de reportes
  (`resumen_por_tipo`) que agrupa en **una** consulta (`values().annotate`) y
  suma por clave. Soporte quita `choices` y define
  `get_tipo_dispositivo_display()` a mano, como ya hace `Activo`, para no tocar
  plantillas ni vistas.
- Descartado: mantener `choices` en el ticket con una lista dinámica: Django
  congela `choices` en la migración y obliga a migrar con cada tipo nuevo.
- Descartado: validar largos solo con `DataError` al confirmar: el usuario se
  enteraría tarde y sin saber qué fila ni qué columna.

## Decisiones

- Largo excedido en el Excel: nuevo estado `error_campo_largo` con el nombre de
  la columna y el máximo (`Error: Marca de más de 100 caracteres`). Se evalúa
  después de `error_tipo_largo`, que se mantiene.
- `DataError` se suma a las excepciones atrapadas por fila en
  `confirmar_importar_activos`.
- Etiqueta de la casilla «escritorio» del exportador pasa de «Computador de
  escritorio» a «Equipo Escritorio» (la de `TIPOS`), igual que en el resto.
- La migración de Soporte solo cambia la validación (`AlterField`), no datos.

## Queda al constructor

Nombres internos, ids de las casillas, orden de las pruebas.
