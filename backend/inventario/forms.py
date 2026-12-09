import os

from django import forms

from .models import Activo, CatalogoModelo, clave_tipo, tipos_disponibles

ALLOWED_ACTA_EXTENSIONS = {'.pdf', '.jpg', '.jpeg', '.png'}

# ── Campos por tipo ────────────────────────────────────────────────────────────
CAMPOS_CELULAR = [
    "imei", "almacenamiento", "ram_celular", "procesador_celular",
    "tipo_disco_celular", "cuenta_correo_dispositivo", "numero_linea", "operador",
]
CAMPOS_PC = [
    "nombre_equipo", "disco_capacidad", "tipo_disco", "ram", "procesador",
    "sistema_operativo", "licencia_so", "usuario_red", "usuario_admin_local",
    "ip_equipo", "mac_equipo",
]
CAMPOS_TELEFONO = ["extension", "puerto_jack", "linea_asignada"]
CAMPOS_MONITOR = ["pulgadas", "resolucion", "tipo_panel", "conectores"]

CAMPOS_TIPO = {
    "celular": CAMPOS_CELULAR,
    "escritorio": CAMPOS_PC,
    "portatil": CAMPOS_PC,
    "telefono_fijo": CAMPOS_TELEFONO,
    "monitor": CAMPOS_MONITOR,
}

CAMPOS_COMUNES = [
    "tipo_dispositivo", "catalogo", "marca", "modelo", "serial", "estado",
    "ubicacion_fisica", "fecha_compra", "proveedor", "valor_compra",
    "garantia_fabrica_meses", "garantia_extendida", "anios_garantia_extendida",
    "foto_activo", "observaciones",
]

ALL_SPECIFIC = CAMPOS_CELULAR + CAMPOS_PC + CAMPOS_TELEFONO + CAMPOS_MONITOR


class ResolutorTipos:
    """Resuelve tipos escritos a mano contra los existentes, con una sola
    lectura de la base.

    Si el texto coincide (sin mayúsculas ni tildes) con el valor o la etiqueta
    de un tipo conocido, devuelve ese valor; si no, el texto con espacios
    colapsados y, si venía todo en minúscula, con la primera letra en
    mayúscula. Un tipo nuevo se recuerda, así otra escritura del mismo tipo en
    la misma importación lo reusa en vez de crear un segundo."""

    def __init__(self):
        self._por_clave = {}
        for valor, etiqueta in tipos_disponibles():
            self._por_clave.setdefault(clave_tipo(valor), valor)
            self._por_clave.setdefault(clave_tipo(etiqueta), valor)
        self._existentes = set(self._por_clave.values())

    def resolver(self, texto):
        """Devuelve `(valor, es_nuevo)`; `es_nuevo` indica que el tipo no
        existía en la base cuando se creó el resolutor."""
        limpio = " ".join(str(texto).split()) if texto is not None else ""
        if not limpio:
            return "", False
        clave = clave_tipo(limpio)
        valor = self._por_clave.get(clave)
        if valor is None:
            valor = limpio[0].upper() + limpio[1:] if limpio == limpio.lower() else limpio
            self._por_clave[clave] = valor
        return valor, valor not in self._existentes


def resolver_tipo(texto):
    """Resuelve un solo tipo escrito por el usuario (ver `ResolutorTipos`).
    Sin texto no hay nada que buscar: sale sin consultar la base."""
    if texto is None or not str(texto).strip():
        return ""
    return ResolutorTipos().resolver(texto)[0]


OPCION_NUEVO_TIPO = "__nuevo__"
OPCION_VACIA = ("", "---------")
MENSAJE_TIPO_FUERA_DE_LISTA = "Elige un tipo de la lista."


def _con_tipo_actual(opciones, instancia):
    """Añade el tipo de la instancia si no figura entre las opciones."""
    tipo_actual = instancia.tipo_dispositivo if instancia and instancia.pk else ""
    if tipo_actual and tipo_actual not in [valor for valor, _ in opciones]:
        opciones.append((tipo_actual, tipo_actual))
    return opciones


class _NuevoTipoMixin(forms.Form):
    """Campo auxiliar 'nuevo_tipo' para crear tipos de dispositivo desde la
    pantalla: si el usuario escribe un valor acá, ese valor se guarda como el
    tipo_dispositivo del modelo (el campo es CharField, sin restricción real
    de choices a nivel BD)."""

    nuevo_tipo = forms.CharField(
        label="Nombre del tipo nuevo",
        required=False,
        max_length=50,
        help_text="Ejemplo: Impresora, Diadema, UPS… (se guardará como nuevo tipo).",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )


class ActivoForm(forms.ModelForm):
    class Meta:
        model = Activo
        fields = CAMPOS_COMUNES + ALL_SPECIFIC
        widgets = {
            "tipo_dispositivo": forms.Select(attrs={"class": "form-select", "id": "id_tipo_dispositivo"}),
            "catalogo": forms.Select(attrs={"class": "form-select", "id": "id_catalogo"}),
            "marca": forms.TextInput(attrs={"class": "form-control"}),
            "modelo": forms.TextInput(attrs={"class": "form-control"}),
            "serial": forms.TextInput(attrs={"class": "form-control"}),
            "estado": forms.Select(attrs={"class": "form-select"}),
            "ubicacion_fisica": forms.TextInput(attrs={"class": "form-control"}),
            "fecha_compra": forms.DateInput(attrs={"class": "form-control", "type": "date"}, format="%Y-%m-%d"),
            "proveedor": forms.TextInput(attrs={"class": "form-control"}),
            "valor_compra": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "garantia_fabrica_meses": forms.NumberInput(attrs={"class": "form-control"}),
            "garantia_extendida": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "anios_garantia_extendida": forms.NumberInput(attrs={"class": "form-control"}),
            "foto_activo": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "observaciones": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            # Celular
            "imei": forms.TextInput(attrs={"class": "form-control"}),
            "almacenamiento": forms.TextInput(attrs={"class": "form-control"}),
            "ram_celular": forms.TextInput(attrs={"class": "form-control"}),
            "procesador_celular": forms.TextInput(attrs={"class": "form-control"}),
            "tipo_disco_celular": forms.TextInput(attrs={"class": "form-control"}),
            "cuenta_correo_dispositivo": forms.EmailInput(attrs={"class": "form-control"}),
            "numero_linea": forms.TextInput(attrs={"class": "form-control"}),
            "operador": forms.TextInput(attrs={"class": "form-control"}),
            # PC
            "nombre_equipo": forms.TextInput(attrs={"class": "form-control", "placeholder": "PC-CONTABILIDAD-01"}),
            "disco_capacidad": forms.TextInput(attrs={"class": "form-control"}),
            "tipo_disco": forms.TextInput(attrs={"class": "form-control"}),
            "ram": forms.TextInput(attrs={"class": "form-control"}),
            "procesador": forms.TextInput(attrs={"class": "form-control"}),
            "sistema_operativo": forms.TextInput(attrs={"class": "form-control"}),
            "licencia_so": forms.TextInput(attrs={"class": "form-control"}),
            "usuario_red": forms.TextInput(attrs={"class": "form-control"}),
            "usuario_admin_local": forms.TextInput(attrs={"class": "form-control"}),
            "ip_equipo": forms.TextInput(attrs={"class": "form-control", "placeholder": "192.168.1.x"}),
            "mac_equipo": forms.TextInput(attrs={"class": "form-control", "placeholder": "AA:BB:CC:DD:EE:FF"}),
            # Teléfono Fijo
            "extension": forms.TextInput(attrs={"class": "form-control"}),
            "puerto_jack": forms.TextInput(attrs={"class": "form-control"}),
            "linea_asignada": forms.TextInput(attrs={"class": "form-control"}),
            # Monitor
            "pulgadas": forms.NumberInput(attrs={"class": "form-control", "step": "0.1"}),
            "resolucion": forms.TextInput(attrs={"class": "form-control", "placeholder": "1920x1080"}),
            "tipo_panel": forms.TextInput(attrs={"class": "form-control", "placeholder": "IPS / VA / TN"}),
            "conectores": forms.TextInput(attrs={"class": "form-control", "placeholder": "HDMI, DisplayPort, VGA"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Catálogo es opcional: permite crear/editar activos sin elegir modelo de catálogo
        self.fields["catalogo"].required = False
        # Make all specific fields optional at form level (model already nullable)
        for campo in ALL_SPECIFIC:
            self.fields[campo].required = False
        # El tipo es obligatorio y ofrece los tipos fijos y los ya en uso
        self.fields["tipo_dispositivo"].required = True
        # Sin recortar espacios: "celular " no es la opción "celular"
        self.fields["tipo_dispositivo"].strip = False
        opciones = [OPCION_VACIA, *_con_tipo_actual(tipos_disponibles(), self.instance)]
        self.fields["tipo_dispositivo"].choices = opciones
        self.fields["tipo_dispositivo"].widget.choices = opciones

    def clean_tipo_dispositivo(self):
        # El campo es CharField: .choices solo afecta al widget, así que se
        # comprueba aquí que el valor posteado sea una de las opciones
        valor = self.cleaned_data.get("tipo_dispositivo")
        if valor and valor not in [v for v, _ in self.fields["tipo_dispositivo"].choices]:
            raise forms.ValidationError(MENSAJE_TIPO_FUERA_DE_LISTA)
        return valor


class CatalogoModeloForm(_NuevoTipoMixin, forms.ModelForm):
    class Meta:
        model = CatalogoModelo
        fields = ["tipo_dispositivo", "marca", "modelo", "especificaciones_json"]
        widgets = {
            "tipo_dispositivo": forms.Select(attrs={"class": "form-select"}),
            "marca": forms.TextInput(attrs={"class": "form-control"}),
            "modelo": forms.TextInput(attrs={"class": "form-control"}),
            "especificaciones_json": forms.Textarea(
                attrs={"class": "form-control font-mono", "rows": 4, "placeholder": '{"ram": "8GB", "disco": "512GB"}'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Si el usuario escribe nuevo_tipo, ese valor es el que manda:
        # por eso el select no es estrictamente requerido a nivel formulario
        self.fields["tipo_dispositivo"].required = False
        self.fields["tipo_dispositivo"].strip = False
        opciones = [OPCION_VACIA, *_con_tipo_actual(tipos_disponibles(), self.instance)]
        opciones.append((OPCION_NUEVO_TIPO, "+ Crear tipo nuevo…"))
        self.fields["tipo_dispositivo"].choices = opciones
        self.fields["tipo_dispositivo"].widget.choices = opciones
        # Datos que lee static/js/tipo_dispositivo.js (el centinela no se duplica)
        self.fields["tipo_dispositivo"].widget.attrs.update(
            {
                "data-opcion-nuevo": OPCION_NUEVO_TIPO,
                "data-bloque-nuevo": "bloque-nuevo-tipo",
            }
        )

    def clean(self):
        cleaned_data = super().clean()
        if "nuevo_tipo" in self.errors:
            if cleaned_data.get("tipo_dispositivo") == OPCION_NUEVO_TIPO:
                cleaned_data["tipo_dispositivo"] = ""
            return cleaned_data
        nuevo = resolver_tipo(cleaned_data.get("nuevo_tipo", ""))
        elegido = cleaned_data.get("tipo_dispositivo")
        if nuevo:
            cleaned_data["tipo_dispositivo"] = nuevo
        elif elegido == OPCION_NUEVO_TIPO:
            cleaned_data["tipo_dispositivo"] = ""
            self.add_error("nuevo_tipo", "Escribe el nombre del tipo nuevo.")
        elif elegido and elegido not in [v for v, _ in self.fields["tipo_dispositivo"].choices]:
            # El campo es CharField: .choices solo afecta al widget
            cleaned_data["tipo_dispositivo"] = ""
            self.add_error("tipo_dispositivo", MENSAJE_TIPO_FUERA_DE_LISTA)
        elif not elegido and "tipo_dispositivo" not in self.errors:
            raise forms.ValidationError("Debe seleccionar un tipo de dispositivo o crear uno nuevo.")
        return cleaned_data


class AsignacionForm(forms.ModelForm):
    class Meta:
        from .models import Asignacion
        model = Asignacion
        fields = ["usuario", "accesorios", "condicion_entrega", "observaciones"]
        widgets = {
            "usuario": forms.Select(attrs={"class": "form-select"}),
            "accesorios": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Cargador, mouse, maletín, base…"}
            ),
            "condicion_entrega": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Nuevo / usado en buen estado"}
            ),
            "observaciones": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Observaciones sobre la asignación..."}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from usuarios.models import Usuario
        self.fields["usuario"].queryset = Usuario.objects.filter(estado="activo")


class DevolucionForm(forms.Form):
    observaciones = forms.CharField(
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Motivo o estado de la devolución..."}),
        required=False
    )


class TrasladoForm(forms.Form):
    usuario_destino = forms.ModelChoiceField(
        queryset=None,
        widget=forms.Select(attrs={"class": "form-select"}),
        label="Usuario Destino"
    )
    observaciones = forms.CharField(
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Motivo del traslado..."}),
        required=False
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from usuarios.models import Usuario
        self.fields["usuario_destino"].queryset = Usuario.objects.filter(estado="activo")


class SubirActaForm(forms.Form):
    escaneado_firmado = forms.FileField(
        widget=forms.ClearableFileInput(attrs={"class": "form-control"}),
        label="Acta Firmada (PDF/Imagen)"
    )

    def clean_escaneado_firmado(self):
        file = self.cleaned_data.get('escaneado_firmado')
        if file:
            ext = os.path.splitext(file.name)[1].lower()
            if ext not in ALLOWED_ACTA_EXTENSIONS:
                raise forms.ValidationError(
                    "Tipo de archivo no permitido. Solo PDF, JPG o PNG."
                )
        return file
