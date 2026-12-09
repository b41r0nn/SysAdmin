// Muestra u oculta la casilla «tipo nuevo» según la opción elegida del select.
// Sin JS la casilla queda visible y, si trae texto, gana sobre el select.
(function () {
  "use strict";

  var select = document.querySelector("select[data-opcion-nuevo]");
  if (!select) return;

  var bloque = document.getElementById(select.dataset.bloqueNuevo);
  if (!bloque) return;
  var casilla = bloque.querySelector("input");
  if (!casilla) return;

  var opcionNueva = select.dataset.opcionNuevo;

  function actualizar(alCargar) {
    if (select.value === opcionNueva) {
      bloque.hidden = false;
      if (!alCargar) casilla.focus();
    } else {
      bloque.hidden = true;
      // Vaciar: si quedara texto oculto, ganaría en silencio al enviar.
      casilla.value = "";
    }
  }

  // El formulario volvió con error y la casilla trae texto: se mantiene visible.
  if (casilla.value.trim() !== "") {
    select.value = opcionNueva;
    bloque.hidden = false;
  } else {
    actualizar(true);
  }

  select.addEventListener("change", function () {
    actualizar(false);
  });
})();
