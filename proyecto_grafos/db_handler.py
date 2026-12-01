# Titulo: Proyecto 4 - Manejo de la base de datos
# Alumno: Angel Said Vazquez Cisneros
# Fecha: 01/12/2026
# Descripcion: Todo lo de sqlite3 y pandas esta aqui. Crea las tablas
#              nodos y conexiones, guarda conexiones nuevas, las consulta
#              con JOIN y arma el grafo para Dijkstra.

import os
import sqlite3
import pandas as pd
from grafos import Grafo

# La base se busca en la misma carpeta que este archivo
CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_DB = os.path.join(CARPETA, "nodos.db")

# Conexiones de prueba
DATOS_PRUEBA = [
    ("Casa", "Escuela", 7), ("Casa", "Plaza", 9), ("Casa", "Mercado", 14),
    ("Escuela", "Plaza", 10), ("Escuela", "Biblioteca", 15),
    ("Plaza", "Biblioteca", 11), ("Plaza", "Mercado", 2),
    ("Biblioteca", "Cine", 6), ("Mercado", "Cine", 9),
    ("Zoologico", "Linea 2", 5),
]

# Consulta con JOIN: la tabla conexiones solo tiene los id, los nombres
# se sacan de la tabla nodos 
CONSULTA_JOIN = """
    SELECT c.id_conexion,
           o.nombre AS origen,
           d.nombre AS destino,
           c.peso
    FROM conexiones AS c
    JOIN nodos AS o ON c.id_origen = o.id_nodo
    JOIN nodos AS d ON c.id_destino = d.id_nodo
    ORDER BY c.id_conexion
"""


class ErrorBaseDatos(Exception):
    """Error al leer o escribir en nodos.db (archivo danado, bloqueado)."""


def conectar() -> sqlite3.Connection:
    """Abre nodos.db con las llaves foraneas activadas."""
    conexion = sqlite3.connect(ARCHIVO_DB)
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def crear_tablas() -> None:
    """Crea las tablas si no existen y mete los datos de prueba.

    Los datos de prueba solo se agregan si la tabla conexiones esta vacia.
    """
    try:
        with conectar() as conexion:
            conexion.execute("""
                CREATE TABLE IF NOT EXISTS nodos (
                    id_nodo INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre  TEXT NOT NULL UNIQUE
                )
            """)
            conexion.execute("""
                CREATE TABLE IF NOT EXISTS conexiones (
                    id_conexion INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_origen   INTEGER NOT NULL,
                    id_destino  INTEGER NOT NULL,
                    peso        REAL NOT NULL CHECK (peso > 0),
                    FOREIGN KEY (id_origen) REFERENCES nodos (id_nodo),
                    FOREIGN KEY (id_destino) REFERENCES nodos (id_nodo),
                    UNIQUE (id_origen, id_destino),
                    CHECK (id_origen <> id_destino)
                )
            """)
            total = conexion.execute(
                "SELECT COUNT(*) FROM conexiones").fetchone()[0]
        if total == 0:
            for origen, destino, peso in DATOS_PRUEBA:
                registrar_conexion(origen, destino, peso)
    except sqlite3.OperationalError as error:
        raise ErrorBaseDatos("No se pudo crear la base: " + str(error))
    except sqlite3.DatabaseError as error:
        raise ErrorBaseDatos("nodos.db esta danado: " + str(error))


def obtener_id_nodo(conexion: sqlite3.Connection, nombre: str) -> int:
    """Regresa el id de un nodo; si no existe lo crea primero."""
    fila = conexion.execute(
        "SELECT id_nodo FROM nodos WHERE nombre = ?", (nombre,)).fetchone()
    if fila is not None:
        return fila[0]
    cursor = conexion.execute(
        "INSERT INTO nodos (nombre) VALUES (?)", (nombre,))
    return cursor.lastrowid


def validar_conexion(origen: str, destino: str,
                     peso: float) -> tuple[str, str, float]:
    """Limpia los textos y revisa que los datos sirvan para Dijkstra."""
    origen = origen.strip()
    destino = destino.strip()
    if origen == "" or destino == "":
        raise ValueError("El origen y el destino no pueden quedar vacios.")
    if origen.lower() == destino.lower():
        raise ValueError("El origen y el destino deben ser diferentes.")
    peso = float(peso)
    if peso <= 0:
        raise ValueError("El peso debe ser mayor que 0.")
    return origen, destino, peso


def existe_conexion(conexion: sqlite3.Connection, id_a: int,
                    id_b: int) -> bool:
    """Revisa si ya hay un tramo entre los dos nodos, en cualquier sentido."""
    fila = conexion.execute("""
        SELECT COUNT(*) FROM conexiones
        WHERE (id_origen = ? AND id_destino = ?)
           OR (id_origen = ? AND id_destino = ?)
    """, (id_a, id_b, id_b, id_a)).fetchone()
    return fila[0] > 0


def registrar_conexion(origen: str, destino: str, peso: float) -> None:
    """Guarda un tramo nuevo. Lanza ValueError si los datos no sirven."""
    origen, destino, peso = validar_conexion(origen, destino, peso)
    try:
        with conectar() as conexion:
            id_origen = obtener_id_nodo(conexion, origen)
            id_destino = obtener_id_nodo(conexion, destino)
            if existe_conexion(conexion, id_origen, id_destino):
                raise ValueError("Ya existe una conexion entre " + origen +
                                 " y " + destino + ".")
            conexion.execute(
                "INSERT INTO conexiones (id_origen, id_destino, peso) "
                "VALUES (?, ?, ?)", (id_origen, id_destino, peso))
    except sqlite3.IntegrityError:
        raise ValueError("La base rechazo la conexion: revisa que no este "
                         "repetida y que el peso sea mayor que 0.")
    except sqlite3.OperationalError as error:
        raise ErrorBaseDatos("No se pudo guardar en nodos.db: " + str(error))


def eliminar_conexion(id_conexion: int) -> None:
    """Borra un tramo por su id."""
    try:
        with conectar() as conexion:
            cursor = conexion.execute(
                "DELETE FROM conexiones WHERE id_conexion = ?",
                (id_conexion,))
            if cursor.rowcount == 0:
                raise ValueError("No existe la conexion " +
                                 str(id_conexion) + ".")
    except sqlite3.IntegrityError:
        raise ValueError("La base no permitio borrar la conexion.")
    except sqlite3.OperationalError as error:
        raise ErrorBaseDatos("No se pudo borrar en nodos.db: " + str(error))


def consultar_conexiones() -> pd.DataFrame:
    """Regresa la tabla de tramos con los nombres (consulta con JOIN)."""
    try:
        with conectar() as conexion:
            tabla = pd.read_sql_query(CONSULTA_JOIN, conexion)
    except sqlite3.OperationalError as error:
        raise ErrorBaseDatos("No se pudo leer nodos.db: " + str(error))
    except pd.errors.DatabaseError as error:
        raise ErrorBaseDatos("Error en la consulta: " + str(error))
    tabla.columns = ["ID", "Origen", "Destino", "Peso"]
    return tabla


def cargar_grafo() -> Grafo:
    """Arma el grafo en memoria a partir de la consulta con JOIN."""
    grafo = Grafo()
    tabla = consultar_conexiones()
    for _, fila in tabla.iterrows():
        grafo.agregar_arista(fila["Origen"], fila["Destino"],
                             float(fila["Peso"]))
    return grafo


def contar_registros() -> tuple[int, int]:
    """Regresa cuantos nodos y cuantas conexiones hay en la base."""
    try:
        with conectar() as conexion:
            nodos = conexion.execute(
                "SELECT COUNT(*) FROM nodos").fetchone()[0]
            conexiones = conexion.execute(
                "SELECT COUNT(*) FROM conexiones").fetchone()[0]
    except sqlite3.OperationalError as error:
        raise ErrorBaseDatos("No se pudo leer nodos.db: " + str(error))
    except sqlite3.DatabaseError as error:
        raise ErrorBaseDatos("nodos.db esta danado: " + str(error))
    return nodos, conexiones
