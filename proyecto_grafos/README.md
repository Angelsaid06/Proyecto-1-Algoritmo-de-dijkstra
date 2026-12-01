# Proyecto 4 - Grafos con SQLite

Angel Said Vazquez Cisneros - 225361652
Programacion III

## De que trata

Es la red de transporte que hemos usado en los proyectos pasados, son lugares
conectados entre si y cada conexion tiene un peso (distancia o tiempo). En la
pagina se pueden agregar conexiones, borrarlas, verlas en una tabla y calcular
la ruta mas corta con Dijkstra.

Lo que cambio en este proyecto es que antes todo se guardaba en nodos.csv y
ahora se guarda en una base de datos de SQLite que se llama nodos.db.

## Como funciona

La base tiene 2 tablas:

- nodos: guarda cada lugar con su id y su nombre
- conexiones: guarda el id del origen, el id del destino y el peso. Los id
  son llaves foraneas de la tabla nodos y el peso tiene que ser mayor a 0

Para mostrar los nombres en vez de los id hice una consulta con JOIN, y con
eso mismo se arma el grafo y se guarda en st.session_state para no estar
leyendo la base a cada rato.

Los archivos son:

- app.py: la pagina en streamlit
- db_handler.py: todo lo de la base de datos (crear tablas, guardar, borrar,
  consultar)
- grafos.py: las clases Nodo y Grafo con el algoritmo de Dijkstra
- nodos.db: la base de datos con datos de prueba
- gato.png: la imagen de la pagina

Si quieren probar cuando no hay ruta pueden poner Casa y Zoologico, porque
Zoologico no esta conectado con los demas.

## Herramientas

- Python 3.13
- Streamlit, pandas y flake8 (las versiones estan en requirements.txt)
- sqlite3 (ya viene con python)
- DBeaver para revisar las tablas
- VS Code

## Como correrlo

Primero instalar las librerias:

```
pip install -r requirements.txt
```

Y luego:

```
streamlit run app.py
```

(a mi me funciono mejor con `python -m streamlit run app.py`)

## Conclusion

En esta materia aprendi a separar el codigo en varios archivos y a usar
clases, al principio yo hacia todo en un solo archivo. Me gusto que fuimos
usando el mismo proyecto todo el semestre, primero en consola, luego con
CSV y JSON, despues con Streamlit y ahora con la base de datos.

Lo que mas me gusto fue hacer la pagina en streamlit porque ya se ve como un
programa de verdad. Lo que mas me costo fue lo de las excepciones y acomodar
que va en cada archivo. Siento que puedo mejorar en usar mejor git y en
practicar mas SQL.
