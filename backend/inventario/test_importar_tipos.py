"""Tipos de dispositivo en la importación de activos por Excel.

Desde v1.15 los formularios reusan el tipo existente sin importar mayúsculas ni
tildes. Estas pruebas fijan lo mismo para la importación: una sola regla
(`ResolutorTipos`), sin duplicados dentro del mismo archivo, y con aviso en la
vista previa de los tipos que se van a crear.
"""

from io import BytesIO
from unittest import mock

import openpyxl
from django.contrib.auth import get_user_model
from django.db import DataError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from inventario.forms import ResolutorTipos, resolver_tipo
from inventario.models import Activo, CatalogoModelo

ENCABEZADOS = ["Tipo de dispositivo", "Marca", "Modelo", "Serial", "Estado"]
MENSAJE_TIPO_LARGO = "Error: tipo de más de 50 caracteres"


def _xlsx(filas):
    libro = openpyxl.Workbook()
    hoja = libro.active
    hoja.append(ENCABEZADOS)
    for fila in filas:
        hoja.append(fila)
    contenido = BytesIO()
    libro.save(contenido)
    return SimpleUploadedFile(
        "activos.xlsx",
        contenido.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


class ImportarTiposTests(TestCase):
    def setUp(self):
        usuario = get_user_model().objects.create_user(
            username="importa_tipos", password="testpass123", rol="superadmin"
        )
        self.client.force_login(usuario)

    def _subir(self, filas):
        return self.client.post(reverse("inventario:importar"), {"archivo": _xlsx(filas)})

    def test_tipo_sin_tilde_usa_el_fijo(self):
        r = self._subir([["Portatil", "Lenovo", "T14", "S1", "Disponible"]])
        fila = r.context["filas"][0]
        self.assertEqual(fila["datos"]["tipo_dispositivo"], "portatil")
        self.assertIs(fila["tipo_nuevo"], False)
        self.assertEqual(fila["preview"]["tipo"], "Portátil")
        self.assertContains(r, "Portátil")

    def test_variantes_de_un_tipo_nuevo_dan_uno_solo(self):
        r = self._subir([
            ["diadema", "J", "E1", "S1", "Disponible"],
            ["DIADEMA", "J", "E2", "S2", "Disponible"],
        ])
        tipos = [f["datos"]["tipo_dispositivo"] for f in r.context["filas"]]
        self.assertEqual(tipos, ["Diadema", "Diadema"])
        self.assertTrue(all(f["tipo_nuevo"] for f in r.context["filas"]))
        self.assertEqual(r.context["resumen"]["tipos_nuevos"], ["Diadema"])
        self.assertContains(r, "Se creará 1 tipo nuevo: Diadema.")
        self.assertContains(r, "tipo nuevo</span>", count=2)

    def test_varios_tipos_nuevos_en_plural(self):
        r = self._subir([
            ["Impresora", "HP", "M404", "S1", "Disponible"],
            ["UPS", "APC", "BX1100", "S2", "Disponible"],
        ])
        self.assertContains(
            r, "Se crearán 2 tipos nuevos: Impresora, UPS. Revisa que estén bien escritos antes de confirmar."
        )

    def test_primera_fila_duplicada_no_esconde_el_aviso(self):
        Activo.objects.create(serial="S1", tipo_dispositivo="escritorio", marca="HP", modelo="X", estado="disponible")
        r = self._subir([
            ["UPS", "APC", "A", "S1", "Disponible"],
            ["UPS", "APC", "B", "S2", "Disponible"],
        ])
        primera, segunda = r.context["filas"]
        self.assertEqual(primera["estado"], "duplicado")
        self.assertEqual(segunda["estado"], "ok")
        self.assertIs(segunda["tipo_nuevo"], True)
        self.assertEqual(r.context["resumen"]["tipos_nuevos"], ["UPS"])

    def test_tipo_nuevo_solo_en_filas_con_error_no_se_avisa(self):
        r = self._subir([["Impresora", "HP", "M404", None, "Disponible"]])
        self.assertEqual(r.context["filas"][0]["estado"], "error_falta_serial")
        self.assertEqual(r.context["resumen"]["tipos_nuevos"], [])
        self.assertNotContains(r, "Se crear")

    def test_tipo_largo_es_error_y_no_se_importa(self):
        r = self._subir([["x" * 51, "HP", "M404", "S1", "Disponible"]])
        self.assertEqual(r.context["filas"][0]["estado"], "error_tipo_largo")
        self.assertContains(r, MENSAJE_TIPO_LARGO)
        self.client.post(reverse("inventario:importar_confirmar"))
        self.assertFalse(Activo.objects.filter(serial="S1").exists())

    def test_celda_numerica_o_con_espacios(self):
        r = self._subir([
            [123, "X", "Y", "S1", "Disponible"],
            ["  mouse ", "Logitech", "M90", "S2", "Disponible"],
        ])
        self.assertEqual(r.status_code, 200)
        tipos = [f["datos"]["tipo_dispositivo"] for f in r.context["filas"]]
        self.assertEqual(tipos, ["123", "Mouse"])

    def test_tipo_con_html_se_escapa(self):
        r = self._subir([["<b>x</b>", "HP", "M404", "S1", "Disponible"]])
        self.assertContains(r, "&lt;b&gt;x&lt;/b&gt;")
        self.assertNotContains(r, "<b>x</b>")

    def test_confirmar_crea_con_el_tipo_resuelto(self):
        self._subir([["diadema", "Jabra", "Evolve", "S9", "Disponible"]])
        filas = self.client.session["importar_activos_filas"]
        self.assertIs(filas[0]["tipo_nuevo"], True)
        self.client.post(reverse("inventario:importar_confirmar"))
        self.assertEqual(Activo.objects.get(serial="S9").tipo_dispositivo, "Diadema")

    def test_la_plantilla_ya_no_exige_los_cinco_tipos(self):
        r = self.client.get(reverse("inventario:importar_plantilla"))
        libro = openpyxl.load_workbook(BytesIO(r.content))
        texto = "\n".join(str(c.value) for c in libro["Instrucciones"]["A"] if c.value)
        linea_tipo = next(linea for linea in texto.splitlines() if "Tipo de dispositivo:" in linea)
        self.assertNotIn("exactamente uno de", linea_tipo)
        self.assertIn("o uno nuevo", texto)


    def test_marca_larga_es_error_en_vista_previa(self):
        r = self._subir([["Portatil", "M" * 101, "T14", "S1", "Disponible"]])
        fila = r.context["filas"][0]
        self.assertEqual(fila["estado"], "error_campo_largo")
        self.assertEqual(fila["campo_largo"], "Marca")
        self.assertEqual(fila["largo_max"], 100)
        self.assertEqual(r.context["resumen"]["errores"], 1)
        self.assertContains(r, "Error: Marca de más de 100 caracteres")
        self.client.post(reverse("inventario:importar_confirmar"))
        self.assertFalse(Activo.objects.exists())

    def test_serial_largo_es_error(self):
        r = self._subir([["Portatil", "Lenovo", "T14", "S" * 151, "Disponible"]])
        fila = r.context["filas"][0]
        self.assertEqual(fila["estado"], "error_campo_largo")
        self.assertEqual(fila["campo_largo"], "Serial")

    def test_textos_en_el_limite_son_ok(self):
        r = self._subir([["Portatil", "M" * 100, "T14", "S" * 150, "Disponible"]])
        self.assertEqual(r.context["filas"][0]["estado"], "ok")

    def test_columna_calculada_se_ignora_al_importar(self):
        libro = openpyxl.Workbook()
        hoja = libro.active
        hoja.append(ENCABEZADOS + ["Fecha vencimiento garantía", "En garantía"])
        hoja.append(["Portatil", "Lenovo", "T14", "S1", "Disponible", "2027-01-01", "Sí"])
        contenido = BytesIO()
        libro.save(contenido)
        archivo = SimpleUploadedFile("activos.xlsx", contenido.getvalue())
        r = self.client.post(reverse("inventario:importar"), {"archivo": archivo})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context["filas"][0]["estado"], "ok")
        self.client.post(reverse("inventario:importar_confirmar"))
        self.assertTrue(Activo.objects.filter(serial="S1").exists())

    def test_campos_importables_son_campos_reales(self):
        from inventario.views.excel import CAMPOS_IMPORTABLES, LABEL_TO_CAMPO

        nombres = {f.name for f in Activo._meta.get_fields()}
        campos = {LABEL_TO_CAMPO[etiqueta][0] for etiqueta in CAMPOS_IMPORTABLES}
        self.assertEqual(campos - nombres, set())
        self.assertFalse(campos & {"id", "fecha_creacion", "fecha_actualizacion"})

    def test_columna_id_no_fija_la_clave_primaria(self):
        libro = openpyxl.Workbook()
        hoja = libro.active
        hoja.append(["ID"] + ENCABEZADOS)
        hoja.append([5000, "Portatil", "Lenovo", "T14", "S1", "Disponible"])
        contenido = BytesIO()
        libro.save(contenido)
        self.client.post(
            reverse("inventario:importar"),
            {"archivo": SimpleUploadedFile("activos.xlsx", contenido.getvalue())},
        )
        self.client.post(reverse("inventario:importar_confirmar"))
        self.assertNotEqual(Activo.objects.get(serial="S1").pk, 5000)

    def _subir_con(self, encabezado, valor):
        libro = openpyxl.Workbook()
        hoja = libro.active
        hoja.append(ENCABEZADOS + [encabezado])
        hoja.append(["Portatil", "Lenovo", "T14", "S1", "Disponible", valor])
        contenido = BytesIO()
        libro.save(contenido)
        return self.client.post(
            reverse("inventario:importar"),
            {"archivo": SimpleUploadedFile("activos.xlsx", contenido.getvalue())},
        )

    def test_valor_que_la_base_rechaza_es_error_en_vista_previa(self):
        for encabezado, valor in (
            ("IP del equipo", "N/A"),
            ("Garantía fábrica (meses)", 99999),
            ("Valor de compra", "1000000000000000"),
        ):
            with self.subTest(encabezado):
                r = self._subir_con(encabezado, valor)
                fila = r.context["filas"][0]
                self.assertEqual(fila["estado"], "error_campo_invalido")
                self.assertEqual(fila["campo_invalido"], encabezado)
                self.assertTrue(fila["motivo"])
                self.assertContains(r, f"Error: {encabezado}:")

    def test_valores_validos_siguen_siendo_ok(self):
        for encabezado, valor in (
            ("IP del equipo", "192.168.1.20"),
            ("Garantía fábrica (meses)", 12),
            ("Valor de compra", "1.200.000"),
        ):
            with self.subTest(encabezado):
                r = self._subir_con(encabezado, valor)
                self.assertEqual(r.context["filas"][0]["estado"], "ok")

    def test_data_error_al_confirmar_cuenta_como_error(self):
        self._subir([["Portatil", "Lenovo", "T14", "S1", "Disponible"]])
        with mock.patch(
            "inventario.views.excel.Activo.objects.create",
            side_effect=DataError("valor demasiado largo"),
        ):
            r = self.client.post(reverse("inventario:importar_confirmar"), follow=True)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "0 activos creados")
        self.assertContains(r, "1 con error")


class ResolutorTiposTests(TestCase):
    def setUp(self):
        CatalogoModelo.objects.create(tipo_dispositivo="Diadema", marca="J", modelo="E1")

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
            for tipo in ("portatil", "Diadema", "UPS", "ups", "Mouse"):
                r.resolver(tipo)

    def test_resolver_tipo_vacio_no_consulta(self):
        with self.assertNumQueries(0):
            self.assertEqual(resolver_tipo(""), "")
            self.assertEqual(resolver_tipo("   "), "")
            self.assertEqual(resolver_tipo(None), "")
