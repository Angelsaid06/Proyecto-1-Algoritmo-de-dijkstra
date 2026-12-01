# Titulo: Proyecto 4 - Interfaz web con Streamlit y SQLite
# Alumno: Angel Said Vazquez Cisneros
# Fecha: 01/12/2026
# Descripcion: Pagina para registrar conexiones, verlas en tabla y en un
#              dibujo de la red, y calcular la ruta mas corta con Dijkstra.
#              Los datos se guardan en nodos.db por medio de db_handler.py.

import streamlit as st
import db_handler

st.set_page_config(page_title="Rutas con Dijkstra", layout="wide")

# Un poco de estilo para que se vea mas bonito (colores pastel)
st.markdown("""
<style>
div[data-testid="stHeading"] h1 { color: #8A6BBE; }
div[data-testid="stHeading"] h2,
div[data-testid="stHeading"] h3 { color: #6F8FC9; }
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 2px solid #F6D6E6;
    border-radius: 12px;
    padding: 8px 14px;
}
div[data-testid="stForm"] {
    background-color: #FFF1E6;
    border: 2px solid #FFD9BF;
    border-radius: 12px;
}
.stButton button, div[data-testid="stFormSubmitButton"] button {
    background-color: #F6D6E6;
    border: none;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)


def actualizar_memoria() -> None:
    """Vuelve a leer la base y guarda el grafo y la tabla en la memoria."""
    st.session_state["grafo"] = db_handler.cargar_grafo()
    st.session_state["tabla"] = db_handler.consultar_conexiones()


def dibujo_red(grafo, ruta: list[str] | None = None) -> str:
    """Arma el texto DOT para dibujar la red; la ruta se pinta de rosa."""
    tramos_ruta = []
    if ruta is not None:
        for i in range(len(ruta) - 1):
            tramos_ruta.append((ruta[i], ruta[i + 1]))
            tramos_ruta.append((ruta[i + 1], ruta[i]))

    lineas = ["graph red {", "  rankdir=LR;",
              '  node [shape=box style="rounded,filled" fillcolor="#E3ECFA" '
              'color="#6F8FC9" fontname="Arial" fontsize=11];',
              '  edge [fontname="Arial" fontsize=10 color="#9AA5B1"];']
    for nombre in grafo.nodos:
        if ruta is not None and nombre in ruta:
            lineas.append('  "' + nombre + '" [fillcolor="#F6D6E6" '
                          'color="#C2185B"];')
        else:
            lineas.append('  "' + nombre + '";')

    ya_dibujadas = []
    for nombre in grafo.nodos:
        for vecino, peso in grafo.nodos[nombre].vecinos.items():
            if (vecino, nombre) in ya_dibujadas:
                continue
            ya_dibujadas.append((nombre, vecino))
            estilo = ""
            if (nombre, vecino) in tramos_ruta:
                estilo = ' color="#C2185B" penwidth=3'
            lineas.append('  "' + nombre + '" -- "' + vecino + '" [label="' +
                          f"{peso:g}" + '"' + estilo + "];")
    lineas.append("}")
    return "\n".join(lineas)


# cargar la base una sola vez
# Solo se consulta nodos.db si el grafo no esta todavia en session_state,
# asi no se vuelve a leer la base cada vez que se mueve algo en la pagina
if "grafo" not in st.session_state:
    try:
        db_handler.crear_tablas()
        actualizar_memoria()
    except db_handler.ErrorBaseDatos as error:
        st.error("No se pudo abrir la base de datos. " + str(error))
        st.stop()
    except ValueError as error:
        st.error("Los datos de prueba no son validos. " + str(error))
        st.stop()

grafo = st.session_state["grafo"]
tabla = st.session_state["tabla"]

# encabezado
col_titulo, col_imagen = st.columns([4, 1])
with col_titulo:
    st.title("Red de transporte con Dijkstra")
    st.write("Registra conexiones entre lugares, guardalas en la base de "
             "datos y calcula la ruta mas corta.")
with col_imagen:
    st.image("gato.png", width=170)

# pestanas
tab_ruta, tab_registro, tab_red = st.tabs(
    ["Calcular ruta", "Registrar conexion", "Ver red"])

# Pestana 1: calcular la ruta mas corta
with tab_ruta:
    st.subheader("Ruta mas corta")
    nombres = sorted(grafo.nodos.keys())

    if len(nombres) < 2:
        st.info("Registra al menos una conexion para calcular rutas.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            origen = st.selectbox("Nodo de origen", nombres)
        with col2:
            destino = st.selectbox("Nodo de destino", nombres, index=1)

        ruta = None
        if st.button("Calcular ruta"):
            if origen == destino:
                st.warning("Elige un origen y un destino diferentes.")
            else:
                try:
                    distancia, ruta = grafo.dijkstra(origen, destino)
                    if distancia is None:
                        st.error("No existe una ruta entre " + origen +
                                 " y " + destino + ".")
                    else:
                        st.success("Ruta encontrada")
                        c1, c2 = st.columns(2)
                        c1.metric("Costo total", f"{distancia:g}")
                        c2.metric("Paradas", len(ruta))
                        st.info(" -> ".join(ruta))
                except KeyError as error:
                    st.error("El nodo " + str(error) + " ya no esta en "
                             "la red. Recarga la pagina.")
                except TypeError:
                    st.error("Hay un peso que no es numero en la red.")

        st.graphviz_chart(dibujo_red(grafo, ruta))

# Pestana 2: registrar o borrar una conexion
with tab_registro:
    st.subheader("Nueva conexion")

    with st.form("form_conexion", clear_on_submit=True):
        nuevo_origen = st.text_input("Origen")
        nuevo_destino = st.text_input("Destino")
        peso = st.number_input("Peso (distancia o tiempo)", min_value=0.1,
                               value=1.0, step=0.5)
        guardar = st.form_submit_button("Guardar conexion")

    if guardar:
        try:
            db_handler.registrar_conexion(nuevo_origen, nuevo_destino, peso)
            actualizar_memoria()
            st.success("Conexion guardada: " + nuevo_origen.strip() +
                       " <-> " + nuevo_destino.strip() + " (" +
                       f"{peso:g}" + ")")
        except ValueError as error:
            st.warning(str(error))
        except db_handler.ErrorBaseDatos as error:
            st.error(str(error))

    st.subheader("Borrar conexion")
    if len(tabla) == 0:
        st.info("No hay conexiones para borrar.")
    else:
        opciones = {}
        for _, fila in tabla.iterrows():
            texto = (str(fila["ID"]) + ". " + fila["Origen"] + " <-> " +
                     fila["Destino"] + " (" + f"{fila['Peso']:g}" + ")")
            opciones[texto] = int(fila["ID"])
        elegida = st.selectbox("Conexion a borrar", list(opciones.keys()))
        if st.button("Borrar conexion"):
            try:
                db_handler.eliminar_conexion(opciones[elegida])
                actualizar_memoria()
                st.rerun()
            except ValueError as error:
                st.warning(str(error))
            except db_handler.ErrorBaseDatos as error:
                st.error(str(error))

# Pestana 3: ver lo que hay en la base
with tab_red:
    st.subheader("Conexiones guardadas en nodos.db")
    st.caption("Consulta con JOIN entre las tablas conexiones y nodos.")

    if len(tabla) == 0:
        st.info("La red esta vacia. Registra una conexion primero.")
    else:
        st.dataframe(tabla, hide_index=True)

        with st.expander("Ver nodos y sus vecinos"):
            for nombre in sorted(grafo.nodos.keys()):
                vecinos = grafo.nodos[nombre].vecinos
                st.write("**" + nombre + "**: " +
                         ", ".join(vecinos.keys()))

# barra lateral 
# Va al final para que los numeros ya incluyan lo recien guardado
with st.sidebar:
    st.header("Resumen de la red")
    try:
        total_nodos, total_conexiones = db_handler.contar_registros()
        st.metric("Nodos en la base", total_nodos)
        st.metric("Conexiones en la base", total_conexiones)
    except db_handler.ErrorBaseDatos as error:
        st.error(str(error))
    except ValueError as error:
        st.warning(str(error))
    st.caption("Datos guardados en nodos.db (SQLite)")
