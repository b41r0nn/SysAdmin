# Tipos unificados en la importación por Excel · Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** La importación de activos por Excel resuelve el tipo de cada fila con la misma regla que los formularios, sin duplicar dentro del archivo, y avisa en la vista previa de los tipos nuevos.

**Architecture:** `ResolutorTipos` (en `inventario/forms.py`, junto a `resolver_tipo`) carga la lista de tipos una vez y recuerda los nuevos; `resolver_tipo` pasa a delegar en él. `_parsear_excel_activos` crea uno por archivo. La vista previa muestra el nombre visible, la insignia «tipo nuevo» y un aviso con la lista.

**Tech Stack:** Django 5.2, openpyxl, plantillas Django + Bootstrap 5.3.

**Spec:** `docs/superpowers/specs/2026-12-09-tipos-en-importacion-excel-design.md`

## Global Constraints

- Español en código, mensajes, pruebas y commits; commits **sin** atribución. Sin commits, ramas ni push sin autorización explícita del usuario (los pasos «Commit» se omiten si no la hay).
- Sin migraciones (`makemigrations --check` → `No changes detected`). Sin CDN ni `onclick`.
- Largo máximo del tipo: 50. Estado nuevo de fila: `error_tipo_largo`, texto «Error: tipo de más de 50 caracteres».
- Aviso de tipos nuevos, texto exacto: «Se crearán N tipos nuevos: A, B. Revisa que estén bien escritos antes de confirmar.» (singular: «Se creará 1 tipo nuevo: A. Revisa que esté bien escrito antes de confirmar.»), en `alert` con `text-bg-warning` (nada de rojo).
- Insignia por fila: «tipo nuevo», `badge text-bg-warning`.
- Pruebas desde `backend/`: `POSTGRES_DB= PYTHONIOENCODING=utf-8 ../.venv/Scripts/python.exe manage.py test <etiqueta> --noinput`; lint `../.venv/Scripts/ruff.exe check .`.
- Pruebas nuevas en `backend/inventario/test_importar_tipos.py` (archivo nuevo). Usuario con `CustomUser.objects.create_user(username=..., password="testpass123", rol="superadmin")`.
- Ningún `.py` puede contener el nombre literal de la constante de matriz de permisos de `accounts/permisos.py` que empieza por `PERMISOS_POR`.

**Corrección del plan frente a la spec (ruling):** la spec dice que solo la primera fila de un tipo nuevo lleva `tipo_nuevo`. Si esa primera fila es un duplicado (serial ya existe) no se importa y la siguiente, que sí crea el tipo, saldría sin aviso. Por eso `es_nuevo` significa **«no existía en la base al empezar la importación»**: todas las filas de un tipo nuevo llevan la insignia, y el aviso lista cada tipo nuevo una vez, tomado solo de filas `ok`.

## Review Focus

1. **Primera fila de un tipo nuevo duplicada** (serial existente) y la segunda `ok` → la segunda lleva «tipo nuevo» y el aviso lo lista → prueba en Tarea 2.
2. **Tipo nuevo solo en filas con error o duplicadas** → no aparece en el aviso (no se va a crear) → prueba en Tarea 2.
3. **Celda de tipo numérica o con espacios alrededor** (`  diadema `, `123`) → se resuelve como texto sin romper → prueba en Tarea 2.
4. **Tipo con HTML** (`<b>x</b>`) en el Excel → escapado en la tabla y en el aviso → prueba en Tarea 2.
5. **La sesión guarda las filas como JSON**: `tipo_nuevo` debe ser `bool` y la confirmación usa el tipo ya resuelto en `datos`, sin volver a resolver → prueba en Tarea 2 (confirmar tras vista previa).

---

### Task 1: `ResolutorTipos`

**Files:**
- Modify: `backend/inventario/forms.py:40-54` (`resolver_tipo`)
- Test: `backend/inventario/test_importar_tipos.py` (nuevo)

**Interfaces:**
- Consumes: `inventario.models.clave_tipo(texto) -> str`, `inventario.models.tipos_disponibles() -> list[tuple[str, str]]`.
- Produces:
  - `inventario.forms.ResolutorTipos()` — en `__init__` llama a `tipos_disponibles()` **una vez** y guarda las claves conocidas (clave del valor y de la etiqueta → valor) y el conjunto de valores que existían al empezar.
  - `ResolutorTipos.resolver(texto) -> tuple[str, bool]` — `(valor, es_nuevo)`. Acepta cualquier objeto (`str(texto)` si no es `None`). Regla de valor idéntica a la actual de `resolver_tipo`. Un valor nuevo se registra en las claves conocidas para las siguientes llamadas. `es_nuevo` = el valor no estaba entre los que existían al empezar (vacío → `("", False)`).
  - `resolver_tipo(texto) -> str` = `ResolutorTipos().resolver(texto)[0]`.

- [ ] **Step 1: Escribir las pruebas que fallan** (`ResolutorTiposTests`; `setUp` crea `CatalogoModelo(tipo_dispositivo="Diadema", marca="J", modelo="E1")`)

```python
def test_reconoce_fijos_y_existentes_sin_tildes_ni_mayusculas(self):
    r = ResolutorTipos()
    self.assertEqual(r.resolver("Portatil"), ("portatil", False))
    self.assertEqual(r.resolver("DIADEMA"), ("Diadema", False))

def test_tipo_nuevo_se_recuerda_y_sigue_siendo_nuevo(self):
    r = ResolutorTipos()
    self.assertEqual(r.resolver("IMPRESORA"), ("IMPRESORA", True))
    self.assertEqual(r.resolver("impresora"), ("IMPRESORA", True))

def test_respeta_lo_escrito_y_mayuscula_inicial_si_todo_minuscula(self):
    r = ResolutorTipos()
    self.assertEqual(r.resolver("UPS"), ("UPS", True))
    self.assertEqual(r.resolver("  camara   web "), ("Camara web", True))

def test_vacio_y_no_texto(self):
    r = ResolutorTipos()
    self.assertEqual(r.resolver(None), ("", False))
    self.assertEqual(r.resolver("   "), ("", False))
    self.assertEqual(r.resolver(123), ("123", True))

def test_carga_la_lista_una_sola_vez(self):
    r = ResolutorTipos()
    with self.assertNumQueries(0):
        for t in ("portatil", "Diadema", "UPS", "ups", "Mouse"):
            r.resolver(t)
```

- [ ] **Step 2: Correr y ver que fallan** — `... manage.py test inventario.test_importar_tipos --noinput` → `ImportError: cannot import name 'ResolutorTipos'`.
- [ ] **Step 3: Implementar** según Interfaces; `resolver_tipo` delega.
- [ ] **Step 4: Correr** `inventario.test_importar_tipos` e `inventario.test_tipos` → `OK` (las 41 de `test_tipos` siguen verdes sin tocarlas).
- [ ] **Step 5: Commit** (solo con autorización) — `inventario: ResolutorTipos, una sola regla de tipos con memoria`

---

### Task 2: La importación usa el resolutor y avisa

**Files:**
- Modify: `backend/inventario/views/excel.py` — `_normalizar_valor` (~230-240), `_parsear_excel_activos` (~266-322), `importar_activos` (resumen, ~345-360), instrucciones de `descargar_plantilla_activos` (~577-578)
- Modify: `backend/inventario/templates/inventario/importar_preview.html` (aviso sobre la tabla; celda de tipo ~97; estados ~102-110)
- Test: `backend/inventario/test_importar_tipos.py`

**Interfaces:**
- Consumes: `ResolutorTipos` (Tarea 1); `inventario.models._ver_tipo(tipo) -> str`.
- Produces:
  - `_normalizar_valor` devuelve el tipo solo recortado (la resolución ya no vive ahí; `TIPOS_VALIDOS` deja de usarse para el tipo — borrarlo si queda sin uso).
  - Cada fila de `_parsear_excel_activos`: `datos["tipo_dispositivo"]` = valor resuelto; `fila["tipo_nuevo"]: bool`; `preview["tipo"]` = `_ver_tipo(valor)`. Orden de estados: falta serial → `error_falta_serial`; serial existente → `duplicado`; sin tipo → `error_falta_tipo`; tipo resuelto de más de 50 → `error_tipo_largo`; si no, `ok`.
  - `resumen["tipos_nuevos"]: list[str]` — valores distintos con `tipo_nuevo` de filas `ok`, en orden de aparición.
  - Plantilla: aviso con el texto exacto de Global Constraints cuando `resumen.tipos_nuevos`; insignia «tipo nuevo» junto al tipo en filas `ok` con `tipo_nuevo`; rama `error_tipo_largo` antes del `else`.
  - Instrucciones de la plantilla, en lugar de las dos líneas de «exactamente uno de»:
    `  - Tipo de dispositivo: uno de los existentes (Celular, Equipo Escritorio, Portátil, Teléfono Fijo, Monitor` /
    `      o los creados en el catálogo) o uno nuevo. Se reconoce sin importar mayúsculas ni tildes;` /
    `      los tipos nuevos se avisan en la vista previa antes de importar.`

- [ ] **Step 1: Escribir las pruebas que fallan** (`ImportarTiposTests`; ayudante `_xlsx(filas)` que arma con openpyxl un libro en memoria con encabezados `["Tipo de dispositivo", "Marca", "Modelo", "Serial", "Estado"]` y devuelve un `SimpleUploadedFile("activos.xlsx", ...)`; `_subir(filas)` hace `POST inventario:importar` con `{"archivo": ...}`)

```python
def test_tipo_sin_tilde_usa_el_fijo(self):            # "Portatil" → contexto filas[0]["datos"]["tipo_dispositivo"] == "portatil", tipo_nuevo False, preview "Portátil"
def test_variantes_de_un_tipo_nuevo_dan_uno_solo(self):
    r = self._subir([["diadema", "J", "E1", "S1", "Disponible"], ["DIADEMA", "J", "E2", "S2", "Disponible"]])
    tipos = [f["datos"]["tipo_dispositivo"] for f in r.context["filas"]]
    self.assertEqual(tipos, ["Diadema", "Diadema"])
    self.assertTrue(all(f["tipo_nuevo"] for f in r.context["filas"]))
    self.assertEqual(r.context["resumen"]["tipos_nuevos"], ["Diadema"])
    self.assertContains(r, "Se creará 1 tipo nuevo: Diadema.")
def test_primera_fila_duplicada_no_esconde_el_aviso(self):   # activo S1 ya existe; filas UPS/S1 y UPS/S2 → la de S2 ok con tipo_nuevo y tipos_nuevos == ["UPS"]
def test_tipo_nuevo_solo_en_filas_con_error_no_se_avisa(self):  # fila "Impresora" sin serial → tipos_nuevos == [] y sin "Se crear"
def test_tipo_largo_es_error_y_no_se_importa(self):          # "x"*51 → estado "error_tipo_largo", contiene "Error: tipo de más de 50 caracteres"; confirmar → no crea
def test_celda_numerica_o_con_espacios(self):                # 123 y "  mouse " → "123" y "Mouse", sin 500
def test_tipo_con_html_se_escapa(self):                      # "<b>x</b>" → contiene "&lt;b&gt;x&lt;/b&gt;", no "<b>x</b>"
def test_confirmar_crea_con_el_tipo_resuelto(self):          # subir "diadema"/S9 sin existir; la sesión guarda tipo_nuevo is True; POST inventario:importar_confirmar → Activo S9 con tipo "Diadema"
def test_la_plantilla_ya_no_exige_los_cinco_tipos(self):     # GET inventario:importar_plantilla; hoja "Instrucciones" sin "exactamente uno de" en la línea del tipo y con "o uno nuevo"
```

- [ ] **Step 2: Correr y ver que fallan** — `... manage.py test inventario.test_importar_tipos --noinput` → fallos de aserción (`KeyError: 'tipo_nuevo'`, tipos sin resolver).
- [ ] **Step 3: Implementar** según Interfaces.
- [ ] **Step 4: Correr** `inventario` y `core` → `OK` (incluye `ImportarFilaConErrorTests`).
- [ ] **Step 5: Commit** (solo con autorización) — `inventario: la importacion por Excel resuelve los tipos y avisa de los nuevos`

---

### Task 3: Verificación y revisión

- [ ] **Step 1:** Suite completa desde `backend/` → `OK`, 1063 + las nuevas, 6 omitidas en Windows. `ruff` limpio, `makemigrations --check` sin cambios.
- [ ] **Step 2:** Probar en el navegador con un `.xlsx` real sobre una copia desechable de la base local: aviso, insignia y error de tipo largo visibles; confirmar crea los activos.
- [ ] **Step 3:** `/code-review` y `/coderabbit:code-review` sobre el diff; corregir lo confirmado con su prueba y repetir el paso 1.
- [ ] **Step 4:** Actualizar en `AGENTS.md` la viñeta «Tipos de dispositivo»: la importación por Excel ya pasa por `ResolutorTipos`; quedan Soporte y Reportes. Reportar al usuario; PR, CI, merge y despliegue solo con su autorización.
