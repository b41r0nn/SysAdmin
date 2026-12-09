# Tipos en Soporte y Reportes, campos largos (v1.15.2) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Que Soporte y los reportes de inventario usen todos los tipos de dispositivo, que un texto largo del Excel no dé 500, y que `resolver_tipo("")` no consulte la base.

**Architecture:** Reusa los helpers de `inventario.models`. Reportes gana `resumen_por_tipo` y `valores_de_tipos` en `reports/datos.py`; Soporte quita `choices` y define `get_tipo_dispositivo_display`; la importación valida largos contra `max_length` en la vista previa.

**Tech Stack:** Django 5.2, openpyxl, plantillas Django + Bootstrap.

**Spec:** `docs/superpowers/specs/2026-12-09-tipos-soporte-reportes-y-largos-design.md`

## Global Constraints

- Español en código, mensajes y pruebas. Sin commits sin autorización explícita.
- Suite: desde `backend/`, `POSTGRES_DB= PYTHONIOENCODING=utf-8 ../.venv/Scripts/python.exe manage.py test --noinput`; lint `../.venv/Scripts/ruff.exe check .`; `makemigrations --check --dry-run` limpio al final.
- Nunca escribir en un .py el nombre literal de la constante de la matriz de permisos que empieza por `PERMISOS_POR`.

## Review Focus

1. Un tipo guardado con otra escritura («DIADEMA» y «Diadema») debe sumarse en una sola fila del resumen y entrar en el filtro.
2. El resumen agrupado no debe partirse por el `order_by` del queryset (Django mete el orden en el GROUP BY).
3. Un ticket viejo con tipo fijo («portatil») sigue mostrándose «Portátil».
4. Un valor del formulario público que no está en `tipos_disponibles()` se rechaza.
5. Una celda numérica larga (no str) no debe romper la validación de largos.

---

### Task 1: `resolver_tipo("")` sin consultas

**Files:** Modify `backend/inventario/forms.py` (`resolver_tipo`) · Test `backend/inventario/test_importar_tipos.py`

- [ ] Prueba `test_resolver_tipo_vacio_no_consulta`: con `assertNumQueries(0)`, `resolver_tipo("")`, `resolver_tipo("   ")` y `resolver_tipo(None)` devuelven `""`.
- [ ] Correr → FAIL (2 consultas).
- [ ] `resolver_tipo` sale con `""` si el texto, sin espacios, está vacío, antes de crear el `ResolutorTipos`.
- [ ] Correr → PASS.

### Task 2: Importación: largos y `DataError`

**Files:** Modify `backend/inventario/views/excel.py`, `backend/inventario/templates/inventario/importar_preview.html` · Test `backend/inventario/test_importar_tipos.py`

**Produces:** estado de fila `error_campo_largo` con claves `campo_largo` (etiqueta de columna) y `largo_max` (int).

- [ ] Pruebas (con `_xlsx`/`_subir` existentes):
  - `test_marca_larga_es_error_en_vista_previa`: marca de 101 caracteres → fila `estado == "error_campo_largo"`, `campo_largo == "Marca"`, `largo_max == 100`; la respuesta contiene «Error: Marca de más de 100 caracteres»; `resumen.errores == 1`.
  - `test_serial_largo_es_error`: serial de 151 → `error_campo_largo`, `campo_largo == "Serial"`.
  - `test_textos_en_el_limite_son_ok`: marca de 100 y serial de 150 → `ok`.
  - `test_data_error_al_confirmar_cuenta_como_error`: sesión con una fila `ok`; `mock.patch` de `Activo.objects.create` con `side_effect=DataError("valor demasiado largo")` → redirect, mensaje con «0 activos creados» y «1 con error».
- [ ] Correr → FAIL.
- [ ] Helper `_campo_largo(registro) -> tuple[str, int] | None`: primer campo de texto (`str`) cuyo `Activo._meta.get_field(campo).max_length` se excede; devuelve (etiqueta de columna, máximo). Estado `error_campo_largo` tras `error_tipo_largo`. `DataError` (de `django.db`) se suma al `except` de `confirmar_importar_activos`. Plantilla: rama `error_campo_largo` → `Error: {{ fila.campo_largo }} de más de {{ fila.largo_max }} caracteres`.
- [ ] Correr → PASS.

### Task 3: Soporte con los tipos reales

**Files:** Modify `backend/soporte/models.py`, `backend/soporte/forms.py`; Create migración `soporte/0004_*` (`makemigrations soporte`) · Test `backend/soporte/tests.py`

- [ ] Pruebas:
  - `test_reporte_publico_ofrece_tipos_creados`: con un `Activo` tipo «Diadema», el GET del formulario público contiene `value="Diadema"`.
  - `test_reporte_publico_guarda_tipo_creado`: POST con `tipo_dispositivo="Diadema"` crea ticket con ese tipo.
  - `test_reporte_publico_rechaza_tipo_inexistente`: POST con `tipo_dispositivo="Inventado"` → no crea ticket, error en el campo.
  - `test_ticket_muestra_tipo_legible`: `Ticket(tipo_dispositivo="portatil").get_tipo_dispositivo_display() == "Portátil"` y con «Diadema» devuelve «Diadema».
- [ ] Correr → FAIL.
- [ ] Quitar `choices=TIPOS` del modelo y añadir `get_tipo_dispositivo_display()` con `_ver_tipo`. El campo del formulario usa `choices` callable: `[("", "Selecciona el tipo (opcional)")] + tipos_disponibles()`. `makemigrations soporte`.
- [ ] Correr → PASS.

### Task 4: Reportes con todos los tipos

**Files:** Modify `backend/reports/datos.py`, `backend/reports/views.py`, `backend/inventario/views/excel.py` (`exportar_opciones`), `backend/inventario/templates/inventario/inventario_exportar_opciones.html` · Test `backend/reports/tests.py`

**Produces:** `valores_de_tipos(solicitados: list[str]) -> list[str]` (unión de `variantes_de_tipo`); `resumen_por_tipo(activos_qs, tipos: list[tuple[str, str]]) -> list[dict]` con claves `label,total,disponibles,asignados,mantenimiento,reparacion,baja`, una consulta agrupada, suma por `clave_tipo` del valor o de su etiqueta.

- [ ] Pruebas:
  - `test_resumen_incluye_tipos_creados`: activos «Diadema» (disponible) y «DIADEMA» (asignado) + un «portatil» → la fila «Diadema» tiene total 2, disponibles 1, asignados 1; la de «Portátil» total 1.
  - `test_resumen_una_consulta`: `assertNumQueries(1)` sobre `resumen_por_tipo` con un queryset ordenado.
  - `test_valores_de_tipos_incluye_variantes`: `set(valores_de_tipos(["Diadema"])) == {"Diadema", "DIADEMA"}`.
  - `test_excel_inventario_filtra_tipo_creado`: GET `reports:inventario_excel?tipos=Diadema` → la hoja trae los 2 seriales de diadema y no el del portátil; el resumen trae «Diadema».
  - `test_opciones_exportar_lista_tipos_creados`: GET de `inventario:exportar_opciones` contiene `value="Diadema"`.
- [ ] Correr → FAIL.
- [ ] Implementar los dos helpers; en `inventario_pdf` e `inventario_excel` usar `tipos_disponibles()` (filtrados por lo pedido) y `valores_de_tipos` para el filtro; `exportar_opciones` pasa `tipos`; la plantilla genera las casillas con un bucle (la de «todos» se mantiene).
- [ ] Correr → PASS.

### Task 5: Cierre

- [ ] Suite completa, ruff, `makemigrations --check --dry-run`.
- [ ] Revisión final del diff (`/code-review` y `/audit-suite:full-audit`, pedidos por el usuario).
