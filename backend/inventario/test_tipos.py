from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser

from .forms import OPCION_NUEVO_TIPO, ActivoForm, CatalogoModeloForm, resolver_tipo
from .models import Activo, CatalogoModelo, clave_tipo, tipos_disponibles, variantes_de_tipo


def crear_activo(serial, tipo_dispositivo="monitor"):
    return Activo.objects.create(
        serial=serial,
        tipo_dispositivo=tipo_dispositivo,
        marca="HP",
        modelo="X",
        estado="disponible",
    )


class TiposDisponiblesTests(TestCase):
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

    def test_devuelve_una_lista_nueva_en_cada_llamada(self):
        self.assertIsNot(tipos_disponibles(), tipos_disponibles())


class ResolverTipoTests(TestCase):
    def setUp(self):
        CatalogoModelo.objects.create(tipo_dispositivo="Impresora", marca="HP", modelo="M404")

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


def datos(**kw):
    base = {
        "tipo_dispositivo": "monitor",
        "nuevo_tipo": "",
        "marca": "HP",
        "modelo": "X",
        "especificaciones_json": "{}",
    }
    base.update(kw)
    return base


class CatalogoModeloFormTests(TestCase):
    def test_ultima_opcion_es_crear_tipo_nuevo_y_ofrece_los_existentes(self):
        CatalogoModelo.objects.create(tipo_dispositivo="Impresora", marca="HP", modelo="M404")
        opciones = CatalogoModeloForm().fields["tipo_dispositivo"].choices
        self.assertEqual(opciones[-1], (OPCION_NUEVO_TIPO, "+ Crear tipo nuevo…"))
        self.assertIn(("Impresora", "Impresora"), opciones)

    def test_tipo_nuevo_reusa_el_existente(self):
        CatalogoModelo.objects.create(tipo_dispositivo="Impresora", marca="HP", modelo="M404")
        form = CatalogoModeloForm(datos(tipo_dispositivo=OPCION_NUEVO_TIPO, nuevo_tipo="impresora"))
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().tipo_dispositivo, "Impresora")

    def test_opcion_nueva_con_casilla_vacia_o_espacios_es_error(self):
        for texto in ("", "   "):
            form = CatalogoModeloForm(datos(tipo_dispositivo=OPCION_NUEVO_TIPO, nuevo_tipo=texto))
            self.assertFalse(form.is_valid())
            self.assertIn("nuevo_tipo", form.errors)
            self.assertNotIn("tipo_dispositivo", form.errors)
            self.assertEqual(form.non_field_errors(), [])

    def test_tipo_de_51_caracteres_es_error_de_formulario(self):
        form = CatalogoModeloForm(datos(tipo_dispositivo=OPCION_NUEVO_TIPO, nuevo_tipo="x" * 51))
        self.assertFalse(form.is_valid())
        self.assertIn("nuevo_tipo", form.errors)

    def test_sin_js_la_casilla_gana_a_la_opcion_elegida(self):
        form = CatalogoModeloForm(datos(tipo_dispositivo="monitor", nuevo_tipo="UPS"))
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().tipo_dispositivo, "UPS")

    def test_sin_opcion_ni_casilla_da_error_general(self):
        form = CatalogoModeloForm(datos(tipo_dispositivo="", nuevo_tipo=""))
        self.assertFalse(form.is_valid())
        self.assertTrue(form.non_field_errors())

    def test_choque_con_modelo_existente_es_error_no_500(self):
        CatalogoModelo.objects.create(tipo_dispositivo="Impresora", marca="HP", modelo="X")
        form = CatalogoModeloForm(datos(tipo_dispositivo=OPCION_NUEVO_TIPO, nuevo_tipo="impresora"))
        self.assertFalse(form.is_valid())
        self.assertIn("existe", str(form.errors))

    def test_editar_sin_tocar_conserva_el_tipo_creado(self):
        modelo = CatalogoModelo.objects.create(tipo_dispositivo="Impresora", marca="HP", modelo="X")
        form = CatalogoModeloForm(datos(tipo_dispositivo="Impresora"), instance=modelo)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().tipo_dispositivo, "Impresora")

    def test_el_marcador_nunca_se_guarda_como_tipo(self):
        form = CatalogoModeloForm(datos(tipo_dispositivo=OPCION_NUEVO_TIPO, nuevo_tipo=""))
        self.assertFalse(form.is_valid())
        self.assertFalse(CatalogoModelo.objects.filter(tipo_dispositivo=OPCION_NUEVO_TIPO).exists())

    def test_marcador_con_texto_largo_no_llega_a_la_instancia(self):
        modelo = CatalogoModelo.objects.create(tipo_dispositivo="Impresora", marca="HP", modelo="X")
        form = CatalogoModeloForm(
            datos(tipo_dispositivo=OPCION_NUEVO_TIPO, nuevo_tipo="x" * 51), instance=modelo
        )
        self.assertFalse(form.is_valid())
        self.assertNotEqual(form.instance.tipo_dispositivo, OPCION_NUEVO_TIPO)

    def test_camino_feliz_con_el_marcador_guarda_el_tipo_nuevo(self):
        form = CatalogoModeloForm(datos(tipo_dispositivo=OPCION_NUEVO_TIPO, nuevo_tipo="UPS"))
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().tipo_dispositivo, "UPS")


class ActivoFormTiposTests(TestCase):
    def test_activo_ofrece_tipos_del_catalogo_sin_opcion_nueva(self):
        CatalogoModelo.objects.create(tipo_dispositivo="Impresora", marca="HP", modelo="M404")
        opciones = ActivoForm().fields["tipo_dispositivo"].choices
        self.assertIn(("Impresora", "Impresora"), opciones)
        self.assertNotIn(OPCION_NUEVO_TIPO, [v for v, _ in opciones])


def _usuario(rol):
    return CustomUser.objects.create_user(
        username=f"tipos_{rol}", password="testpass123", rol=rol
    )


class PantallaCatalogoTests(TestCase):
    def setUp(self):
        self.client.force_login(_usuario("superadmin"))

    def test_nuevo_pinta_la_casilla_las_especificaciones_y_la_opcion(self):
        r = self.client.get(reverse("inventario:catalogo_crear"))
        self.assertTemplateUsed(r, "inventario/catalogo_form.html")
        for texto in (
            'name="nuevo_tipo"',
            'name="especificaciones_json"',
            "+ Crear tipo nuevo…",
            "js/tipo_dispositivo.js",
            'data-opcion-nuevo="__nuevo__"',
            'data-bloque-nuevo="bloque-nuevo-tipo"',
            'id="bloque-nuevo-tipo"',
        ):
            self.assertContains(r, texto)

    def test_editar_pinta_la_misma_pantalla_con_los_datos(self):
        modelo = CatalogoModelo.objects.create(tipo_dispositivo="monitor", marca="Dell", modelo="P2419")
        r = self.client.get(reverse("inventario:catalogo_editar", args=[modelo.pk]))
        self.assertEqual(r.status_code, 200)
        self.assertTemplateUsed(r, "inventario/catalogo_form.html")
        self.assertContains(r, "Dell")

    def test_crear_con_tipo_nuevo_y_volver_a_verlo_ofrecido(self):
        r = self.client.post(
            reverse("inventario:catalogo_crear"),
            {
                "tipo_dispositivo": "__nuevo__",
                "nuevo_tipo": "UPS",
                "marca": "APC",
                "modelo": "BX1100",
                "especificaciones_json": "{}",
            },
        )
        self.assertRedirects(r, reverse("inventario:catalogo_lista"))
        self.assertTrue(CatalogoModelo.objects.filter(tipo_dispositivo="UPS").exists())
        self.assertContains(self.client.get(reverse("inventario:catalogo_crear")), '<option value="UPS"')

    def test_error_vuelve_a_la_pantalla_con_el_mensaje(self):
        r = self.client.post(
            reverse("inventario:catalogo_crear"),
            {
                "tipo_dispositivo": "__nuevo__",
                "nuevo_tipo": "",
                "marca": "APC",
                "modelo": "BX1100",
                "especificaciones_json": "{}",
            },
        )
        self.assertEqual(r.status_code, 200)
        self.assertTemplateUsed(r, "inventario/catalogo_form.html")
        self.assertContains(r, "Escribe el nombre del tipo nuevo.")


class FiltrosTiposTests(TestCase):
    def setUp(self):
        self.client.force_login(_usuario("superadmin"))

    def test_filtros_de_catalogo_y_activos_ofrecen_el_tipo_creado(self):
        CatalogoModelo.objects.create(tipo_dispositivo="Impresora", marca="HP", modelo="M404")
        for nombre in ("inventario:catalogo_lista", "inventario:lista"):
            self.assertContains(self.client.get(reverse(nombre)), '<option value="Impresora"')

    def test_filtrar_por_tipo_con_tildes_y_espacios(self):
        CatalogoModelo.objects.create(tipo_dispositivo="Impresora Láser", marca="HP", modelo="L1")
        CatalogoModelo.objects.create(tipo_dispositivo="Impresora", marca="Epson", modelo="E1")
        r = self.client.get(reverse("inventario:catalogo_lista"), {"tipo": "Impresora Láser"})
        self.assertEqual([c.modelo for c in r.context["catalogo"]], ["L1"])

    def test_tipo_con_html_se_pinta_escapado(self):
        CatalogoModelo.objects.create(tipo_dispositivo="<b>x</b>", marca="HP", modelo="H1")
        crear_activo("SN-HTML-1", tipo_dispositivo="<b>x</b>")
        for nombre in ("inventario:catalogo_lista", "inventario:lista"):
            r = self.client.get(reverse(nombre))
            self.assertContains(r, "&lt;b&gt;x&lt;/b&gt;")
            self.assertNotContains(r, "<b>x</b>")


class PermisosCatalogoTests(TestCase):
    def test_rol_lectura_no_entra_a_crear(self):
        self.client.force_login(_usuario("lectura"))
        url = reverse("inventario:catalogo_crear")
        self.assertEqual(self.client.get(url).status_code, 302)
        self.assertEqual(self.client.get(url, HTTP_HX_REQUEST="true").status_code, 403)


class VariantesDeTipoTests(TestCase):
    def setUp(self):
        CatalogoModelo.objects.create(tipo_dispositivo="Impresora", marca="HP", modelo="M404")
        CatalogoModelo.objects.create(tipo_dispositivo="impresora", marca="Epson", modelo="L3250")
        crear_activo("SN-VAR-1", tipo_dispositivo="Portatil")
        self.client.force_login(_usuario("superadmin"))

    def test_lista_sin_duplicados_casi_iguales(self):
        claves = [clave_tipo(v) for v, _ in tipos_disponibles()]
        self.assertEqual(claves.count("impresora"), 1)
        self.assertEqual(claves.count("portatil"), 1)
        valores = [v for v, _ in tipos_disponibles()]
        self.assertNotIn("Portatil", valores)
        self.assertIn(("portatil", "Portátil"), tipos_disponibles())

    def test_gana_el_primero_en_orden_de_valor(self):
        valores = [v for v, _ in tipos_disponibles()]
        self.assertIn("Impresora", valores)
        self.assertNotIn("impresora", valores)

    def test_variantes_incluyen_valor_y_equivalentes(self):
        self.assertCountEqual(variantes_de_tipo("Impresora"), ["Impresora", "impresora"])
        self.assertCountEqual(variantes_de_tipo("portatil"), ["portatil", "Portatil"])
        self.assertEqual(variantes_de_tipo("nada"), ["nada"])

    def test_filtro_de_catalogo_lista_las_dos_variantes(self):
        r = self.client.get(reverse("inventario:catalogo_lista"), {"tipo": "Impresora"})
        self.assertCountEqual([c.modelo for c in r.context["catalogo"]], ["M404", "L3250"])

    def test_filtro_de_activos_incluye_la_variante(self):
        r = self.client.get(reverse("inventario:lista"), {"tipo": "portatil"})
        self.assertEqual([a.serial for a in r.context["activos"]], ["SN-VAR-1"])


def _datos_activo(**kw):
    base = {
        "tipo_dispositivo": "monitor",
        "marca": "HP",
        "modelo": "X",
        "serial": "SN-F-1",
        "estado": "disponible",
    }
    base.update(kw)
    return base


class OpcionVaciaYValidacionTests(TestCase):
    def setUp(self):
        CatalogoModelo.objects.create(tipo_dispositivo="Access Point", marca="TP", modelo="AP1")

    def test_ambos_formularios_arrancan_con_opcion_vacia(self):
        vacia = ("", "---------")
        self.assertEqual(ActivoForm().fields["tipo_dispositivo"].choices[0], vacia)
        self.assertEqual(CatalogoModeloForm().fields["tipo_dispositivo"].choices[0], vacia)
        self.assertEqual(CatalogoModeloForm().fields["tipo_dispositivo"].choices[-1][0], OPCION_NUEVO_TIPO)

    def test_activo_sin_tipo_da_error_en_el_campo(self):
        form = ActivoForm(_datos_activo(tipo_dispositivo=""))
        self.assertFalse(form.is_valid())
        self.assertIn("tipo_dispositivo", form.errors)

    def test_catalogo_sin_tipo_ni_casilla_sigue_con_error_general(self):
        form = CatalogoModeloForm(datos(tipo_dispositivo="", nuevo_tipo=""))
        self.assertFalse(form.is_valid())
        self.assertIn("Debe seleccionar un tipo de dispositivo o crear uno nuevo.", form.non_field_errors())

    def test_activo_rechaza_valores_fuera_de_las_opciones(self):
        for valor in ("__nuevo__", "celular "):
            form = ActivoForm(_datos_activo(tipo_dispositivo=valor))
            self.assertFalse(form.is_valid())
            self.assertIn("Elige un tipo de la lista.", form.errors.get("tipo_dispositivo", []))

    def test_catalogo_rechaza_valor_fuera_de_las_opciones(self):
        form = CatalogoModeloForm(datos(tipo_dispositivo="no-existe", nuevo_tipo=""))
        self.assertFalse(form.is_valid())
        self.assertIn("Elige un tipo de la lista.", form.errors.get("tipo_dispositivo", []))

    def test_catalogo_con_casilla_manda_aunque_el_select_sea_invalido(self):
        form = CatalogoModeloForm(datos(tipo_dispositivo="no-existe", nuevo_tipo="UPS"))
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().tipo_dispositivo, "UPS")

    def test_editar_activo_con_tipo_antiguo_sin_tocarlo_es_valido(self):
        activo = crear_activo("SN-DIA-1", tipo_dispositivo="Diadema")
        form = ActivoForm(_datos_activo(tipo_dispositivo="Diadema", serial="SN-DIA-1"), instance=activo)
        self.assertTrue(form.is_valid(), form.errors)
