// Interfaz del catálogo de documentos.
// Las consultas usan rutas relativas (/api/...): el navegador habla solo con
// el frontend (Nginx), y Nginx las reenvía al servicio "api" por la red interna.

const estadoIndicador = document.getElementById("estado-indicador");
const estadoDetalle = document.getElementById("estado-detalle");
const botonVerificar = document.getElementById("boton-verificar");
const filtroCategoria = document.getElementById("filtro-categoria");
const resumen = document.getElementById("resumen");
const tablaDocumentos = document.getElementById("tabla-documentos");

async function verificarEstado() {
  estadoIndicador.textContent = "Verificando";
  estadoIndicador.className = "indicador";
  try {
    const respuesta = await fetch("/api/health", { cache: "no-store" });
    if (!respuesta.ok) throw new Error(`HTTP ${respuesta.status}`);
    const datos = await respuesta.json();
    const hora = new Date(datos.verificado).toLocaleTimeString("es-CL");
    estadoIndicador.textContent = "Operativo";
    estadoIndicador.classList.add("ok");
    estadoDetalle.textContent =
      `Servicio ${datos.servicio} · entorno ${datos.entorno} · ` +
      `${datos.documentos} documentos · verificado a las ${hora}`;
  } catch (error) {
    estadoIndicador.textContent = "Sin respuesta";
    estadoIndicador.classList.add("error");
    estadoDetalle.textContent = "No fue posible contactar a la API.";
  }
}

function celda(texto, clase) {
  const td = document.createElement("td");
  if (clase) {
    const etiqueta = document.createElement("span");
    etiqueta.className = clase;
    etiqueta.textContent = texto;
    td.appendChild(etiqueta);
  } else {
    td.textContent = texto;
  }
  return td;
}

function mostrarDocumentos(documentos) {
  tablaDocumentos.replaceChildren();
  for (const doc of documentos) {
    const fila = document.createElement("tr");
    fila.append(
      celda(doc.codigo),
      celda(doc.titulo),
      celda(doc.categoria, "categoria"),
      celda(doc.version),
      celda(doc.actualizado),
      celda(doc.area),
      celda(doc.formato)
    );
    tablaDocumentos.appendChild(fila);
  }
}

function completarCategorias(categorias) {
  if (filtroCategoria.options.length > 1) return;
  for (const nombre of categorias) {
    const opcion = document.createElement("option");
    opcion.value = nombre;
    opcion.textContent = nombre;
    filtroCategoria.appendChild(opcion);
  }
}

async function cargarDocumentos() {
  const categoria = filtroCategoria.value;
  const url = categoria
    ? `/api/documentos?categoria=${encodeURIComponent(categoria)}`
    : "/api/documentos";
  try {
    const respuesta = await fetch(url, { cache: "no-store" });
    if (!respuesta.ok) throw new Error(`HTTP ${respuesta.status}`);
    const datos = await respuesta.json();
    completarCategorias(datos.categorias);
    mostrarDocumentos(datos.documentos);
    const ambito = categoria ? `en la categoría ${categoria}` : "en el catálogo";
    resumen.textContent = `${datos.total} documentos ${ambito} · fuente: /api/documentos`;
  } catch (error) {
    tablaDocumentos.replaceChildren();
    resumen.textContent = "No fue posible cargar el catálogo desde la API.";
  }
}

botonVerificar.addEventListener("click", verificarEstado);
filtroCategoria.addEventListener("change", cargarDocumentos);

verificarEstado();
cargarDocumentos();
