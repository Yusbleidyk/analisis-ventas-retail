"""
Construye una base SQLite a partir del CSV limpio, para poder responder
preguntas de negocio con SQL puro (no solo con pandas). Simula el escenario
real de un analista que recibe una base de datos y tiene que consultarla.
"""

import sqlite3
import pandas as pd

RUTA_CSV = "data/online_retail_clean.csv"
RUTA_DB = "data/ventas.db"


def construir_base_de_datos():
    df = pd.read_csv(RUTA_CSV, parse_dates=["InvoiceDate"])
    conexion = sqlite3.connect(RUTA_DB)
    df.to_sql("ventas", conexion, if_exists="replace", index=False)
    conexion.close()
    print(f"Base de datos creada en: {RUTA_DB} ({len(df):,} filas en la tabla 'ventas')")


if __name__ == "__main__":
    construir_base_de_datos()
