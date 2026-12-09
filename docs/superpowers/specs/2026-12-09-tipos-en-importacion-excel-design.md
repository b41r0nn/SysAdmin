# Tipos de dispositivo unificados en la importación por Excel

Fecha: 2026-12-09 · Tamaño: cambio pequeño · Módulo: `inventario` (importación de activos)

## Para qué

Desde v1.15 los formularios reusan el tipo existente sin importar mayúsculas ni tildes
(`resolver_tipo`). La importación por Excel no: compara solo contra las etiquetas de los 5
tipos fijos sin quitar tildes y guarda cualquier otro texto tal cual. «Portatil» sin tilde
crea un tipo aparte de «Portátil», «DIADEMA» uno aparte de «Diadema», y dos filas del mismo
archivo con «impresora» e «IMPRESORA» crean dos tipos. Hay que cerrar ese hueco.

## Estado de partida

- `views/excel.py`: `_normalizar_valor` usa `TIPOS_VALIDOS` (etiqueta fija en minúscula →
  clave); `_parsear_excel_activos` arma las filas de la vista previa (`ok`, `duplicado`,
  `error_falta_serial`, `error_falta_tipo`) y las guarda en sesión;
  `confirmar_importar_activos` crea los `Activo` de las filas `ok`.
- La vista previa (`importar_preview.html`) muestra el tipo crudo (`portatil`) y no avisa de
  tipos nuevos.
- La hoja «Instrucciones» de la plantilla dice que el tipo debe ser «exactamente uno de»
  los 5 fijos, cosa que la importación no exige.
- Producción (2026-12-09): sin variantes duplicadas guardadas; no hay datos que limpiar.

## Enfoques considerados

- **Resolutor por importación (elegido).** Un objeto que carga la lista de tipos una vez y
  recuerda los tipos nuevos que va viendo en el archivo.
- `resolver_tipo` fila por fila: descartado; no ve los duplicados dentro del mismo archivo
  y hace 2 consultas por fila.
- Pasada previa que agrupa los tipos del archivo: descartado; mismo resultado con la regla
  repartida en dos sitios.

Qué hacer con un tipo que no existe: **importarlo y avisarlo en la vista previa** (elegido
por el usuario). Descartados: importarlo en silencio y rechazar la fila.

## Diseño

1. **`inventario.forms.ResolutorTipos`**: al crearse carga `tipos_disponibles()` una vez.
   `resolver(texto) -> tuple[str, bool]` devuelve `(valor, es_nuevo)` con la misma regla que
   hoy tiene `resolver_tipo` (vacío → `("", False)`; coincide por `clave_tipo` con el valor o
   la etiqueta de un tipo conocido → ese valor; si no, texto con espacios colapsados y
   mayúscula inicial solo si venía todo en minúscula). Un tipo nuevo se añade a los conocidos,
   así la siguiente fila con la misma clave lo reusa. `es_nuevo` significa «no existía en la
   base al empezar la importación» y vale para todas las filas de ese tipo (corregido en el
   plan: si la primera fila de un tipo nuevo es duplicada, la siguiente quedaría sin aviso).
   `resolver_tipo(texto)` pasa a ser `ResolutorTipos().resolver(texto)[0]`: una sola regla.
2. **Importación**: `_parsear_excel_activos` crea un `ResolutorTipos` por archivo y resuelve el
   tipo de cada fila con él (`TIPOS_VALIDOS` deja de usarse para el tipo). Cada fila lleva
   `tipo_nuevo` (bool) y en `preview` el nombre visible (`_ver_tipo`).
3. **Tipo demasiado largo**: más de 50 caracteres (el `max_length` del campo) → fila en estado
   nuevo `error_tipo_largo`, «Error: tipo de más de 50 caracteres». Hoy esa fila llega a
   `Activo.objects.create` y en PostgreSQL lanza `DataError`, que el `except` no atrapa (500).
4. **Vista previa**: junto al tipo, insignia «tipo nuevo» en las filas `ok` que lo crean, y
   sobre la tabla un aviso con la lista de tipos nuevos distintos («Se crearán 2 tipos nuevos:
   Impresora, UPS. Revisa que estén bien escritos antes de confirmar.»). Sin rojo: es un
   aviso, no un error (`text-bg-warning`, como la programación de mantenimiento).
5. **Plantilla**: la hoja «Instrucciones» dice que el tipo puede ser uno de los existentes o
   uno nuevo, que se reconoce sin importar mayúsculas ni tildes, y que los nuevos se avisan en
   la vista previa.

## Lo que no se hace

- Soporte y Reportes (siguen con la lista fija; van después).
- Renombrar o fusionar tipos.
- La importación de usuarios.

## Cómo se prueba (TDD)

- `ResolutorTipos`: «portatil» y «Portátil» → `portatil`, no nuevo; «IMPRESORA» sin
  existir → `("IMPRESORA", True)` y luego «impresora» → `("IMPRESORA", True)`; «UPS» se
  respeta; vacío → `("", False)`; carga la lista una vez (`assertNumQueries` en varias
  llamadas).
- `resolver_tipo` sigue pasando sus pruebas actuales.
- Importación con un `.xlsx` armado en memoria (openpyxl): «Portatil» → `portatil`;
  «diadema»/«DIADEMA» en dos filas sin existir → un solo tipo, las dos con
  `tipo_nuevo` y el aviso lo lista una vez; tipo de 51 caracteres → `error_tipo_largo` y no se crea; la vista previa
  muestra «tipo nuevo» y el aviso con la lista; confirmar crea los activos con el tipo
  resuelto.
- La plantilla descargada ya no contiene «exactamente uno de» en la línea del tipo.

## Revisión al terminar

`/code-review` y `/coderabbit:code-review` sobre el diff (pedidos por el usuario); después la
cadena habitual con autorización explícita en cada paso.
