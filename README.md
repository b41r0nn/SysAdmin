# SysAdmin · Sistema de Gestión IT



            .---''''''''''''''''''''''''''''''''''''''''---.
          .-'     ((((                                         '-.
        .'       ((((   ____  _____ ____ ___ _   _  ___  ____     '.
       /        ((((   |  _ \| ____|  _ \_ _| | | |/ _ \/ ___|      \
      |        ((((    | |_) |  _| | | | | || |_| | | | \___ \       |
      |       ((((     |  _ <| |___| |_| | ||  _  | |_| |___) |      |
       \     ((((      |_| \_\_____|____/___|_| |_|\___/|____/      /
        '.    (((((                   S.A.S.                      .'
          '-.  ((((((((((((((((((((((((((((((((((((((((((((    .-'
              '---........................................---'
                   S u   D i s t r i b u i d o r   H o s p i t a l a r i o ®

                            ~ Su Distribuidor Hospitalario® ~

          ███████╗██╗   ██╗███████╗ █████╗ ██████╗ ███╗   ███╗██╗███╗   ██╗
          ██╔════╝╚██╗ ██╔╝██╔════╝██╔══██╗██╔══██╗████╗ ████║██║████╗  ██║
          ███████╗ ╚████╔╝ ███████╗███████║██║  ██║██╔████╔██║██║██╔██╗ ██║
          ╚════██║  ╚██╔╝  ╚════██║██╔══██║██║  ██║██║╚██╔╝██║██║██║╚██╗██║
          ███████║   ██║   ███████║██║  ██║██████╔╝██║ ╚═╝ ██║██║██║ ╚████║
          ╚══════╝   ╚═╝   ╚══════╝╚═╝  ╚═╝╚═════╝ ╚═╝     ╚═╝╚═╝╚═╝  ╚═══╝





> **Versión:** 1.11.0 · **Fecha:** 2026-09-29 · **Estado:** Etapas 0-8 + Fases 1-7 (plan completo + seguridad)  
> Sistema integral de gestión de inventario IT, usuarios, mantenimiento, hoja de vida por activo, sincronización con OCS Inventory NG, repositorio de documentos, roles/permisos, tickets, préstamos, detección de vencimiento de licencias y gestión de cuentas


## 📊 Estado del Proyecto

| Módulo                        | App Django       | Estado     | Etapa  |
| ----------------------------- | ---------------- | ---------- | ------ |
| 🔐 Autenticación               | `accounts`       | ✅ Completa | 0-1    |
| 📊 Dashboard                   | `core`           | ✅ Completa | 0      |
| 👥 Usuarios                    | `usuarios`       | ✅ Completa | 2      |
| 💻 Inventario                  | `inventario`     | ✅ Completa | 3      |
| 📈 Reportes                    | `reports`        | ✅ Completa | 4      |
| 🔧 Mantenimiento               | `mantenimiento`  | ✅ Completa | 5      |
| 🔑 Contraseñas                 | `passwords`      | ✅ Completa | 6      |
| 🔄 Yule (OCS)                  | `yule`           | ✅ Completa | 7B     |
| 💾 Inventario de software por activo | `inventario` | ✅ Completa | 7B-bis |
| 📦 Vista global de software ("quién tiene qué") | `inventario` | ✅ Completa | 7B-bis |
| 📁 Documentos                  | `documentos`     | ✅ Completa | 8      |
| 🛡️ Administración              | `administracion` | ✅ Completa | Fase 1 |
| 🔳 Etiquetas QR                | `inventario`     | ✅ Completa | Fase 2 |
| 🔔 Notificaciones              | `notificaciones` | ✅ Completa | Fase 3 |
| 📅 Calendario mantenimiento    | `mantenimiento`  | ✅ Completa | Fase 3 |
| 📋 Portal de reporte de fallas | `mantenimiento`  | ✅ Completa | Fase 3 |
| 🎫 Helpdesk / Tickets          | `soporte`        | ✅ Completa | Fase 4 |
| 💠 Licencias de software       | `licencias`      | ✅ Completa | Fase 5 |
| 🔁 Préstamos de equipos        | `prestamos`      | ✅ Completa | Fase 6 |
| 🧪 Tests de cobertura          | todas las apps   | ✅ Completa | Fase 4 |
| 🛡️ Seguridad del login (django-axes) + auditoría de fallos | `accounts` | ✅ Completa | Fase 7 |
| 🔒 HTTPS interno (nginx + cert autofirmado) | infraestructura | ✅ Completa | Fase 7 |
| 🧯 Auditoría de seguridad y hardening (2026-10-19) | todas | ✅ Completa | Auditoría |
| ⚙️ Configuración del sistema (módulos, roles, seguridad, correo, retención) | `administracion` | ✅ Completa | Fase A |

**Producción** (2026-10-28, v1.13.1): 26 activos · Django 5.2 LTS · contenedor sin root · **723 tests en verde** (SQLite y PostgreSQL, en CI). Incluye mantenimiento v2, la importación de contraseñas desde Excel y los arreglos de robustez del 28-oct. Auditoría 2026-10-19 aplicada completa (ver Changelog v1.12.0 y v1.12.1).

**Producción** (2026-11-05, v1.14): módulo de Configuración desplegado · **1013 tests en verde** (CI y contenedor de producción) · cron de limpieza reinstalado, así que la pantalla de retención manda sobre la limpieza semanal.

---

## 🏗️ Stack Técnico

| Componente        | Tecnología                          |
| ----------------- | ----------------------------------- |
| **Backend**       | Django 5.2 LTS + Python 3.11 + gunicorn 23 |
| **Base de Datos** | PostgreSQL 15                       |
| **Frontend**      | Bootstrap 5.3 + HTMX                |
| **Reportes**      | WeasyPrint 70 (PDF) + openpyxl (Excel) |
| **Seguridad**     | Cryptography + Argon2               |
| **Contenedores**  | Docker Compose (Django corre como usuario `app`, UID 1000, con el código dentro de la imagen) |
| **Proxy Inverso** | Nginx 1.25                          |
| **Red**           | LAN Local (192.168.1.250)           |

---

## 📁 Estructura del Proyecto

```
SysAdmin/
├── docker-compose.yml              ← Orquestación de servicios
├── .env                            ← Variables de entorno (NO commitear)
├── .gitignore
├── requirements.txt
├── setup_server.sh                 ← Setup inicial Ubuntu Server
├── SYSADMIN_HANDOFF.md             ← Documentación técnica completa
├── README.md                       ← Este archivo
├── nginx/                          ← Proxy inverso
│   ├── Dockerfile
│   └── nginx.conf
└── backend/                        ← Aplicación Django
    ├── Dockerfile
    ├── entrypoint.sh               ← Migraciones + collectstatic
    ├── manage.py
    ├── requirements.txt
    ├── static/                     ← CSS + JS + Imágenes
    │   ├── css/sysadmin.css        ← Design system
    │   ├── js/sysadmin.js
    │   └── img/
    ├── templates/
    │   └── base.html               ← Plantilla base (sidebar + topbar)
    ├── sysadmin/                   ← Configuración Django
    │   ├── settings/base.py        ← común (no se usa directo)
    │   ├── settings/local.py       ← desarrollo (manage.py)
    │   ├── settings/production.py  ← producción (wsgi / Docker)
    │   ├── urls.py
    │   └── wsgi.py
    ├── accounts/                   ← Autenticación (Login/Logout)
    ├── core/                       ← Dashboard (Estadísticas)
    ├── usuarios/                   ← Gestión de personas
    ├── inventario/                 ← Gestión de activos
    │   └── views/                  ← activos, movimientos, qr, catalogo, excel
    ├── reports/                    ← Reportes y exportes (PDF/Excel)
    │   ├── views.py · datos.py · excel_estilo.py
    ├── mantenimiento/              ← Órdenes de mantenimiento
    ├── passwords/                  ← Vault de contraseñas cifradas
    ├── yule/                       ← Sincronización OCS Inventory NG
    └── documentos/                 ← Manuales, procedimientos y documentos
```

---

## 🚀 Puesta en Marcha

### Paso 1: Preparar Servidor Ubuntu

En el servidor Ubuntu como **root**:

```bash
sudo bash setup_server.sh
```

Este script instala automáticamente:
- Docker + Docker Compose
- Python 3.11
- PostgreSQL client
- Requisitos del sistema

### Paso 2: Copiar Proyecto al Servidor

**Opción A: Via SCP** (desde tu PC)
```bash
scp -r "ruta/local/SysAdmin" usuario@192.168.1.250:/opt/sysadmin/app
```

**Opción B: Via Git**
```bash
git clone https://github.com/tu-usuario/SysAdmin.git /opt/sysadmin/app
```

### Paso 3: Configurar Variables de Entorno

```bash
cd /opt/sysadmin/app
cp .env.example .env
nano .env
```

**Valores obligatorios a cambiar:**

```ini
# Django
SECRET_KEY=generado_con_secrets.token_urlsafe(50)
PASSWORDS_ENCRYPTION_KEY=clave_fernet_de_44_caracteres
DEBUG=False
DJANGO_SETTINGS_MODULE=sysadmin.settings.production
ALLOWED_HOSTS=192.168.1.250,localhost,127.0.0.1

# Base de datos
POSTGRES_DB=sysadmin_db
POSTGRES_USER=sysadmin_user
POSTGRES_PASSWORD=contraseña_segura_aqui
DB_HOST=db
DB_PORT=5432

# Seguridad HTTPS (detrás de nginx)
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_HSTS_SECONDS=31536000
TRUSTED_ORIGINS=https://192.168.1.250:6060

# OCS Configuration (Yule)
OCS_BASE_URL=http://192.168.1.250:8081/ocsapi/v1
OCS_USER=Administrador
OCS_TOKEN=token_ocs_aqui
OCS_VERIFY_SSL=True

# Vault de contraseñas: clave Fernet propia (obligatoria en producción)
PASSWORDS_ENCRYPTION_KEY=clave_fernet_44_caracteres
```

> `TRUSTED_ORIGINS` y `SECRET_KEY` son **obligatorios** en producción: si faltan, Django no arranca (no hay valores por defecto).

> **Nota:** `manage.py` y `wsgi.py` cargan `.env` automáticamente en desarrollo con `python-dotenv`. En producción Docker las variables vienen del `env_file` de `docker-compose.yml`.

### Paso 4: Levantar Contenedores

```bash
docker compose up -d --build
```

> El código de Django va **dentro de la imagen**: cualquier cambio de código requiere `docker compose build django` antes del `up`. Para actualizar una instalación existente seguir `GUIA_DEPLOY_PASO_A_PASO.md` §8b.

Verificar que todo esté corriendo:
```bash
docker compose ps
```

Esperado:
```
NAME            STATUS
sysadmin_db     healthy
sysadmin_django healthy
sysadmin_nginx  started
```

### Paso 5: Crear SuperAdmin

```bash
docker exec -it sysadmin_django python manage.py createsuperuser
```

Seguir las instrucciones en pantalla para crear usuario y contraseña.

### Paso 6: Acceder a la Aplicación

Desde cualquier PC de la red LAN (el acceso es **HTTPS** con cert autofirmado → aviso de seguridad esperable al primer ingreso):

```
https://192.168.1.250:6060
```

El puerto `6061` redirige automáticamente de HTTP → HTTPS:

```
http://192.168.1.250:6061   →   https://192.168.1.250:6060
```

Admin panel:
```
https://192.168.1.250:6060/admin
```

---

## 🔧 Comandos Útiles

### Estado y Logs

```bash
# Ver estado de todos los contenedores
docker compose ps

# Ver logs en tiempo real del Django
docker compose logs -f django

# Ver logs del Nginx
docker compose logs -f nginx

# Ver logs de PostgreSQL
docker compose logs -f postgres

# Reiniciar un servicio específico
docker compose restart django

# Detener todos los servicios
docker compose down

# Detener TODO y borrar volúmenes (¡CUIDADO! Borra la BD)
docker compose down -v
```

### Base de Datos y Migraciones

```bash
# Ejecutar migraciones pendientes
docker exec -it sysadmin_django python manage.py migrate

# Crear migraciones desde cambios en models.py
docker exec -it sysadmin_django python manage.py makemigrations

# Ver estado de migraciones
docker exec -it sysadmin_django python manage.py showmigrations

# Recolectar archivos estáticos
docker exec -it sysadmin_django python manage.py collectstatic --noinput
```

### Sincronización OCS (Yule)

```bash
# Sincronización normal (respeta frecuencia mínima)
docker exec -it sysadmin_django python manage.py sync_ocs

# Forzar sincronización sin validar frecuencia
docker exec -it sysadmin_django python manage.py sync_ocs --force

# Sincronizar como usuario específico
docker exec -it sysadmin_django python manage.py sync_ocs --user=admin

# Ver historial en web
# https://192.168.1.250:6060/yule/historial/
```

### Inventario de software (OCS)

```bash
# Simular sin escribir nada (qué cambiaría)
docker exec sysadmin_django python manage.py sincronizar_software --dry-run --verbose

# Sincronizar la flota completa
docker exec sysadmin_django python manage.py sincronizar_software --verbose --pausa 2

# Solo un activo puntual
docker exec sysadmin_django python manage.py sincronizar_software --activo 24 --verbose

# Ver el log del cron diario
tail -f /var/log/sysadmin-software-sync.log
```

El cron corre solo a las **03:07**. Ver `AGENT_RUNBOOK.md`.

Vistas: `/inventario/<pk>/software/` (software del activo) · `/inventario/software/` (qué programas hay y en cuántos activos).

### Backups

```bash
# Crear backup manual de la BD
/opt/sysadmin/backups/backup.sh

# Ver logs del último backup
cat /opt/sysadmin/backups/backup.log

# Listar todos los backups
ls -lh /opt/sysadmin/backups/
```

---

## 📚 Módulos Principales

### 1. Inventario (Etapa 3)

Gestión completa de activos IT con soporte para múltiples tipos de dispositivos.

**Dispositivos soportados:**
- Celulares (IMEI, línea, operador)
- Equipos de escritorio
- Portátiles
- Teléfonos fijos
- Monitores

**Características:**
- ✅ CRUD completo con validación
- ✅ Seguimiento de garantía
- ✅ Historial de movimientos
- ✅ Actas de asignación en PDF
- ✅ **Etiquetas QR imprimibles** (etiqueta individual, selección masiva de hasta 8 por hoja A4 y código QR integrado en la ficha del activo). El QR apunta a `/inventario/qr/<token>/` (público, no adivinable); las etiquetas impresas antes de 2026-10-19 usan `/inventario/<id>/qr/publico/`, que sigue funcionando pero pide login
- ✅ Exportación a Excel
- ✅ **Importación masiva desde Excel** (plantilla descargable, vista previa, confirmación)
- ✅ **Plantilla Excel** con 39 columnas, 2 ejemplos (Portátil/Celular) y hoja Instrucciones
- ✅ **Inventario de software por activo desde OCS** (programa, versión, editor, fecha de instalación, y si se sigue viendo o se retiró; se actualiza solo cada día)

**Acceso:** `https://192.168.1.250:6060/inventario/`
**Software por activo:** `https://192.168.1.250:6060/inventario/<pk>/software/`
**Todos los equipos, quién tiene qué:** `https://192.168.1.250:6060/inventario/software/`

---

### 2. Usuarios (Etapa 2)

Gestión de personal de la organización.

**Campos:**
- Nombre completo
- Documento de identidad
- Cargo y área
- Correo y teléfono
- Foto de perfil
- Activos asignados

**Características:**
- ✅ CRUD completo con validación
- ✅ Foto de perfil
- ✅ Activos asignados
- ✅ **Importación masiva desde Excel** (plantilla descargable, vista previa, confirmación)
- ✅ **Plantilla Excel** con 6 columnas, 2 ejemplos y hoja Instrucciones

**Acceso:** `https://192.168.1.250:6060/usuarios/`

---

### 3. Reportes (Etapa 4)

Generación de reportes y exportación de datos.

**Reportes disponibles:**
- 📄 PDF de inventario con estilo de marca, columnas configurables y filtro por tipo
- 📄 PDF de usuarios por área
- 📊 Excel de inventario detallado (columnas seleccionables, resumen por categorías, totales)
- 📊 Excel de movimientos (filtrable por fecha)
- 📊 Excel de costos y amortización

**Pantalla de opciones de exportación:** `/inventario/exportar/opciones/` permite elegir formato (Excel/PDF), tipo de dispositivo y columnas.

**Acceso:** `https://192.168.1.250:6060/reports/`

---

### 4. Mantenimiento (Etapa 5, rediseñado en v1.13)

Programación del preventivo por equipo, checklists por tipo, correctivos y acta de mantenimiento de una hoja.

**Características:**
- **Pantalla principal por equipo** (`/mantenimiento/`): tarjetas Le toca, Programados, En garantía y Al día; pestañas Por hacer (los que les toca, los programados y los que les toca en los próximos 30 días), En garantía, Al día, Historial y Fallas reportadas. Cada fila muestra el equipo, el responsable (o "No asignado"), el último mantenimiento con su acta y el estado; acciones Programar / Cambiar fecha e Iniciar
- **Checklists por tipo** (`/mantenimiento/checklists/`): una plantilla por tipo de equipo (hoy portátil y escritorio), editable desde la app (agregar, quitar y reordenar puntos; sección; si aplica en garantía; frecuencia en meses, 12 por defecto). Un tipo con plantilla entra en la programación. Los activos dados de baja no aparecen
- **Programación**: al equipo le toca el preventivo a los 12 meses del último preventivo completo (cerrado y fuera de garantía); si nunca tuvo uno, cuando vence la garantía; sin garantía calculable, desde que se registró el equipo. Los correctivos y los preventivos en garantía no mueven la fecha. La fecha programada es opcional, por equipo, y gana sobre todo lo demás. **Sin rojos**: "Le toca desde dd/mm/aaaa" va en ámbar
- **Hacer un preventivo**: Iniciar copia a la orden los puntos de la plantilla (todos fuera de garantía; solo los que aplican en garantía si el equipo está en garantía ese día). Cada punto se marca al instante (HTMX) como Bien, Con falla o No aplica; "Con falla" exige observación (150 caracteres). Fotos (hasta 3 en el acta), repuestos, observaciones y estado final (Operativo, Operativo con observaciones, Fuera de servicio). Un equipo no puede tener dos preventivos abiertos
- **Cerrar y reabrir**: cerrar exige todos los puntos con resultado, las fallas con observación y el estado final; el técnico es la cuenta que cierra (si no tiene nombre completo y cargo, el formulario los pide una vez y los guarda). La fecha de cierre puede ser pasada, nunca futura. Una orden cerrada no se edita; con permiso de escritura se puede **Reabrir** (descongela el acta)
- **Correctivos**: portal "Reportar falla", escalamiento desde Soporte o creación a mano, para cualquier tipo de equipo. Sin checklist: llevan Diagnóstico y Solución (600 caracteres cada uno), fotos, repuestos y estado final
- **Acta de mantenimiento (PDF)**: una sola hoja carta (fuente DejaVu Sans) con encabezado (código y versión desde Administración › Configuración), datos del equipo, QR a la hoja de vida, responsable de la asignación activa, checklist en dos columnas con resumen, hasta 3 fotos, repuestos, cuadro de observaciones y firmas. Se genera siempre desde los datos congelados al cerrar (`datos_acta`), así no cambia aunque después cambie el activo, la asignación o la cuenta. **El tamaño se acomoda solo**: elige la letra más grande que entre en la hoja (de 11 pt a 6,8 pt) y, si sobra espacio, estira el cuadro de observaciones hasta las firmas en vez de dejar un blanco al medio
- **Acta firmada**: se imprime, se firma a mano y se sube en el detalle de la orden (PDF, JPG o PNG, hasta 10 MB). La campana avisa de las actas de mantenimiento cerradas sin firmar, y vuelve a avisar si la orden se reabrió después de subirla. Si se reabre la orden, el acta firmada se conserva marcada "de una versión anterior"
- **Órdenes de formato anterior**: las creadas antes de v1.13 se ven en solo lectura (checklist viejo, estado de partes, PDF anterior)
- **Avisos, calendario, dashboard y Excel con la programación**: la campana avisa "Le toca mantenimiento" (una vez por ciclo) y "Mañana: mantenimiento de ..."; el calendario muestra órdenes y equipos programados; el dashboard muestra "Les toca mantenimiento"; el Excel de mantenimiento trae En garantía, Estado final y Técnico
- **Planes de mantenimiento por categoría: retirados** (modelo, pantallas, rutas, avisos y eventos de calendario)
- **Hoja de vida y reportes**: la hoja de vida (pantalla y PDF) muestra por orden el resumen del checklist ("N bien · N con falla · N no aplica"), las fallas con su observación, En garantía, el estado final y los enlaces al acta y al acta firmada (en el PDF, enlaces absolutos armados con `QR_BASE_URL`). El PDF de reportes de mantenimiento ganó las columnas "En garantía" y "Estado final"

**Acceso:** `https://192.168.1.250:6060/mantenimiento/`

---

### 5. Contraseñas (Etapa 6)

Vault seguro de credenciales con cifrado.

**Características:**
- ✅ Cifrado simétrico Fernet con clave propia (`PASSWORDS_ENCRYPTION_KEY`); `manage.py rotar_clave_vault` re-cifra lo guardado con la clave anterior
- ✅ Código de acceso por vault con hash Argon2; 5 intentos fallidos bloquean 15 min
- ✅ Ver secretos en claro: solo **superadmin** y **admin** (el rol lectura ve el listado, no los secretos)
- ✅ Auditoría de accesos (`secreto_visto`, `codigo_invalido`, `secreto_ilegible`, …)
- ✅ Exportación segura (sin secretos; celdas sin fórmulas)
- ✅ Importación masiva desde Excel por bóveda: plantilla descargable (columnas en formato Texto), vista previa que nunca muestra las claves, duplicados (mismo título y usuario) omitidos sin sobrescribir; cada clave se cifra apenas se lee el archivo

**Acceso:** `https://192.168.1.250:6060/passwords/`

---

### 6. Documentos (Etapa 8)

Repositorio centralizado de manuales, procedimientos, políticas y documentos generales.

**Características:**
- ✅ CRUD de documentos con archivo adjunto
- ✅ Categorías personalizables
- ✅ Tipos de documento: manual, procedimiento, política, general
- ✅ Control de versión y fecha de versión
- ✅ Filtros por tipo, categoría y texto
- ✅ Descarga directa de archivos
- ✅ Iconos por tipo de archivo (PDF, Word, Excel, etc.)
- ✅ Solo tipos permitidos (PDF, Office, OpenDocument, imágenes, txt/csv/md, zip, vsdx) y máximo 50 MB

**Acceso:** `https://192.168.1.250:6060/documentos/`

---

### 7. Yule - OCS Inventory (Etapa 7B)

Sincronización automática con OCS Inventory NG para detección de equipos.

**Características:**
- ✅ Sincronización bidireccional
- ✅ Retry logic con exponential backoff
- ✅ Búsqueda automática de matches (serial/MAC/hostname)
- ✅ Auditoría completa de sincronizaciones
- ✅ Dashboard con estadísticas
- ✅ Admin customizado

**Configuración requerida:**
```ini
OCS_BASE_URL=https://ocs.tu-empresa.local/ocsapi/v1
OCS_USER=usuario_ocs
OCS_TOKEN=token_ocs_aqui
OCS_VERIFY_SSL=True
```

**Vistas disponibles:**
| URL                        | Descripción                             |
| -------------------------- | --------------------------------------- |
| `/yule/`                   | Dashboard principal                     |
| `/yule/equipos/`           | Lista paginada con filtros              |
| `/yule/equipos/<id>/`      | Detalle del equipo                      |
| `/yule/equipos/sin-match/` | Equipos sin vincular a inventario local |
| `/yule/historial/`         | Auditoría de sincronizaciones           |

**3 formas de sincronizar:**

1. **Web UI** (Recomendado para pruebas)
   ```
   https://192.168.1.250:6060/yule/ → Botón "Sincronizar ahora"
   ```

2. **Django Admin**
   ```
   https://192.168.1.250:6060/admin/yule/configuracionyule/
   ```

3. **Command Line** (Automatización)
   ```bash
   docker exec -it sysadmin_django python manage.py sync_ocs --force
   ```

**Troubleshooting:**

| Problema               | Solución                                           |
| ---------------------- | -------------------------------------------------- |
| No conecta a OCS       | Verificar URL, credenciales, certificados SSL      |
| Equipos sin vincular   | Usar búsqueda de matches por serial/MAC en detalle |
| Sincronización lenta   | Aumentar timeout en client.py (default: 15s)       |
| Error 401 Unauthorized | Regenerar token en OCS Admin                       |

---

## 📋 Tareas Críticas Pendientes

1. **Archivos sensibles fuera de OneDrive** (PC de desarrollo): `.env`, `sysadmin_data.dump`, `*.sqlite3`, `nginx/certs/`, `backend/media/` no deben quedar en carpetas sincronizadas.
2. **Etiquetas QR viejas**: las impresas antes de 2026-10-19 piden login al escanearlas. Reimprimir las que deban verse sin sesión.
3. **Tests**: ✅ **1013 OK** (6 omitidas en Windows: las 4 del acta, que piden WeasyPrint real, y las 2 de concurrencia, que piden PostgreSQL). En el CI no se omite ninguna.
4. **Cron del inventario de software**: corre solo a las **03:07**. En un servidor nuevo: `sudo bash /opt/sysadmin/app/deploy/instalar_cron_software.sh`.

---

## 📝 Documentación Completa

Para documentación técnica detallada, configuración avanzada, y arquitectura:

**Ver:** [SYSADMIN_HANDOFF.md](SYSADMIN_HANDOFF.md)

**Etiquetas QR — tamaño e impresión:** [ETIQUETAS_IMPRESION.md](ETIQUETAS_IMPRESION.md) (plaqueta física **50 × 30 mm**, definida en `.label` de `etiqueta_pdf.html`)

Este documento contiene:
- Detalles de cada etapa implementada
- Modelos de datos completos
- Estructura de ficheros
- Configuración Django (INSTALLED_APPS, settings)
- Instrucciones para patching
- Cambios históricos (changelog)

---

## 🎨 Design System

El proyecto utiliza un design system consistente:

**Colores:**
- `--sa-primary-light`: Principal suave
- `--sa-primary-dark`: Principal oscuro
- `--sa-bg`: Fondo principal
- `--sa-border`: Bordes

**Fuentes:**
- `Sora`: Interfaz (headings)
- `JetBrains Mono`: Código y datos técnicos

**Componentes:**
- `sa-card`: Tarjetas
- `sa-table`: Tablas
- `sa-stat-*`: Estadísticas
- Bootstrap 5.3 para todo lo demás

---

## ⚙️ Información del Servidor

```
IP: 192.168.1.250
SO: Ubuntu Server 22.04 LTS
Red: LAN Interna
BD: PostgreSQL 15 en contenedor
```

---

## 📅 Changelog

### 2026-12-10 — v1.15.3 · Valores inválidos en la importación y panel de Reportes (en producción desde el 2026-12-10)

- **Importación por Excel**: la vista previa avisa de los valores que la base no acepta (una IP como «N/A», un número fuera de rango o con demasiados dígitos, un estado que no existe), con la columna y el motivo. Antes la fila salía OK y fallaba al confirmar.
- **Panel de Reportes**: «Inventario por tipo» cuenta igual que los reportes PDF y Excel; las escrituras distintas de un mismo tipo suman en una sola fila.

### 2026-12-09 — v1.15.2 · Tipos de dispositivo en Soporte y Reportes (en producción desde el 2026-12-09)

**Soporte y los reportes de inventario usan todos los tipos de dispositivo**, no solo los 5 fijos.

- **Reportes PDF y Excel de inventario**: el resumen por categoría incluye los tipos creados (Diadema, Mouse, Cámara Web…) y suma las escrituras distintas de un mismo tipo. Las casillas para filtrar por tipo muestran todos los tipos.
- **Reportar una falla** (formulario público): se puede elegir cualquier tipo existente; no se pueden crear tipos nuevos desde ahí.
- **Importación por Excel**: un texto más largo de lo que admite su columna (marca, modelo, serial…) sale como error en la vista previa, con la columna y el máximo, y ya no da un error del servidor al confirmar. Las columnas «ID», «Última actualización» y las de garantía calculada se ignoran al importar.

### 2026-12-09 — v1.15.1 · Tipos de dispositivo en la importación por Excel (en producción desde el 2026-12-09)

**La importación de activos por Excel reconoce los tipos igual que los formularios**: «Portatil», «portátil» o «DIADEMA» usan el tipo que ya existe, y un tipo nuevo escrito de varias formas en el mismo archivo se crea una sola vez.

- **La vista previa avisa** con la etiqueta «tipo nuevo» en cada fila que lo crea y un aviso arriba con la lista, para revisar la escritura antes de confirmar.
- **Un tipo de más de 50 caracteres** sale como error en la vista previa (antes daba un error del servidor al confirmar).
- **La plantilla** ya no dice que el tipo debe ser uno de los 5 fijos.
- **Sigue con la lista fija** (seguimiento): Soporte y Reportes (resuelto en v1.15.2).

### 2026-12-09 — v1.15 · Tipos de dispositivo nuevos desde el catálogo (en producción desde el 2026-12-09)

**En «Nuevo/Editar modelo de catálogo» el desplegable de tipo termina en «+ Crear tipo nuevo…»**: al elegirla aparece la casilla para escribirlo, y el tipo creado sale después en el formulario de activo y en los filtros de activos y de catálogo.

- **Por qué antes no se podía.** El campo para escribir un tipo nuevo existía desde septiembre, pero la pantalla del catálogo reutilizaba la plantilla del activo, que nunca lo pintaba (tampoco las especificaciones). Ahora el catálogo tiene su propia pantalla.
- **Sin duplicados.** Lo escrito se compara sin mayúsculas ni tildes contra los tipos que ya existen: «impresora» usa «Impresora», «Portatil» usa «Portátil». «UPS» se guarda tal cual. Al filtrar por un tipo salen también los registros guardados con otra escritura del mismo nombre.
- **Los formularios arrancan en blanco** y no aceptan un tipo que no esté en la lista.
- **Sigue con la lista fija** (seguimiento): la importación por Excel (resuelto en v1.15.1), Soporte y Reportes.

**Pruebas**: 1063 OK (41 nuevas; 6 omitidas en Windows, 2 en el contenedor de producción, ninguna en `test-postgres`).

### 2026-11-10 — v1.14.1 · La limpieza de archivos ya no borra lo que no puede juzgar (en producción desde el 2026-11-10)

Secuela del incidente del 1-nov, en el que la limpieza semanal borró archivos que **sí** estaban en uso (arreglado el 5-nov) y se restauraron desde respaldo.

- **El barrido de archivos de media informa, no borra.** Listaba como «huérfano» todo archivo sin una fila que lo referenciara y lo borraba a los 30 días. En producción eso incluía **7 actas firmadas escaneadas reales** cuya fila ya no existía: ~3,7 MB de documentos que se habrían destruido en diciembre. Ahora el cron semanal **dice cuáles son** y termina con «no se borraron»; borrarlos exige `--borrar-media-huerfana` a mano, mirando antes la lista. Un archivo sin referencia puede seguir siendo un documento legal.
- **Las pruebas ya no escriben en el `media` de la instalación.** Varias subían archivos de verdad sin aislar `MEDIA_ROOT`, y como la verificación del despliegue manda correr la suite *dentro del contenedor de producción*, cada ejecución dejaba una copia: había **87 archivos basura** acumulados (de 8 y 9 bytes). Ahora el *runner* de pruebas le da a toda la suite un `MEDIA_ROOT` temporal — comprobado en producción: 141 archivos antes de correr la suite y 141 después.
- **Y dejan de depender del entorno donde corren.** `MEDIA_ACCEL_REDIRECT` vale distinto en desarrollo y en producción, y dos pruebas que leían el contenido de un archivo servido fallaban **solo dentro del contenedor**, con un error que ni local ni el CI podían ver. El *runner* lo fija también, así que la suite mide siempre el mismo camino salvo que una prueba pida lo contrario.
- **Auditoría de integridad** (detalle en `SYSADMIN_HANDOFF.md`): los 426 archivos del despliegue coinciden byte a byte con `master`, la base tiene el mismo esquema que el respaldo (47 tablas, 448 columnas), ninguna tabla perdió filas y las 48 referencias de archivo tienen su archivo en disco.

**Pruebas**: 1022 OK (6 omitidas en Windows; en el CI ninguna).

### 2026-11-05 — v1.14 · Módulo de Configuración (en producción desde el 2026-11-05)

**Lo que antes era una constante en el código o una variable del `.env` ahora se cambia desde `/administracion/` y surte efecto en la petición siguiente, sin reiniciar el contenedor.**

- **Catálogo de módulos** en base de datos (10 módulos): se encienden y apagan desde `/administracion/modulos/`. Un módulo apagado **desaparece del menú y del tablero, y todas sus URL dan 404** antes de llegar a la vista, también a un superusuario. Los 4 esenciales (Inventario, Usuarios, Administración, Configuración) no se pueden apagar, ni forzando el POST ni con un `UPDATE` a mano en la tabla. Licencias y Préstamos vienen apagados a propósito.
- **Matriz de roles y permisos editable** (`/administracion/roles/`): 10 módulos × 3 roles, una celda por clic. La columna del superadministrador es fija y la vista la rechaza aunque se mande el POST a mano. Los permisos se leen **por un único punto** (`nivel_permiso`), así que no quedan dos verdades sobre quién puede qué.
- **Seguridad configurable** (`/administracion/seguridad/`): minutos de sesión, intentos antes de bloquear, horas de bloqueo y longitud mínima de contraseña. `horas_de_bloqueo = 0` significa **bloqueo que no caduca**, no «sin bloqueo»; se sale con los comandos `axes_reset*`.
- **Correo** (`/administracion/correo/`): servidor SMTP, contraseña, remitente, botón para **probar el envío** y para reintentar la cola. Los correos de la cola salían como `webmaster@localhost`; ahora llevan el remitente configurado. Y los errores del servidor se guardan con la contraseña tachada: si el SMTP rechazaba el login repitiendo la credencial en su respuesta, esa credencial quedaba **en texto plano** en la cola y en cada respaldo (también en base64, que es como viaja en el `AUTH`).
- **Retención de datos** (`/administracion/datos/`): cuántos días se guardan el historial y los archivos de media, con un botón que **simula la limpieza** y dice qué borraría sin borrar nada. La limpieza semanal incluye ahora las tablas de `axes`, que con el bloqueo sin caducidad ya no se purgaban solas. **Si la retención no se puede leer, la limpieza no borra nada y lo dice**: antes caía a 365 días y borraba con ese número, lo que en una instalación con retención mayor destruía lo que el administrador había elegido conservar.
- **Auditoría de la configuración**: todo cambio deja renglón, y **ningún secreto llega nunca a la auditoría** (se registra `(cambiada)`).
- **Ningún valor de la pantalla puede tumbar la aplicación**: los seis campos numéricos tienen tope arriba y abajo, y los lectores los acotan además al leerlos, porque un `UPDATE` directo se salta los validadores del modelo. Sin eso, un `999999999` en «minutos de sesión» daba **500 en cada petición autenticada** y uno en «retención» reventaba el cron de limpieza sin que nadie lo viera.

**Un paso del despliegue no es automático** y en esta versión hubo que hacerlo a mano: el cron de limpieza vive en `/etc/cron.d` del host, no viaja con la imagen, y hay que reinstalarlo con `sudo` (`GUIA_DEPLOY_PASO_A_PASO.md` §7c). Ya está hecho; sin él la pantalla de retención no tendría efecto sobre la limpieza semanal.

**Pruebas**: 1013 OK (6 omitidas en Windows).

### 2026-10-28 — v1.13.1 · Robustez, acta que aprovecha la hoja y arreglo del borrado en la bóveda (en producción desde el 2026-10-28)

**Acta de mantenimiento: tamaño dinámico.** Antes el acta arrancaba en 8,5 pt y solo sabía achicarse; con poco contenido dejaba un bloque de ~5 cm en blanco antes de las firmas. Ahora:
- 7 escalas (11 pt → 6,8 pt) y gana **la más grande que entra en una sola hoja**, buscada por bisección (3 renders en vez de 7, para no alargar la descarga).
- Un segundo render **reparte el blanco**: mide la página ya maquetada y estira el cuadro de observaciones hasta las firmas, que es donde el espacio sirve para escribir a mano.
- La reserva del pie era de 11,6 em fijos (el peor caso: nombre y cargo en dos renglones en ambas firmas) con un pie real de 8,6 em; ahora se ajusta **al pie medido de cada acta**.
- Si no se puede medir o si al estirar el acta se pasara a dos hojas, se usa la disposición de siempre: **la regla de una sola hoja nunca depende de esto**.

**Bóveda de contraseñas: error 500 al borrar.** La página de confirmación (tanto de un vault como de una credencial) usaba `{% url volver_url **volver_kwargs %}`, y el tag `{% url %}` de Django no desempaqueta diccionarios: la plantilla no compilaba. Ahora la URL se resuelve en la vista. Las pruebas que había solo hacían `POST` (que redirige sin renderizar), por eso la suite no lo veía; se agregaron dos que **abren** ambas páginas.

**Robustez de mantenimiento** (pendientes menores de las revisiones de v1.13):
- **Iniciar**: la fila del activo se bloquea con `select_for_update`, así que dos clics simultáneos ya no abren dos preventivos del mismo equipo.
- **Iniciar**: la consulta de software a OCS salió **fuera** de la transacción (con OCS caído tardaba hasta ~45 s con los bloqueos tomados) y no se llama si el equipo ya tiene un preventivo abierto.
- **Acta firmada**: se valida por los primeros bytes (PDF, JPEG, PNG), no solo por la extensión.
- **Reabrir**: no reabre si el equipo ya tiene otro preventivo abierto.
- **Calendario**: no muestra la programación de equipos dados de baja, igual que el tablero.
- **Historial**: buscar "Nombre Apellido" encuentra las órdenes de ese técnico (antes se miraban nombre y apellido por separado).

**Pruebas**: 723 OK. Las del acta corren con WeasyPrint real en CI, en Linux y **dentro del contenedor de producción**; las de concurrencia solo en PostgreSQL (job `test-postgres` del CI).

### 2026-10-27 — v1.13 · Mantenimiento v2 + importación de contraseñas desde Excel (en producción desde el 2026-10-27)

- ✅ **Mantenimiento rediseñado por equipo**: pantalla principal con tarjetas y pestañas (Por hacer, En garantía, Al día, Historial, Fallas reportadas), programación (garantía + ciclo de 12 meses desde el último preventivo completo, fecha programada opcional, sin rojos), checklists por tipo editables desde la app (`PlantillaChecklist`, `PuntoPlantilla`; portátil y escritorio precargados) y preventivo con puntos Bien / Con falla / No aplica
- ✅ **Acta de mantenimiento de una hoja carta** (PDF con QR, checklist en dos columnas, hasta 3 fotos y firmas) generada desde los datos congelados al cerrar (`datos_acta`); **acta firmada** subible (PDF/JPG/PNG, 10 MB) y aviso de las que faltan; Reabrir una orden cerrada
- ✅ Correctivos con formulario nuevo (Diagnóstico y Solución, estado final); técnico = cuenta que cierra (`CustomUser.cargo`); código y versión del acta en Administración › Configuración
- ✅ **Planes por categoría retirados**; avisos de la campana, calendario, dashboard ("Les toca mantenimiento"), Excel (En garantía, Estado final, Técnico), hoja de vida y PDF de reportes usan la programación y el checklist
- ✅ Órdenes anteriores en solo lectura (formato 1)
- ✅ Incluye la **importación de contraseñas desde Excel** (Etapa A, ver entrada del 2026-10-23)
- ✅ Migraciones `mantenimiento/0009` a `0015`, `accounts/0003_customuser_cargo`, `administracion/0004_acta_mantenimiento`
- ✅ Suite **711 OK**: en Windows/SQLite con 4 omitidas (3 del acta, que necesitan WeasyPrint real, y la de concurrencia de PostgreSQL) y en Linux con WeasyPrint real con 1 omitida (la de PostgreSQL). Las pruebas del acta confirman con WeasyPrint real que cabe en una sola hoja carta

### 2026-10-23 — Importación de contraseñas desde Excel (rama `feat/importar-contrasenas`, pendiente de despliegue)

- ✅ **Contraseñas › Importar desde Excel**, dentro de cada bóveda: plantilla `plantilla_importar_contrasenas.xlsx`, vista previa por fila (nuevas / ya existen / con error) y confirmación. Encabezados flexibles ("Clave", "Password"…), claves numéricas sin `.0`, URL sin esquema → `https://`, máx. 1.000 filas / 5 MB
- ✅ Seguridad: la clave se cifra al leer el archivo; ni la sesión, ni el HTML, ni la bitácora (`importacion_excel`) la contienen. Solo `passwords: escritura` (superadmin)
- ✅ Endurecida tras la revisión final: doble clic en Confirmar no duplica (bloqueo por bóveda + lote de la vista previa); un Excel con celdas con formato lejos de los datos o con varias hojas se lee en modo streaming; las claves que Excel alteró (fecha u hora, VERDADERO/FALSO, porcentaje, moneda, números de más de 15 cifras, #N/A) salen con error; aviso de columnas no reconocidas y de falta de Usuario; si las columnas parecen pegadas en otro orden no se importa nada; las filas de ejemplo de la plantilla no se importan; sin claves en logs ni en archivos temporales (`FILE_UPLOAD_MAX_MEMORY_SIZE` = 6 MB)
- ✅ Arreglos de la auditoría final: el Excel subido no toca el disco ni en Django (solo en memoria; más de 6 MB se rechaza sin leerlo) ni en nginx (buffer de 6 MB en la ruta de importar); archivos fabricados acotados (fila más allá de la 1.048.576, partes del zip de más de 5 MB o 20 MB en total descomprimido, cientos de hojas declaradas); la vista previa en sesión tiene tope de 2 MB; los nombres de equipo sin dominio (SRV-DC01) y las descripciones en la columna URL ya no bloquean el archivo, y el aviso dice qué columna y por qué (si ese valor queda como nota, que no se cifra, la fila avisa «Revisa»); una fila con la clave y la URL corridas sale con error; los errores de Estado/Fecha y un archivo sin encabezados no muestran valores; `limpiar_historial` borra las sesiones vencidas
- ✅ Suite **511 OK** (1 omitida: la prueba de concurrencia solo corre en PostgreSQL)

### 2026-10-22 — v1.12.1 · Correcciones tras salir a producción

- ✅ **Fechas que se borraban al editar** (`8d759c0`): con `es-co`, los `DateInput` renderizaban `14/03/2025` y el `<input type="date">` solo acepta `2025-03-14`; el navegador descartaba el valor y al guardar la fecha quedaba vacía (p. ej. la fecha de compra del activo). Se fija `format="%Y-%m-%d"` en los 11 campos de fecha (inventario, licencias, préstamos, mantenimiento, bóveda y documentos). Test `CamposFechaFormatoISOTests` revisa todos los formularios
- ✅ **Lista de activos y catálogo daban error 500** (`31903ce`): imports relativos rotos tras dividir `inventario/views`. Test de humo `SmokeVistasTests` abre las páginas de cada módulo
- ✅ **Pillow 12.3.0 → 13.0.0** (`8be9ae3`): 24 CVE; QR, actas PDF y Excel verificados con la imagen real
- ✅ **OCS: PHP parcheado contra php2shell** (CVE-2026-109618/109619): `php8.1` `2ubuntu2.25` → `2ubuntu2.28` en `ocsinventory-server`; `patch_ocs_server.sh` lo reaplica. SysAdmin no usa PHP
- ✅ **OCS: la API `/ocsapi` exige usuario y contraseña** (antes cualquiera en la LAN leía el inventario); clave de la API rotada a 28 caracteres. Sin cambios en Yule ni en los agentes
- ✅ Suite **469/469 OK** (SQLite y PostgreSQL) · CI en verde

### 2026-10-19 — v1.12.0 · Auditoría de seguridad y hardening

- ✅ **Dependencias**: Django 4.2 (sin soporte) → **5.2.18 LTS**, gunicorn 22 → 23 (CVE request smuggling), WeasyPrint 60.2 → 70 (6 CVEs), psycopg2, openpyxl y django-htmx al día. `pip-audit` sin hallazgos. Se quitó `python-decouple`
- ✅ **Bóveda**: solo superadmin/admin ven secretos; límite de 5 intentos del código de acceso; clave Fernet propia en producción + comando `rotar_clave_vault`; un secreto ilegible muestra aviso en vez de error 500
- ✅ **QR público por token** (no enumerable); URL vieja por id con login
- ✅ **Documentos**: lista blanca de extensiones y máximo 50 MB
- ✅ **Excel**: ninguna celda exportada se guarda como fórmula (formula injection)
- ✅ **Actas PDF**: solo se guardan en disco si el usuario tiene escritura
- ✅ **Campana de notificaciones**: recalcula como mucho cada 5 min por usuario
- ✅ **nginx**: CSP mínima, sin `X-XSS-Protection` obsoleto
- ✅ **Contenedor Django sin root** (usuario `app`, UID 1000), sin `build-essential`, código dentro de la imagen; permisos del servidor 755/644 y `.env` 600
- ✅ **Settings**: sin `SECRET_KEY` aleatoria ni SQLite de respaldo en `base.py`; `TRUSTED_ORIGINS` obligatorio; sesión por defecto 30 min
- ✅ **CI**: `pip-audit` y tests con PostgreSQL bloquean
- ✅ **Refactor**: `inventario/views.py` → paquete de 5 módulos; `reports/views.py` → `views` + `datos` + `excel_estilo`; `sync_software.py` → `software_sync_flota.py`
- ✅ **OCS**: contraseña root de MySQL rotada
- ✅ Suite **465/465 OK** (SQLite y PostgreSQL)

### 2026-09-24 — v1.10.0 · Seguridad del login + HTTPS interno (Fase 7)

- ✅ **django-axes 8.3.1**: rate limit/lockout del login (5 intentos fallidos por usuario+IP → bloqueo con cooloff 1h). Reemplaza el middleware custom `LoginRateLimitMiddleware`. Reset del contador con login exitoso (`AXES_RESET_ON_SUCCESS`). `django-axes==8.3.1` agregada a `requirements.txt`
- ✅ **Mensajes de error genéricos**: `SysAdminAuthenticationForm` ("Usuario o contraseña incorrectos.") — no revela si el usuario existe; mensaje propio para cuenta inactiva
- ✅ **Auditoría de intentos fallidos**: signals en `accounts/signals.py` registran `login_fallido` y `cuenta_bloqueada` (usuario + IP) en `RegistroAuditoria` (módulo `auth`)
- ✅ **Password validators**: min 10 caracteres + similitud con atributos + comunes + numéricos
- ✅ **Headers de seguridad**: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin` (verificados en runtime)
- ✅ **Cookies de sesión**: `HttpOnly`, `SameSite=Lax`, sesión expira al cerrar navegador; timeout por inactividad configurable con `SESSION_COOKIE_AGE` (default 180 s) + `SESSION_SAVE_EVERY_REQUEST=True`
- ✅ **HTTPS interno LAN**: cert autofirmado en `nginx/certs/` (CN=192.168.1.250, 825 días); nginx con server 443 ssl + redirect 301 de HTTP; accesos `https://192.168.1.250:6060` y `http://...:6061` → https
- ✅ Suite automatizada **313/313 OK al cerrar esta fase** (hoy **404/404**) · `manage.py check` 0 issues · `makemigrations --check` sin cambios

### 2026-09-29 — v1.11.0 · Inventario de software por activo + vista global + cron diario

- ✅ **`SoftwareInstalado`**: una fila por (activo, nombre, versión) con editor, fecha de instalación, última vez visto, fecha de retiro y si sigue presente. Lo retirado no se borra. Migración `0009_softwareinstalado`
- ✅ **Vista por activo** `/inventario/<pk>/software/` y **vista global** `/inventario/software/` (qué programas hay y en cuántos equipos)
- ✅ **Las vistas leen de la base**, no de OCS. Antes cada visita era un request a OCS; con 24 equipos, 24 requests por página
- ✅ **Solo se escriben diferencias**: un reporte idéntico da 0 escrituras
- ✅ **Las bajas solo se cuentan si el reporte llegó de verdad**: un OCS caído o un equipo no vinculado no vacían la base (si no, el lunes "reinstalaría" los 122 programas del fin de semana)
- ✅ **Cron diario a las 03:07** (`/etc/cron.d/sysadmin-sincronizar-software`), log en `/var/log/sysadmin-software-sync.log`
- ✅ **`sincronizar_software`**: comando CLI con `--dry-run`, `--verbose`, `--activo`, `--pausa`; errores aislados por equipo
- ✅ Hook que lee el software de los activos recién vinculados, sin tumbar el sync de hardware si falla
- ✅ Suite automatizada **404/404 OK**

### 2026-09-17 — v1.9.1 · Hoja de vida por activo + Reporte PDF de activos con mantenimiento

- ✅ **Hoja de vida por activo** (HTMX): búsqueda por serial/marca/modelo desde `/mantenimiento/hoja-de-vida/`; botones "Hoja de vida" en las listas de órdenes y planes
- ✅ **PDF de hoja de vida multi-página** (`mantenimiento_hoja_vida_pdf`): fichas de identificación + historial de mantenimiento + checklist + estado de partes (OCS) + software snapshot, generado con WeasyPrint
- ✅ **Reporte de activos con mantenimiento** (`mantenimiento_reportes_activos_pdf`): una fila por activo con al menos un mantenimiento cerrado (serial, marca/modelo, tipo, fecha del último mantenimiento)
- ✅ Suite automatizada **271/271 OK** · `manage.py check` 0 issues

### 2026-09-10 — v1.9.0 · Detección de vencimiento de licencias + Gestión de cuentas

- ✅ Ejecutados los **9 commits del sprint** (grupo §13 del resumen de sesión): `1565d08`→`5094cba` (security, QR, mantenimiento, soporte, licencias, prestamos, cobertura, drift, docs). Working tree limpio, suite 203/203 previo a commits.
- ✅ **Detector de licencias en notificaciones** (`c9f18ac`): nuevo tipo `licencia` en la campana + choice `contrato` en `TIPOS_LICENCIA`. `_detectar_licencias` marca vencidas / por vencer (≤7 días), excluye canceladas y sin fecha; integrdo en `generar_notificaciones` solo para roles con acceso a `licencias`. Migraciones `licencias/0002` + `notificaciones/0002`. 6 tests nuevos.
- ✅ **Gestión de cuentas de usuario** (`36d58bb`): `/administracion/cuentas/` — listado con búsqueda HTMX, crear con contraseña temporal (una sola vez), cambiar rol, activar/desactivar y resetear contraseña. `is_superuser`/`is_staff` **solo para rol `superadmin`**. Guardas anti auto-desmoción/auto-desactivación. 8 tests nuevos.
- ✅ Verificación final: suite **217/217 OK** · `manage.py check` 0 issues · `makemigrations --check` sin cambios · `.env` y `db.sqlite3` no versionados.

### 2026-09-10 — Fase 4: Tests de cobertura

- ✅ Tests para las 7 apps sin cobertura: `core`, `usuarios`, `mantenimiento`, `documentos`, `passwords`, `reports`, `yule` (81 tests nuevos)
- ✅ CRUD completo + permisos por rol + login required en cada módulo
- ✅ PDFs de `reports` probados con WeasyPrint mockeado en `sys.modules` (sin GTK)
- ✅ Fix bug producción: `passwords` registraba `AccesoLog` después de borrar el vault/credencial → `ValueError: save() prohibited`; el log ahora se escribe antes del `delete()`
- ✅ Suite completa: **153/153 tests OK**, `manage.py check` 0 issues

### 2026-09-10 — v1.5.0 · Fase 3 completa (checklist + criticidad + calendario + reportar)

- ✅ **Checklist por orden**: `ChecklistItem` con plantilla en `PlanMantenimiento`; al crear una orden con plan asociado se copian los items como lista de chequeo; toggle HTMX con barra de progreso en el detalle de orden
- ✅ **Criticidad de planes**: campo `criticidad` (`baja/media/alta`) con badge de color en la tabla de planes y el detalle del plan
- ✅ **Calendario de mantenimiento**: FullCalendar CDN + endpoint JSON con ordenes (por fecha de apertura) y planes preventivos (por proxima ejecucion), colores por estado/criticidad
- ✅ **Portal de reporte de fallas**: `/mantenimiento/reportar/` accesible para cualquier usuario autenticado (rol lectura incluido); crea orden en estado `reportada`, tipo `correctivo`, prioridad `alta`
- ✅ **Management command** `generar_notificaciones_mantenimiento` (idempotente: 1 notificación por usuario, sin duplicados al correr 2 veces)
- ✅ 12 tests nuevos en `mantenimiento/tests.py` → suite total **153/153 OK**
- ✅ Migración `mantenimiento/0002_planmantenimiento_criticidad_and_more`

### 2026-09-10 — v1.6.0 · Fase 4: Helpdesk / Tickets (app `soporte`)

- ✅ Nueva app `soporte`: modelo `Ticket` (asunto, descripcion, prioridad, estado abierto/en_proceso/resuelto/cerrado/escalado, solicitante, asignado_a)
- ✅ Portal de creación abierto a cualquier usuario autenticado (`@login_required`); lista/detalle exigen `soporte` lectura; asignar/editar/escalar exigen escritura (módulo nuevo en `PERMISOS_POR_ROL`)
- ✅ Notificación tipo `aviso` al asignar un ticket (`aviso_usuario`, idempotente por `objetokey=ticket:{pk}` — sin duplicados al reasignar)
- ✅ **Escalar ticket → orden de mantenimiento**: botón en el detalle que crea `OrdenMantenimiento` correctiva/abierta con FK `ticket` y prioridad heredada; el ticket pasa a estado `escalado` (no permite duplicar la orden)
- ✅ FK opcional `ticket` en `OrdenMantenimiento` (SET_NULL)
- ✅ Sidebar: enlace "Soporte" condicional por rol
- ✅ 14 tests nuevos en `soporte/tests.py` → suite total **167/167 OK**
- ✅ Migraciones `soporte/0001_initial` + `mantenimiento/0003_ordenmantenimiento_ticket`

### 2026-09-10 — v1.7.0 · Fase 5: Licencias de software (app `licencias`)

- ✅ Nueva app `licencias`: modelo `LicenciaSoftware` (nombre, versión, proveedor, clave/serial, tipo, cantidad, fecha compra/vencimiento, costo, estado, responsable, equipos cubiertos M2M a `inventario.Activo`, observaciones)
- ✅ Estado efectivo calculado: `activa / por_vencer (≤7d) / vencida / cancelada` derivado de vencimiento y estado manual
- ✅ CRUD completo: lista con filtros + estadísticas + detalle + crear/editar/eliminar (confirmación)
- ✅ Exportación **Excel** con headers REDIHOS azul + **PDF** vía WeasyPrint (mock en tests) — patrón `CAMPOS_LICENCIAS` extraíble
- ✅ Módulo `licencias` añadido a `PERMISOS_POR_ROL`: superadmin/admin = escritura; tecnico/lectura = lectura
- ✅ Sidebar: enlace "Licencias" entre Mantenimiento y Documentos
- ✅ Filtro genérico `get_item` para dict en plantillas (`accounts/templatetags/permisos_extras.py`)
- ✅ 19 tests en `licencias/tests.py` → suite total **186/186 OK**
- ✅ Migración `licencias/0001_initial` (generada y validada en BD limpia temporal)

### 2026-09-10 — v1.8.0 · Fase 6: Préstamos de equipos (app `prestamos`)

- ✅ Nueva app `prestamos`: modelo `Prestamo` (activo FK a `inventario.Activo`, solicitante FK a usuario, fecha préstamo, devolución prevista/real, destino, observaciones)
- ✅ Estado calculado: `devuelto > vencido (prevista pasada) > activo`; `dias_retraso` para vencidos
- ✅ Validación de préstamo vigente: un equipo no puede prestarse dos veces mientras no se registre devolución
- ✅ CRUD + "Registrar devolución" (POST, idempotente) — sin eliminar para preservar el historial
- ✅ Lista con filtros (búsqueda + estado) y estadísticas (total/activos/vencidos/devueltos)
- ✅ Módulo `prestamos` añadido a `PERMISOS_POR_ROL`: superadmin/admin/tecnico = escritura; lectura = lectura
- ✅ Sidebar: enlace "Préstamos" tras Licencias
- ✅ 16 tests en `prestamos/tests.py` → suite total **202/202 OK** · `manage.py check` 0 issues
- ✅ Migración `prestamos/0001_initial` (generada y validada en BD limpia temporal)
- 🏁 **Plan por fases completado** (1-6)

### 2026-09-10 — v1.8.1 · Corrección de BD local + drift de migraciones

- ✅ `db.sqlite3` local reconstruida de cero (historial de migraciones inconsistente pre-existente sin `accounts_customuser` y sin datos de negocio): `migrate` aplica las **42 migraciones** en orden; superuser dev `admin` (superadmin) y singleton `ConfiguracionSistema` creados. BD antigua respaldada en `backend/db.sqlite3.legacy_20260910`.
- ✅ Drift resuelto: `yule/0002` (renombres de índices) y `administracion/0002` (choices de `modulo` con los módulos Fases 4-6); `makemigrations --check` → *No changes detected*.
- ✅ Suite completa **202/202 OK** · `manage.py check` 0 issues.

### 2026-09-10 — Fase 2: Etiquetas QR para activos

- ✅ Código QR por activo (URL de la ficha) en PNG
- ✅ PDF de etiqueta individual (50×30 mm) con datos del equipo
- ✅ Selección masiva de activos → PDF con hasta 8 etiquetas por hoja A4
- ✅ Vista previa del QR en la ficha del activo + botones en lista y tabla
- ✅ Dependencia nueva `qrcode==8.2`
- ✅ Registro de fases en `FASES.md`

### 2026-09-10 — Fase 1: Módulo de Administración (roles, permisos y auditoría)

- ✅ Roles `superadmin`/`admin`/`tecnico`/`lectura` + matriz de permisos
- ✅ Decorador `@requiere_permiso` aplicado en todas las vistas de los módulos
- ✅ Nueva app `administracion`: auditoría de eventos (incl. login/logout) y configuración del sistema
- ✅ Sidebar condicional por rol (template tag `tiene_permiso`)
- ✅ WeasyPrint con imports locales (herramientas de desarrollo locales habilitadas)
- ✅ Tests automatizados: 61/61 OK (suite completa en `accounts`, `administracion`, `inventario`, `notificaciones`, `yule`)

### 2026-09-09 — Post-v1.1.0: Importación masiva Activos + Usuarios + Plantillas Excel

- ✅ **Importación masiva de Activos**: subir .xlsx → vista previa con estado por fila (OK/Duplicado/Error) → confirmar
- ✅ **Importación masiva de Usuarios**: mismo patrón, vista previa, confirmación
- ✅ **Plantillas Excel descargables** para ambos módulos (botón en UI):
  - Activos: 39 columnas, 2 ejemplos (Portátil/Celular), hoja Instrucciones completa
  - Usuarios: 6 columnas, 2 ejemplos, hoja Instrucciones con formato de nombre
- ✅ Parser robusto: mapea labels exactos de CAMPOS_INVENTARIO, normaliza choices/moneda/fechas/booleanos
- ✅ Race guard: doble verificación de serial/documento en confirmación
- ✅ Botón "Descargar plantilla" en ambas pantallas de importación
- ✅ Commit `d952a6f`

### 2026-09-04 — Post-v1.1.0: Reportes configurables

### 2026-09-03 — v1.1.0: Catálogo en activos, fixes y módulo Documentos

- ✅ Nuevo módulo `documentos`: repositorio de manuales, procedimientos, políticas y documentos generales
- ✅ Campo `Activo.catalogo` (FK a `CatalogoModelo`) con autocompletado de marca/modelo en el formulario
- ✅ Campo `Activo.nombre_equipo` para equipos de escritorio/portátil
- ✅ Fix de errores 500 en mantenimiento, asignaciones, reportes y exportación PDF
- ✅ Fix visual de stat-cards en detalle de activo
- ✅ Mejoras en exportación Excel de inventario (48 columnas con estilo)
- ✅ PDFs de actas y reportes abren en nueva pestaña
- ✅ Puerto de acceso cambiado a `6060` (evita `ERR_UNSAFE_PORT`)
- ✅ Healthcheck en contenedor Django y dependencia `condition: service_healthy` para Nginx
- ✅ Commit `d9ee7cd` tag `v1.1.0`

### 2026-06-05 — Yule 7B Completada

- ✅ Sincronización OCS Inventory implementada (~1900 líneas)
- ✅ Modelos: EquipoOCS, SincronizacionLog, ConfiguracionYule
- ✅ Cliente con retry logic exponencial (1s, 2s, 4s)
- ✅ 7 vistas web + 5 templates responsive
- ✅ Admin customizado con badges y estadísticas
- ✅ Management command `sync_ocs` con flags
- ✅ Búsqueda automática de matches en inventario
- ✅ Documentación consolidada en README + HANDOFF

### 2026-05-10 — Etapas 4-6 Completadas

- Reportes (4): PDF + Excel, filtros por fecha
- Mantenimiento (5): Planes, órdenes, repuestos
- Contraseñas (6): Vault cifrado, auditoría

### 2026-05-04 — Etapas 0-3 Completadas

- Fundación Django + Docker + Nginx
- Autenticación con sesión 30min
- Gestión de usuarios
- Inventario 5 tipos dispositivos + movimientos

---

## 🤝 Soporte

Para issues, contactar al equipo de sistemas.

Para documentación técnica completa, ver **SYSADMIN_HANDOFF.md**

--- 

**Última actualización:** 2026-09-24  
**Proyecto:** 100% Funcional · Listo para producción
