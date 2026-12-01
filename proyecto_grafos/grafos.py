# Titulo: Proyecto 4 - Clases del grafo y algoritmo de Dijkstra
# Alumno: Angel Said Vazquez Cisneros
# Fecha: 01/12/2026
# Descripcion: Clases Nodo y Grafo con Dijkstra para la ruta mas corta.
#              Es la misma logica de la Unidad 1, solo con Type Hints
#              y docstrings.


class Nodo:
    """Un lugar del mapa (una estacion, una casa, etc.)."""

    def __init__(self, nombre: str) -> None:
        self.nombre = nombre
        self.vecinos: dict[str, float] = {}  # vecino -> peso del camino

    def agregar_vecino(self, otro_nodo: str, peso: float) -> None:
        """Guarda un vecino con el peso del camino hacia el."""
        self.vecinos[otro_nodo] = peso


class Grafo:
    """Guarda todos los nodos en un diccionario y calcula rutas."""

    def __init__(self) -> None:
        self.nodos: dict[str, Nodo] = {}  # nombre -> objeto Nodo

    def agregar_nodo(self, nombre: str) -> None:
        """Agrega un nodo si todavia no existe."""
        if nombre not in self.nodos:
            self.nodos[nombre] = Nodo(nombre)

    def agregar_arista(self, nombre1: str, nombre2: str,
                       peso: float) -> None:
        """Conecta dos nodos en los dos sentidos (el camino va y viene)."""
        self.agregar_nodo(nombre1)
        self.agregar_nodo(nombre2)
        self.nodos[nombre1].agregar_vecino(nombre2, peso)
        self.nodos[nombre2].agregar_vecino(nombre1, peso)

    def dijkstra(self, origen: str,
                 destino: str) -> tuple[float | None, list[str] | None]:
        """Regresa (costo, ruta) del camino mas corto.

        Si no hay camino regresa (None, None). Si algun nodo no existe
        se lanza KeyError con su nombre.
        """
        if origen not in self.nodos:
            raise KeyError(origen)
        if destino not in self.nodos:
            raise KeyError(destino)

        # Al inicio todas las distancias son infinito, menos el origen
        distancias = {}
        anteriores = {}  # para saber por donde llegue a cada nodo
        for nombre in self.nodos:
            distancias[nombre] = float("inf")
            anteriores[nombre] = None
        distancias[origen] = 0

        no_visitados = list(self.nodos.keys())

        while len(no_visitados) > 0:
            # 1. Buscar el nodo no visitado con la menor distancia
            actual = None
            for nombre in no_visitados:
                if actual is None or distancias[nombre] < distancias[actual]:
                    actual = nombre

            # Si lo mas chico es infinito ya no hay mas caminos
            if distancias[actual] == float("inf"):
                break

            if actual == destino:
                break

            # 2. Actualizar la distancia de los vecinos
            for vecino in self.nodos[actual].vecinos:
                peso = self.nodos[actual].vecinos[vecino]
                nueva_distancia = distancias[actual] + peso
                if nueva_distancia < distancias[vecino]:
                    distancias[vecino] = nueva_distancia
                    anteriores[vecino] = actual

            no_visitados.remove(actual)

        # Si el destino sigue en infinito no hay ruta
        if distancias[destino] == float("inf"):
            return None, None

        # 3. Reconstruir el camino hacia atras desde el destino
        ruta = []
        nodo = destino
        while nodo is not None:
            ruta.append(nodo)
            nodo = anteriores[nodo]
        ruta.reverse()

        return distancias[destino], ruta
