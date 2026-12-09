# Tipo de dispositivo al vuelo · Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** En «Nuevo/Editar modelo de catálogo», el desplegable de tipo termina en «+ Crear tipo nuevo…», y los tipos creados aparecen después en todos los desplegables y filtros de inventario.

**Architecture:** El tipo sigue siendo texto libre en `tipo_dispositivo` (sin migración). Una sola función arma la lista de tipos (fijos + en uso) y otra resuelve lo que el usuario escribe contra los existentes para no duplicar. El catálogo deja de reutilizar la plantilla del activo y tiene la suya, con un JS estático que muestra u oculta la casilla del tipo nuevo.

**Tech Stack:** Django 5.2, plantillas Django + Bootstrap 5.3, JS sin dependencias en `backend/static/js/`.

**Spec:** `docs/superpowers/specs/2026-12-09-tipo-dispositivo-al-vuelo-design.md`

## Global Constraints

- Todo en español: código, mensajes, pruebas, commits. Commits **sin** atribución (`Co-Authored-By`, «Generated with», menciones a Claude).
- **No commitear, pushear ni crear ramas sin autorización explícita del usuario.** Los pasos «Commit» se ejecutan solo si la dio; si no, se deja el cambio en el árbol.
- Sin migraciones: `makemigrations --check` debe seguir diciendo `No changes detected`.
- Sin CDN ni `onclick` en línea; el JS va en `backend/static/js/tipo_dispositivo.js` (regla B8, `VendorAssetsTests`).
- Permisos sin cambios: crear/editar catálogo siguen con `requiere_permiso("inventario", "escritura")`.
- Valor centinela de la opción: `"__nuevo__"`. Texto visible: `+ Crear tipo nuevo…`.
- Largo máximo del tipo: 50 (el `max_length` del campo del modelo).
- Correr pruebas desde `backend/` en Git Bash: `POSTGRES_DB= PYTHONIOENCODING=utf-8 ../.venv/Scripts/python.exe manage.py test <etiqueta> --noinput`. Lint: `../.venv/Scripts/ruff.exe check .`
- Pruebas nuevas en `backend/inventario/test_tipos.py` (archivo nuevo). Usuarios de prueba con `CustomUser.objects.create_user(username=..., password="testpass123", rol=<rol>)`; roles: `superadmin` (escritura) y `lectura` (solo lectura en inventario).

## Review Focus

1. **Un tipo con HTML** (`<b>x</b>`, comillas) guardado en la base se pinta escapado en desplegables, filtros y la insignia del listado → prueba en Tarea 3.
2. **Tipo nuevo que choca con un modelo existente**: «impresora» + HP + X cuando ya existe «Impresora» + HP + X → error de formulario «ya existe», nunca `IntegrityError`/500 → prueba en Tarea 2.
3. **Solo espacios** en la casilla con «+ Crear tipo nuevo…» elegido → error en la casilla, no se guarda un tipo vacío → prueba en Tarea 2.
4. **Editar un modelo con tipo creado a mano sin tocar el desplegable** conserva el tipo → prueba en Tarea 2.
5. **Filtrar por un tipo con tildes y espacios** (`?tipo=Impresora Láser`) devuelve solo esos → prueba en Tarea 3.

---

### Task 1: Lista única de tipos y resolución de lo escrito

**Files:**
- Modify: `backend/inventario/models.py` (junto a `TIPOS` y `_ver_tipo`, líneas ~19-48)
- Modify: `backend/inventario/forms.py:40-46` (sustituye `_normalizar_nuevo_tipo`)
- Test: `backend/inventario/test_tipos.py` (nuevo)

**Interfaces:**
- Produces:
  - `inventario.models.clave_tipo(texto: str) -> str` — minúsculas, sin tildes (NFKD sin marcas combinantes), espacios colapsados y sin bordes.
  - `inventario.models.tipos_disponibles() -> list[tuple[str, str]]` — `(valor, etiqueta)`: los de `TIPOS` más los valores distintos no vacíos de `CatalogoModelo.tipo_dispositivo` y `Activo.tipo_dispositivo` que no estén en `TIPOS` (como `(v, v)`), cada valor una vez, ordenados por `clave_tipo(etiqueta)`. Lista nueva en cada llamada.
  - `inventario.forms.resolver_tipo(texto: str) -> str` — `""` si queda vacío; si `clave_tipo(texto)` coincide con `clave_tipo` del valor **o** de la etiqueta de algún tipo de `tipos_disponibles()`, devuelve ese valor; si no, el texto con espacios colapsados, y con la primera letra en mayúscula solo si venía todo en minúscula.

- [ ] **Step 1: Escribir las pruebas que fallan** (`TiposDisponiblesTests`, `ResolverTipoTests`)

```python
def test_clave_tipo_ignora_mayusculas_tildes_y_espacios(self):
    self.assertEqual(clave_tipo("  Teléfono   FIJO "), "telefono fijo")

def test_incluye_fijos_y_los_en_uso_una_sola_vez(self):
    CatalogoModelo.objects.create(tipo_dispositivo="Impresora", marca="HP", modelo="M404")
    CatalogoModelo.objects.create(tipo_dispositivo="Impresora", marca="Epson", modelo="L3250")
    crear_activo("SN-UPS-1", tipo_dispositivo="UPS")
    valores = [v for v, _ in tipos_disponibles()]
    for esperado in ("celular", "escritorio", "portatil", "telefono_fijo", "monitor", "Impresora", "UPS"):
        self.assertEqual(valores.count(esperado), 1)
    self.assertNotIn("", valores)

def test_ordenados_por_nombre_visible(self):
    CatalogoModelo.objects.create(tipo_dispositivo="Impresora", marca="HP", modelo="M404")
    etiquetas = [e for _, e in tipos_disponibles()]
    self.assertEqual(etiquetas, sorted(etiquetas, key=clave_tipo))

# ResolverTipoTests — setUp crea CatalogoModelo(tipo_dispositivo="Impresora", ...)
def test_reusa_el_existente_sin_importar_mayusculas(self):
    self.assertEqual(resolver_tipo("impresora"), "Impresora")
def test_texto_de_un_tipo_fijo_da_su_clave(self):
    self.assertEqual(resolver_tipo("Portátil"), "portatil")
    self.assertEqual(resolver_tipo("telefono fijo"), "telefono_fijo")
def test_respeta_mayusculas_escritas(self):
    self.assertEqual(resolver_tipo("UPS"), "UPS")
def test_todo_minuscula_lleva_mayuscula_inicial_y_colapsa_espacios(self):
    self.assertEqual(resolver_tipo("  impresora   laser "), "Impresora laser")
def test_vacio_o_espacios_da_vacio(self):
    self.assertEqual(resolver_tipo("   "), "")
```

- [ ] **Step 2: Correr y ver que fallan**
Run: `... manage.py test inventario.test_tipos --noinput` → Expected: `ImportError` de `clave_tipo` / `tipos_disponibles` / `resolver_tipo`.

- [ ] **Step 3: Implementar** `clave_tipo` y `tipos_disponibles` en `models.py` (con `unicodedata`; `values_list(..., flat=True).distinct()` con `.order_by()` vacío en cada tabla), y `resolver_tipo` en `forms.py`. Borrar `_normalizar_nuevo_tipo` (su único uso es `CatalogoModeloForm`, que se reescribe en la Tarea 2; si deja el archivo roto, la Tarea 2 lo cierra en el mismo ciclo).

- [ ] **Step 4: Correr y ver que pasan**
Run: igual que el paso 2 → Expected: `OK`.

- [ ] **Step 5: Commit** (solo con autorización) — `inventario: una sola lista de tipos de dispositivo y resolucion sin duplicados`

---

### Task 2: Formularios con la opción «+ Crear tipo nuevo…»

**Files:**
- Modify: `backend/inventario/forms.py` — `_NuevoTipoMixin` (~49-60), `ActivoForm.__init__` (~123-135), `CatalogoModeloForm` (~138-177)
- Test: `backend/inventario/test_tipos.py`

**Interfaces:**
- Consumes: `tipos_disponibles()`, `resolver_tipo()` (Tarea 1).
- Produces:
  - `inventario.forms.OPCION_NUEVO_TIPO = "__nuevo__"`.
  - `CatalogoModeloForm`: opciones = `tipos_disponibles()` + el tipo actual de la instancia si faltara + `(OPCION_NUEVO_TIPO, "+ Crear tipo nuevo…")` al final. Campo `nuevo_tipo` con `max_length=50`, etiqueta «Nombre del tipo nuevo».
  - Reglas de `clean()`: si `nuevo_tipo` trae texto, manda `resolver_tipo(nuevo_tipo)` (también sin JS, con otra opción elegida); si se eligió `OPCION_NUEVO_TIPO` y el texto queda vacío → `add_error("nuevo_tipo", "Escribe el nombre del tipo nuevo.")`; si no hay ni opción ni texto → error general actual «Debe seleccionar un tipo de dispositivo o crear uno nuevo.». El valor resuelto se escribe en `cleaned_data["tipo_dispositivo"]` **antes** de que `_post_clean` construya la instancia, así `validate_unique` ve el tipo final; el `save()` sobrescrito se elimina.
  - `ActivoForm`: opciones = `tipos_disponibles()` + el tipo actual si faltara. Sin la opción de tipo nuevo.

- [ ] **Step 1: Escribir las pruebas que fallan** (`CatalogoModeloFormTests`, `ActivoFormTiposTests`; `datos(**kw)` arma `{"tipo_dispositivo": ..., "nuevo_tipo": "", "marca": "HP", "modelo": "X", "especificaciones_json": "{}"}`)

```python
def test_ultima_opcion_es_crear_tipo_nuevo_y_ofrece_los_existentes(self):
    CatalogoModelo.objects.create(tipo_dispositivo="Impresora", marca="HP", modelo="M404")
    opciones = CatalogoModeloForm().fields["tipo_dispositivo"].choices
    self.assertEqual(opciones[-1], (OPCION_NUEVO_TIPO, "+ Crear tipo nuevo…"))
    self.assertIn(("Impresora", "Impresora"), opciones)

def test_tipo_nuevo_reusa_el_existente(self):        # "impresora" con "Impresora" en base → instancia "Impresora"
def test_opcion_nueva_con_casilla_vacia_o_espacios_es_error(self):   # nuevo_tipo="   " → "nuevo_tipo" in form.errors
def test_tipo_de_51_caracteres_es_error_de_formulario(self):         # "x"*51 → "nuevo_tipo" in form.errors
def test_sin_js_la_casilla_gana_a_la_opcion_elegida(self):           # tipo="monitor", nuevo_tipo="UPS" → "UPS"
def test_sin_opcion_ni_casilla_da_error_general(self):               # tipo="", nuevo_tipo="" → form.non_field_errors()
def test_choque_con_modelo_existente_es_error_no_500(self):          # existe ("Impresora","HP","X"); POST "impresora"/HP/X → not is_valid(), error menciona "existe"
def test_editar_sin_tocar_conserva_el_tipo_creado(self):             # instancia "Impresora"; form con instance y tipo="Impresora" → guarda "Impresora"
def test_activo_ofrece_tipos_del_catalogo_sin_opcion_nueva(self):    # ActivoForm().fields["tipo_dispositivo"].choices tiene "Impresora" y no OPCION_NUEVO_TIPO
```

- [ ] **Step 2: Correr y ver que fallan** → Expected: `ImportError` de `OPCION_NUEVO_TIPO` y fallos de aserción.
- [ ] **Step 3: Implementar** según el bloque Interfaces.
- [ ] **Step 4: Correr `inventario.test_tipos` e `inventario`** → Expected: `OK` (las pruebas viejas de inventario siguen verdes).
- [ ] **Step 5: Commit** (solo con autorización) — `inventario: crear tipo de dispositivo desde el desplegable del catalogo`

---

### Task 3: Pantalla propia del catálogo, JS y filtros

**Files:**
- Create: `backend/inventario/templates/inventario/catalogo_form.html`
- Create: `backend/static/js/tipo_dispositivo.js`
- Modify: `backend/inventario/views/catalogo.py` — `crear_catalogo`, `editar_catalogo` (plantilla) y `lista_catalogo` (`"tipos": tipos_disponibles()`)
- Modify: `backend/inventario/views/activos.py:49-64` (`"tipos": tipos_disponibles()`)
- Test: `backend/inventario/test_tipos.py`

**Interfaces:**
- Consumes: `tipos_disponibles()`, `OPCION_NUEVO_TIPO`, `CatalogoModeloForm`.
- Produces:
  - Plantilla `inventario/catalogo_form.html`: extiende `base.html`, mismo encabezado `sa-card` que `form.html`; migas Inventario › Catálogo (`inventario:catalogo_lista`) › `{{ titulo }}`; campos tipo, casilla de tipo nuevo, marca, modelo y especificaciones, cada uno con sus errores; `non_field_errors`; botones Guardar y Cancelar (vuelve a `inventario:catalogo_lista`).
  - La casilla va en `<div id="bloque-nuevo-tipo">` **visible en el HTML**; el `<select>` lleva `data-opcion-nuevo="__nuevo__"` y `data-bloque-nuevo="bloque-nuevo-tipo"`. Sin JS, la casilla se ve siempre y gana (Tarea 2).
  - `tipo_dispositivo.js` (cargado en `{% block extra_js %}` con `{% static %}`): al cargar y en cada `change` del select con `data-opcion-nuevo`, muestra el bloque y enfoca la casilla si está elegida la opción nueva; si no, oculta el bloque y **vacía la casilla** (si no se vaciara, el texto oculto ganaría en silencio). Excepción al cargar: si la casilla ya trae texto (el formulario volvió con error), se elige la opción nueva y el bloque queda visible.
  - Contexto de las dos vistas: `{"form": form, "titulo": "Nuevo Modelo de Catálogo" | "Editar Modelo de Catálogo"}`.

- [ ] **Step 1: Escribir las pruebas que fallan** (`PantallaCatalogoTests`, `FiltrosTiposTests`, `PermisosCatalogoTests`)

```python
def test_nuevo_pinta_la_casilla_las_especificaciones_y_la_opcion(self):
    r = self.client.get(reverse("inventario:catalogo_crear"))
    self.assertTemplateUsed(r, "inventario/catalogo_form.html")
    for texto in ('name="nuevo_tipo"', 'name="especificaciones_json"',
                  "+ Crear tipo nuevo…", "js/tipo_dispositivo.js"):
        self.assertContains(r, texto)

def test_editar_pinta_la_misma_pantalla_con_los_datos(self):        # 200, catalogo_form.html, contiene la marca guardada
def test_crear_con_tipo_nuevo_y_volver_a_verlo_ofrecido(self):
    r = self.client.post(reverse("inventario:catalogo_crear"),
        {"tipo_dispositivo": "__nuevo__", "nuevo_tipo": "UPS", "marca": "APC", "modelo": "BX1100", "especificaciones_json": "{}"})
    self.assertRedirects(r, reverse("inventario:catalogo_lista"))
    self.assertTrue(CatalogoModelo.objects.filter(tipo_dispositivo="UPS").exists())
    self.assertContains(self.client.get(reverse("inventario:catalogo_crear")), '<option value="UPS"')
def test_error_vuelve_a_la_pantalla_con_el_mensaje(self):            # "__nuevo__" + "" → 200 y "Escribe el nombre del tipo nuevo."
def test_filtros_de_catalogo_y_activos_ofrecen_el_tipo_creado(self): # GET catalogo_lista e inventario:lista contienen '<option value="Impresora"'
def test_filtrar_por_tipo_con_tildes_y_espacios(self):               # catálogo "Impresora Láser" y "Impresora"; GET catalogo_lista?tipo=Impresora Láser → solo el primero
def test_tipo_con_html_se_pinta_escapado(self):                      # tipo "<b>x</b>" en catálogo → listas contienen "&lt;b&gt;x&lt;/b&gt;" y no "<b>x</b>"
def test_rol_lectura_no_entra_a_crear(self):                         # GET → 302; con HTTP_HX_REQUEST="true" → 403
```

- [ ] **Step 2: Correr y ver que fallan** → Expected: `TemplateDoesNotExist`/aserciones fallidas.
- [ ] **Step 3: Implementar** plantilla, JS y vistas según Interfaces.
- [ ] **Step 4: Correr `inventario` y `core`** → Expected: `OK` (incluye `SmokeVistasTests` y `VendorAssetsTests`).
- [ ] **Step 5: Mirarlo en el navegador** con `manage.py runserver` local: elegir «+ Crear tipo nuevo…» muestra y enfoca la casilla; volver a «Monitor» la oculta y la vacía; un error de formulario la deja visible con el texto. Si la base local no está migrada, correr antes `manage.py migrate` (base SQLite local, no producción).
- [ ] **Step 6: Commit** (solo con autorización) — `inventario: pantalla propia del catalogo y tipos creados en los filtros`

---

### Task 4: Verificación completa y revisión

**Files:**
- Modify: `AGENTS.md` (una línea en «Reglas aprendidas»: los tipos de dispositivo salen de `tipos_disponibles()`; no pasar `TIPOS` a una lista ni a un formulario)

- [ ] **Step 1: Suite completa** — `... manage.py test --noinput` desde `backend/` → Expected: `OK` con las 6 omitidas de siempre en Windows y 1022 + las nuevas.
- [ ] **Step 2: Lint y migraciones** — `../.venv/Scripts/ruff.exe check .` → `All checks passed!`; `... manage.py makemigrations --check --dry-run` → `No changes detected`.
- [ ] **Step 3: `/code-review` y `/security-review`** sobre el diff (pedidos por el usuario). Corregir lo confirmado con su prueba y repetir los pasos 1–2.
- [ ] **Step 4: Línea en `AGENTS.md`** y reportar al usuario. PR, CI, merge, despliegue y documentación del HANDOFF solo cuando lo autorice el usuario.
