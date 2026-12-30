"""
Ejecuta cada consulta de sql/consultas_negocio.sql contra data/ventas.db
y guarda los resultados en sql/resultados/ como CSV, para dejar evidencia
real y reproducible de las respuestas (no numeros inventados a mano).
"""

import os
import sqlite3
import pandas as pd

RUTA_DB = "data/ventas.db"
RUTA_SQL = "sql/consultas_negocio.sql"
CARPETA_RESULTADOS = "sql/resultados"


def leer_consultas(ruta: str) -> list[tuple[str, str]]:
    with open(ruta, encoding="utf-8") as f:
        contenido = f.read()

    bloques = [b.strip() for b in contenido.split(";") if b.strip()]
    consultas = []
    nombre_actual = "consulta"
    for bloque in bloques:
        lineas = bloque.splitlines()
        comentario = next((l.strip("-- ").strip() for l in lineas if l.strip().startswith("--")), nombre_actual)
        sql = "\n".join(l for l in lineas if not l.strip().startswith("--")).strip()
        if sql:
            consultas.append((comentario, sql))
    return consultas


def ejecutar_consultas():
    os.makedirs(CARPETA_RESULTADOS, exist_ok=True)
    conexion = sqlite3.connect(RUTA_DB)
    consultas = leer_consultas(RUTA_SQL)

    for i, (descripcion, sql) in enumerate(consultas, start=1):
        resultado = pd.read_sql_query(sql, conexion)
        nombre_archivo = f"{CARPETA_RESULTADOS}/consulta_{i}.csv"
        resultado.to_csv(nombre_archivo, index=False)
        print(f"--- Consulta {i}: {descripcion} ---")
        print(resultado.head(10).to_string(index=False))
        print(f"Guardado en: {nombre_archivo}\n")

    conexion.close()


if __name__ == "__main__":
    ejecutar_consultas()
