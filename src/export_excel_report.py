"""
Genera un reporte ejecutivo en Excel con varias hojas, como el tipo de
entregable que se le pide a un analista para presentar a jefatura
(sin necesidad de que el destinatario sepa Python ni SQL).
"""

import pandas as pd

RUTA_DATOS = "data/online_retail_clean.csv"
RUTA_RFM = "data/rfm_clientes.csv"
RUTA_SALIDA = "reportes/Reporte_Ejecutivo_Ventas.xlsx"


def construir_reporte():
    df = pd.read_csv(RUTA_DATOS, parse_dates=["InvoiceDate"])
    rfm = pd.read_csv(RUTA_RFM)

    resumen_mensual = (
        df.set_index("InvoiceDate")
        .resample("ME")["TotalPrice"]
        .sum()
        .reset_index()
        .rename(columns={"InvoiceDate": "Mes", "TotalPrice": "Ingresos (GBP)"})
    )

    top_productos = (
        df.groupby("Description")["TotalPrice"]
        .sum()
        .sort_values(ascending=False)
        .head(20)
        .reset_index()
        .rename(columns={"Description": "Producto", "TotalPrice": "Ingresos (GBP)"})
    )

    ingresos_pais = (
        df.groupby("Country")["TotalPrice"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
        .rename(columns={"Country": "Pais", "TotalPrice": "Ingresos (GBP)"})
    )

    resumen_segmentos = (
        rfm["Segmento"]
        .value_counts()
        .reset_index()
        .rename(columns={"index": "Segmento", "Segmento": "Segmento", "count": "Numero de clientes"})
    )

    with pd.ExcelWriter(RUTA_SALIDA, engine="openpyxl") as writer:
        resumen_mensual.to_excel(writer, sheet_name="Ingresos mensuales", index=False)
        top_productos.to_excel(writer, sheet_name="Top 20 productos", index=False)
        ingresos_pais.to_excel(writer, sheet_name="Ingresos por pais", index=False)
        resumen_segmentos.to_excel(writer, sheet_name="Segmentos de clientes", index=False)
        rfm.to_excel(writer, sheet_name="Detalle RFM por cliente", index=False)

    print(f"Reporte ejecutivo guardado en: {RUTA_SALIDA}")


if __name__ == "__main__":
    import os

    os.makedirs("reportes", exist_ok=True)
    construir_reporte()
