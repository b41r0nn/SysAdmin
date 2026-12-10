# SysAdmin · HANDOFF DOCUMENT
> Documento actualizado: 2026-12-10 · **v1.15.4** · 1104 tests OK · **desplegado en producción el 2026-12-10** (`7110a12`)
> **v1.15.4** (2026-12-10, PR #11): SysAdmin también se abre por **https://sysadmin.app**; nginx toma la IP real detrás de ese proxy. Detalle en «CHANGELOG DE PRODUCCIÓN» → 2026-12-10 · v1.15.4.
> **v1.15.3** (2026-12-10, PR #10): la vista previa del Excel avisa de los valores que la base rechaza y el panel de Reportes cuenta los tipos por clave. Detalle en «CHANGELOG DE PRODUCCIÓN» → 2026-12-10 · v1.15.3.
> v1.15.2 (2026-12-09, PR #9): Soporte y los reportes de inventario usan todos los tipos de dispositivo; la importación por Excel ya no da 500 por textos largos. Detalle en «CHANGELOG DE PRODUCCIÓN» → 2026-12-09 · v1.15.2.
> v1.15.1 (2026-12-09, PR #8): la importación por Excel resuelve los tipos de dispositivo como los formularios y avisa de los nuevos. Detalle en «CHANGELOG DE PRODUCCIÓN» → 2026-12-09 · v1.15.1.
> **v1.15** (2026-12-09, PR #7): tipos de dispositivo nuevos desde el desplegable del catálogo. Detalle en «CHANGELOG DE PRODUCCIÓN» → 2026-12-09.
> v1.14 (módulo de Configuración) salió el 2026-11-05 con el cron de §7c y el parche `8a88b46`, que descubre todos los modelos con `FileField` en `limpiar_historial` y falla cerrado ante errores de BD, más la restauración de `media/` desde el snapshot `b3f81371` de `restic`.
> **v1.14.1** (2026-11-10, dos rondas el mismo día: `ddbaa36` y `0fe6f5f`) cierra las dos secuelas de aquello: el barrido de `media` **informa en vez de borrar** —había 7 actas firmadas reales sin fila que las referenciara— y la suite deja de escribir en el `media` de la instalación donde corre. Detalle en «MÓDULO DE CONFIGURACIÓN» → «Auditoría del 2026-11-10».

---

## CHANGELOG DE PRODUCCIÓN

### 2026-12-10 · v1.15.4 · https://sysadmin.app e IP real detrás del proxy

- **Qué**: SysAdmin se abre también por `https://sysadmin.app` (zona en el DNS del dominio → `192.168.1.250`). El 443 es del nginx de Hikvision: `~/nombres-app/apps.conf`, montado en su `conf.d`, reenvía `sysadmin.app` a `https://192.168.1.250:6060` con el certificado de la CA del dominio (`redihossas-BASE3-CA`, vence dic-2028). `https://192.168.1.250:6060` sigue igual.
- **Por qué hubo que tocar el código**: ese proxy llega al nginx de SysAdmin por la puerta de enlace de una red Docker (`172.19.0.1`). Con `X-Forwarded-For $remote_addr`, axes y la auditoría habrían visto una sola IP para todos: un usuario que fallara la contraseña habría bloqueado a todos.
- **Arreglo** (`nginx/nginx.conf`): `set_real_ip_from 172.16.0.0/12` + `real_ip_header X-Forwarded-For`, sin `real_ip_recursive` (último valor, el que agrega el proxy). Solo se confía en redes Docker: la LAN no puede fingir su IP. Lo vigila `core.tests.NginxIPRealTests` (se omite en la imagen de Django, donde no viaja `nginx.conf`).
- **`.env` de producción**: `sysadmin.app` en `ALLOWED_HOSTS` y `https://sysadmin.app` en `TRUSTED_ORIGINS`.
- **Verificado**: suite local 1104 OK; CI verde (4 jobs); suite en el contenedor de producción 1104 OK (skipped=4); nginx real en contenedor desechable (por el proxy `6.6.6.6, 192.168.1.77` → `192.168.1.77`; desde la LAN con XFF falso se conserva la IP); en producción, por `sysadmin.app` el log de nginx registra la IP del PC (`192.168.1.137`) y el POST del login pasa CSRF. Respaldo previo en `backups/pre-sysadmin-app-20261210-1056/` (db.dump validado, code.tgz, env.bak).
- **Ojo**: `sysadmin.app` está registrado por un tercero en internet; fuera de la LAN lleva a otro sitio.

### 2026-12-10 · v1.15.3 · Valores inválidos en la importación y panel de Reportes

**Qué cambió.**
- **Importación Excel**: `_campo_invalido` pasa cada valor de la fila por `field.clean()` del
  modelo (IP, `max_digits`, `choices` de estado…) y compara los enteros con
  `BaseDatabaseOperations.integer_field_ranges`; el fallo es la fila `error_campo_invalido`
  («Error: IP del equipo: Ingrese una dirección de IPv4 o IPv6 válida.»). Un estado desconocido
  («Prestado») también es error: antes se guardaba crudo.
- **Panel de Reportes**: `_build_activos_resumen` usa `resumen_por_tipo`; los 5 fijos salen aunque
  estén en cero y los creados solo con activos.

**Causa raíz.** La vista previa solo revisaba serial, tipo y largos; el resto de la validación la
hacía PostgreSQL al confirmar (`DataError`, desde v1.15.2 contado como fila con error, sin decir
cuál). SQLite no valida rangos de enteros, por eso la comparación usa los rangos de la base
genérica de Django y no los del motor conectado.

**Fuera de alcance, a propósito.** `mantenimiento/forms.py::_opciones_categorias`: los checklists se
asocian al activo por tipo exacto (`ejecucion.plantilla_para`, `programacion.py`); unificar solo el
desplegable podría desenganchar un checklist. En producción no hay variantes (comprobado el
2026-12-09) ni forma de crearlas desde v1.15; checklists actuales: `escritorio`, `portatil`.

**Despliegue.** Respaldo en `backups/pre-pendientes-menores-20261210-0705/` (`db.dump` validado: 47
tablas). CI 4/4. Sin migraciones. Suite dentro del contenedor: 1102 OK (skipped=2). Humo de solo lectura: el
panel suma 30 de 30 activos; IP «N/A» y 99999 meses salen como error con el mensaje en español.

---

### 2026-12-09 · v1.15.2 · Tipos en Soporte y Reportes, campos largos en la importación

**Qué cambió.**
- **Reportes**: el resumen por tipo de `inventario_pdf` e `inventario_excel` recorría solo `TIPOS`;
  en producción quedaban fuera 14 de 30 activos (8 Diademas, 2 «Teclado y Mouse», Mouse, Cámara
  Web, Micrófono, Teléfono IP). Ahora usa `reports.datos.resumen_por_tipo` sobre
  `tipos_disponibles()`: una consulta agrupada (antes 6 por tipo), variantes sumadas por
  `clave_tipo`. El filtro usa `valores_de_tipos` y compara por clave; las casillas de
  `inventario_exportar_opciones.html` salen de `tipos_disponibles()`.
- **Soporte**: `Ticket.tipo_dispositivo` pierde `choices=TIPOS` (migración `soporte/0004`, sin SQL
  en PostgreSQL) y define `get_tipo_dispositivo_display()` con `_ver_tipo`. El formulario público
  ofrece `tipos_disponibles()` con `choices` callable y no deja crear tipos.
- **Importación Excel**: un texto más largo que su `max_length` es la fila `error_campo_largo`
  («Error: Marca de más de 100 caracteres»), y `DataError` al confirmar cuenta como fila con error.
  Dejan de importarse `ID` (fijaba la clave primaria), `Última actualización` (la exclusión decía
  `ultima_actualizacion`, nombre que no existe) y «En garantía»/«Fecha vencimiento garantía»
  (propiedades sin setter: `AttributeError` → 500 al reimportar una exportación).
- `resolver_tipo("")` vuelve a 0 consultas.

**Causa raíz.** v1.15 movió la fuente de tipos a `tipos_disponibles()` pero Soporte y Reportes
seguían leyendo la constante `TIPOS`; SQLite no hace cumplir `max_length` y por eso el `DataError`
solo aparecía en PostgreSQL.

**Despliegue.** Respaldo en `backups/pre-tipos-soporte-20261209-1301/` (`db.dump` validado: 47
tablas). CI 4/4. `migrate` aplicó `soporte.0004` al arrancar. Suite dentro del contenedor: 1098 OK
(skipped=2). Humo de solo lectura sobre la base real: el resumen suma 30 de 30 activos; el formulario
público ofrece 11 tipos.

**Pendiente.** La vista previa solo valida largos (IP inválida o números fuera de rango fallan al
confirmar como error de fila). El panel de Reportes (`_build_activos_resumen`) y
`mantenimiento/forms.py::_opciones_categorias` siguen con valores crudos.

---

### 2026-12-09 · v1.15.1 · Tipos de dispositivo en la importación por Excel

**Qué cambió.** La importación de activos (`inventario/views/excel.py`) ya no compara el tipo
solo contra las etiquetas de los 5 fijos: pasa por `inventario.forms.ResolutorTipos`, la misma
regla de `resolver_tipo` (sin mayúsculas ni tildes, contra fijos + tipos en uso). Se crea uno por
archivo: lee los tipos una vez y recuerda los nuevos, así «impresora» e «IMPRESORA» del mismo
Excel dan un solo tipo. `resolver_tipo` delega en él. Sin migraciones.

**Causa raíz.** `_normalizar_valor` usaba `TIPOS_VALIDOS` (etiqueta fija en minúscula → clave):
«Portatil» sin tilde, «DIADEMA» o cualquier tipo creado en el catálogo se guardaban tal cual
venían y abrían un tipo aparte.

**Vista previa.** Muestra el nombre visible del tipo, la insignia «tipo nuevo» en las filas que
lo crean (todas, no solo la primera: si la primera es duplicada, la siguiente quedaría sin aviso)
y un aviso ámbar con la lista («Se crearán 2 tipos nuevos: …»), tomada solo de filas `ok`. Un
tipo de más de 50 caracteres es la fila `error_tipo_largo`: antes llegaba a `Activo.objects.create`
y en PostgreSQL lanzaba `DataError`, que el `except` no atrapa (500). La hoja «Instrucciones» de
la plantilla ya no exige los 5 tipos fijos.

**Incidente del día.** Se empujaron por error a `master` dos commits a medias (`18a4d69`,
`94090e2`) y el CI quedó rojo; `master` se devolvió a `3d9ccdc` con `--force-with-lease` y el
trabajo entró por el PR #8.

**Despliegue.** Respaldo en `backups/pre-tipos-excel-20261209-1008/` (`db.dump` validado: 47
tablas). Suite dentro del contenedor: 1078 OK (skipped=2). Humo con la vista previa sobre la base
real sin confirmar: «DIADEMA» → «Diadema» existente, «Portatil» → `portatil`, solo «Impresora
prueba» como nuevo; ningún activo creado.

**Pendiente.** Soporte (`choices=TIPOS`, pide migración) y Reportes siguen con la lista fija.
Aplazados de la revisión: `resolver_tipo("")` hace 2 consultas por envío de formulario (antes 0);
confirmar la importación no atrapa `DataError`, así que marca o modelo de más de 100 caracteres o
serial de más de 150 siguen dando 500 en PostgreSQL.

### 2026-12-09 · v1.15 · Tipos de dispositivo nuevos desde el catálogo

**Qué cambió.** En «Nuevo/Editar modelo de catálogo» el desplegable de tipo termina en
**«+ Crear tipo nuevo…»**; al elegirla aparece la casilla `nuevo_tipo`
(`static/js/tipo_dispositivo.js` la muestra, la oculta y la vacía; sin JS queda visible y
manda). El tipo creado sale después en el formulario de activo y en los filtros de activos y
de catálogo. Sin migraciones ni cambios de permisos.

**Causa raíz de que no se pudiera.** `_NuevoTipoMixin` y el campo `nuevo_tipo` existen desde
`1b57b6b` (2026-09-15), pero `crear_catalogo` y `editar_catalogo` renderizaban
`inventario/form.html`, la plantilla **del activo**, que pinta sus campos uno por uno por
nombre: `nuevo_tipo` y `especificaciones_json` nunca aparecían. Ahora el catálogo tiene
`inventario/catalogo_form.html`. Además, el desplegable del catálogo solo listaba los 5 tipos
fijos y los filtros pasaban `TIPOS` a la plantilla, así que un tipo creado no se volvía a ver.

**Piezas** (regla en `AGENTS.md` → «Tipos de dispositivo»):

| Pieza | Qué hace |
| --- | --- |
| `models.tipos_disponibles()` | Única lista: fijos de `TIPOS` + los ya usados en catálogo y activos, deduplicados por `clave_tipo` (sin mayúsculas, tildes ni espacios repetidos) |
| `models.variantes_de_tipo(valor)` | Los filtros usan `tipo_dispositivo__in=`: filtrar «Impresora» trae también lo guardado como «impresora» |
| `forms.resolver_tipo(texto)` | Reusa el existente («Portatil» → `portatil`); si es nuevo, respeta lo escrito («UPS») y solo pone mayúscula inicial si venía todo en minúscula |
| `forms.OPCION_NUEVO_TIPO` | Centinela `__nuevo__`; `clean()` garantiza que nunca se guarda |
| Ambos formularios | Arrancan con opción vacía y rechazan un tipo fuera de la lista (`strip=False` para que `"celular "` no pase recortado) |

**Tipos que ya había en producción** y que desde hoy salen en el desplegable del catálogo
(antes solo en el de activo): Diadema, Mouse, Teclado y Mouse, Telefono IP.

**Seguimiento (fuera de alcance):** la importación por Excel (`views/excel.py`) no pasa por
`resolver_tipo`; Soporte (`soporte/models.py` con `choices=TIPOS`, cambiarlo exige migración) y
Reportes (`reports/views.py`, `reports/datos.py`) siguen con la lista fija. El icono por tipo de
`partials/tabla.html` cae al genérico para los tipos creados.

**Despliegue (2026-12-09, `088fce7`).**

| Qué | Dato |
| --- | --- |
| Lo que había | `0fe6f5f` (verificado por `md5sum` antes de desplegar) |
| Cambios | 7 archivos bajo `backend/`; nada en `deploy/`, `nginx/`, dependencias ni migraciones; sin renombres ni borrados |
| Respaldo previo | `backups/2026-12-09-0854/db.dump` (206 742 bytes, 47 tablas con datos según `pg_restore -l`) + `code.tgz` |
| Paquete | `git archive` con LF, 529 archivos, 0 CR en `entrypoint.sh`; `chmod +x` tras extraer |
| Verificación | `healthy`; login 200; `tipo_dispositivo.js` servido por nginx (200); humo con el test client: nuevo y editar catálogo, listados y activo nuevo en 200, con la casilla, las especificaciones y la opción nueva |
| Suite | CI del PR #7: los 4 jobs en verde (`test` 1063 OK, 2 omitidas; `test-postgres` 1063 OK). Dentro del contenedor de producción, todas las apps: **1063 OK (2 omitidas)**, 0 archivos nuevos en `media` |

**Trampa nueva del despliegue.** `tar czf` del código para el respaldo falla con
*Permission denied* en `nginx/certs/server.key` (es de root): excluir `nginx/certs`, que no
viaja con el despliegue.

### 2026-09-29 · Inventario de software por activo + cron diario

**Qué cambió.** Cada equipo tiene ahora su propia lista de software con versión,
editor y fecha de instalación, más una vista global que responde "¿quién tiene
este programa?". Antes solo se podía consultar OCS equipo por equipo desde la web.

- **Modelo** `inventario.SoftwareInstalado`: una fila por (activo, nombre, versión)
  con `fecha_instalacion` / `fecha_ultima_vista` / `fecha_retiro` / `presente`. Lo
  retirado **no se borra**, para conservar cuándo se detectó el cambio.
  Migración `0009_softwareinstalado`, aplicada con respaldo previo en
  `/tmp/antes-software.sql`.
- **Vistas**: `/inventario/<pk>/software/` y `/inventario/software/`.
- **`aplicar_reporte()`** (`backend/inventario/software_sync.py`) compara por
  conjuntos y **solo escribe diferencias**: un reporte idéntico da 0 escrituras.

**Las tres decisiones que evitan datos falsos** (lo importante de esta fase):

1. **Las bajas solo se calculan si el reporte llegó de verdad.** Si OCS no
   responde o el equipo no está vinculado, no se toca una fila. Sin esta regla un
   equipo apagado el fin de semana aparecería vacío y el lunes el sistema
   "reinstalaría" sus 122 programas. Un reporte que llega vacío **sí** marca todo
   como retirado, porque es información real.
2. **`"Unavailable"` se guarda como vacío.** Es la cadena literal que OCS devuelve
   cuando el agente no informa el campo. Si se guardara tal cual, cada vuelta
   crearía una versión nueva y daría de baja la anterior.
3. **Coexistencia de versiones** (runtimes de 32 y 64 bits) se distingue de un
   reemplazo mirando si la versión anterior **sigue en el reporte**, no en la
   base: el retiro se calcula después del alta, así que en la base las dos cosas
   se ven iguales.

**Las vistas leen de la base, no de OCS.** Antes cada visita a la ficha de
software golpeaba OCS; con 24 equipos son 24 requests por página abierta. Ahora
solo la base, y el botón "Leer de OCS" fuerza la lectura.

**Automatización:**

- `python manage.py sincronizar_software` con `--dry-run`, `--verbose`,
  `--activo PK`, `--pausa SEG`. Los errores van aislados por equipo: un corte de
  OCS no deja la base a medias.
- **Cron diario a las 03:07** en `/etc/cron.d/sysadmin-sincronizar-software`,
  log en `/var/log/sysadmin-software-sync.log`. Instalar con
  `sudo bash /opt/sysadmin/app/deploy/instalar_cron_software.sh` (hace falta sudo
  porque `docker exec` corre como root). **Arrancó 2 veces por hora (minutos 20 y
  50) y se bajó a diario**: con 24 activos no se detectan instalaciones en
  minutos, y cada vuelta son 24 requests a OCS. El retraso sube de 4h a hasta 24h,
  que para inventario no importa.
- **Hook** `_sincronizar_software_tras_equipos()` en `backend/yule/sync.py`:
  lee el software solo de los activos que aún no tienen nada guardado, y va
  **después** de guardar el log del sync para que un fallo ahí no tumbe el sync
  de hardware. Releer la flota entera serían N requests extra en cada vuelta.

**Estado real de los datos:** 24 activos, **1 vinculado a OCS** (W11F35F,
`EquipoOCS pk=2`) con **121 programas**. OCS devuelve 122 registros y se guardan
121: `Dell Optimizer 6.3.4.0` viene duplicado. El resto de la flota se está
cargando por partes.

**Tests:** 404/404, locales y en el server (313 previos + 91 nuevos).

### 2026-09-28 · Causa raíz de "OCS no registra equipos"

El agente OCS apuntaba a `/ocsreports` o a `/ocsapi/v1`. El receptor de
inventarios es **`/ocsinventory`** (raíz, sin subruta). Con la URL corregida el
agente real reporta `200` y Yule ya muestra el inventario completo. Los campos
vacíos que se veían (serial, procesador, IP, MAC, usuario) eran bugs del parser
de Yule, no de OCS. Detalle en la sección 0 de `docs/informes/INFORME_OCS_YULE_2026-09-25.md`.

### 2026-09-25 · OCS Inventory NG en producción + fix de MEDIA_ROOT

**MEDIA_ROOT: volumen con nombre → bind mount (fix real).**
El primer deploy usaba `media_volume:/app/media` en `docker-compose.yml`.
Consecuencias: los archivos subidos por la web quedaban dentro de
`/var/lib/docker/volumes/`, invisibles desde el host, imposibles de respaldar,
y el `rsync` de despliegue los excluía (`backend/media/` en los excludes). Los
registros de `documentos_documento` existían en la BD pero "ver" fallaba porque
el archivo no estaba en disco. Además nginx servía `/media/` desde el mismo
volumen (`nginx.conf:40-42`), así que cambiar solo un servicio no bastaba.

Cambios aplicados:
- `docker-compose.yml`: `./backend/media:/app/media` en **django y nginx**; se
  eliminó la declaración del volumen `media_volume` (ya sin uso).
- `setup_server.sh`: crea `/opt/sysadmin/app/backend/media` con `chmod 777`
  antes de levantar (si no, Docker lo crea como root y el contenedor corre como
  uid 1000 → `Permission denied` al subir).
- `setup_server.sh` (`backup.sh`): la ruta de media era
  `/opt/sysadmin/media/` (inexistente) → corregida a
  `/opt/sysadmin/app/backend/media/`, y se agregó el `.env` al paquete
  (contiene `SECRET_KEY` y `PASSWORDS_ENCRYPTION_KEY`, sin los cuales el vault
  queda ilegible).

**Documentos: los 2 PDFs sí estaban en el server.** El dump de BD no
transporta archivos, y la búsqueda en la máquina local dio negativo (los 365
archivos de `backend/media/` local son casi todos de 0 KB, uploads de pruebas;
el volumen Docker `SysAdmin_media_volume` estaba vacío), lo que llevó a pensar
que los archivos se habían perdido. Corrección: **estaban en
`/opt/sysadmin/app/backend/media/documentos/2026/09/`** y no se veían desde el
contenedor por el bug del volumen con nombre, no por ausencia. Ahora con el bind
mount: `MANUAL_PARA_RESTAURAR_BASE_DE_DATOS.pdf` (453 458 B, PDF 1.7, 7 pág.) y
`Actualizacion_version_de_DMS.pdf` (425 403 B, PDF 1.7, 4 pág.) sirven **200** vía
nginx. No hay que volver a subirlos.

### 2026-09-25 · OCS Inventory NG 2.12.1 desplegado (puerto 8081)

- Puerto `:8081` (no 8080) porque el host tiene **80/443 ocupados por
  Hikvision**. Por eso el `ocsproxy` de OCS (que pide `80:80` y `443:443`)
  queda en `Restarting (1)` y se deja **detenido** a propósito; el acceso
  directo al server en 8081 lo reemplaza.
- La tabla de usuarios es **`operators`**, no `users`. `NEW_ACCESSLVL` debe ser
  `'sadmin'` (NULL → "NO HAY DEFINIDO NINGÚN NIVEL DE PERMISOS") y
  `PASSWORD_VERSION` debe ser `1` (con `2` se traba el primer ingreso).
- **Parche obligatorio** en `require/html_header.php:236`: bug de PHP 8 donde
  `array_search()` recibe `null` (a diferencia de la línea 92 del mismo archivo,
  que sí valida `is_array()`). Sin el parche la consola muestra solo el logo.
- API JSON: `/ocsapi/v1/` responde 404 (normal, no existe) pero
  `/ocsapi/v1/computers` responde 200. `null` en el cuerpo = sin equipos
  inventariados, no es error.
- Agente Windows publicado en `http://192.168.1.250:8081/download/OcsInventoryAgent.exe`.
  El repo correcto es `OCSInventory-NG/WindowsAgent` (no `OCSInventory-Agent`).
  El server no puede descargar de GitHub (proxy: raíz 200, sub-rutas 404), hay
  que bajar en Windows y hacer `scp`.
- SOAP no funciona (`Cannot find XML::Entities`): `libxml-entities-perl` no
  existe en Ubuntu 22.04. La web y la API JSON sí.

Detalle completo en `OCS_INVENTORY_SETUP.md` (reescrito) y `AGENT_RUNBOOK.md`.

### 2026-09-25 (tarde) · Yule "Parcial" + `PASSWORDS_ENCRYPTION_KEY` inválida

**Síntoma:** el historial de Yule mostraba todas las sincronizaciones en estado
*Parcial* con 0 detectados y la lista de equipos vacía.

**Causa raíz (dos, encadenadas):**

1. `PASSWORDS_ENCRYPTION_KEY` del `.env` de producción **no era una clave Fernet
   válida**. `build_fernet()` (`passwords/crypto.py:15`) lanzaba
   `ValueError: Fernet key must not be 32 url-safe base64-encoded bytes`, así que
   `ConfiguracionYule.set_ocs_password()` nunca podía guardar la contraseña: el
   `save()` del formulario de `/yule/configuracion/` moría con el error y
   `password_cifrada` quedaba vacío. Con el token vacío, `is_configured()`
   (`client.py:41`) es `False` y `sincronizar_equipos_ocs()` corta en `sync.py:97`
   con estado *parcial* y el mensaje "Integración OCS desactivada o sin
   configurar. No se sincronizó." — **sin llegar a llamar a OCS**. El vault de
   passwords estaba igual de roto.
   Corregido con una clave Fernet de 44 chars. **La 1 credencial que venía del
   dump local quedó ilegible** (estaba cifrada con la clave del entorno de
   desarrollo): hay que volver a capturarla.
2. La URL configurada era `http://192.168.1.250:8081/ocsreports` (la web de OCS)
   en vez de `.../ocsapi/v1`. Fijada en BD y en el `.env`.

**Otros fixes de la misma sesión:**

- Usuario de API de OCS `sistemas` creado en `operators` (`sadmin`,
  `PASSWORD_VERSION=1`); su contraseña queda cifrada en
  `yule_configuracionyule.password_cifrada` y en `OCS_TOKEN` del `.env` como
  fallback. `test_connection()` = `True` por ambos caminos.
- El `.env` tenía `OCS_BASE_URL=http://localhost:8080` y `OCS_TOKEN` vacío →
  corregidos a `http://192.168.1.250:8081/ocsapi/v1` y `OCS_USER=sistemas`.
- `SECRET_KEY` sí estaba correctamente fijado en el `.env` (67 chars).
- **Trampa documentada:** `backend/sysadmin/settings/__init__.py` está vacío; el
  módulo real es `sysadmin.settings.base`. Con `sysadmin.settings` cualquier
  script responde "The SECRET_KEY setting must not be empty".
- **Trampa documentada:** los bcrypt de OCS contienen `$`, así que `$HASH` no
  puede ir dentro de un `-e "..."` de mysql entre comillas dobles (bash expande
  `$2y$...`); hay que usar un heredoc sin comillas.
- Esta versión de OCS **no tiene tabla `ocs_computers`** (ni `hosts`): el
  inventario vive en `hardware`, `bios`, `networks`, `software`, etc. El
  indicador de equipos inventariados es `SELECT COUNT(*) FROM hardware` (0 por
  ahora: ningún agente ha reportado).
- **Bug del cliente corregido:** `OCSClient.get_computers()` pedía
  `computers?limit=0` y OCS 2.12 rechaza ese valor (responde texto plano que
  empieza con `Argument...`, no JSON), así que `response.json()` lanzaba
  `Expecting value: line 1 column 1 (char 0)` y el sync quedaba en *fallo*
  aunque la autenticación funcionara. Ahora pide `limit=1000`
  (`OCSClient.computers_limit`) y el parseo pasa por `_json_body()`, que trata
  cuerpo vacío/`null` como lista vacía y, si OCS devuelve texto plano, reporta el
  mensaje real de OCS en el error. 6 tests nuevos (319 en total, OK).

---

## ESTADO ACTUAL (2026-06-05)

| Etapa         | Módulo                                                          | Estado                                                                                                                     |
| ------------- | --------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| 0             | Fundación Docker+Django+Nginx                                   | ✅ COMPLETA                                                                                                                 |
| 1             | accounts — Login/auth/sesión                                    | ✅ COMPLETA                                                                                                                 |
| 2             | usuarios — BD personas                                          | ✅ COMPLETA                                                                                                                 |
| 3             | inventario — Activos                                            | ✅ COMPLETA · import masiva + plantillas v1.1.0+ · etiquetas QR (Fase 2) · software por activo + vista global (Fase 7B-bis) |
| 4             | reports — Reportes                                              | ✅ COMPLETA · export configurables Excel/PDF post-v1.1.0                                                                    |
| 5             | mantenimiento — Órdenes                                         | ✅ COMPLETA                                                                                                                 |
| 6             | passwords — Vault                                               | ✅ COMPLETA                                                                                                                 |
| 7B            | yule — Sincronización OCS                                       | ✅ COMPLETA                                                                                                                 |
| 8             | documentos — Repositorio documental                             | ✅ COMPLETA v1.1.0                                                                                                          |
| Fase 1        | administracion — Roles + permisos + auditoría                   | ✅ COMPLETA 2026-09-10                                                                                                      |
| Fase 2        | inventario — Etiquetas QR                                       | ✅ COMPLETA 2026-09-10                                                                                                      |
| Fase 3        | notificaciones + checklist + criticidad + calendario + reportar | ✅ COMPLETA 2026-09-10                                                                                                      |
| Fase 4 EXTRA  | Tests de cobertura (todas las apps)                             | ✅ COMPLETA 2026-09-10 · 153 tests                                                                                          |
| Fase 4 (plan) | Helpdesk / Tickets (app `soporte`)                              | ✅ COMPLETA 2026-09-10 · 167 tests                                                                                          |
| Fase 5        | Licencias de software (app `licencias`)                         | ✅ COMPLETA 2026-09-10 · 186 tests                                                                                          |
| Fase 6        | Préstamos de equipos (app `prestamos`)                          | ✅ COMPLETA 2026-09-10 · 202 tests                                                                                          |
| v1.9.0        | Detector vencimiento de licencias en notificaciones             | ✅ COMPLETA 2026-09-10 · `c9f18ac`                                                                                          |
| v1.9.0        | Gestión de cuentas de usuario `/administracion/cuentas/`        | ✅ COMPLETA 2026-09-10 · `36d58bb`                                                                                          |
| —             | Commits del sprint §13 (9) ejecutados                           | ✅ COMPLETA 2026-09-10 · `1565d08`→`5094cba`                                                                                |
| Fase 7        | Seguridad del login (django-axes) + auditoría de fallos         | ✅ COMPLETA 2026-09-24 · 313 tests                                                                                          |
| Fase 7        | HTTPS interno LAN (nginx + cert autofirmado)                    | ✅ COMPLETA 2026-09-24 · validado en producción                                                                             |
| Fase 7B       | Causa raíz "OCS no registra equipos" (URL del agente)           | ✅ COMPLETA 2026-09-28                                                                                                      |
| Fase 7B-bis   | Inventario de software por activo + vista global + cron diario  | ✅ COMPLETA 2026-09-29 · 404 tests                                                                                          |

---

## 🔴 TAREAS CRÍTICAS PENDIENTES

0. **Vincular los 23 activos que no tienen OCS** — de 24 activos, solo W11F35F está vinculado a un `EquipoOCS` y es el único con software guardado. El cron diario corre bien pero le pregunta a un solo equipo. Es el pendiente que más valor aporta ahora; se resuelve desde Yule › equipos sin match. El usuario sigue cargando la flota por partes.

1. ~~**Deploy v1.1.0 + Fases 1-7 + v1.9.0 en servidor**~~ → **RESUELTO 2026-09-24**: los tres contenedores arriba, `sysadmin_db` y `sysadmin_django` healthy, migraciones aplicadas, `SECRET_KEY` y `PASSWORDS_ENCRYPTION_KEY` reales en `.env`, módulos verificados.

2. ~~**Validar HTTPS (Fase 7) en el servidor**~~ → **RESUELTO 2026-09-24**: `https://192.168.1.250:6060` carga sin 500 y `http://...:6061` redirige 301. Recordar renovar el cert (~dic 2028).

3. **Decidir manejo de `admin.py`**: la mayoría de apps registran modelos sin restricciones (borrado/CRUD completo vía /admin/). Solo `administracion` (auditoría) y `yule/SincronizacionLog` son read-only. Decidir `unregister` vs `has_delete_permission`.

4. **Usuarios legados**: cuentas creadas antes de la migración de roles o vía `createsuperuser` pueden tener `rol != superadmin` con `is_staff=True` → aún entran a /admin/. Validador manual.

5. **Tests automatizados activos**: 404/404 tests OK (todas las apps — Fases 1-7 + 7B-bis). Ejecutar con `manage.py test`. En el server: `docker exec -e SECURE_SSL_REDIRECT=False -e DEBUG=True sysadmin_django python manage.py test --noinput` (sin esos overrides fallan ~225 por el redirect HTTPS).

6. ~~drift de migraciones~~ → **RESUELTO 2026-09-10**: se generaron y aplicaron `yule/0002` (renombres de índices) y `administracion/0002` (choices de `modulo` con módulos nuevos). `makemigrations --check` → *No changes detected*.

7. **BD local dev reconstruida el 2026-09-10**: el `db.sqlite3` previo tenía historial de migraciones inconsistente (sin `accounts_customuser` ni datos de negocio). Se reconstruyó de cero: `migrate` (42 migraciones), superuser `admin` (rol `superadmin`) y singleton `ConfiguracionSistema`. Credencial dev generada localmente, **no versionada** (no registrar en commits ni en `.env.example`).

8. ~~**Cambios de seguridad sin commitear (Fase 7)**~~ → **RESUELTO**: commit `26d0a6d` y siguientes, ya en `origin/master`. Ver detalle en `docs/sesiones/SESION_2026-09-24_RESUMEN.md`.

---

## ✅ FASE 1 — Módulo de Administración (roles + permisos + auditoría) [Completada 2026-09-10]

- Matriz de permisos `accounts/permisos.py` (`PERMISOS_POR_ROL`) + decorador `@requiere_permiso(módulo, nivel)` en TODAS las vistas (usuarios, inventario, reports, mantenimiento, passwords, documentos, yule→inventario).
- Roles en `CustomUser.rol` (superadmin/admin/tecnico/lectura) con migración + data migration.
- Nueva app **`administracion`**: `RegistroAuditoria` (con signals login/logout), `ConfiguracionSistema` (singleton, usado en etiquetas QR y actas), vistas `auditoria/` y `configuracion/`, template tag `tiene_permiso` + sidebar condicional.
- WeasyPrint movido a imports locales (desbloquea `makemigrations`/`check`/`test` local sin GTK).
- Tests: `accounts/tests.py`, `administracion/tests.py`.

## ✅ FASE 2 — Etiquetas QR para activos [Completada 2026-09-10]

- Dependencia nueva: `qrcode==8.2` (PNG puro, sin GTK). QR cifra la URL absoluta de la ficha del activo (`inventario/detalle`).
- Endpoints nuevos en `inventario` (todos `@requiere_permiso("inventario", "lectura")`):
  - `GET /inventario/<pk>/qr/` → PNG del código QR (usado en la ficha del activo).
  - `GET /inventario/<pk>/etiqueta/` → PDF de etiqueta individual (50×30 mm).
  - `GET/POST /inventario/etiquetas/` → página de selección masiva → PDF con hasta 8 etiquetas por hoja A4.
- Plantillas: `inventario/etiqueta_pdf.html` (standalone WeasyPrint, patrón `acta_pdf.html`) y `inventario/etiquetas_seleccion.html` (web con checkboxes, selector "todos" y contador).
- Integración: botón en `lista.html`, icono QR por fila en `partials/tabla.html`, vista previa del QR + botón en `detalle.html`.
- La cabecera de la etiqueta usa `ConfiguracionSistema.nombre_empresa` y NIT de la Fase 1.
- Tests: `inventario/tests.py` (10 nuevos: permisos, PNG válido, PDF mockeado sin WeasyPrint real, selección masiva, render de plantilla con QR real).
## ✅ FASE 3 — Sistema de notificaciones por usuario [Completada 2026-09-10]

- Nueva app **`notificaciones`**: modelo `Notificacion`, detectores perezosos, vistas de bandeja y marcar leídas.
- **Detectores** (corren al consultar bandeja/campana, idempotentes via `get_or_create`):
  - `garantia` — activos con garantía vencida (≤ hoy) o por vencer (≤ 30 días). Excluye dados de baja.
  - `mantenimiento` — `PlanMantenimiento.proxima_ejecucion` atrasada o próxima (7 días). Solo `estado="activo"`.
  - `acta` — `ActaAsignacion` sin firma escaneada.
  - `ocs` — `EquipoOCS` sin `activo_local` vinculado.
- **Permisos por rol**: cada detector solo corre si el rol tiene acceso al módulo relevante (`_puede_ver` usa `PERMISOS_POR_ROL`).
- **Fix aplicado**: `_detectar_actas` usa `Q(escaneado_firmado="") | Q(escaneado_firmado__isnull=True)` (FileField almacena `""`, no NULL).
- **Campana HTMX** en sidebar: badge de no leídas cargado al cargar la página (`hx-trigger="load"`).
- **Vistas**: `lista_notificaciones`, `cantidad`, `marcar_leida`, `marcar_todas_leidas` — todas `@login_required`, sin `@requiere_permiso`.
- Tests: `notificaciones/tests.py` (31 tests — modelo, detectores, idempotencia, vistas, permisos).
- Suite completa: 61/61 tests OK, `manage.py check` 0 issues.

## ✅ FASE 4 — Tests de cobertura [Completada 2026-09-10]

- Tests para las 7 apps sin cobertura previa (81 tests nuevos):
  - `core/tests.py` (3): dashboard login/status/context.
  - `usuarios/tests.py` (12): CRUD + plantilla Excel + permisos.
  - `mantenimiento/tests.py` (16): planes, órdenes (cerrar/ya cerrada), repuestos + permisos.
  - `documentos/tests.py` (11): CRUD documentos/categorías + protección categoría + permisos.
  - `passwords/tests.py` (17): vaults, credenciales con cifrado Fernet, acceso con código Argon2, export, logs + permisos.
  - `reports/tests.py` (12): index, 5 Excel, 2 PDF (WeasyPrint mockeado vía `patch.dict("sys.modules")`) + permisos.
  - `yule/tests.py` (10): models + vistas (reemplaza placeholder).
- **Bug real corregido**: `passwords/views.py` — `_log_action` corría después de `delete()` (FK apuntaba a objeto borrado → `ValueError: save() prohibited`). Ahora el log se escribe antes del borrado (`vault_eliminar`, `credencial_eliminar`).
- Detalle: en ModelForm, un campo con `blank=False` y `default` sigue siendo `required`; los tests ahora envían `estado`/`orden` donde corresponde.
- Suite completa: **142/142 tests OK**, `manage.py check` 0 issues.

## ✅ FASE 7 — Seguridad del login + HTTPS interno [Completada 2026-09-24]

Endurecimiento del login siguiendo instrucciones del arquitecto (7 tareas). Los cambios quedaron **en el working tree, SIN commitear** (revisión del arquitecto).

### 1. Rate limit / lockout — django-axes 8.3.1
- `django-axes==8.3.1` en `requirements.txt` (raíz). Migraciones de axes aplicadas.
- Settings (`sysadmin/settings/base.py`):
  - `INSTALLED_APPS += "axes"`; `MIDDLEWARE` reemplaza `accounts.middleware.LoginRateLimitMiddleware` (eliminado) por `axes.middleware.AxesMiddleware`.
  - `AUTHENTICATION_BACKENDS = ["axes.backends.AxesStandaloneBackend", "django.contrib.auth.backends.ModelBackend"]`
  - `AXES_FAILURE_LIMIT = 5`, `AXES_COOLOFF_TIME = 1` (hora), `AXES_LOCKOUT_PARAMETERS = [["username", "ip_address"]]`, `AXES_RESET_ON_SUCCESS = True`
  - Mensajes de lockout genéricos (`AXES_IP_COOLOFF_MESSAGE`, `AXES_COOLOFF_MESSAGE`, `AXES_LOCKOUT_MESSAGE`).
- Runtime real verificado: 5 intentos fallidos → HTTP **429** (bloqueo); login exitoso → `AccessAttempt` reseteado a 0.

### 2. Mensajes de error genéricos — `accounts/forms.py` (nuevo)
- `SysAdminAuthenticationForm(AuthenticationForm)`: `invalid_login` = "Usuario o contraseña incorrectos." (no revela si el usuario existe); `inactive` = "Esta cuenta está inactiva. Contacte al administrador."
- Conectado vía `authentication_form=` en `accounts/urls.py`.

### 3. Auditoría de intentos fallidos — `accounts/signals.py` (nuevo)
- `user_login_failed` → `registrar_auditoria(modulo="auth", accion="login_fallido", detalle="…usuario '<username>'.")`.
- `axes.signals.user_locked_out` → `accion="cuenta_bloqueada"` (usuario + IP).
- IP: soporta `HTTP_X_FORWARDED_FOR` (primer hop) detrás de nginx.
- Cargado en `accounts/apps.py::ready()`.

### 4. Password validators
- `AUTH_PASSWORD_VALIDATORS`: `MinimumLengthValidator(min_length=10)`, `UserAttributeSimilarityValidator`, `CommonPasswordValidator`, `NumericPasswordValidator`.

### 5. Headers de seguridad
- `SECURE_CONTENT_TYPE_NOSNIFF = True`, `X_FRAME_OPTIONS = "DENY"`, `SECURE_REFERRER_POLICY = "same-origin"` (verificados en runtime: `nosniff`/`DENY`/`same-origin`).

### 6. Cookies de sesión
- `SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SAMESITE = "Lax"`, `SESSION_COOKIE_AGE = 28800` (8 h), `SESSION_EXPIRE_AT_BROWSER_CLOSE = True`.
- `SESSION_COOKIE_SECURE`/`CSRF_COOKIE_SECURE`/`SECURE_SSL_REDIRECT` siguen configurables por env (default `False`).

### 7. HTTPS interno LAN
- Cert autofirmado `nginx/certs/server.crt` + `server.key` (CN=192.168.1.250, 825 días: 24-sep-2026 → 27-dic-2028), generado con OpenSSL de Git (Windows).
- `nginx/nginx.conf`: puerto 80 → `return 301 https://$host$request_uri`; puerto 443 ssl con certificates + headers de seguridad; proxy a `django:8000` con `X-Forwarded-Proto`.
- `docker-compose.yml`: puertos nginx `6060:443` (HTTPS) + `6061:80` (HTTP → redirect); volumen `./nginx/certs:/etc/nginx/certs:ro`.
- CSRF trusted origins incluyen `https://localhost:6060` / `https://192.168.1.250:6060` (defaults y `.env`).

### Tests
- `accounts/tests.py`: clase `LoginSeguridadTests` (~11 tests: mensaje genérico, no revela existencia, 5 fallos en BD, 429, auditoría, reset por éxito, cookies, headers, config axes, validators).
- `administracion/tests.py` y `soporte/tests.py`: migrados a `force_login` (axes exige request en `authenticate`).
- Suite completa: **313/313 OK** (302 + 11) · `manage.py check` 0 issues · `makemigrations --check` sin cambios.

### Notas
- **Pendiente de validar con Docker**: https:// carga sin 500 y http:// → 301 (Docker Desktop no corriendo en la máquina local).
- Credenciales de test usadas en validación (`validacion_seg`) y registros `auth/login_fallido` en la `db.sqlite3` de dev (no versionada).

## CRONOGRAMA ETAPAS 6 Y 7 (PROPUESTA vs REALIDAD)

### ✅ ETAPA 6 — passwords (Completada)
- 6A: Base técnica (Vault, Credencial, migraciones)
- 6B: CRUD + UI (Forms, vistas, templates)
- 6C: Seguridad (cifrado, argon2)
- 6D: Export + Logs (CSV/Excel, auditoría)

**Status**: COMPLETA · Modelos, vistas, templates, admin

---

### ✅ ETAPA 7B — yule (Sincronización) [Completada 2026-06-05]

#### Implementación

**Modelos (models.py - 140 líneas)**
- `EquipoOCS`: Almacena equipos de OCS con relación FK a Inventario local
- `SincronizacionLog`: Auditoría de cada sincronización (estado, estadísticas, duración)
- `ConfiguracionYule`: Configuración global (frecuencia, auto-sync para futuro Celery)

**Cliente OCS (client.py - 180 líneas)**
```python
class OCSClient:
    - is_configured()        # Verifica credenciales
    - request()             # HTTP con retry logic (3 intentos, exponential backoff)
    - get_computers()       # Obtiene lista de OCS
    - test_connection()     # Valida conectividad
```

Excepciones:
- `OCSClientException` (base)
- `OCSAuthError` (401, 403)
- `OCSConnectionError` (timeout, conexión)

**Sincronización (sync.py - 250 líneas)**
```python
sincronizar_equipos_ocs(usuario, force)
    # Valida frecuencia mínima
    # Conecta OCS y obtiene equipos
    # Crea/actualiza EquipoOCS en BD
    # Marca desaparecidos
    # Genera SincronizacionLog
    # Retorna (log, mensaje)

verificar_equipos_sin_match()          # Lista equipos no vinculados
buscar_posibles_matches(equipo)        # Busca por serial/MAC/hostname
```

**Vistas (views.py - 200 líneas)**
1. `index` — Dashboard con estadísticas
2. `equipos_lista` — Paginada (25), filtros, búsqueda HTMX
3. `equipo_detalle` — Info completa + posibles matches
4. `sincronizar` — POST para sync manual (admin only)
5. `historial_sincronizaciones` — Auditoría con filtros
6. `equipos_sin_match` — Sin vincular a inventario
7. `test_conexion_ocs` — API JSON

**Admin (admin.py - 250 líneas)**
- `EquipoOCSAdmin`: List display con badges, filters, search, fieldsets
- `SincronizacionLogAdmin`: Read-only, estadísticas formateadas
- `ConfiguracionYuleAdmin`: Editable, auto-asigna user

**Management Command (sync_ocs.py)**
```bash
python manage.py sync_ocs           # Normal
python manage.py sync_ocs --force   # Fuerza sin validar frecuencia
python manage.py sync_ocs --user=admin
```

**Templates (5 HTML - ~800 líneas)**
- `index.html`: Dashboard mejorado
- `equipos_lista.html`: Listado paginado
- `equipo_detalle.html`: Información completa
- `historial_sincronizaciones.html`: Auditoría
- `equipos_sin_match.html`: Sin vincular

**Migrations (0001_initial.py)**
- 3 modelos + 4 índices (id_ocs, hostname, mac, activo_local)

**URLs**
```python
/yule/                      # Dashboard
/yule/equipos/              # Lista paginada
/yule/equipos/<id>/         # Detalle
/yule/equipos/sin-match/    # Sin vincular
/yule/sincronizar/          # POST sync
/yule/historial/            # Auditoría
/yule/api/test-conexion/    # API JSON
```

#### Estadísticas Yule 7B

| Métrica             | Valor |
| ------------------- | ----- |
| Líneas de código    | ~1900 |
| Modelos Django      | 3     |
| Vistas              | 7     |
| Templates           | 5     |
| Admin classes       | 3     |
| Management commands | 1     |
| Migrations          | 1     |

#### Configuración `.env`

```ini
OCS_BASE_URL=https://ocs.tu-empresa.local/ocsapi/v1
OCS_USER=usuario_ocs
OCS_TOKEN=token_ocs_aqui
OCS_VERIFY_SSL=True
```

> **Instalación del servidor OCS:** ver `OCS_INVENTORY_SETUP.md` — runbook completo de instalación en 192.168.1.250 y conexión con Yule.

#### Próximos Pasos (7C-7D)

- [ ] Alertas por equipos nuevos/sin match
- [ ] Sincronización automática con Celery
- [ ] Reporte de comparación OCS vs Inventario
- [ ] Dashboard mejorado con métricas OCS

**Status**: LISTO PARA TESTING EN SERVIDOR

---

### CRONOGRAMA ORIGINAL (Referencia)


## STACK TÉCNICO

- Backend: Django 5.2 LTS + Python 3.11 + gunicorn 23 (contenedor sin root, usuario `app` UID 1000)
- DB: PostgreSQL 15
- Frontend: Bootstrap 5.3 + Django Templates + HTMX
- Fuentes: Sora (UI) + JetBrains Mono (datos técnicos)
- Reportes PDF: WeasyPrint · Excel: openpyxl
- Contenedores: Docker Compose · Proxy: Nginx
- Servidor: Ubuntu Server 22.04 · IP: 192.168.1.250 · Solo LAN
- 1 SuperAdmin únicamente

---

## RUTA LOCAL (PC Windows)

```
C:\Users\Sistemas\OneDrive - EMPRESA\Escritorio\Vscode\SysAdmin\
```

---

## DESIGN SYSTEM (variables CSS — NO cambiar)

```css
--sa-primary:       #1a56db
--sa-primary-dark:  #1341b0
--sa-primary-light: #e8effe
--sa-accent:        #0ea5e9
--sa-sidebar-bg:    #0f172a
--sa-sidebar-w:     260px
--sa-sidebar-w-col: 68px
--sa-topbar-h:      60px
--sa-bg:            #f1f5f9
--sa-card-bg:       #ffffff
--sa-font:          'Sora', sans-serif
--sa-font-mono:     'JetBrains Mono', monospace
--sa-radius:        10px
--sa-radius-lg:     16px
```

---

## ESTRUCTURA DE ARCHIVOS (completa a la fecha)

```
SysAdmin/
├── docker-compose.yml                ← puertos 6060:443 (https) + 6061:80 (http→https)
├── .env
├── .gitignore
├── README.md                        ← DOCUMENTACIÓN CON YULE 7B
├── AGENTS.md                        ← instrucciones para el agente (leer siempre)
├── AGENT_RUNBOOK.md                 ← runbook operativo de producción
├── SYSADMIN_HANDOFF.md              ← ESTE DOCUMENTO
├── CHECKLIST_DEPLOY.md              ← runbook de despliegue en producción
├── FASES.md                         ← registro del plan por fases
├── MANUAL_AGENTE_OCS.md             ← procedimiento de instalación del agente en clientes
├── OCS_INVENTORY_SETUP.md           ← setup y diagnóstico de OCS
├── setup_server.sh
├── deploy/                          ← artefactos de despliegue en el host
│   ├── sysadmin-sincronizar-software.cron    ← cron diario 03:07 (se instala en /etc/cron.d/)
│   └── instalar_cron_software.sh             ← instalador (requiere sudo)
├── docs/
│   └── sesiones/                    ← bitácora histórica de sesiones (resúmenes)
├── nginx/
│   ├── Dockerfile
│   ├── nginx.conf                   ← 443 ssl + redirect 301 desde 80
│   └── certs/                       ← FASE 7: server.crt + server.key (autofirmado)
└── backend/
    ├── Dockerfile
    ├── entrypoint.sh
    ├── manage.py
    ├── requirements.txt             ← copia histórica (puede desalinearse)
    ├── static/
    │   ├── css/sysadmin.css
    │   ├── js/sysadmin.js
    │   └── img/
    ├── templates/
    │   └── base.html
    ├── sysadmin/
    │   ├── settings/
    │   │   ├── __init__.py
    │   │   └── base.py
    │   ├── urls.py
    │   └── wsgi.py
    ├── accounts/                ← ETAPA 0-1 COMPLETA · FASE 7: forms.py (login genérico) + signals.py (auditoría de fallos)
    ├── core/                    ← ETAPA 0 COMPLETA
    ├── usuarios/                ← ETAPA 2 COMPLETA
    ├── inventario/              ← ETAPA 3 COMPLETA · FASE 7B-bis: software por activo
    ├── reports/                 ← ETAPA 4 COMPLETA
    ├── mantenimiento/           ← ETAPA 5 COMPLETA
    ├── passwords/               ← ETAPA 6 COMPLETA
    ├── yule/                    ← ETAPA 7B COMPLETA · FASE 7B-bis: hook post-sync
    ├── documentos/              ← ETAPA 8 COMPLETA v1.1.0
    ├── administracion/          ← FASE 1: auditoría + configuración + roles
    └── notificaciones/          ← FASE 3: notificaciones por usuario

    └── inventario/              ← FASE 7B-bis: inventario de software
        ├── software_sync.py     ← aplicar_reporte(): compara y escribe solo diferencias
        ├── software_sync_flota.py ← recorrido de la flota con errores aislados por equipo
        ├── management/commands/
        │   └── sincronizar_software.py   ← comando que ejecuta el cron
        ├── migrations/0009_softwareinstalado.py
        └── templates/inventario/
            ├── software.html               ← software de un activo
            └── software_global.html        ← quién tiene cada programa

    └── yule/                    ← ETAPA 7B COMPLETA
        ├── __init__.py
        ├── admin.py             ← Admin customizado con badges
        ├── apps.py
        ├── client.py            ← Cliente OCS con retry logic
        ├── models.py            ← 3 modelos (Equipo, Log, Config)
        ├── sync.py              ← Sincronización + _sincronizar_software_tras_equipos()
        ├── views.py             ← 7 vistas
        ├── urls.py              ← 6 rutas
        ├── tests.py             ← Tests
        ├── migrations/
        │   ├── __init__.py
        │   └── 0001_initial.py  ← Migraciones iniciales
        ├── management/
        │   ├── __init__.py
        │   └── commands/
        │       ├── __init__.py
        │       └── sync_ocs.py  ← Command para sincronizar
        └── templates/yule/
            ├── index.html                           ← Dashboard
            ├── equipos_lista.html                   ← Lista paginada
            ├── equipo_detalle.html                  ← Detalle
            ├── historial_sincronizaciones.html      ← Auditoría
            └── equipos_sin_match.html               ← Sin vincular
```

---

## APPS DJANGO (sysadmin/settings/base.py)

```python
INSTALLED_APPS = [
    # django defaults...
    "accounts",
    "core",
    "usuarios",
    "inventario",
    "reports",
    "mantenimiento",
    "passwords",
    "yule",              # ← ETAPA 7B: Sincronización OCS
    "documentos",        # ← ETAPA 8: Repositorio documental v1.1.0
    "administracion",    # ← FASE 1: Auditoría + configuración + roles
    "notificaciones",    # ← FASE 3: Notificaciones por usuario
    "axes",              # ← FASE 7: Rate limit / lockout del login
]
```

---

## MODELO usuarios.Usuario (referencia para FK en inventario)

```python
class Usuario(models.Model):
    nombre_completo     = CharField(max_length=200)
    documento_identidad = CharField(max_length=50, unique=True)
    cargo               = CharField(max_length=150)
    area                = CharField(max_length=150)
    correo              = EmailField()
    telefono            = CharField(max_length=50, blank=True)
    estado              = CharField(choices=[("activo","Activo"),("inactivo","Inactivo")], default="activo")
    foto                = ImageField(upload_to="usuarios/fotos/", blank=True, null=True)
    fecha_creacion      = DateTimeField(auto_now_add=True)
```

---

## ETAPA 3 — INVENTARIO: PLAN DE FRAGMENTACIÓN

El módulo inventario es el más grande. Se divide en **6 sub-etapas** independientes.
Cada sub-etapa cabe en un chat sin problemas de tokens.

```
3A → Models + Migration          ✅ COMPLETA
3B → Forms + Views CRUD          ✅ COMPLETA (incluye CRUD CatalogoModelo)
3C → Views movimientos + acta    ✅ COMPLETA (vistas + URLs wired)
3D → Templates lista + detalle   ✅ COMPLETA (lista + tabla partial + detalle + catalogo_lista)
3E → Templates form + acta PDF   ✅ COMPLETA (form.html + asignacion_form.html + acta_pdf.html)
3F → Patches + integración       ✅ COMPLETA · integrada en repo (deploy vía Docker; patches obsoletos eliminados)
```

### SUB-ETAPA 3A — Models + Migration

**Archivos a crear:**
```
backend/inventario/__init__.py
backend/inventario/apps.py
backend/inventario/models.py        ← PRINCIPAL
backend/inventario/admin.py
backend/inventario/migrations/__init__.py
backend/inventario/migrations/0001_initial.py
```

**Modelos requeridos:**

`CatalogoModelo` — plantillas para autocompletar al registrar
- tipo_dispositivo, marca, modelo, especificaciones_json

`Activo` — modelo principal (single table, campos nullable por tipo)
- Campos comunes: tipo_dispositivo (choices), marca, modelo, serial (único), estado
  (activo/en_mantenimiento/dado_de_baja/en_reparacion), ubicacion_fisica,
  fecha_compra, proveedor, valor_compra, garantia_fabrica_meses,
  garantia_extendida (bool), anios_garantia_extendida, foto_activo,
  observaciones, fecha_creacion (auto), fecha_actualizacion (auto)
- Campos Celular: imei (único, null), almacenamiento, ram_celular, procesador_celular,
  tipo_disco_celular, cuenta_correo_dispositivo, numero_linea, operador
- Campos Escritorio/Portátil: disco_capacidad, tipo_disco, ram, procesador,
  sistema_operativo, licencia_so, usuario_red, usuario_admin_local, ip_equipo, mac_equipo
- Campos Teléfono Fijo: extension, puerto_jack, linea_asignada
- Campos Monitor: pulgadas, resolucion, tipo_panel, conectores
- Properties calculadas: en_garantia (bool), fecha_vencimiento_garantia

`Asignacion` — registro de asignación activo↔usuario
- activo (FK Activo), usuario (FK usuarios.Usuario), fecha_asignacion,
  fecha_devolucion (null), observaciones, activa (bool, default True)

`Movimiento` — historial de ingresos/egresos/traslados/devoluciones
- activo (FK Activo), tipo (choices: ingreso/egreso/traslado/devolucion/baja),
  fecha, descripcion, realizado_por (CharField), usuario_destino (FK null)

`ActaAsignacion` — vincula asignación con PDF firmado
- asignacion (OneToOne), fecha_generacion (auto), pdf_generado (FileField),
  escaneado_firmado (FileField, null), observaciones

**Tipos de dispositivo (choices):**
```python
TIPOS = [
    ("celular", "Celular"),
    ("escritorio", "Equipo Escritorio"),
    ("portatil", "Portátil"),
    ("telefono_fijo", "Teléfono Fijo"),
    ("monitor", "Monitor"),
]
```

**Estado Activo (choices):**
```python
ESTADOS = [
    ("disponible", "Disponible"),
    ("asignado", "Asignado"),
    ("en_mantenimiento", "En mantenimiento"),
    ("en_reparacion", "En reparación"),
    ("dado_de_baja", "Dado de baja"),
]
```

---

### SUB-ETAPA 3B — Forms + Views CRUD activos

**Archivos a crear:**
```
backend/inventario/forms.py
backend/inventario/views.py         ← solo CRUD activos (lista/detalle/crear/editar)
backend/inventario/urls.py
```

**Vistas:**
- `lista_activos(request)` → filtros: tipo, estado, q (nombre/serial/marca) + HTMX partial
- `detalle_activo(request, pk)` → ficha completa + historial movimientos + asignación actual
- `crear_activo(request)` → form dinámico por tipo
- `editar_activo(request, pk)`
- `toggle_baja_activo(request, pk)` → nunca eliminar, solo cambiar estado a dado_de_baja

**Forms:**
- `ActivoForm` — ModelForm con widgets Bootstrap; mostrar/ocultar campos por tipo (JS en 3E)
- `CatalogoModeloForm` — para CRUD del catálogo

**URLs namespace:** `inventario`
```python
urlpatterns = [
    path("", lista_activos, name="lista"),
    path("nuevo/", crear_activo, name="crear"),
    path("<int:pk>/", detalle_activo, name="detalle"),
    path("<int:pk>/editar/", editar_activo, name="editar"),
    path("<int:pk>/baja/", toggle_baja_activo, name="baja"),
    # movimientos — se agregan en 3C
]
```

---

### SUB-ETAPA 3C — Views movimientos + acta PDF

**Archivos a modificar/ampliar:**
```
backend/inventario/views.py         ← agregar vistas de movimientos
backend/inventario/urls.py          ← agregar URLs movimientos
```

**Vistas nuevas:**
- `asignar_activo(request, pk)` → crea Asignacion + Movimiento(ingreso) + ActaAsignacion
- `devolver_activo(request, pk)` → cierra Asignacion activa, crea Movimiento(devolucion)
- `trasladar_activo(request, pk)` → devuelve + reasigna, crea Movimiento(traslado)
- `generar_acta_pdf(request, asignacion_pk)` → WeasyPrint → PDF response
- `subir_acta_firmada(request, asignacion_pk)` → upload escaneado

**Forms nuevos (agregar a forms.py):**
- `AsignacionForm` — usuario, observaciones
- `DevolucionForm` — observaciones
- `TrasladoForm` — usuario_destino, observaciones
- `SubirActaForm` — escaneado_firmado

---

### SUB-ETAPA 3D — Templates lista + detalle

**Archivos a crear:**
```
backend/inventario/templates/inventario/lista.html
backend/inventario/templates/inventario/partials/tabla.html
backend/inventario/templates/inventario/detalle.html
```

**lista.html:** extends base.html · filtros tipo/estado/búsqueda HTMX · stats cards (total/asignados/disponibles/baja) · tabla responsive

**partials/tabla.html:** solo tabla — target HTMX para búsqueda en vivo

**detalle.html:** ficha activo · campos según tipo · badge estado · asignación actual (card) · historial movimientos (timeline) · actas (lista con botón subir firmada) · botones editar/dar de baja/asignar

---

### SUB-ETAPA 3E — Templates form + acta PDF

**Archivos a crear:**
```
backend/inventario/templates/inventario/form.html
backend/inventario/templates/inventario/asignacion_form.html
backend/inventario/templates/inventario/acta_pdf.html    ← WeasyPrint
```

**form.html:** form dinámico — campos comunes siempre visibles + secciones colapsables por tipo (JS oculta/muestra según select tipo_dispositivo)

**asignacion_form.html:** form simple para asignar/devolver/trasladar

**acta_pdf.html:** template limpio sin sidebar para WeasyPrint — logo empresa + datos activo + datos usuario + fecha + espacio firma

---

### SUB-ETAPA 3F — Patches + integración

**Archivos a modificar:**
```
backend/sysadmin/settings/base.py   ← activar 'inventario' en INSTALLED_APPS
backend/sysadmin/urls.py            ← agregar path inventario
backend/core/views.py               ← stats inventario en dashboard
backend/templates/base.html         ← quitar disabled del link Inventario en sidebar
```

**Stats dashboard (core/views.py):**
```python
from inventario.models import Activo
"total_activos": Activo.objects.count(),
"activos_asignados": Activo.objects.filter(estado="asignado").count(),
"activos_disponibles": Activo.objects.filter(estado="disponible").count(),
```

---

## CONVENCIONES DEL PROYECTO (respetar siempre)

1. Nunca eliminar registros — solo desactivar/dar de baja
2. Todos los modelos: `fecha_creacion` auto + `fecha_actualizacion` auto_now
3. Login requerido en todas las vistas (`@login_required`)
4. HTMX en listas: partial devuelto cuando `HX-Request` header presente
5. Mensajes Django (`messages.success/warning/error`) en todas las acciones
6. Namespace en todas las apps URLs (`app_name = "xxx"`)
7. Templates extienden `base.html` — bloque `{% block content %}`
8. CSS: solo variables `--sa-*`, clases Bootstrap 5.3
9. PDFs: WeasyPrint con template separado `*_pdf.html`
10. Formularios: widgets con `class="form-control"` o `class="form-select"`

---

## INSTRUCCIÓN PARA LA IA EN NUEVO CHAT

```
Proyecto: SysAdmin (sistema gestion IT)
Stack: Django 5.2 LTS · PostgreSQL 15 · Bootstrap 5.3 · HTMX · Docker Compose
Etapas 0, 1, 2 completas. Iniciando Etapa 3 — inventario, sub-etapa [INDICAR: 3A/3B/3C/3D/3E/3F].
Respetar design system --sa-*, convenciones del proyecto, nunca recrear archivos existentes.
Terse responses. Código completo. Sin fluff.
```

---

## REQUIREMENTS.TXT ACTUAL (2026-10-22)

```
Django==5.2.18
gunicorn==23.0.0
psycopg2-binary==2.9.13
WeasyPrint==70.0
pydyf==0.13.0
openpyxl==3.1.5
cryptography==50.0.2
argon2-cffi==23.1.0
python-dotenv==1.2.2
Pillow==13.0.0
qrcode==8.2
django-htmx==1.23.0
django-axes==8.3.1
requests==2.33.0
```

> **Nota:** `backend/requirements.txt` es la fuente de verdad de dependencias (el build de Docker la instala desde `./backend`). El duplicado de la raíz se eliminó en 2026-09-24 para evitar divergencias.

---

## COMANDOS POST-ETAPA 3A (ejecutar tras copiar archivos)

```bash
docker exec -it sysadmin_django python manage.py migrate
docker exec -it sysadmin_django python manage.py collectstatic --noinput
docker compose restart django
```

---

## ACTUALIZACIÓN 2026-09-03 — v1.1.0

### Resumen
Release que consolida estabilización del sistema, mejora el módulo de inventario y agrega el módulo de documentos.

### Nuevo módulo: `documentos`

**Modelos (`documentos/models.py`)**
- `Categoria`: nombre, descripción, orden
- `Documento`: título, descripción, categoría FK, tipo (manual/procedimiento/política/general), archivo, versión, fecha de versión, activo, usuario creador

**Vistas (`documentos/views.py`)**
- `lista_documentos` — listado con filtros por texto, tipo y categoría
- `crear_documento`, `editar_documento`, `eliminar_documento`
- `descargar_documento` — descarga directa del archivo
- `lista_categorias`, `crear_categoria`, `editar_categoria`, `eliminar_categoria`

**Templates**
- `lista.html`, `form.html`, `categorias_lista.html`, `confirmar_eliminar.html`, `confirmar_eliminar_categoria.html`

**URLs namespace `documentos`**
- `/documentos/`
- `/documentos/nuevo/`
- `/documentos/<pk>/editar/`
- `/documentos/<pk>/eliminar/`
- `/documentos/<pk>/descargar/`
- `/documentos/categorias/`

### Mejoras en inventario
- `Activo.catalogo`: FK opcional a `CatalogoModelo`; el formulario ahora autocompleta marca y modelo al seleccionar un catálogo
- `Activo.nombre_equipo`: nuevo campo para equipos escritorio/portátil
- Endpoint JSON `/inventario/catalogo/json/` para filtrar catálogos por tipo
- Fix de errores visuales en `detalle.html` y `sysadmin.css`
- Fix de errores 500 en mantenimiento, asignaciones, reportes y exportación PDF
- Exportación Excel de inventario mejorada (48 columnas con estilo)

### Infraestructura y estabilidad
- Puerto de acceso cambiado de `6000` a `6060` (evita `ERR_UNSAFE_PORT`)
- Healthcheck en servicio Django y Nginx depende de `condition: service_healthy`
- `SECRET_KEY` real en `.env`
- Pin de `pydyf==0.10.0` para evitar error en WeasyPrint

### Archivos creados/modificados relevantes
- Creados: `backend/documentos/`, `backend/inventario/migrations/0004_activo_nombre_equipo.py`, `backend/inventario/migrations/0005_activo_catalogo.py`
- Modificados: `backend/inventario/*`, `backend/sysadmin/settings/base.py`, `backend/sysadmin/urls.py`, `backend/templates/base.html`, `backend/reports/views.py`

### Comandos post-deploy v1.1.0
```bash
docker compose exec django python manage.py migrate inventario
docker compose exec django python manage.py migrate documentos
docker compose exec django python manage.py collectstatic --noinput
docker compose restart django
```

---

## ACTUALIZACIÓN 2026-09-04 — Reportes configurables

### Resumen
Mejoras post-release sobre los reportes de inventario: export Excel/PDF ahora comparten la misma pantalla de configuración, permiten filtrar por tipo de dispositivo y elegir qué columnas exportar.

### Excel de inventario
- Hoja única "Inventario" que combina lista de activos + resumen por categorías + totales.
- 48 campos disponibles a través de `/inventario/exportar/opciones/`.
- Logo proporcional calculado con PIL, centrado en área A1:B1.
- Banner con texto desplazado a columna C para no tapar el logo.
- Configuración de página horizontal, ajuste a ancho y centrado horizontal.
- Anchos de columna calculados solo sobre filas de datos, sin incluir el resumen.

### PDF de inventario
- Nuevo diseño con banner de marca, fichas/tarjetas por activo y cards de resumen.
- Columnas configurables: se construyen dinámicamente desde `CAMPOS_INVENTARIO`.
- Filtro por tipo de dispositivo.
- Badges de estado con colores según el estado crudo.
- Valor total solo aparece si se incluye `valor_compra` entre los campos.
- Se abre en nueva pestaña desde la pantalla de opciones.

### Pantalla de opciones (`/inventario/exportar/opciones/`)
- Selector de formato: Excel o PDF.
- Filtro multi-select por tipo de dispositivo con JS que oculta/muestra secciones de columnas.
- Checkboxes de columnas agrupados por sección.
- Botones "Reporte completo" y "Generar con selección".
- La acción del formulario cambia vía JS según el formato elegido.

### Archivos creados/modificados relevantes
- Creado: `backend/inventario/templates/inventario/inventario_exportar_opciones.html`
- Modificados: `backend/reports/views.py`, `backend/reports/templates/reports/inventario_pdf.html`, `backend/reports/templates/reports/index.html`, `backend/inventario/views.py`, `backend/inventario/urls.py`

### Commits
- `4ab2594` feat(reports): reporte de inventario configurable en PDF/Excel con filtros y estilo de marca
- `a7a0258` docs: actualiza docs/sesiones/SESION_2026-09-04_RESUMEN con hash final 4ab2594

---

## ACTUALIZACIÓN 2026-09-09 — Importación masiva Activos + Usuarios + Plantillas Excel

### Resumen
Implementación de importación masiva desde Excel para Activos e Usuarios, siguiendo el mismo patrón: subir archivo → vista previa con estado por fila → confirmar creación. Incluye plantillas Excel descargables con ejemplos e instrucciones.

### Importación masiva de Activos (`/inventario/importar/`)
- **Parser robusto**: Lee primera hoja .xlsx, mapea headers por label exacto contra `CAMPOS_INVENTARIO` (39 campos soportados)
- **Normalización automática**:
  - Tipo de dispositivo: "Portátil" → `portatil`, "Equipo Escritorio" → `escritorio`, etc.
  - Estado: "Disponible" → `disponible`, "En mantenimiento" → `en_mantenimiento`, etc.
  - Booleanos: "Sí/No" → True/False
  - Moneda: "$1.234.567" → 1234567.0
  - Fechas: "2024-03-15" / "15/03/2024" / "15-03-2024" → ISO string
  - Pulgadas: "15,6" → 15.6
- **Vista previa**: Tabla con Tipo/Marca/Modelo/Serial + badge estado:
  - ✅ **OK** (tiene serial + tipo)
  - ⚠️ **Ya existe — se omite** (serial ya en BD)
  - ❌ **Error: falta serial** / **Error: falta tipo**
- **Race guard**: Doble verificación de serial en confirmación (evita duplicados entre preview y confirmar)
- **Plantilla Excel descargable** (`/inventario/importar/plantilla/`): 39 columnas, 2 filas ejemplo (Portátil + Celular), hoja Instrucciones completa

### Importación masiva de Usuarios (`/usuarios/importar/`)
- Mismo patrón: subir → preview → confirmar
- Parser reordena nombre: "Calle Rivera Bairon Nicolas" → "Bairon Nicolas Calle Rivera"
- Valida: Identificación única, Nombre obligatorio
- **Plantilla Excel descargable** (`/usuarios/importar/plantilla/`): 6 columnas, 2 ejemplos, hoja Instrucciones con formato de nombre

### UI
- Botón "Descargar plantilla" en ambas pantallas de importación
- Badges de estado con colores consistentes (OK=success, Duplicado=warning, Error=danger)

### Archivos creados/modificados
- Creados: `backend/inventario/templates/inventario/importar.html`, `importar_preview.html`
- Creados: `backend/usuarios/views.py` (+descargar_plantilla_usuarios), `backend/usuarios/urls.py` (+plantilla)
- Modificados: `backend/inventario/views.py` (+LABEL_TO_CAMPO, _normalizar_valor, _parsear_excel_activos, importar_activos, confirmar_importar_activos, descargar_plantilla_activos), `backend/inventario/urls.py`, `backend/inventario/templates/inventario/lista.html`, `backend/usuarios/templates/usuarios/importar.html`

### Commits
- `d952a6f` feat: importación masiva Activos + Usuarios con plantillas Excel

---

## CHANGELOG

### 2026-05-04 — Revisión y corrección Etapa 3 (3A–3C)

**Hallazgos corregidos:**

1. **`pdf_generado` obligatorio en `ActaAsignacion`** → Cambiado a `null=True, blank=True`.
   La vista `generar_acta_pdf` ahora persiste el PDF en el FileField usando `ContentFile`
   la primera vez que se genera.

2. **CRUD `CatalogoModelo` faltante** → Añadidas 3 vistas (`lista_catalogo`, `crear_catalogo`,
   `editar_catalogo`) en `views.py` y sus URLs en `urls.py`.
   Template pendiente: `inventario/catalogo_lista.html` (crear en 3D).

3. **URLs de movimientos 3C no mapeadas** → `urls.py` actualizado con las 5 rutas:
   `asignar`, `devolver`, `trasladar`, `acta_pdf`, `subir_acta`.

**Archivos modificados:**
- `inventario/models.py` — línea 194: `pdf_generado` ahora nullable
- `inventario/views.py` — import `ContentFile` + `CatalogoModelo`, fix `generar_acta_pdf`, CRUD catálogo
- `inventario/urls.py` — rutas completas (CRUD + movimientos + catálogo)

**Pendiente para migración:**
```bash
docker exec -it sysadmin_django python manage.py makemigrations inventario
docker exec -it sysadmin_django python manage.py migrate
```

### 2026-05-04 — Sub-etapa 3D: Templates lista + detalle

**Archivos creados:**
- `inventario/templates/inventario/lista.html` — Vista principal con stats cards, filtros HTMX, tabla
- `inventario/templates/inventario/partials/tabla.html` — Partial HTMX con íconos por tipo, badges de estado
- `inventario/templates/inventario/detalle.html` — Ficha completa: specs por tipo, asignación actual, timeline movimientos, actas
- `inventario/templates/inventario/catalogo_lista.html` — Lista filtrable del catálogo con specs JSON como badges

**Design system respetado:**
- Clases `sa-card`, `sa-table`, `sa-stat-icon`, `sa-stat-value`, `sa-stat-label`
- Variables CSS `--sa-primary-light`, `--sa-font-mono`, `--sa-bg`, `--sa-border`
- Bootstrap 5.3 badges subtle, Bootstrap Icons
- HTMX con `hx-get`, `hx-target`, `hx-trigger`, `hx-push-url`

---

### 2026-05-04 — Sub-etapa 3E: Templates form + acta PDF

**Archivos creados:**
- `inventario/templates/inventario/form.html` — Formulario dinámico de activos: secciones colapsables por tipo (celular/escritorio+portátil/teléfono/monitor) controladas por JS vanilla inline. Toggle para garantía extendida.
- `inventario/templates/inventario/asignacion_form.html` — Form genérico reutilizable para asignar/devolver/trasladar/subir acta. Ícono y texto del botón se adaptan según `accion` en contexto.
- `inventario/templates/inventario/acta_pdf.html` — Template WeasyPrint puro A4 (sin sidebar/base.html). Tablas de datos con filas condicionales por tipo de dispositivo, cláusula legal, 3 espacios de firma (empleado, sistemas, jefe).

**Nota técnica `form.html`:**
- JS inline dentro de `{% block content %}` (no depende de `{% block extra_js %}` en base.html).
- En modo editar: `toggleSecciones()` se dispara al cargar para mostrar la sección correcta según el tipo del activo existente.

### 2026-05-04 — Sub-etapa 3F: Patches + integración

> ⚠️ Histórico: el flujo de "aplicar patches a mano en servidor" quedó reemplazado
> por el deploy vía Docker (`docker compose up -d --build`). Los archivos
> `INSTRUCCIONES_PATCHES*.txt` fueron eliminados por obsoletos (2026-09-24).

**Cambios que aplicaban (para contexto histórico):**
1. `backend/sysadmin/settings/base.py` → descomentar `"inventario"` en INSTALLED_APPS
2. `backend/sysadmin/urls.py` → agregar `path("inventario/", include("inventario.urls", namespace="inventario"))`
3. `backend/core/views.py` → agregar import `Activo` y 4 stats al contexto del dashboard
4. `backend/templates/base.html` → quitar `disabled` del link Inventario en sidebar
5. `backend/usuarios/views.py` → (bonus) conectar activos reales en `detalle_usuario`

**Estado final:** Todo el código del módulo inventario está listo e integrado en el repo.

---

### 2026-05-04 — Reconstrucción de Entorno Local (Post-Etapa 3F)

**Contexto:** Los archivos locales solo contenían las aplicaciones `usuarios` e `inventario` sueltas, faltando toda la estructura principal de Django y los archivos necesarios para levantar Docker localmente de acuerdo al `docker-compose.yml`.

**Acciones realizadas (Sin borrar código existente):**
- Se creó la carpeta `backend/` y se movieron las carpetas y archivos de `usuarios` e `inventario` hacia adentro para respetar la estructura de Docker.
- Se reconstruyó la fundación (Etapas 0 y 1 perdidas localmente):
  - `backend/manage.py` y `backend/sysadmin/settings/base.py` + `urls.py`.
  - Aplicación mínima `accounts` (con `CustomUser` y `login.html`).
  - Aplicación mínima `core` (con vista `dashboard`).
  - Template `backend/templates/base.html` con sidebar, Bootstrap 5.3 y HTMX.
  - `backend/Dockerfile` y `nginx/Dockerfile` + `nginx.conf`.

**Estado final:** El código local ahora tiene la estructura de un proyecto completo. Ya es posible ejecutar `docker compose up -d --build` localmente para probar los módulos, realizar migraciones y validar todo el trabajo de Inventario antes de llevarlo al servidor Ubuntu real.

---

*Última actualización: 2026-05-04 · Etapa 3 completa · Entorno local reconstruido y listo para testeo Docker*

---

*Última actualización: 2026-06-05 · Yule 7B completa · Proyecto 100% funcional*

---

## CHANGELOG RECIENTE

### 2026-09-24 — Deploy producción completado (Docker Compose · 192.168.1.250) · migración de datos

- **Contenedores 3/3 arriba**: `sysadmin_db` (postgres:15-alpine, healthy), `sysadmin_django` (healthy), `sysadmin_nginx` (started). Conviven con el stack Hikvision (puertos/red/volúmenes propios, sin colisión).
- **Acceso**: `https://192.168.1.250:6060` (nginx SSL → django), `http://192.168.1.250:6061` → 301 → https. Cert autofirmado CN=192.168.1.250 (825 días) en `nginx/certs/`.
- **Fix redirect-loop (crítico)**: `backend/sysadmin/settings/base.py` ahora define `SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')`. Sin esto, con `SECURE_SSL_REDIRECT=True` + `DEBUG=False`, Django ignora el `X-Forwarded-Proto` de nginx y 301-redirige todo → healthcheck entra en loop → `unhealthy`. El healthcheck de django en `docker-compose.yml` manda `X-Forwarded-Proto: https` para que responda 200.
- **`.env` producción**: `DEBUG=False`, `SECRET_KEY`, `PASSWORDS_ENCRYPTION_KEY`, `POSTGRES_PASSWORD` + flags de seguridad `True`. Invalidado con `unofficial` superuser `Administrador`.
- **Migración de datos**: `pg_dump -Fc` del SysAdmin local (contenedor `sysadmin_db`) → `scp` → `pg_restore --clean --if-exists --no-owner --no-privileges` en el servidor. Conteos verificados desde el propio `sysadmin_db`: 67 usuarios_usuario · 23 activos · 2 documentos · 1 credencial · 1 ticket. Login real corre sobre `accounts.CustomUser` (2 superusuarios); `usuarios.usuario` es el registro de personal/activantes (sin `username`/`is_superuser` — no confundir con el modelo de login).
- **Pendientes**: (1) backups a NAS — `backup.sh` en `/opt/sysadmin/backups/` sin destino configurado ni cron (el cron actual del server es de Hikvision, no pisar); (2) OCS/Yule — endpoint no configurado en el servidor (`Error OCS: OCS no está configurado`), solo agregar credenciales/endpoint para activar sincronización.

### 2026-09-24 — v1.10.0 · Seguridad del login + HTTPS interno (Fase 7)

- **django-axes 8.3.1**: rate limit/lockout por usuario+IP (5 intentos → bloqueo 1h), reset por login exitoso. Reemplaza `accounts.middleware.LoginRateLimitMiddleware` (eliminado). Dependencia `django-axes==8.3.1` en `requirements.txt` (raíz). Migraciones de axes aplicadas.
- **Mensajes genéricos de login**: `accounts/forms.py` → `SysAdminAuthenticationForm` ("Usuario o contraseña incorrectos." / "Esta cuenta está inactiva…"), conectado en `accounts/urls.py`.
- **Auditoría de fallos**: `accounts/signals.py` registra `login_fallido` (señal `user_login_failed`) y `cuenta_bloqueada` (señal `user_locked_out` de axes) en `RegistroAuditoria` con usuario+IP. Cargado desde `accounts/apps.py::ready()`.
- **Password validators**: `AUTH_PASSWORD_VALIDATORS` con `MinimumLength(min_length=10)` + simitud + comunes + numéricos.
- **Headers de seguridad**: `SECURE_CONTENT_TYPE_NOSNIFF`, `X_FRAME_OPTIONS=DENY`, `SECURE_REFERRER_POLICY=same-origin` (verificados en runtime).
- **Cookies de sesión**: `HttpOnly`, `SameSite=Lax`, `SESSION_COOKIE_AGE=28800` (8 h), `SESSION_EXPIRE_AT_BROWSER_CLOSE=True`.
- **HTTPS interno LAN**: cert autofirmado en `nginx/certs/` (CN=192.168.1.250, 825 días); `nginx/nginx.conf` con server 443 ssl + redirect 301 desde puerto 80; `docker-compose.yml` con `6060:443` (https) y `6061:80` (http→https), volumen `./nginx/certs`; CSRF trusted origins https.
- **Tests**: `LoginSeguridadTests` en `accounts/tests.py` (+11); `administracion`/`soporte` migrados a `force_login`. Suite completa **313/313 OK** · `manage.py check` 0 issues.
- **Login "reportar falla" en nueva pestaña** (`26d0a6d`): `accounts/templates/accounts/login.html` con `target="_blank" rel="noopener"`.
- ⚠️ **SIN COMMITEAR**: los cambios de seguridad (10 modificados + 1 eliminado + 3 nuevos) quedan en el working tree para revisión del arquitecto. Ver `docs/sesiones/SESION_2026-09-24_RESUMEN.md`.

### 2026-09-10 — v1.9.0 · Cierre del plan por fases (11 commits ejecutados)

- Ejecutados los **9 commits del sprint** (agrupación §13 del resumen): `1565d08` (security), `f329696` (etiquetas QR, alerta "hasta 24 por hoja A4"), `e4dcac2` (mantenimiento), `9f6524f` (soporte), `d9dd3b9` (licencias), `4a17326` (prestamos), `d8b7033` (cobertura), `4c52b9d` (drift migraciones), `5094cba` (docs v1.8.1).
- **Detector de licencias en notificaciones** (`c9f18ac`): nuevo tipo `licencia` en `Notificacion.TIPOS` y choice `contrato` en `TIPOS_LICENCIA`. `_detectar_licencias` marca vencidas/póximo-vencimiento a 7 días (excluye canceladas y sin fecha), con `objetokey="licencia:<pk>"` e idempotencia. Migraciones `licencias/0002` y `notificaciones/0002`. 6 tests nuevos.
- **Gestión de cuentas de usuario** (`36d58bb`): `/administracion/cuentas/` con listado + búsqueda HTMX, crear (password temporal mostrada una sola vez), cambiar rol, activar/desactivar (guardas anti auto-desmoción/auto-desactivación) y resetear contraseña. **`is_superuser`/`is_staff` solo para rol `superadmin`** (el rol app `admin` queda en `/administracion/`, NO entra a `/admin/`). Vistas `lista_cuentas`, `crear_cuenta`, `cambiar_rol_cuenta`, `toggle_cuenta`, `resetear_password`; forms `CuentaForm`/`CuentaRolForm`; templates `cuentas_lista`/`cuenta_form`/`cuenta_rol`/`partials/tabla_cuentas` + botón "Cuentas" en auditoría. 8 tests nuevos.
- **Verificación final**: suite **217/217 OK** · `manage.py check` 0 issues · `makemigrations --check` sin cambios · working tree limpio · `.env` y `db.sqlite3` no versionados.

### 2026-09-10 — Corrección BD local + drift de migraciones

- `db.sqlite3` local estaba roto: historial de migraciones inconsistente pre-existente (falta `accounts.0001`/`accounts.0002` y la tabla `accounts_customuser`; apps antiguas creadas por syncdb), sin datos de negocio. Se reconstruyó de cero con `migrate` → **42 migraciones aplicadas** en orden.
- Superuser dev `admin` (rol `superadmin`) y singleton `ConfiguracionSistema` creados. La BD antigua quedó respaldada en `backend/db.sqlite3.legacy_20260910`.
- Drift resuelto: `yule/0002` (renombres de índices) y `administracion/0002` (choices de `modulo` sincronizados con los módulos nuevos de las Fases 4-6). `makemigrations --check` → *No changes detected*.
- Suite completa **202/202 OK** · `manage.py check` 0 issues · `makemigrations --check` sin drift.

### 2026-09-10 — Fase 4: Tests de cobertura

- Tests para `core`, `usuarios`, `mantenimiento`, `documentos`, `passwords`, `reports`, `yule` (81 nuevos).
- Fix producción: `passwords/views.py` registraba `AccesoLog` después de borrar el objeto (vault/credencial) → `ValueError: save() prohibited`; el log ahora precede al `delete()`.
- PDFs de `reports` probados con WeasyPrint mockeado en `sys.modules` (patrón Fase 2, sin GTK).
- Suite completa: 142/142 tests OK, `manage.py check` 0 issues.

### 2026-09-10 — Fase 3: Mantenimiento completo (checklist + criticidad + calendario + reportar)

- **Notificaciones**: app `notificaciones` con detectores perezosos (garantía, mantenimiento, actas, OCS), vistas bandeja/cantidad/marcar_leida, campana HTMX en sidebar. Fix `_detectar_actas` (field vacío `""` detectado además de NULL). Mgmt command `generar_notificaciones_mantenimiento`.
- **Checklist**: modelo `ChecklistItem` (plan plantilla → copia a orden al crear). Formset de items en crear/editar plan. Toggle completado vía HTMX (`partials/checklist_orden.html`) con barra de progreso en detalle de orden.
- **Criticidad**: campo `criticidad` (`baja/media/alta`) en `PlanMantenimiento` con badge de color en tabla de planes y en el detalle del plan.
- **Estado `reportada`** añadido a `OrdenMantenimiento`.
- **Calendario**: FullCalendar (CDN) + endpoint JSON `calendario_eventos` mostrando ordenes y planes preventivos con colores por estado/criticidad.
- **Portal de reporte**: `/mantenimiento/reportar/` — `@login_required`, sin permiso de módulo. Crea `OrdenMantenimiento` con estado `reportada`, tipo `correctivo`, prioridad `alta`. Enlace visible en sidebar para todos los usuarios autenticados.
- 12 tests nuevos (checklist plan→orden 3, toggle 1, command idempotente 1, reporte portal 4, calendario 2) → suite total **153/153** OK.
- Migración: `mantenimiento/0002_..._criticidad_and_more.py` generada con `sysadmin.settings._tmp_scratch` (SQLite temporal, eliminado después).

### 2026-09-10 — Fase 6: Préstamos de equipos (app `prestamos`)

- Modelo `Prestamo`: activo FK (PROTECT) a `inventario.Activo`, solicitante FK (PROTECT) a usuario, fecha_prestamo (default hoy), fecha_devolucion_prevista, fecha_devolucion, destino, observaciones; índice `(fecha_prestamo, fecha_devolucion_prevista)`.
- Estado calculado: devuelto > vencido (prevista pasada) > activo; `dias_retraso` para vencidos.
- Validación `PrestamoForm`: bloquea un segundo préstamo vigente del mismo equipo y previstas anteriores al préstamo.
- CRUD + "Registrar devolución" (POST idempotente); sin vista de eliminar (se preserva el historial).
- Módulo `prestamos` en `PERMISOS_POR_ROL`: superadmin/admin/tecnico = escritura; lectura = lectura. Sidebar tras Licencias.
- Migración `prestamos/0001_initial` generada y validada en BD limpia temporal (`_tmp_scratch`, eliminada).
- 16 tests en `prestamos/tests.py` → suite total **202/202** OK, `manage.py check` 0 issues.
- 🏁 **Plan por fases completado (1-6).**

### 2026-09-10 — Fase 5: Licencias de software (app `licencias`)

- Modelo `LicenciaSoftware`: nombre, version, proveedor, clave/serial, tipo (volumen/individual/oem/suscripcion), cantidad, fechas compra/vencimiento, costo, estado (activa/cancelada), responsable, observaciones, timestamps.
- M2M opcional `activos` → `inventario.Activo` con related_name `licencias`.
- Estado efectivo computado (`estado_efectivo`): cancelada > vencida (> fecha) > por_vencer (≤7 días) > activa; filtro de lista por estado efectivo.
- CRUD completo + detalle con equipos cubiertos + eliminar con confirmación.
- Migración `licencias/0001_initial` generada y validada en BD limpia temporal (`_tmp_scratch`, eliminada).
- Módulo `licencias` en `PERMISOS_POR_ROL`: superadmin/admin = escritura; tecnico/lectura = lectura. Sidebar entre Mantenimiento y Documentos.
- Exports Excel (openpyxl) y PDF (weasyprint lazy) con patrón `CAMPOS_LICENCIAS` (mismo estándar que `CAMPOS_INVENTARIO`).
- Nuevo filtro genérico `get_item` en `accounts/templatetags/permisos_extras.py`.
- 19 tests en `licencias/tests.py` → suite total **186/186** OK, `manage.py check` 0 issues.

### 2026-09-10 — Fase 4 (plan): Helpdesk / Tickets (app `soporte`)

- Modelo `Ticket`: asunto, descripcion, prioridad, estado (abierto/en_proceso/resuelto/cerrado/escalado), solicitante FK (PROTECT), asignado_a FK (SET_NULL), índice (estado, fecha_creacion).
- Módulo `soporte` añadido a `PERMISOS_POR_ROL`: superadmin/admin/tecnico = escritura; lectura = lectura. `crear_ticket` es portal abierto (`@login_required`).
- `asignar_ticket` guarda asignación, pasa a `en_proceso` y notifica al técnico vía `notificaciones.services.aviso_usuario` (idempotente; reasignar no duplica).
- `escalar_ticket` crea `OrdenMantenimiento` (correctivo/abierta) con nueva FK opcional `ticket` en `OrdenMantenimiento`, heredando la prioridad; el ticket pasa a `escalado` y no se puede duplicar la orden.
- Sidebar: enlace "Soporte" condicional por rol.
- 14 tests en `soporte/tests.py` → suite total **167/167** OK, `manage.py check` 0 issues.
- Migraciones: `soporte/0001_initial` + `mantenimiento/0003_ordenmantenimiento_ticket` (generadas con BD temporal `_tmp_scratch`, eliminada).

### 2026-09-10 — Fase 4 EXTRA: Tests de cobertura (todas las apps)

- Tests nuevos: core (3), usuarios (12), mantenimiento (16), documentos (11), passwords (17), reports (12), yule (10) → 81 tests.
- Fix producción: `passwords/views.py` `AccesoLog` registrado antes del `delete()` (corregido durante la escritura de tests de passwords).
- Mock de WeasyPrint en tests de reports: `patch.dict("sys.modules", {"weasyprint": _FakeWeasyprint})`.
- Suite completa: 153/153 tests OK, `manage.py check` 0 issues.

### 2026-09-10 — Fase 2: Etiquetas QR para activos

- `qrcode==8.2` (PNG puro, sin GTK). QR cifra URL absoluta de la ficha.
- Endpoints: `/<pk>/qr/` (PNG), `/<pk>/etiqueta/` (PDF 50×30 mm), `/etiquetas/` (selección masiva → PDF A4, 8 por hoja).
- Plantillas: `etiqueta_pdf.html` (WeasyPrint) y `etiquetas_seleccion.html` (web).
- Integración: botón en lista, icono QR por fila en tabla, vista previa + botón en detalle.
- 10 tests en `inventario/tests.py`.

### 2026-09-10 — Fase 1: Módulo de Administración (roles + permisos + auditoría)

- Roles `superadmin`/`admin`/`tecnico`/`lectura` + matriz `PERMISOS_POR_ROL`.
- Decorador `@requiere_permiso` en todas las vistas de todos los módulos.
- App `administracion`: `RegistroAuditoria` (signals login/logout), `ConfiguracionSistema` (singleton).
- Sidebar condicional por rol (template tag `tiene_permiso`).
- WeasyPrint con imports locales (herramientas de desarrollo habilitadas sin GTK).
- Suite completa: 30 tests OK (accounts + administracion + inventario + yule).

### 2026-06-05 — Yule 7B Completada

**Etapa 7B — Sincronización OCS Inventory NG**

Implementación completa (~1900 líneas de código):

**Backend:**
- `yule/models.py`: EquipoOCS, SincronizacionLog, ConfiguracionYule (3 modelos, 4 índices)
- `yule/client.py`: OCSClient con retry logic exponencial, 3 tipos de excepciones, timeout configurable
- `yule/sync.py`: sincronizar_equipos_ocs() con búsqueda de matches (serial/MAC/hostname)
- `yule/views.py`: 7 vistas (dashboard, lista, detalle, sin-match, historial, sincronizar, test-API)
- `yule/admin.py`: Admin customizado con badges, filtros, formateo de estadísticas
- `yule/management/commands/sync_ocs.py`: Comando CLI con flags --force y --user

**Frontend:**
- 5 templates HTML responsive (Bootstrap 5)
- Dashboard con config, conexión status, estadísticas
- Lista paginada con filtros HTMX
- Historial auditoría con badges de estado

**Características:**
- ✅ Sincronización manual (web, admin, CLI)
- ✅ Retry logic con exponential backoff (1s, 2s, 4s)
- ✅ Búsqueda automática de matches en inventario local
- ✅ Auditoría completa de todas las sincronizaciones
- ✅ Management command para automatización futura

**Estado:** LISTO PARA TESTING EN SERVIDOR

**Próximos pasos:**
```bash
# En servidor
docker exec -it sysadmin_django python manage.py migrate yule
# Configurar .env con credenciales OCS reales
docker exec -it sysadmin_django python manage.py sync_ocs --force
```

---

### 2026-06-05 — Consolidación de Documentación

- Documentación de Yule 7B integrada en README.md (sección completa)
- Documentación de Yule 7B integrada en SYSADMIN_HANDOFF.md
- Archivos separados YULE_7B.md y YULE_7B_COMPLETADO.md eliminados
- Single source of truth: todo en README.md y HANDOFF

---

### Notas Previas (Archivo para referencia)

#### 2026-05-05 — Reportes 4A

- Etapa 4A implementada: tablero de reportes con indicadores base.
- Exportables disponibles: PDF inventario + Excel inventario y movimientos.
- Filtros por rango (default 30 dias) para movimientos.

**Archivos actualizados:**
- `backend/reports/views.py` — contexto de reportes, filtros por rango, exports PDF/Excel.
- `backend/reports/urls.py` — rutas de export.
- `backend/reports/templates/reports/index.html` — tablero con tarjetas, tablas y filtros.

**Archivos creados:**
- `backend/reports/templates/reports/inventario_pdf.html` — template PDF WeasyPrint.

**Rutas nuevas:**
- `/reports/inventario/pdf/`
- `/reports/inventario/excel/`
- `/reports/movimientos/excel/`

**Pendiente sugerido (4B):**
- Reporte de costos (valor_compra) y amortizacion simple.
- Export Excel usuarios por area/cargo.
- KPI mensual de movimientos.

*Ultima actualizacion: 2026-05-05 · Etapa 4A completada en repo*

---

## ACTUALIZACION 2026-05-05 — 4B

---

### 2026-05-10 — Etapa 6A: Base tecnica passwords

**Cambios aplicados:**
- App `passwords` creada con modelos `Vault` y `Credencial` + migracion inicial.
- Rutas activadas en `sysadmin/urls.py` y sidebar visible solo para admin.
- Vista base `passwords/index.html` con listado inicial de vaults.

### 2026-05-10 — Etapa 6B: CRUD + UI passwords

**Cambios aplicados:**
- CRUD de vaults y credenciales (crear/editar/eliminar) con permisos admin.
- Vistas y templates: lista de vaults, lista de credenciales, formularios y confirmaciones.
- Filtros simples por texto/estado en credenciales.

### 2026-05-10 — Etapa 6C: Seguridad + cifrado

**Cambios aplicados:**
- Cifrado de secretos con `cryptography` (Fernet) y utilitario `passwords/crypto.py`.
- Hash de acceso por vault con `argon2` + flag `acceso_requerido`.
- Formulario de vault permite definir codigo de acceso; secretos no se muestran, solo se actualizan si se reescriben.
- Vista para desbloquear y mostrar secreto desde la lista de credenciales.
- Setting `PASSWORDS_ENCRYPTION_KEY` desde `.env` (fallback a `SECRET_KEY`).

### 2026-05-10 — Etapa 6D: Export + logs

**Cambios aplicados:**
- Modelo `AccesoLog` para auditoria de acciones (vault/credencial/usuario).
- Export Excel de credenciales (sin secretos) por vault.
- Vista de logs con filtros por accion y busqueda.

---

## HISTORIAL ORDENADO POR FECHA (RESUMEN)

### 2026-05-04
- Etapa 3 (3A–3F): inventario completo, templates 3D/3E, patches 3F documentados.
- Foundation reconstruida (Docker + Django base + accounts/core + base.html).

### 2026-05-05
- Reports 4A/4B: tablero, PDF/Excel y costos.

### 2026-05-06
- Mantenimiento: CRUD planes/ordenes/repuestos + acciones.

### 2026-05-10
- Passwords 6A–6D: app base, CRUD, cifrado y logs/export.
- `entrypoint.sh` + `.gitignore` agregados; Dockerfile actualizado para entrypoint.

- Reportes ampliados con costos y amortizacion simple (vida util 36 meses).
- KPI mensual de movimientos (ultimos 12 meses).
- Export Excel usuarios (resumen por area/cargo + listado) y costos.

## DETALLE ETAPA 4B (reports)

**Archivos actualizados:**
- `backend/reports/views.py` — KPI mensual, costos/amortizacion, exports nuevos.
- `backend/reports/urls.py` — rutas /usuarios/excel y /costos/excel.
- `backend/reports/templates/reports/index.html` — seccion costos + KPI mensual + botones export.

**Rutas nuevas:**
- `/reports/usuarios/excel/`
- `/reports/costos/excel/`

**Notas tecnicas:**
- Amortizacion lineal por meses desde fecha_compra.
- Top 8 activos por valor actual estimado en tablero.
- Sin migraciones nuevas.

*Ultima actualizacion: 2026-05-05 · Etapa 4B completada en repo*

---

## ACTUALIZACION 2026-05-05

- Etapa 4 (reports) avanzada a tablero funcional con exportables.
- Reportes ahora incluyen resumen de inventario por estado/tipo, usuarios por area y movimientos en rango.
- Exportables disponibles: PDF inventario y Excel inventario/movimientos.
- Filtros por rango de fechas para movimientos con default 30 dias.

## ESTADO ACTUALIZADO

| Etapa | Modulo                        | Estado                                             |
| ----- | ----------------------------- | -------------------------------------------------- |
| 0     | Fundacion Docker+Django+Nginx | ✅ COMPLETA                                         |
| 1     | accounts — Login/auth/sesion  | ✅ COMPLETA                                         |
| 2     | usuarios — BD personas        | ✅ COMPLETA                                         |
| 3     | inventario — Activos          | ✅ INTEGRADO EN REPO · pendiente deploy en servidor |
| 4     | reports                       | 🟡 TABLERO BASE + EXPORTS (PDF/Excel)               |
| 5     | mantenimiento                 | ⏳                                                  |
| 6     | passwords                     | ⏳                                                  |
| 7     | yule (OCS)                    | ⏳                                                  |

## DETALLE ETAPA 4 (reports) — 4A

**Archivos actualizados:**
- `backend/reports/views.py` — contexto de reportes, filtros de rango, export PDF/Excel.
- `backend/reports/urls.py` — rutas de export: inventario PDF/Excel, movimientos Excel.
- `backend/reports/templates/reports/index.html` — tablero con tarjetas, tablas y filtros.

**Archivos creados:**
- `backend/reports/templates/reports/inventario_pdf.html` — plantilla PDF WeasyPrint para resumen.

**Rutas nuevas:**
- `/reports/inventario/pdf/` → PDF resumen inventario
- `/reports/inventario/excel/` → Excel resumen + listado de activos
- `/reports/movimientos/excel/` → Excel movimientos por rango

**Notas tecnicas:**
- No hay migraciones nuevas.
- Default de rango: ultimos 30 dias.
- Export Excel usa openpyxl (incluido en requirements).

**Pendiente Etapa 4 (4B sugerido):**
- Reporte de costos (valor_compra) y amortizacion basica.
- Export Excel de usuarios por area/cargo.
- Vista de KPIs mensuales (movimientos por mes).

*Ultima actualizacion: 2026-05-05 · Etapa 4A lista en repo*

---

## ETAPA 5 — MANTENIMIENTO: PLAN DE FRAGMENTACION

El modulo mantenimiento se divide en **5 sub-etapas**:

```
5A → Models + Migration
5B → Forms + Views CRUD
5C → Templates lista + detalle + form
5D → Programacion preventiva + alertas
5E → Integracion dashboard + reports
```

### SUB-ETAPA 5A — Models + Migration

**Archivos a crear:**
```
backend/mantenimiento/__init__.py
backend/mantenimiento/apps.py
backend/mantenimiento/models.py
backend/mantenimiento/admin.py
backend/mantenimiento/migrations/__init__.py
backend/mantenimiento/migrations/0001_initial.py
```

**Modelos requeridos (propuesta):**

`PlanMantenimiento`
- activo (FK inventario.Activo)
- tipo (preventivo/correctivo)
- frecuencia_dias (int)
- fecha_inicio, proxima_ejecucion
- estado (activo/pausado)
- responsable (CharField)
- observaciones
- fecha_creacion, fecha_actualizacion

`OrdenMantenimiento`
- plan (FK null) + activo (FK)
- tipo (preventivo/correctivo)
- estado (abierta/en_proceso/cerrada/cancelada)
- prioridad (baja/media/alta)
- fecha_apertura, fecha_cierre
- tecnico_asignado
- descripcion, diagnostico, acciones, costo_estimado, costo_real
- fecha_creacion, fecha_actualizacion

`Repuesto`
- nombre, referencia, cantidad, costo_unitario
- orden (FK OrdenMantenimiento)

### SUB-ETAPA 5B — Forms + Views CRUD

**Archivos a crear/modificar:**
```
backend/mantenimiento/forms.py
backend/mantenimiento/views.py
backend/mantenimiento/urls.py
```

**Vistas base:**
- lista_planes, detalle_plan, crear_plan, editar_plan, toggle_plan
- lista_ordenes, detalle_orden, crear_orden, editar_orden, cerrar_orden

### SUB-ETAPA 5C — Templates

**Archivos a crear:**
```
backend/mantenimiento/templates/mantenimiento/lista_planes.html
backend/mantenimiento/templates/mantenimiento/detalle_plan.html
backend/mantenimiento/templates/mantenimiento/lista_ordenes.html
backend/mantenimiento/templates/mantenimiento/detalle_orden.html
backend/mantenimiento/templates/mantenimiento/form_plan.html
backend/mantenimiento/templates/mantenimiento/form_orden.html
backend/mantenimiento/templates/mantenimiento/partials/tabla_planes.html
backend/mantenimiento/templates/mantenimiento/partials/tabla_ordenes.html
```

### SUB-ETAPA 5D — Programacion preventiva + alertas

**Objetivo:**
- Recalcular `proxima_ejecucion` al cerrar orden preventiva.
- Alertas visuales en listas: atrasadas, proximas (7 dias).

### SUB-ETAPA 5E — Integracion dashboard + reports

**Objetivo:**
- Contadores en dashboard (ordenes abiertas, atrasadas).
- Export Excel de ordenes por rango.

*Plan agregado: 2026-05-05 · Etapa 5 definida en sub-etapas*

---

## ACTUALIZACION 2026-05-05 — 5A

- App `mantenimiento` creada con modelos base y migracion inicial.
- Modelos: PlanMantenimiento, OrdenMantenimiento, Repuesto.
- Admin registrado para gestion inicial.

**Archivos creados:**
- `backend/mantenimiento/__init__.py`
- `backend/mantenimiento/apps.py`
- `backend/mantenimiento/models.py`
- `backend/mantenimiento/admin.py`
- `backend/mantenimiento/migrations/0001_initial.py`

**Notas tecnicas:**
- FK a `inventario.Activo` con `PROTECT`.
- Fechas y costos listos para CRUD en 5B.
- Sin integracion en settings/urls aun (se hara en 5E).

*Ultima actualizacion: 2026-05-05 · Etapa 5A completada en repo*

---

## ACTUALIZACION 2026-05-05 — 5B

- CRUD backend para mantenimiento (planes y ordenes) creado.
- App `mantenimiento` activada en settings y rutas publicadas.
- Intento de migracion ejecutado, pero el contenedor `sysadmin_django` no estaba disponible.

**Archivos creados:**
- `backend/mantenimiento/forms.py`
- `backend/mantenimiento/views.py`
- `backend/mantenimiento/urls.py`

**Archivos actualizados:**
- `backend/sysadmin/settings/base.py` — agregar `mantenimiento` a `INSTALLED_APPS`.
- `backend/sysadmin/urls.py` — ruta `/mantenimiento/`.

**Notas tecnicas:**
- Vistas incluyen filtros + HTMX partials para listas (planes y ordenes).
- `cerrar_orden` cierra orden y setea `fecha_cierre` si no existe.
- Validacion: si se selecciona plan, el activo debe coincidir.

**Comandos (fallaron por contenedor no existente):**
```bash
docker exec -it sysadmin_django python manage.py makemigrations mantenimiento
docker exec -it sysadmin_django python manage.py migrate
```

*Ultima actualizacion: 2026-05-05 · Etapa 5B backend completada en repo*


## ACTUALIZACION 2026-05-05 — Docker + migraciones

- Fix en Dockerfile backend: el build fallaba por `COPY ../requirements.txt` fuera del contexto.
- Se agrego `backend/requirements.txt` para el build local.
- Contenedores levantados y migraciones aplicadas.

**Archivos actualizados:**
- `backend/Dockerfile` — ahora copia `requirements.txt` desde el contexto.

**Archivos creados:**
- `backend/requirements.txt` — espejo del requirements raiz.

**Comandos ejecutados:**
docker compose up -d --build
docker exec -it sysadmin_django python manage.py makemigrations mantenimiento
docker exec -it sysadmin_django python manage.py migrate
```

- Templates completos para mantenimiento (planes y ordenes): listas, detalles y formularios.
- Listas con filtros HTMX + tarjetas de estado.
- Detalles con resumen + tablas de ordenes/repuestos.

**Archivos creados:**
- `backend/mantenimiento/templates/mantenimiento/lista_planes.html`
- `backend/mantenimiento/templates/mantenimiento/partials/tabla_planes.html`
- `backend/mantenimiento/templates/mantenimiento/detalle_plan.html`
- `backend/mantenimiento/templates/mantenimiento/form_plan.html`
- `backend/mantenimiento/templates/mantenimiento/lista_ordenes.html`
- `backend/mantenimiento/templates/mantenimiento/partials/tabla_ordenes.html`
- `backend/mantenimiento/templates/mantenimiento/detalle_orden.html`
- `backend/mantenimiento/templates/mantenimiento/form_orden.html`

**Notas tecnicas:**
- Vistas exponen choices para filtros (tipo/estado/prioridad).
- Breadcrumbs y estilos alineados al design system `--sa-*`.

*Ultima actualizacion: 2026-05-05 · Etapa 5C completada en repo*

---

## ACTUALIZACION 2026-05-05 — 5D

- Recalculo de `proxima_ejecucion` al cerrar orden preventiva.
- Alertas visuales en planes: atrasado (< hoy) y proximo (<= 7 dias).
- Check de Django OK tras cambios.

**Archivos actualizados:**
- `backend/mantenimiento/views.py` — logica de recalculo + contexto de alertas.
- `backend/mantenimiento/templates/mantenimiento/partials/tabla_planes.html` — badges atrasado/proximo.
- `backend/mantenimiento/templates/mantenimiento/detalle_plan.html` — badge de alerta en plan.

**Comandos ejecutados:**
```bash
docker exec -it sysadmin_django python manage.py check
```

*Ultima actualizacion: 2026-05-05 · Etapa 5D completada en repo*

---

## ACTUALIZACION 2026-05-05 — 5E

- Dashboard integra contadores de mantenimiento: ordenes abiertas y atrasadas.
- Reportes incluye export Excel de ordenes de mantenimiento por rango.

**Archivos actualizados:**
- `backend/core/views.py` — agrega contadores de mantenimiento.
- `backend/core/templates/core/dashboard.html` — tarjetas de ordenes abiertas/atrasadas.
- `backend/reports/views.py` — nuevo export `mantenimiento_excel`.
- `backend/reports/urls.py` — ruta `/reports/mantenimiento/excel/`.
- `backend/reports/templates/reports/index.html` — boton export mantenimiento.

*Ultima actualizacion: 2026-05-05 · Etapa 5E completada en repo*

---

## CRONOLOGIA COMPLETA (ORDENADA POR FECHA)

> Esta seccion resume todas las actualizaciones por fecha y mantiene el detalle original en sus secciones respectivas.

### 2026-05-04
- Etapa 3 (3A–3F) completa + patches documentados.
- Reconstruccion de entorno local y base Docker/Django.

### 2026-05-05
- Reports 4A/4B: tablero + PDF/Excel + costos/KPI.
- Mantenimiento 5A–5E: modelos, CRUD, templates, alertas, dashboard y export.
- Docker + migraciones para mantenimiento.

### 2026-05-06
- Reports (PDF inventario/usuarios) y ajustes de mantenimiento (repuestos/acciones).

### 2026-05-10
- Passwords 6A–6D: app base, CRUD, cifrado, acceso, export y logs.
- `.gitignore` + `entrypoint.sh` y Dockerfile actualizado para entrypoint.

---

## ACTUALIZACION 2026-05-18 — CAMBIOS IMPORTANTES

- Finalización de la Etapa 7 (Yule OCS Integration).
- Estabilización del módulo de Passwords.
- Limpieza de contenedores Docker y optimización de volúmenes.
- Documentación de procedimientos de respaldo (backup) y recuperación.

**Archivos actualizados:**
- `backend/yule/views.py` - lógicas de sincronización con OCS.
- `backend/passwords/utils.py` - mejoras en el cifrado.
- `docker-compose.yml` - ajustes en límites de memoria.

---

## AUDITORIA DE SEGURIDAD 2026-07-22

Auditoría exhaustiva realizada el 2026-07-22. Se aplicaron **10 cambios seguros** sin riesgo de romper funcionalidad existente. **7 hallazgos quedan pendientes** por riesgo de regresión.

### Cambios aplicados (seguros)

**Fase 1 — Settings**
- `SECRET_KEY`: ahora se genera aleatorio si no existe en `.env` (con log crítico). No rompe nada porque el `.env` real ya tiene el valor.
- `SESSION_EXPIRE_AT_BROWSER_CLOSE = True` y `SESSION_COOKIE_AGE = 3600`: sesiones expiran al cerrar navegador y a 1 hora.
- `CSRF_TRUSTED_ORIGINS` ahora se puede configurar via `TRUSTED_ORIGINS` en `.env`. Defaults se mantienen.
- `PASSWORDS_ENCRYPTION_KEY`: warning si no está configurado (fallback sigue siendo SECRET_KEY).
- Configuración de logging de seguridad agregada (logger `security`).

**Fase 2 — Nginx**
- Headers de seguridad agregados a `nginx/nginx.conf`:
  - `X-Content-Type-Options: nosniff`
  - `X-Frame-Options: DENY`
  - `X-XSS-Protection: 1; mode=block`
  - `Referrer-Policy: strict-origin-when-cross-origin`

**Fase 3 — Rate limiting**
- Nuevo middleware `accounts/middleware.py` (`LoginRateLimitMiddleware`): limita a 5 intentos de login por minuto por IP. Sin dependencias externas. Agregado a `MIDDLEWARE` en settings.

**Fase 4 — Validación de archivos**
- `inventario/forms.py` (`SubirActaForm`): valida que el acta subida sea `.pdf`, `.jpg`, `.jpeg` o `.png`.
- `usuarios/forms.py` (`UsuarioForm`): valida que la foto sea `.jpg`, `.jpeg`, `.png`, `.gif` o `.webp`.

**Fase 5 — Mejoras menores**
- `yule/views.py` (`_mask_token`): tokens de 10 caracteres o menos ahora se enmascaran completamente (antes: 6).

### Preocupaciones pendientes (requieren evaluación de impacto)

Estos hallazgos **no se aplicaron** porque pueden romper funcionalidad existente. Se documentan aquí para revisión futura:

1. **Usuario no-root en Docker**: el `Dockerfile` actual ejecuta como root. Agregar `USER django-user` puede romper permisos en volúmenes montados (`./backend`, `static_volume` y el bind mount `./backend/media`). Requiere migración de permisos en el servidor (`chown -R 1000:1000 backend/media`).

2. **Content-Security-Policy (CSP)**: agregar CSP puede romper scripts inline y Bootstrap JS usados en templates. Requiere auditoría de todos los templates para ajustar nonces/policies.

3. **WeasyPrint `base_url=None`**: actualmente se usa `request.build_absolute_uri("/")` en `inventario/views.py:286` y `reports/views.py:202`. Cambiar a `None` puede romper la carga de imágenes/logo en PDFs generados.

4. **Validación MIME real con `python-magic`**: actualmente la validación es por extensión. Validar contenido real requiere agregar `python-magic` a `requirements.txt` (dependencia del sistema libmagic). No verificado en el entorno.

5. **Cambiar URL del admin (`/admin/`)**: cambiar a algo no obvio puede afectar accesos existentes y bookmarks de administradores.

6. **Reducir `client_max_body_size` en Nginx (de 50M)**: 50M puede ser excesivo, pero reducirlo puede romper uploads legítimos (actas escaneadas, fotos). Requiere definir tamaño máximo real necesario.

7. **Validación de `DEBUG` en producción**: actualmente `DEBUG` se lee de variable de entorno. Considerar solo permitir `DEBUG=True` cuando `ENVIRONMENT=development` explícitamente.

### Variables de entorno nuevas (opcionales)

Para aprovechar los cambios:
- `TRUSTED_ORIGINS`: lista separada por comas de origins CSRF de confianza para producción. Si no se define, se usan los defaults de desarrollo.
- `SECRET_KEY`: ya existía pero ahora su ausencia genera log crítico (en vez de usar valor inseguro).
- `PASSWORDS_ENCRYPTION_KEY`: ya existía pero ahora su ausencia genera warning (sigue funcionando con fallback).

*Auditoría completada 2026-07-22*

---

## AUDITORIA DE SEGURIDAD 2026-10-19

Ramas `fix/auditoria-2026-10-19` y `fix/auditoria-pendientes-2026-10-19` (merge en `master`). Tag de respaldo previo: `pre-auditoria-2026-10-19`.

- **Dependencias**: Django 5.2.18 LTS, gunicorn 23, WeasyPrint 70 (+ pydyf 0.13), psycopg2 2.9.13, openpyxl 3.1.5, django-htmx 1.23. Sin `python-decouple`. `django.utils.timezone.utc` ya no existe en Django 5 (`yule/sync.py` usa `datetime.timezone.utc`).
- **Vault**: `accounts.permisos.puede_ver_secretos` (superadmin/admin); 5 intentos fallidos del código → bloqueo 15 min (caché); `AccesoLog` registra `codigo_invalido` y `secreto_ilegible`. `passwords.crypto.build_fernet` usa `MultiFernet([clave propia, clave derivada de SECRET_KEY])`; `manage.py rotar_clave_vault [--dry-run]` re-cifra.
- **QR**: `Activo.qr_token` (UUID, migración `inventario.0010`). Ruta pública `inventario:qr_publico_token`; `inventario:qr_publico` (por id) exige login.
- **Actas**: `generar_acta_pdf` solo persiste el PDF con permiso de escritura (`accounts.permisos.tiene_permiso`).
- **Documentos**: `DocumentoForm.clean_archivo` con `EXTENSIONES_DOCUMENTO` y 50 MB.
- **Excel**: todos los exportes guardan con `core.utils.guardar_excel` (sin fórmulas).
- **Campana**: `notificaciones.views.cantidad` regenera como mucho cada 5 min por usuario.
- **Settings**: `base.py` sin SECRET_KEY aleatoria ni DATABASES por defecto; `production.py` exige `SECRET_KEY` y `TRUSTED_ORIGINS`.
- **Docker**: imagen sin `build-essential`, usuario `app`, código dentro de la imagen (sin `./backend:/app`), `ENTRYPOINT ["bash", "/app/entrypoint.sh"]`, `.gitattributes` fuerza LF. `media/` y `app_static_volume` pertenecen a UID 1000. Desplegar: `GUIA_DEPLOY_PASO_A_PASO.md` §8b.
- **Estructura**: `inventario/views/` (activos, movimientos, qr, catalogo, excel); `reports/{views,datos,excel_estilo}.py`; `inventario/software_sync_flota.py` (antes `sync_software.py`). Para mockear en tests: `inventario.views.movimientos.encolar_email`.
- **nginx**: CSP mínima (`frame-ancestors`, `object-src`, `base-uri`, `form-action`); sin `X-XSS-Protection`.
- **CI**: `pip-audit` y `test-postgres` bloquean.
- **Servidor**: permisos 755/644, `.env` 600; contraseña root de MySQL de OCS rotada (solo en su `docker-compose.yml`).
- Tests: **465/465** (SQLite y PostgreSQL 15).

---

## MÓDULO DE CONFIGURACIÓN (rama `feat/modulo-configuracion`, 2026-10-29 → 2026-11)

Diseño: `docs/superpowers/specs/2026-10-29-configuracion-y-mesa-de-ayuda-design.md` (Fase A). Plan: `docs/superpowers/plans/2026-10-29-modulo-configuracion.md`. Ledger tarea por tarea, revisión final y auditoría de la deuda: `.superpowers/sdd/2026-10-29-modulo-configuracion/` (`progress.md`, `revision-final.md`, `auditoria-minores.md`).

> **Estado (2026-11-05)**: las **12 tareas hechas, fusionadas en `master` (PR #4) y desplegadas, con el cron de §7c ya reinstalado**. **1013 pruebas, 0 fallos** (6 omitidas en Windows; en el CI ninguna), `ruff` limpio, `makemigrations --check` sin cambios. Todo lo de abajo está confirmado contra el código, no contra el plan.

### Qué existe ahora

La configuración que antes eran constantes en código o variables del `.env` se cambia desde `/administracion/` y **surte efecto en la petición siguiente**, sin reiniciar el contenedor.

| Pieza                      | Dónde vive                                                                                                  | Qué hace                                                                                                                                                                                                                                                           |
| -------------------------- | ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Catálogo de módulos        | `administracion.Modulo` (migraciones `0005`, `0006`); lectura cacheada en `administracion/registro.py`      | Una fila por módulo (10): `clave`, `nombre`, `icono`, `url_nombre`, `orden`, `activo`, `es_esencial`. Licencias y Préstamos se siembran **apagados** a propósito.                                                                                                  |
| Matriz de permisos         | `administracion.Rol` y `PermisoRol` (`0007`, `0008`)                                                        | 4 roles × 10 módulos = **40 filas** sembradas por la migración `0008` desde una copia congelada de la matriz de fábrica (la migración no importa `PERMISOS_POR_ROL`).                                                                                              |
| Resolvedor único           | `accounts.permisos.nivel_permiso(rol, modulo)`                                                              | Único punto de lectura de permisos. Orden de reglas: módulo apagado → `ninguno` para todos; `superadmin` → `escritura` (hardcodeado, no sale de la tabla); si no, la celda de `PermisoRol`.                                                                        |
| 404 en módulos apagados    | `ModuloActivoMiddleware` (`process_view`)                                                                   | Toda URL de un módulo inactivo responde 404 **antes** de la vista, también a un superusuario. `APPS_SIEMPRE_ABIERTAS` (login, tablero, avisos, `admin`) no se filtran. Un anónimo que entra a un módulo apagado recibe 404, no redirección al login: es el diseño. |
| Menú y tablero desde datos | `administracion/context_processors.py` (`catalogo_modulos()`), `templates/base.html`, `core/dashboard.html` | El sidebar es un bucle sobre el catálogo filtrado por permiso. Las tarjetas del tablero van envueltas en `tiene_permiso`. El menú dice «Contraseñas» (nombre del catálogo) y **Yule (OCS) va justo debajo de Notificaciones**: confirmado por el usuario.          |
| Auditoría de configuración | `administracion/auditoria.py` (`auditar_cambios`), `administracion/services.py` (`registrar_auditoria`)     | Ningún secreto llega nunca a un `RegistroAuditoria`: los campos de secreto se registran como `(cambiada)`.                                                                                                                                                         |

**Pantallas** (paquete `administracion/views/`, portada en `/administracion/`):

- **Portada** (`views/inicio.py`): tarjetas de las cinco áreas. El enlace «Configuración» del menú apunta aquí (migración `0009`), ya no a la auditoría.
- **Módulos** (`/administracion/modulos/`): interruptor HTMX por fila (`toggle_modulo`, solo POST; un GET da 405). Los 4 esenciales salen `disabled` y la vista da 400 si se fuerza por POST. Audita con `registrar_auditoria`.
- **Roles y permisos** (`/administracion/roles/`): matriz de 10 × 3 roles editables, una celda por POST (`guardar_permiso`). La columna del superadministrador es texto fijo «Escritura (fijo)» y la vista la rechaza con 400 aunque se mande el POST a mano. Se pinta con `nivel_de` (lo **guardado**), no con `nivel_permiso` (lo efectivo), a propósito: así Licencias y Préstamos, apagados, se pueden dejar listos antes de encenderlos; el apagado se avisa con una insignia en la fila.
- **Seguridad** (`/administracion/seguridad/`, migración `0010`): `sesion_minutos` (def. 30), `intentos_antes_de_bloquear` (5), `horas_de_bloqueo` (1) y `longitud_minima_password` (10). Los defaults coinciden con los settings de antes. Mecanismos: `SesionConfigurableMiddleware` (hereda de `MiddlewareMixin`), `AXES_FAILURE_LIMIT` y `AXES_COOLOFF_TIME` ahora son **rutas con puntos** a `administracion.seguridad.limite_de_intentos` / `tiempo_de_bloqueo`, y `LongitudMinimaConfigurable` reemplaza al validador de longitud. Cada lectura tolera la base caída y cae a constantes de módulo (`INTENTOS_POR_DEFECTO`, `HORAS_DE_BLOQUEO_POR_DEFECTO`), para que una migración a medias no tumbe el login.
  - **`horas_de_bloqueo = 0` significa bloqueo que no caduca** (`BLOQUEO_SIN_CADUCIDAD`, 100 años), no «sin bloqueo». La vía de recuperación son los comandos de axes `axes_reset`, `axes_reset_username` y `axes_reset_ip_username`; el `help_text` del campo lo dice.
- **Correo** (`/administracion/correo/`, migración `0011`): servidor SMTP, contraseña, **remitente** (`correo_remitente`; `remitente_efectivo()` cae al usuario SMTP), botón «Probar envío» (`probar_correo`) y «Reintentar» la cola (`reintentar_correos`), ambos POST normales, no HTMX. **Los campos SMTP salieron del formulario de Empresa** (decisión R13): hay una sola puerta de escritura para la credencial. La pantalla de **Empresa** también audita ahora con `auditar_cambios` (antes guardaba sin renglón). La cola real de notificaciones ahora envía con `from_email=config.remitente_efectivo()` (antes salía como `webmaster@localhost`) y la conexión SMTP lleva `timeout=10`. Los errores del servidor se muestran con la contraseña tachada **antes** de recortar a 500 caracteres.
- **Datos** (`/administracion/datos/`, migraciones `0012`, `0014`): retención configurable (`retencion_dias` def. 365, mín. 30, máx. 3650; `retencion_media_dias` def. 30, mín. 7, máx. 3650) y simulación de limpieza (`simular_limpieza`, ejecuta `limpiar_historial --dry-run`). El comando sin argumentos lee la configuración; un argumento explícito sigue ganando. **Para que el cron semanal la use hay que reinstalar el cron en el host** (`GUIA_DEPLOY_PASO_A_PASO.md` §7c): es lo único de esta versión que un despliegue normal se salta, y sin él la pantalla es decorado. La limpieza incluye ahora `axes_accessattempt`, `axes_accessfailurelog` y `axes_accesslog`, que con el bloqueo sin caducidad ya no se purgaban solas (`AccessLog` nunca se purgó: crece una fila por inicio de sesión correcto).
  - **Si la retención no se puede leer, no se borra nada.** Hasta la Tarea 11B el comando caía a unos respaldos de 365 y 30 días y borraba con ellos; en una instalación con retención mayor eso borraba **más** de lo que el administrador eligió conservar, y es irreversible. Ahora termina sin tocar nada y escribe `NO SE BORRÓ NADA` por `stderr`, que es donde el cron recoge su log. Con `--dias` y `--media-dias` explícitos la base no hace falta y borra igual. **Va a propósito contra el instinto del resto del módulo**, donde se falla abierto para que la aplicación no se esconda: en una limpieza, fallar abierto significa destruir.
  - **Los cuatro campos de seguridad y los dos de retención tienen tope** (migraciones `0013` y `0014`), y los lectores los acotan además al leerlos (`administracion/seguridad.py`, `core/utils.acotado`). No es cinturón y tirantes de más: un `queryset.update()` se salta los validadores del modelo, y con un valor desbordado el login daba 500 por dos caminos distintos (`axes` al calcular el bloqueo y el formateo de la cookie de sesión en cada petición autenticada), mientras la retención desbordada reventaba el cron entero. La `0013` además **acota lo ya guardado** antes de los `AlterField`, porque un `AlterField` no revisa los datos y una fila fuera de rango sobreviviría al despliegue y daría 500 en tres pantallas.

**Qué se quedó en el `.env` y por qué**: `SECRET_KEY`, credenciales de PostgreSQL, `PASSWORDS_ENCRYPTION_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, los ajustes de HTTPS y `SOPORTE_REPORTE_PUBLICO_COOLDOWN_SEGUNDOS` (nginx es la autoridad ahí). Son lo que hace falta para llegar a la base de datos o protegerla: si estuvieran en la base, un error de configuración no tendría cómo corregirse. `SESSION_COOKIE_AGE` del `.env` queda solo como respaldo si no se puede leer la tabla.

### Las cinco propiedades que no se pueden romper

El plan las llama «foco de revisión». La revisión final (`revision-final.md`) las verificó con archivo y línea; cualquier cambio futuro en esta zona debe conservarlas.

1. **Candado sin llave.** Ni desactivar `administracion` ni quitarle escritura al superadministrador pueden dejar la configuración inalcanzable desde la web. Mitad del superadmin: `nivel_permiso` lo concede sin mirar la tabla, así que ni `update()` ni SQL lo degradan. Mitad del módulo: `modulos_activos()` y `catalogo_modulos()` devuelven `activos | MODULOS_ESENCIALES`, una **constante de código** (`accounts/permisos.py`), no la columna `es_esencial`; además `Modulo.save()`/`delete()` y `PermisoRol.clean()` lo impiden por instancia, y un `update()` directo ya no apaga nada (commit `c0fd855`, `c4d4f64`). `/admin/` no registra `Modulo`, `Rol` ni `PermisoRol`.
2. **Tablas de configuración vacías.** Base nueva, `migrate` a medias o caché frío no tumban el login: `modulos_activos()` falla **abierto** (todo activo, con traza en el log) y `catalogo_modulos()` falla **cerrado** (menú vacío). La asimetría es deliberada: no igualarlas.
3. **Un rol que ya no existe** resuelve a `ninguno` y no revienta; `choices` llamable de `CustomUser.rol` no revienta `migrate` sobre una base sin la tabla.
4. **El 404 que se come el login.** Con los 10 módulos apagados, login, tablero y avisos siguen en 200.
5. **La contraseña SMTP.** Guardar el formulario con el campo vacío conserva la guardada, y ningún `RegistroAuditoria` ni ningún mensaje en pantalla contiene el valor.

### Decisiones que parecen errores y no lo son

No «arreglar» sin leer el motivo (todas en `revision-final.md` §d o en el ledger):

- El atajo `is_superuser` en `requiere_permiso`/`tiene_permiso` no respeta el apagado de módulos: el corte lo da el middleware con el 404, antes de llegar al decorador.
- `PERMISOS_POR_ROL` sigue existiendo: es el respaldo de `registro.py` cuando la tabla está vacía. La lista blanca de su vigilancia incluye ese archivo y las pruebas de roles; **las migraciones ya no están exentas** (la `0008` congela literales).
- La matriz se pinta con `nivel_de` y no con `nivel_permiso` (arriba).
- `queryset.update()` y `bulk_create` se saltan `clean()` en `PermisoRol`: es Django. La red real es `nivel_permiso`. Cerrar esa puerta pediría un `CheckConstraint` con migración.
- Tres conteos de `test_roles.py` (4 roles, 10 módulos, «Escritura (fijo)» ×10) se rompen a propósito si alguien siembra un rol o módulo sin mirar la matriz.
- No existe `forms_modulos.py` (el plan lo listaba): el interruptor es un POST suelto.
- `AXES_COOLOFF_TIME` es una ruta con puntos y por eso **siempre es verdadera**: el mensaje de bloqueo dice «temporalmente bloqueada» incluso con 0 horas. Mitigado solo por el `help_text`; arreglarlo pide un `AXES_LOCKOUT_CALLABLE` propio.
- Sin CSRF global en `base.html`: cada pantalla HTMX trae su `hx-headers` (la matriz lo pone una vez en la `<table>` y las celdas lo heredan).

### Lecciones del proceso que costaron caro

- **Un middleware de estilo nuevo no llama `process_request`.** El de sesión existía, estaba registrado y no corría; solo lo cazó una prueba que mira el efecto (`1800 != 300`). Ahora hereda de `MiddlewareMixin`.
- **`cool_off = None` en axes tumba el login de todos**, no bloquea una cuenta: las guardas de axes miran el *setting* (que aquí es un `str`), no el valor devuelto. Por eso el 0 se resuelve a `BLOQUEO_SIN_CADUCIDAD`.
- **`requiere_permiso` devolvía 302 y HTMX lo seguía**, metiendo el login o el tablero completo dentro de una celda. Desde el commit `3c23f43` responde **403** si la petición es de HTMX (también la anónima: `login_required` envuelve por dentro de esa decisión) y `sysadmin.js` tiene un manejador global de `htmx:responseError` que restaura el valor del control y avisa en pantalla.
- **Mensajes de error sin color en toda la aplicación**: `base.html` pintaba `alert-{{ message.tags }}` y la etiqueta de Django para ERROR es `error`, que no existe en Bootstrap 5 (es `alert-danger`). El plan lo mete en la Tarea 11 (una línea, `MESSAGE_TAGS`); **verificar que quedó** (`grep MESSAGE_TAGS backend/sysadmin/settings/`).
- **El ledger se equivocó dos veces sobre la caché** (ver `GUIA_DEPLOY_PASO_A_PASO.md` §7d) y R11 de la Tarea 9 habría tumbado el login. Regla: lo que suena plausible se verifica en el código instalado, no se deduce.

### Deuda conocida que queda

Ordenada de más a menos probable de morder. Todo lo de abajo es deliberado y está razonado en `auditoria-minores.md` y `revision-final.md`; nada concede acceso a quien no lo tiene.

| Deuda                                                                                         | Detalle y por qué se dejó                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| --------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **`ROLES_VER_SECRETOS` fijo en código** (`accounts/permisos.py`)                              | La matriz **no** controla quién ve secretos en claro: subir `passwords` a «escritura» para un rol le deja administrar credenciales pero no revelarlas; eso solo lo tienen `superadmin` y `admin` (`puede_ver_secretos`). Falla cerrado. Fuera de la spec.                                                                                                                                                                                                                                       |
| **No hay pantalla ni `/admin/` para crear o borrar roles**                                    | Un rol nuevo solo se crea por shell y nace con todo en «ninguno» (fail-closed). No hay camino de usuario que lo dispare. Un rol nuevo exige tocar `test_roles.py` (los conteos de arriba).                                                                                                                                                                                                                                                                                                      |
| **`/admin/` no audita la configuración**                                                      | `ConfiguracionSistema` está en `admin.py` con `exclude` (no lista blanca): los campos de seguridad y retención nuevos aparecen allí y **ese camino no deja renglón de auditoría**. Es también la vía de recuperación si alguien se bloquea con una configuración mala.                                                                                                                                                                                                                          |
| **Auditoría escrita después del `save()` y sin transacción**                                  | Patrón de todo el repo. Si `registrar_auditoria` fallara, el cambio quedaría sin renglón. Envolverlo obligaría a `transaction.on_commit` y a `captureOnCommitCallbacks` en todas las pruebas. Si algún día una pantalla de configuración guarda dentro de `atomic()`, la invalidación de caché por `post_save` pasa a `on_commit`.                                                                                                                                                              |
| **`accounts/migrations/0004` depende de `accounts.permisos.administracion_roles_choices`**    | No mover ni renombrar esa función sin editar la migración.                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **Logs de respaldo (fail-open)**                                                              | Salen por el `lastResort` de Python: sin marca de tiempo ni nombre de logger (`LOGGING` solo configura el logger `security`), y repiten un traceback por lectura mientras la tabla esté ilegible (el menú lee ~20 veces por página). Solo ocurre con la tabla inexistente (migración a medias, segundos): con la base caída ni se llega al menú porque las sesiones están en base. Arreglo barato si molesta: un logger `administracion` con el handler `console` y cachear el respaldo 5–10 s. |
| **`except DatabaseError` sin savepoint** (`registro.py`)                                      | En PostgreSQL, una consulta fallida dentro de un `atomic()` aborta la transacción. El camino existe (`notificaciones.services._crear` → `_puede_ver` → `nivel_permiso` corre dentro de los movimientos de inventario con `atomic()`), pero solo se dispara con la tabla ilegible.                                                                                                                                                                                                               |
| **Portada: «N de M activos» cuenta por la columna** (`views/inicio.py`)                       | Si alguien deja un esencial con `activo=False` por SQL, la portada dice que está apagado mientras el resolvedor y el menú lo tratan como activo. Cosmético. Pendiente de la Tarea 12: `CheckConstraint` (con migración) que impida que esa fila exista.                                                                                                                                                                                                                                         |
| **Hay un system check, no un constraint**                                                     | `sysadmin.W002` (`core/checks.py`) avisa si una clave de `MODULOS` no tiene fila en `Modulo`; `test_la_migracion_siembra_los_diez_modulos` lo cubre en CI. Un módulo nuevo necesita su fila en `Modulo`, su entrada en `APP_A_MODULO` y sus filas en `PermisoRol` (migración de datos, con literales congelados).                                                                                                                                                                               |
| **`test_cada_app_del_urlconf_mapea_a_un_modulo_conocido` no mira el urlconf**                 | Recorre el diccionario, no los `app_name` reales: una app nueva entra sin filtro de módulos y ninguna prueba se queja. Se verificó a mano que hoy la cobertura es completa.                                                                                                                                                                                                                                                                                                                     |
| **`media_protegido` no pasa por el middleware**                                               | No tiene `app_name`, así que un superusuario puede seguir bajando archivos de un módulo apagado. El apagado es disponibilidad, no frontera de seguridad.                                                                                                                                                                                                                                                                                                                                        |
| **El atajo `is_superuser` no está en el template tag ni en el menú**                          | Una cuenta de `createsuperuser` nace con `rol="tecnico"`: ve el menú de un técnico pero entra a todo. Preexistente; ahora todo el menú depende de ese camino.                                                                                                                                                                                                                                                                                                                                   |
| **El literal `"superadmin"` sobrevive en `views/cuentas.py` y `partials/tabla_cuentas.html`** | `ROL_SUPERADMIN` debía unificarlos y quedaron fuera. Preexistente.                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **`_matriz_permisos()` devuelve `PERMISOS_POR_ROL` por referencia**                           | Hoy nadie lo muta; una mutación accidental envenenaría el respaldo del proceso entero. Una copia por rol o `MappingProxyType` lo cierra.                                                                                                                                                                                                                                                                                                                                                        |
| **Un solo `ConfiguracionSistema` se lee en vivo**                                             | No se cachea (R12): una consulta extra por petición autenticada en `SesionConfigurableMiddleware`. Aceptado porque `SESSION_SAVE_EVERY_REQUEST=True` ya escribe la sesión en cada petición.                                                                                                                                                                                                                                                                                                     |
| **Ruta `roles/<str:rol>/<str:modulo>/`**                                                      | Captura dos segmentos cualesquiera bajo `roles/`: cualquier ruta nueva de dos segmentos va **antes**.                                                                                                                                                                                                                                                                                                                                                                                           |
| **Dos pruebas de `test_modulos.py` son frágiles**                                             | Una cuenta la subcadena `"disabled"` en la página entera y exige 4 (un `disabled` nuevo en `base.html` la rompe); otra no afirma el código del técnico (hoy 302).                                                                                                                                                                                                                                                                                                                               |
| **`"reportes": "reportes"` en `APP_A_MODULO`**                                                | No es un `app_name` real (el real es `reports`). Muerto e inofensivo.                                                                                                                                                                                                                                                                                                                                                                                                                           |

Cerrado y por tanto **no es deuda**: el 400/302 invisible de HTMX (`3c23f43`), el candado del módulo esencial por `update()` (`c0fd855`, `c4d4f64`), la contraseña SMTP en dos pantallas, el remitente que nunca llegaba a la cola real, la validación de `Rol`/`PermisoRol` al guardar y la matriz de fábrica congelada en la migración.

### Despliegue de v1.14 — hecho el 2026-11-05

| Qué                   | Dato                                                                                                                                                                                                                                                                                                                                                                         |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Commit en `master`    | `9a5bfc3` (merge del PR #4) + `d783f8c` (arreglo de pruebas, sin código de la app)                                                                                                                                                                                                                                                                                           |
| Backup previo         | `backups/2026-11-05-0722/db.dump` (191 621 bytes)                                                                                                                                                                                                                                                                                                                            |
| Migraciones aplicadas | `administracion` `0005`–`0014`, `accounts` `0004` (las aplicó el `entrypoint.sh` al arrancar)                                                                                                                                                                                                                                                                                |
| Siembra verificada    | `10 4 40` · activos los 8, `licencias` y `prestamos` apagados a propósito                                                                                                                                                                                                                                                                                                    |
| Verificación          | humo con el test client dentro del contenedor (portada, las 5 pantallas de configuración y las 8 URL del catálogo resueltas por `reverse`, más 404 en los dos módulos apagados), `curl -sk` al 6060, 0 *tracebacks* y 0 respuestas 5xx en el log, `nginx -t` correcto, y **363 pruebas de `administracion`+`accounts`+`core` dentro del contenedor de producción, 0 fallos** |
| Cron de §7c           | **reinstalado el 2026-11-05 08:10**: `/etc/cron.d/sysadmin-limpiar-historial` ya corre `limpiar_historial` **sin** `--dias` ni `--media-dias`, root:root 0644, y `journalctl -u cron` registró `(*system*sysadmin-limpiar-historial) RELOAD` a las 08:11                                                                                                                     |
| Pendiente             | las 4 verificaciones manuales de abajo (piden interfaz y un SMTP real)                                                                                                                                                                                                                                                                                                       |

Tres cosas que el despliegue dejó aprendidas y conviene no repetir:

- **El `scp` tiene que ir por el alias `sysadmin-prod`**, no por `sistemas@192.168.1.250`: por el host directo pide contraseña y falla con *publickey*. La llave está en el alias.
- **`git archive` no borra lo que git renombró.** Esta versión convirtió `administracion/views.py` en el paquete `views/`, así que hubo que borrar el `views.py` viejo del host a mano después del `tar xzf`. Comprobar siempre con `git diff --diff-filter=RD --name-status <desplegado>..master`.
- Correr la suite dentro del contenedor destapó **3 errores que ni el CI ni la suite local podían ver**, porque `MEDIA_ACCEL_REDIRECT` es `False` en `base.py` y `True` en `production.py` y `MediaProtegidoTests` la heredaba del entorno (arreglado en `d783f8c`). Es un argumento para seguir corriendo la suite en el contenedor como parte de la verificación: es el único sitio donde la suite ve los settings de producción.

### Parche del mismo día (`8a88b46`, 2026-11-05 16:50) — `limpiar_historial` borraba archivos referenciados de `media`

- **Incidente (2026-11-01 04:00)**: la corrida semanal de `limpiar_historial` reportó `Archivos huérfanos de media: 179`. Aunque la mayoría eran archivos de prueba de 8–9 bytes de septiembre (`test_*.txt`, `manual_*.pdf`), también borró los PDF reales de `documentos.Documento` (`RECUPERACION-SERVIDOR-REDHOS-192.168.1.250.pdf`, `Manual_recuperacion_archivos_veam.pdf`, `MANUAL_PARA_RESTAURAR_BASE_DE_DATOS.pdf`, `Actualizacion_version_de_DMS.pdf` y `ActivationCodes_*.txt`).
- **Causa raíz**: `Command._limpiar_media_huerfana()` en `backend/core/management/commands/limpiar_historial.py` tenía una lista fija escrita a mano (`[Activo, Movimiento, ActaAsignacion]`) que solo cubría 3 de los 8 campos `FileField`/`ImageField` del proyecto (dejaba fuera `Documento.archivo`, `Usuario.foto`, `OrdenMantenimiento.foto`, `OrdenMantenimiento.acta_firmada` y `FotoMantenimiento.foto`). No se había notado antes porque el corte de `media` son 30 días y hasta el 25-oct todos los archivos tenían menos de 30 días.
- **Arreglo (`8a88b46`, desplegado con backup previo `backups/2026-11-05-1650/db.dump`)**:
  - `Command._modelos_con_archivos()` descubre dinámicamente todos los modelos de `apps.get_models()` que tengan algún `FileField` (`ImageField` hereda de `FileField`).
  - `Command._archivos_referenciados()` recolecta todas las rutas relativas referenciadas normalizando separadores (`\` → `/`).
  - `Command._limpiar_media_huerfana()` falla cerrado ante `django.db.Error` (incluye `DatabaseError` e `InterfaceError`): si la lectura de referencias falla, escribe por `stderr` que `"no se revisó el disco..."` y devuelve `None` sin borrar nada.
  - **4 pruebas nuevas** en `core.tests.LimpiarHistorialCommandTests` (`test_no_borra_el_archivo_de_un_documento`, `test_no_borra_la_foto_de_un_empleado`, `test_la_limpieza_mira_todos_los_modelos_con_archivos`, `test_si_no_se_pueden_leer_las_referencias_no_borra_nada`). Total suite: **1017 pruebas OK** (6 omitidas en Windows; 42/42 de `core` verificadas dentro del contenedor de producción).
- **Restauración de archivos en producción**:
  - Desde el snapshot de `restic` `b3f81371` (`2026-10-31 02:33`, anterior al barrido del 1-nov) se extrajo únicamente `/opt/sysadmin/app/backend/media` a `/tmp/media-restore`, se copiaron sin sobrescribir (`cp -rn`) los archivos a `/opt/sysadmin/app/backend/media/` y se eliminó `/tmp/media-restore`.
  - Quedaron restaurados en disco los 5 documentos de septiembre/octubre y las 2 actas firmadas (`doc01769020260925155811.pdf` y `doc01835820261001165616.pdf`). Nota: al copiar `documentos/2026/09/` con `cp -rn` también entraron los archivos huérfanos de prueba de 8–9 bytes (`test_*.txt`, `manual_*.pdf`) con `mtime` del 2026-11-05; **esa frase decía que el cron los purgaría al cumplir 30 días y era falsa**: el cron llevaba `--sin-media` desde el 5-nov y no barría nada, y desde el 2026-11-10 el barrido además solo informa. Ver la auditoría de abajo.

### Auditoría del 2026-11-10 — qué quedó mal de la semana anterior

Revisión del trabajo del 5-nov contra los respaldos, el árbol desplegado y la base. **Integridad: correcta.** Lo que apareció fue una secuela del incidente y un defecto de las pruebas.

| Qué se comparó | Resultado |
| --- | --- |
| Los 426 archivos que el despliegue instala, `master` vs host | **426/426 iguales** (md5), 0 faltantes |
| Sobrantes en el host | 1: `backend/db.sqlite3`, inerte del 14-oct (no entra en la imagen, `.dockerignore` lo excluye; producción usa PostgreSQL) |
| Esquema de la base vs `backups/2026-11-05-1650/db.dump` | **47 tablas y 448 columnas idénticas**, nada añadido ni perdido |
| Filas vs ese respaldo | Ninguna tabla perdió filas salvo `django_session` (−4), explicado por el log del cron del 8-nov («Sesiones vencidas: 3») más expiración normal. El resto solo creció: auditoría +6, accesos +5, asignaciones/actas/movimientos +7 cada una |
| Referencias de archivo vs disco | **48 de 48 presentes, 0 referencias rotas**: la restauración del 5-nov quedó completa |
| Corrida del cron del 8-nov | Respetó el `--sin-media`: «Archivos huérfanos de media: no revisado». Sin pérdida nueva |

**Hallazgo 1 — la suite escribía en el `media` de la instalación.** En `media` de producción había **94 archivos sin referenciar**: 87 son basura de las pruebas (**15 de 8 bytes** = `b"%PDF-1.4"` y **72 de 9 bytes** = `b"contenido"`, los literales de `documentos/tests.py:27` y `:58`), una copia por cada ejecución de la suite. `documentos/tests.py`, `mantenimiento/tests.py` y `mantenimiento/test_robustez.py` suben archivos reales sin redefinir `MEDIA_ROOT`. No es un detalle de desarrollo: la receta de verificación de §8b manda correr la suite **dentro del contenedor de producción**, así que el propio paso de verificación ensuciaba los datos que iba a verificar.

Arreglado con un `TEST_RUNNER` (`backend/core/test_runner.py` + `TEST_RUNNER` en `settings/base.py`) que le da a toda la suite un `MEDIA_ROOT` temporal y lo borra al terminar, vigilado por `core.tests.AislamientoDeLaSuiteTests`. **No** se hizo con un `override_settings` por prueba: es la misma disciplina a mano que falló con la lista de modelos, y tres archivos ya se la habían olvidado.

**Hallazgo 2 — los otros 7 no eran basura, y por eso el barrido cambió de comportamiento.** Los 7 restantes son **actas firmadas escaneadas reales** sin fila que las referencie: `Joan Sebastian Diaz.pdf`, `doc00054920260413141601.pdf` (2,9 MB), `doc15953020251023083935_004.pdf`, `doc16761720260106161238.pdf` y `doc16761820260106161403_001..003.pdf`. ~3,7 MB. Para el barrido son huérfanas por definición, y el plan de «dejar que el cron las purgue» las habría destruido en diciembre.

El problema de fondo: **«sin referencia» no significa «sin valor»**. Un acta firmada cuya fila se borró sigue siendo un documento legal. Así que `_limpiar_media_huerfana()` **ahora informa y no borra**: lista los huérfanos y termina con «no se borraron». Borrar exige `--borrar-media-huerfana` a mano, mirando antes la lista. Es la tercera vez que en este módulo se elige la misma asimetría: recuperar disco no compensa destruir lo irreemplazable.

Con eso el `--sin-media` del cron dejó de ser necesario —el barrido ya no borra— y **se quitó al desplegar** (2026-11-10 09:56, con `RELOAD` confirmado en `journalctl -u cron`). La línea del host vuelve a coincidir con la que genera `deploy/instalar_cron_limpieza.sh`; antes divergían y la diferencia era invisible: una reinstalación del cron habría reactivado el borrado en silencio.

**Hallazgo 3 — y lo encontró la propia verificación, ya desplegado v1.14.1.** Al correr la suite dentro del contenedor de producción (ahora que es inofensivo) salió **1 error que ni el local ni el CI pueden ver**: `mantenimiento/test_acta_firmada.py:87` leía `r.streaming_content`, y con `MEDIA_ACCEL_REDIRECT=True` —que es lo que vale en `production.py`— `media_protegido` devuelve un `HttpResponse` vacío con `X-Accel-Redirect`, porque el archivo lo sirve nginx. **Preexistente y solo de pruebas**: producción sirve ese archivo bien.

Es **la segunda vez** que muerde el mismo mecanismo: el 5-nov fue `core.tests.MediaProtegidoTests` y se parcheó prueba por prueba; esta vez demostró que eso no escala. No se vio el 5-nov porque entonces la verificación corrió `administracion accounts core`, sin `mantenimiento`.

Arreglado en el mismo sitio que el `MEDIA_ROOT`: el runner **también fija `MEDIA_ACCEL_REDIRECT = False`** para toda la suite, así que ninguna prueba puede volver a depender del valor del entorno. La que quiere el camino de nginx lo pide explícitamente (`test_x_accel_redirect_en_produccion`). El aislamiento vive en `_aislar_settings()` / `_restaurar_settings()`, separados del setup de Django para poder probarlos sin montar el entorno entero.

**Lección para la receta de verificación**: correr la suite en el contenedor **con todas las etiquetas**, no solo las del módulo tocado. Dos defectos de esta clase aparecieron ahí y ninguno de los dos podía verse en Windows ni en el CI.

**Pendiente, decisión del usuario**: borrar los 87 archivos de 8 y 9 bytes de `media/documentos/2026/09/` (pesan ~700 bytes entre todos, están probados como basura de pruebas). No se tocaron por iniciativa propia.

**No se corrigió a propósito**: el commit `47a9135` tiene el mensaje en inglés, contra la convención; ya está pusheado y reescribir historia es peor que el problema. Se verificó que solo cambia el formato de las tablas del handoff: comparado sin las filas separadoras, el contenido es idéntico.

### El paso que un despliegue normal se salta

Receta general en `GUIA_DEPLOY_PASO_A_PASO.md` §8b (`git archive` con LF → `docker compose build` → `up -d` → `migrate`), con respaldo `.dump` fechado antes. Lo propio de esta versión:

1. **Diez migraciones de `administracion`** (`0005`–`0014`, incluidas las de datos que siembran el catálogo y la matriz) **y una de `accounts`** (`0004`, las opciones del campo `rol`; no mover ni renombrar `accounts.permisos.administracion_roles_choices`, que esa migración importa). Producción venía en `administracion 0004` y `accounts 0003`. Después del `migrate`, confirmar la siembra en el contenedor:

   ```bash
   docker exec sysadmin_django python manage.py shell -c "
   from administracion.models import Modulo, Rol, PermisoRol
   print(Modulo.objects.count(), Rol.objects.count(), PermisoRol.objects.count())"
   ```
   Esperado: `10 4 40`. Si sale distinto, **parar**: el menú y los permisos salen de esas filas.

2. **Reinstalar el cron de limpieza en el host** (§7c). Es lo único que un despliegue normal no toca: el archivo vive en `/etc/cron.d/sysadmin-limpiar-historial`, fuera del contenedor, y el viejo sigue pasando `--dias 365 --media-dias 30`, así que la pantalla de retención quedaría de decorado y nadie se enteraría.

   ```bash
   sudo bash /opt/sysadmin/app/deploy/instalar_cron_limpieza.sh
   sudo cat /etc/cron.d/sysadmin-limpiar-historial   # sin --dias ni --media-dias
   sudo journalctl -u cron --since "-2 min" | grep RELOAD   # cron releyo el archivo
   ```

   `systemctl reload cron` **no existe en este servidor** (*Job type reload is not applicable*); el que sirve es `service cron reload`, y ni ese hace falta: cron relee `/etc/cron.d` por su cuenta.

3. **Nada de nginx**: esta versión no toca `nginx/nginx.conf`.

4. Lo que ninguna prueba cubre y hay que mirar a mano una vez, ya en producción: apagar **Soporte** y ver que desaparece del menú y que su URL da 404; volver a encenderlo y ver que regresa con sus tickets; poner `sesion_minutos` en 1, esperar y confirmar que vuelve a pedir login; y **probar el correo contra el SMTP real** desde `/administracion/correo/` y leer el resultado en pantalla.

---

## v1.13.1 (2026-10-28) — Robustez, acta dinámica y borrado en la bóveda

Tres despliegues el mismo día, todos con backup previo y sin migraciones. Los dos primeros con CI verde; el tercero solo llevó documentación.

| Orden | Commit en `master` | Qué llevó                                                                              | Backup previo (hora del servidor)         |
| ----- | ------------------ | -------------------------------------------------------------------------------------- | ----------------------------------------- |
| 1.º   | `6519f0e` (PR #2)  | 6 arreglos de robustez de mantenimiento                                                | `backups/2026-10-28-0722/db.dump` (191 K) |
| 2.º   | `c671972` (PR #3)  | Acta dinámica + 500 al borrar en la bóveda                                             | `backups/2026-10-28-1230/db.dump` (196 K) |
| 3.º   | `ba112a8`          | Documentación de v1.13.1 y el renombre de un test del acta (**cero código de la app**) | `backups/2026-10-28-1716/db.dump` (196 K) |

### Error 500 al borrar en la bóveda (lo que reportó el usuario)

- **Síntoma**: `GET /passwords/vaults/<id>/eliminar/` → 500 (visto en el log de nginx). El borrado en sí no fallaba: fallaba **mostrar la confirmación**. La página de borrar una credencial estaba igual de rota.
- **Causa**: `passwords/templates/passwords/confirm_delete.html` usaba `{% url volver_url **volver_kwargs %}`. El tag `{% url %}` de Django **no** desempaqueta diccionarios, así que la plantilla no compila: `TemplateSyntaxError: Could not parse the remainder: '**volver_kwargs'`.
- **Arreglo**: la URL de "Cancelar" se resuelve en la vista (`volver_href = reverse(...)`) y la plantilla solo la imprime.
- **Por qué la suite no lo vio**: las pruebas de esas rutas solo hacían `POST`, que redirige sin renderizar la plantilla. Se agregaron dos que hacen `GET` (`passwords.tests.VaultCRUDTests`).

### Acta de mantenimiento: tamaño dinámico (`mantenimiento/acta.py`)

- `ESCALAS = (0..6)`: de 11 pt (escala 0, fotos de 46 mm) a 6,8 pt (escala 6, fotos de 22 mm). La 3 es la letra que usaba el acta antes. `ESCALA_BASE = 3` es el valor por defecto de `contexto_acta()`.
- `_escala_que_cabe()` elige **por bisección** la escala más grande que entra en una hoja: 3 renders en vez de 7. Si no cabe ni con la más chica, lo registra con `logger.warning` y el acta sale en dos hojas.
- `_medidas_para_llenar_la_hoja()` mide la página ya maquetada y devuelve dos altos: `alto_reserva_mm` (la reserva del flujo, ajustada al **pie real medido** más 2 mm de aire; antes eran 11,6 em fijos para el peor caso, con un pie real de 8,6 em) y `alto_obs_mm` (el cuadro de observaciones estirado con todo lo que se libera, menos 3 mm de colchón).
- `documento_acta()` arma y mide; `renderizar_acta()` solo escribe el PDF. **Red de seguridad**: si no se puede medir (documento simulado, o si cambian los internos de WeasyPrint) o si el estirado diera dos hojas, se usa el documento del primer paso.
- Los altos van a la plantilla como **texto ya formateado con punto** (`f"{x:.1f}"`): con `es-co`, un float se renderizaría con coma y rompería el CSS.
- La medición usa internos de WeasyPrint (`pagina._page_box`, `caja._box` para las cajas `position: fixed`), que va fijo en **70.0** en `requirements.txt`.

### Robustez de mantenimiento (PR #2)

| Arreglo                                                                                                                                                            | Dónde                                       |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------- |
| `select_for_update` de la fila del activo al iniciar: dos clics simultáneos no abren dos preventivos                                                               | `ejecucion.iniciar_preventivo`              |
| El snapshot de software de OCS salió fuera del `atomic` (con OCS caído tardaba hasta ~45 s con los bloqueos tomados) y no se llama si ya hay un preventivo abierto | `ejecucion.iniciar_preventivo`              |
| Acta firmada validada por los primeros bytes (PDF/JPEG/PNG), no solo por la extensión                                                                              | `forms.SubirActaFirmadaForm`, `FIRMAS_ACTA` |
| Reabrir no deja dos preventivos abiertos del mismo equipo                                                                                                          | `ejecucion.reabrir_orden`                   |
| El calendario no muestra programaciones de equipos dados de baja                                                                                                   | `views/reportes.calendario_eventos`         |
| Buscar "Nombre Apellido" encuentra las órdenes del técnico (`Concat` + `Coalesce`, portable entre SQLite y PostgreSQL)                                             | `views/ordenes.lista_ordenes`               |

### Verificación hecha en producción

- Las dos páginas que daban 500 responden **200**, con su botón de Cancelar, y no borran nada al abrirlas.
- `mantenimiento.test_acta`: **25 pruebas en verde dentro del contenedor de producción** (`docker exec -e SECURE_SSL_REDIRECT=False -e DEBUG=True sysadmin_django python manage.py test mantenimiento.test_acta`), con el WeasyPrint 70 real de la imagen.
- Historial con búsqueda de nombre completo, calendario, pantalla principal, detalle de la orden de formato 1 y hoja de vida en PDF: todos 200.
- Muestras `acta_tipica.pdf` y `acta_maxima.pdf` regeneradas y revisadas a la vista: una sola hoja carta, sin blanco antes de las firmas.

**Tercer despliegue (`ba112a8`, 17:20)**: se hizo para que el servidor no quedara con los `.md` y el nombre viejo del test (`test_contenido_tipico_sale_en_escala_0`), que es el que se ve al correr la suite dentro del contenedor. No cambia el comportamiento de la app. Verificado: `nginx -t` ok, `/` 302 a login y login 200, `mantenimiento.test_acta` **25 OK** en el contenedor con WeasyPrint 70 real (el test ya corre con su nombre nuevo), humo con el test client en `/`, inventario, mantenimiento, calendario, bóveda, soporte y licencias (todos 200), `sysadmin_django` healthy y logs sin errores.

### Pendientes tras estos despliegues

- **El acta todavía no se ha generado con datos reales**: producción no tiene ninguna orden de formato 2 cerrada. Al cerrar el primer preventivo, descargarla y comprobar que sale en una sola hoja.
- **Backup al NAS**: pendiente, las carpetas del NAS no están creadas. Los `.dump` fechados viven solo en `/opt/sysadmin/app/backups/` (2026-10-27-1754, 2026-10-28-0722, 2026-10-28-1230 y 2026-10-28-1716).
- **Rama `fix/acta-dinamica-y-vault` en GitHub**: borrada del remoto el 2026-10-29 con `git push origin --delete` (estaba contenida en `master`, merge `c671972`, sin commits propios fuera de él). En GitHub ya solo queda `master`.

---

## MANTENIMIENTO V2 · v1.13 (en `master`, desplegado el 2026-10-27)

Diseño: `docs/superpowers/specs/2026-10-23-mantenimiento-y-contrasenas-design.md` (Parte B). Incluye también la importación de contraseñas desde Excel (Etapa A, ver README).

**Modelos nuevos / cambiados (`mantenimiento`)**
- `PlantillaChecklist` (una por `tipo_dispositivo`, `frecuencia_meses`) y `PuntoPlantilla` (sección, descripción, posición, `aplica_en_garantia`, `activo`).
- `ProgramacionMantenimiento` (OneToOne con `Activo`, `fecha_programada`).
- `OrdenMantenimiento`: `en_garantia`, `formato` (1 = anterior, 2 = actual), `tecnico` (FK a la cuenta que cierra), `estado_final`, `observaciones`, `datos_acta` (JSON congelado al cerrar), `acta_firmada` y `acta_firmada_desactualizada`.
- `ChecklistItem`: `seccion`, `resultado` (Bien / Con falla / No aplica) y `observacion`. `FotoMantenimiento.en_acta`.
- `accounts.CustomUser.cargo`; `administracion.ConfiguracionSistema.acta_mant_codigo` y `acta_mant_version`.
- Lógica: `programacion.py` (situación y tablero), `ejecucion.py` (iniciar, marcar, cerrar, reabrir, `datos_para_acta`), `acta.py` (PDF de una hoja). Vistas en el paquete `mantenimiento/views/`.

**Hoja de vida, reportes y avisos (lo que ganaron con v1.13)**
- Hoja de vida (pantalla y PDF): por cada orden de formato 2, resumen del checklist (`N bien · N con falla · N no aplica`), las fallas con su observación, "En garantía" y "Estado final", y enlaces al acta y al acta firmada (con la marca "desactualizada" si la orden se reabrió después de subirla). En el PDF los enlaces son absolutos: `acta.url_absoluta()` les pone delante `QR_BASE_URL`, porque un PDF no tiene *request* (piden iniciar sesión al abrirlos).
- `reporte_mantenimientos_pdf.html`: 10 columnas, con "En garantía" (Sí/No) y "Estado final" nuevas, y "Técnico" en lugar de "Plan" (`orden.tecnico.get_full_name()` y, si no hay, `tecnico_asignado`). El Excel de mantenimiento trae las mismas columnas.
- Avisos de la campana (`notificaciones/services.py`): "Le toca mantenimiento · <serial>" **una vez por ciclo** (la `objetokey` lleva la fecha desde la que le toca: `mant:toca:<activo>:<fecha>`), "Mañana: mantenimiento de <serial>" para las fechas programadas, y "Acta de mantenimiento sin firmar · N° 0001" por cada orden cerrada de formato 2 sin `acta_firmada` o con la firmada desactualizada. Los avisos salen de `programacion.tablero()`, que excluye los equipos dados de baja.

**Migraciones**
- `mantenimiento/0009_plantillachecklist_puntoplantilla`, `0010_plantillas_iniciales` (carga portátil y escritorio), `0011_programacion_y_formato` (marca las órdenes existentes como formato 1), `0012_checklistitem_resultado`, `0013_cierre_y_acta`, `0014_foto_en_acta`.
- `mantenimiento/0015_retirar_planes`: borra `PlanMantenimiento`, `OrdenMantenimiento.plan`, `ChecklistItem.plan` y `ChecklistItem.completado`. Producción tiene 1 plan sin uso, que se elimina. Probada adelante y atrás con datos tipo producción.
- `accounts/0003_customuser_cargo`, `administracion/0004_acta_mantenimiento`.

**Despliegue** (seguir `GUIA_DEPLOY_PASO_A_PASO.md` §8b)
1. Backup previo (igual que §8b; el `.dump` queda en `backups/<TS>/`, que no se sube al repo):
   ```bash
   cd /opt/sysadmin/app
   TS=$(date +%F-%H%M); mkdir -p backups/$TS
   docker exec sysadmin_db sh -c 'pg_dump -U $POSTGRES_USER -d $POSTGRES_DB -Fc' > backups/$TS/db.dump
   ls -lh backups/$TS/db.dump   # debe pesar más de unos pocos KB
   ```
2. Comprobación antes del `migrate` (0015 borra `ChecklistItem.plan`): ningún punto de checklist puede estar colgado de un plan.
   ```bash
   docker exec sysadmin_db sh -c 'psql -U $POSTGRES_USER -d $POSTGRES_DB -c "SELECT count(*) FROM mantenimiento_checklistitem WHERE plan_id IS NOT NULL;"'
   ```
   Esperado `0` (el spec B10: el plan de producción no tiene órdenes ni checklist). Si sale distinto de 0, parar: esas filas se perderían con la migración.
3. Subir el tar (`git archive` con LF, `chmod` del entrypoint).
4. Borrar en el servidor lo que el tar no quita: `backend/mantenimiento/views.py` (ahora es el paquete `views/`), `backend/mantenimiento/views/planes.py`, `views/legado.py` y las plantillas `lista_planes.html`, `detalle_plan.html`, `form_plan.html`, `partials/tabla_planes.html`, `partials/checklist_orden.html`, `partials/estado_partes.html` y `form_orden.html`.
5. `docker compose build django nginx` → `up -d` → `docker exec sysadmin_django python manage.py migrate` (el `entrypoint.sh` ya corre `migrate` al arrancar; el comando sirve para ver la salida).

**nginx y cron (vienen con la Etapa A, importar contraseñas)**
- **nginx hay que reconstruirlo**: esta versión cambia `nginx/nginx.conf` (una `location` propia para `/passwords/vaults/<id>/credenciales/importar/` con `client_body_buffer_size 6m`, para que el Excel con las claves en texto plano no pase por un archivo temporal de nginx, y un 413 propio en español). El `.conf` va dentro de la imagen: el `docker compose build django nginx` del paso 5 ya lo cubre, pero un `up -d` o un `nginx -s reload` **no**. Comprobar después: `docker exec sysadmin_nginx nginx -t` → `syntax is ok` / `test is successful`.
- **El cron no se toca**: `deploy/instalar_cron_limpieza.sh` no cambió y no hay que reinstalarlo. Lo que cambió es el comando que ya corría semanalmente: `limpiar_historial` ahora borra además las sesiones vencidas (ahí quedan las vistas previas de importación abandonadas). Para verlo sin borrar nada: `docker exec sysadmin_django python manage.py limpiar_historial --dias 365 --media-dias 30 --dry-run`.

**Verificación posterior**
- La orden correctiva vieja (formato 1, cerrada, con `estado_partes`) abre en el detalle, la hoja de vida y su PDF.
- Existen las 2 plantillas de checklist (portátil y escritorio) en `/mantenimiento/checklists/`.
- Descargar el acta de una orden cerrada de prueba y comprobar que sale en una sola hoja.
- La hoja de vida y su PDF muestran el resumen del checklist y los enlaces al acta: el PDF los arma con `QR_BASE_URL`, que debe estar en el `.env` del servidor (hoy `https://192.168.1.250:6060`); si está vacío, los enlaces del PDF salen relativos y no se pueden abrir.
- Importar contraseñas: subir un `.xlsx` de prueba con una columna "Servidor" de nombres sin dominio (`SRV-DC01`) → **no** se bloquea el archivo y esas filas salen con el aviso "Revisa: «Servidor» no es una dirección y quedó como nota sin cifrar". Subir uno de más de 5 MB → la página "El archivo pasa de 5 MB" (la da nginx con un 413 propio si pasa de 6 MB, o Django si está entre 5 y 6 MB).

**Datos de producción al 2026-10-23**: 1 orden correctiva cerrada con `estado_partes` (queda en formato 1) y 1 plan sin uso (se elimina con 0015).

**Pendientes tras el despliegue del 2026-10-27**
- **Acta real sin verificar**: producción no tiene todavía ninguna orden de formato 2 cerrada, así que el acta en PDF no se ha descargado con datos reales. Al cerrar el primer preventivo, bajarla y comprobar que sale en **una sola hoja carta**.
- **Backup al NAS (§8 de la guía): pendiente** — las carpetas del NAS aún no están creadas. Por ahora el `.dump` del despliegue vive solo en `/opt/sysadmin/app/backups/2026-10-27-1754/`.
- **Ramas viejas en GitHub**: resuelto. `feat/mantenimiento-v2`, las tres `fix/auditoria-*` y `fix/acta-dinamica-y-vault` (esta el 2026-10-29) ya no están en el remoto: solo queda `master`. En local sigue la rama `backup-antes-limpieza`, que se deja a propósito como respaldo y nunca se sube.

**Tests**: **711 OK** (2026-10-27). En Windows se omiten 4 (las 3 de `ActaUnaHojaTests`, que necesitan WeasyPrint real, y la de concurrencia de PostgreSQL); en Linux con WeasyPrint real, Pango y DejaVu se omite 1 y las del acta confirman que cabe en una sola hoja carta.

---

## CORRECCIONES POSTERIORES (2026-10-20 / 2026-10-22) · v1.12.1

- **Lista de activos y catálogo con error 500** (`31903ce`): al pasar `inventario/views.py` a paquete, los imports dentro de funciones quedaron como `from .models` (deben ser `from ..models`). `core.tests.SmokeVistasTests` abre con superadmin las páginas de lectura de cada módulo para detectar esto.
- **Fechas que se borraban al editar** (`8d759c0`): con `LANGUAGE_CODE = 'es-co'`, un `DateInput` sin `format` renderiza `DD/MM/AAAA`; el `<input type="date">` solo acepta `AAAA-MM-DD`, el navegador vacía el campo y al guardar la fecha queda en `NULL`. Los 11 widgets llevan `format="%Y-%m-%d"`. **Todo `DateInput` nuevo con `type="date"` debe llevarlo**: `core.tests.CamposFechaFormatoISOTests` recorre los formularios de todas las apps y falla si falta. Revisado contra los backups del 19-oct: ningún activo perdió la fecha desde entonces; los 15 sin fecha ya estaban vacíos.
- **Pillow 13.0.0** (`8be9ae3`): 24 CVE de 12.3.0 que hicieron fallar `pip-audit` en CI. Los cambios incompatibles de 13.0 no afectan a la app; QR, PDF (WeasyPrint) y Excel con imagen verificados en un contenedor aislado con la imagen real y luego en producción.
- **OCS — php2shell** (CVE-2026-109618/109619): PHP 8.1 del contenedor `ocsinventory-server` `2ubuntu2.25` → `2ubuntu2.28`; `patch_ocs_server.sh` paso 4. Un graceful no recarga `libphp`: hace falta `docker restart`.
- **OCS — API protegida**: `/ocsapi` exige HTTP Basic (`OCS_USER`/`OCS_TOKEN` del `.env`, `OCS_TOKEN` rotado a 28 caracteres); `patch_ocs_server.sh` paso 5 y `deploy/ocs_verificar_api.sh` lo comprueban. Detalle en `OCS_INVENTORY_SETUP.md`.
- Backups previos en el servidor: `backups/pre-fechas-20261022-*`, `backups/pre-pillow13-20261022-*` (`db.dump`), `backups/pre-ocsapi-auth-20261022-*` (`.env` anterior) e imagen `ocs-server-backup:pre-php2shell-20261022`.
- Tests: **469/469** (SQLite y PostgreSQL 15).

---

*Última actualización: 2026-11-05 · v1.14 · Módulo de Configuración + fix de `limpiar_historial` sobre todos los `FileField` y restauración de `media/` desde restic (1017 tests OK, desplegado en producción el 2026-11-05, commit `8a88b46`)*
