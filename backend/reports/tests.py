from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from inventario.models import Activo, Asignacion
from usuarios.models import Usuario

CustomUser = get_user_model()


class _FakeHTML:
    def __init__(self, *args, **kwargs):
        pass

    def write_pdf(self, *args, **kwargs):
        return b"%PDF-1.4 fake"


class _FakeWeasyprint:
    HTML = _FakeHTML


def _fake_weasyprint():
    return _FakeWeasyprint()


def _user(rol):
    return CustomUser.objects.create_user(
        username=f"rpt_{rol}_{CustomUser.objects.count()}",
        password="x",
        rol=rol,
    )


class ReportsLoginTests(TestCase):
    def test_index_requiere_login(self):
        resp = self.client.get(reverse("reports:index"))
        self.assertEqual(resp.status_code, 302)


class ReportsIndexTests(TestCase):
    def setUp(self):
        self.user = _user("superadmin")
        self.client = Client()
        self.client.force_login(self.user)

    def test_index_returns_200(self):
        resp = self.client.get(reverse("reports:index"))
        self.assertEqual(resp.status_code, 200)


class ReportsExcelTests(TestCase):
    def setUp(self):
        self.user = _user("superadmin")
        self.client = Client()
        self.client.force_login(self.user)

    def test_inventario_excel(self):
        resp = self.client.get(reverse("reports:inventario_excel"))
        self.assertEqual(resp.status_code, 200)
        self.assertIn("spreadsheetml", resp["Content-Type"])

    def test_usuarios_excel(self):
        resp = self.client.get(reverse("reports:usuarios_excel"))
        self.assertEqual(resp.status_code, 200)
        self.assertIn("spreadsheetml", resp["Content-Type"])

    def test_movimientos_excel(self):
        resp = self.client.get(reverse("reports:movimientos_excel"))
        self.assertEqual(resp.status_code, 200)
        self.assertIn("spreadsheetml", resp["Content-Type"])

    def test_costos_excel(self):
        resp = self.client.get(reverse("reports:costos_excel"))
        self.assertEqual(resp.status_code, 200)
        self.assertIn("spreadsheetml", resp["Content-Type"])

    def test_mantenimiento_excel(self):
        resp = self.client.get(reverse("reports:mantenimiento_excel"))
        self.assertEqual(resp.status_code, 200)
        self.assertIn("spreadsheetml", resp["Content-Type"])

    def test_excel_mantenimiento_columnas_nuevas(self):
        from io import BytesIO

        from openpyxl import load_workbook

        from mantenimiento.models import OrdenMantenimiento

        hoy = timezone.localdate()
        tecnico = CustomUser.objects.create_user(
            username="rpt_tecnico_excel", password="x", rol="tecnico", first_name="Ana", last_name="Técnica"
        )
        activo = Activo.objects.create(
            serial="SN-XLS-1", tipo_dispositivo="portatil", marca="HP", modelo="ProBook", estado="disponible"
        )
        OrdenMantenimiento.objects.create(
            activo=activo, tipo="preventivo", estado="cerrada", fecha_apertura=hoy, fecha_cierre=hoy,
            en_garantia=True, tecnico=tecnico, estado_final="operativo", costo_real=150000,
        )
        OrdenMantenimiento.objects.create(
            activo=activo, tipo="correctivo", estado="cerrada", fecha_apertura=hoy - timedelta(days=1),
            fecha_cierre=hoy, tecnico_asignado="Pedro Viejo", costo_estimado=80000,
        )

        resp = self.client.get(reverse("reports:mantenimiento_excel"))
        self.assertEqual(resp.status_code, 200)
        ws = load_workbook(BytesIO(resp.content)).active
        encabezados = [
            "Fecha apertura", "Fecha cierre", "Tipo", "En garantía", "Estado", "Estado final",
            "Prioridad", "Activo", "Serial", "Técnico", "Costo estimado", "Costo real",
        ]
        self.assertEqual([c.value for c in ws[6]], encabezados)
        preventivo = [c.value for c in ws[7]]
        correctivo = [c.value for c in ws[8]]
        self.assertEqual(preventivo[2:10], ["Preventivo", "Sí", "Cerrada", "Operativo", "Media", "HP ProBook", "SN-XLS-1", "Ana Técnica"])
        self.assertEqual(preventivo[11], 150000)
        self.assertEqual(ws.cell(row=7, column=12).number_format, "$#,##0.00")
        self.assertEqual(correctivo[3], "No")
        self.assertEqual(correctivo[9], "Pedro Viejo")
        self.assertEqual(correctivo[10], 80000)
        self.assertEqual(ws.cell(row=8, column=11).number_format, "$#,##0.00")


class ReportsPDFTests(TestCase):
    def setUp(self):
        self.user = _user("superadmin")
        self.client = Client()
        self.client.force_login(self.user)

    def test_inventario_pdf(self):
        with patch.dict(
            "sys.modules",
            {
                "weasyprint": _fake_weasyprint(),
                "weasyprint.HTML": _fake_weasyprint().HTML,
            },
        ):
            resp = self.client.get(reverse("reports:inventario_pdf"))
        self.assertEqual(resp.status_code, 200)

    def test_usuarios_pdf(self):
        with patch.dict(
            "sys.modules",
            {
                "weasyprint": _fake_weasyprint(),
                "weasyprint.HTML": _fake_weasyprint().HTML,
            },
        ):
            resp = self.client.get(reverse("reports:usuarios_pdf"))
        self.assertEqual(resp.status_code, 200)


class ReportsPermisosTests(TestCase):
    def test_tecnico_puede_ver_index(self):
        user = _user("tecnico")
        self.client.force_login(user)
        resp = self.client.get(reverse("reports:index"))
        self.assertEqual(resp.status_code, 200)


def _crear_usuario(nombre):
    return Usuario.objects.create(
        nombre_completo=nombre,
        documento_identidad=f"DOC-{Usuario.objects.count()}",
        cargo="Analista",
        area="Sistemas",
        correo=f"u{Usuario.objects.count()}@redihos.com",
    )


def _crear_activo(serial, **kwargs):
    defaults = {
        "tipo_dispositivo": "escritorio",
        "marca": "HP",
        "modelo": "EliteDesk",
        "estado": "asignado",
    }
    defaults.update(kwargs)
    return Activo.objects.create(serial=serial, **defaults)


class ReportsActivosPorUsuarioTests(TestCase):
    def setUp(self):
        self.user = _user("superadmin")
        self.client.force_login(self.user)
        self.url = reverse("reports:activos_por_usuario")

    def test_endpoint_requiere_login(self):
        self.client.logout()
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)

    def test_sin_q_muestra_placeholder(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Escribe un nombre o documento")

    def test_sin_resultados_muestra_placeholder(self):
        resp = self.client.get(self.url, {"q": "ZzZ inexistente"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Sin resultados")

    def test_con_resultado_muestra_tarjeta(self):
        persona = _crear_usuario("Maria Rodriguez")
        activo = _crear_activo("SN-ASIG-001")
        Asignacion.objects.create(
            activo=activo,
            usuario=persona,
            fecha_asignacion=timezone.now().date(),
            activa=True,
        )
        resp = self.client.get(self.url, {"q": "Maria"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Maria Rodriguez")
        self.assertContains(resp, "SN-ASIG-001")
        self.assertContains(resp, "1 activo asignado")


class ReportsLugarYGarantiaTests(TestCase):
    def setUp(self):
        self.user = _user("superadmin")
        self.client.force_login(self.user)
        self.url = reverse("reports:index")

    def test_index_lista_activos_por_lugar(self):
        _crear_activo("SN-LUG-001", ubicacion_fisica="Bodega Central")
        _crear_activo("SN-LUG-002", ubicacion_fisica="Bodega Central")
        resp = self.client.get(self.url)
        self.assertContains(resp, "Bodega Central")
        self.assertContains(resp, ">2<", html=False)

    def test_index_incluye_garantia_vencida(self):
        hoy = timezone.now().date()
        _crear_activo(
            "SN-GAR-001",
            fecha_compra=hoy - timedelta(days=400),
            garantia_fabrica_meses=12,
            proveedor="Distribuidora X",
        )
        resp = self.client.get(self.url)
        self.assertContains(resp, "SN-GAR-001")
        self.assertContains(resp, "Vencido")

    def test_index_incluye_garantia_vigente(self):
        hoy = timezone.now().date()
        _crear_activo(
            "SN-GAR-002",
            fecha_compra=hoy,
            garantia_fabrica_meses=24,
            proveedor="Distribuidora Y",
        )
        resp = self.client.get(self.url)
        self.assertContains(resp, "SN-GAR-002")
        self.assertContains(resp, "días")

    def test_index_incluye_garantia_extendida_sin_fabrica(self):
        hoy = timezone.now().date()
        _crear_activo(
            "SN-GAR-003",
            fecha_compra=hoy - timedelta(days=100),
            garantia_extendida=True,
            anios_garantia_extendida=2,
            proveedor="Distribuidora Z",
        )
        resp = self.client.get(self.url)
        self.assertContains(resp, "SN-GAR-003")
        self.assertContains(resp, "días")


class TiposEnReportesTests(TestCase):
    """El resumen por tipo y el filtro de los reportes de inventario cubren los
    tipos creados desde el catálogo o el Excel, no solo los cinco fijos."""

    def setUp(self):
        self.client.force_login(_user("superadmin"))
        for serial, tipo, estado in (
            ("SN-D1", "Diadema", "disponible"),
            ("SN-D2", "diadema", "asignado"),
            ("SN-P1", "portatil", "disponible"),
        ):
            Activo.objects.create(serial=serial, tipo_dispositivo=tipo, marca="M", modelo="X", estado=estado)

    def _fila(self, resumen, etiqueta):
        return next(f for f in resumen if f["label"] == etiqueta)

    def test_resumen_incluye_tipos_creados(self):
        from inventario.models import tipos_disponibles
        from reports.datos import resumen_por_tipo

        resumen = resumen_por_tipo(Activo.objects.all(), tipos_disponibles())
        diadema = self._fila(resumen, "Diadema")
        self.assertEqual(
            (diadema["total"], diadema["disponibles"], diadema["asignados"]), (2, 1, 1)
        )
        self.assertEqual(self._fila(resumen, "Portátil")["total"], 1)
        self.assertEqual(self._fila(resumen, "Monitor")["total"], 0)

    def test_resumen_una_consulta(self):
        from reports.datos import resumen_por_tipo

        qs = Activo.objects.order_by("tipo_dispositivo", "marca")
        with self.assertNumQueries(1):
            resumen = resumen_por_tipo(qs, [("Diadema", "Diadema")])
        self.assertEqual(resumen[0]["total"], 2)

    def test_filtro_con_variante_trae_su_fila_en_el_resumen(self):
        from reports.views import _tipos_a_resumir

        self.assertEqual(_tipos_a_resumir(["diadema"], True), [("Diadema", "Diadema")])
        self.assertEqual(_tipos_a_resumir(["Portátil"], True), [("portatil", "Portátil")])

    def test_valores_de_tipos_lee_la_base_una_vez(self):
        from reports.datos import valores_de_tipos

        with self.assertNumQueries(2):
            valores = valores_de_tipos(["Diadema", "portatil", "celular"])
        self.assertEqual(set(valores), {"Diadema", "diadema", "portatil", "celular"})

    def test_valores_de_tipos_incluye_variantes(self):
        from reports.datos import valores_de_tipos

        self.assertEqual(set(valores_de_tipos(["Diadema"])), {"Diadema", "diadema"})

    def test_excel_inventario_filtra_tipo_creado(self):
        import io

        from openpyxl import load_workbook

        resp = self.client.get(reverse("reports:inventario_excel") + "?tipos=Diadema")
        hoja = load_workbook(io.BytesIO(resp.content)).active
        textos = {str(c.value) for fila in hoja.iter_rows() for c in fila if c.value is not None}
        self.assertTrue({"SN-D1", "SN-D2"} <= textos)
        self.assertNotIn("SN-P1", textos)
        self.assertIn("Diadema", textos)

    def test_pdf_inventario_resume_tipos_creados(self):
        from reports import views

        capturado = {}
        original = views.render_to_string

        def capturar(plantilla, contexto=None, *args, **kwargs):
            capturado.update(contexto or {})
            return original(plantilla, contexto, *args, **kwargs)

        with patch.dict(
            "sys.modules",
            {"weasyprint": _fake_weasyprint(), "weasyprint.HTML": _fake_weasyprint().HTML},
        ), patch("reports.views.render_to_string", side_effect=capturar):
            self.client.get(reverse("reports:inventario_pdf"))
        self.assertEqual(self._fila(capturado["resumen"], "Diadema")["total"], 2)

    def test_opciones_exportar_lista_tipos_creados(self):
        resp = self.client.get(reverse("inventario:exportar_opciones"))
        self.assertContains(resp, 'value="Diadema"')
        self.assertContains(resp, 'value="todos"')

    def test_panel_suma_variantes_de_un_tipo(self):
        resp = self.client.get(reverse("reports:index"))
        por_tipo = {f["label"]: f["total"] for f in resp.context["activos_por_tipo"]}
        self.assertEqual(por_tipo["Diadema"], 2)
        self.assertNotIn("diadema", por_tipo)
        self.assertEqual(por_tipo["Portátil"], 1)
        self.assertEqual(por_tipo["Monitor"], 0)

    def test_panel_no_lista_tipos_sin_activos_fuera_de_los_fijos(self):
        from inventario.models import CatalogoModelo

        CatalogoModelo.objects.create(tipo_dispositivo="Impresora", marca="HP", modelo="M404")
        resp = self.client.get(reverse("reports:index"))
        self.assertNotIn("Impresora", [f["label"] for f in resp.context["activos_por_tipo"]])
