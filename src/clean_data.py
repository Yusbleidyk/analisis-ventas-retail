"""
Limpieza del dataset real "Online Retail" (UCI Machine Learning Repository).

Reglas de limpieza aplicadas (documentadas para que cualquiera pueda
auditarlas, no son "magia"):

1. Se descartan filas sin CustomerID: sin cliente identificado no se puede
   hacer analisis de clientes (RFM), y representan compras anonimas/erroneas.
2. Se descartan las facturas canceladas (InvoiceNo que empieza con 'C'):
   son devoluciones, no ventas reales.
3. Se descartan filas con Quantity <= 0 o UnitPrice <= 0: no representan
   una venta valida (ajustes de inventario, errores de carga, etc).
4. Se crea la columna TotalPrice = Quantity * UnitPrice.
5. Se convierte InvoiceDate a datetime real.

El resultado queda en data/online_retail_clean.csv
"""

import pandas as pd

RUTA_ORIGEN = "data/online_retail_raw.csv"
RUTA_DESTINO = "data/online_retail_clean.csv"


def cargar_datos_crudos(ruta: str = RUTA_ORIGEN) -> pd.DataFrame:
    return pd.read_csv(ruta, encoding="latin-1")


def limpiar_datos(df: pd.DataFrame) -> pd.DataFrame:
    filas_iniciales = len(df)

    df = df.dropna(subset=["CustomerID"]).copy()
    filas_tras_customer_id = len(df)

    df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]
    filas_tras_cancelaciones = len(df)

    df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]
    filas_tras_cantidades = len(df)

    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]
    df["CustomerID"] = df["CustomerID"].astype(int)

    print("=== Resumen de limpieza ===")
    print(f"Filas originales:                  {filas_iniciales:,}")
    print(f"Tras quitar CustomerID nulo:        {filas_tras_customer_id:,}")
    print(f"Tras quitar facturas canceladas:    {filas_tras_cancelaciones:,}")
    print(f"Tras quitar cantidad/precio <= 0:   {filas_tras_cantidades:,}")
    print(f"Filas finales limpias:              {len(df):,}")
    print(f"Porcentaje de datos conservados:    {len(df) / filas_iniciales * 100:.1f}%")

    return df


if __name__ == "__main__":
    datos_crudos = cargar_datos_crudos()
    datos_limpios = limpiar_datos(datos_crudos)
    datos_limpios.to_csv(RUTA_DESTINO, index=False)
    print(f"\nGuardado en: {RUTA_DESTINO}")
