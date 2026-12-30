"""
Analisis de negocio sobre el dataset limpio de Online Retail.

Responde preguntas tipicas que le pediria un gerente de ventas/retail a un
analista de datos:

1. Cuanto facturamos y como evoluciona mes a mes?
2. Que productos generan mas ingresos?
3. Que paises concentran las ventas?
4. Que clientes son mas valiosos y cuales estan en riesgo de perderse (RFM)?

Genera graficos en charts/ y un resumen de texto con los numeros clave
(results_summary.txt), que es lo que despues se usa para escribir el
README con resultados reales, no inventados.
"""

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")

RUTA_DATOS = "data/online_retail_clean.csv"
CARPETA_CHARTS = "charts"


def cargar_datos() -> pd.DataFrame:
    df = pd.read_csv(RUTA_DATOS, parse_dates=["InvoiceDate"])
    return df


def kpis_generales(df: pd.DataFrame) -> dict:
    return {
        "ingresos_totales": df["TotalPrice"].sum(),
        "num_ordenes": df["InvoiceNo"].nunique(),
        "num_clientes": df["CustomerID"].nunique(),
        "ticket_promedio": df.groupby("InvoiceNo")["TotalPrice"].sum().mean(),
        "rango_fechas": (df["InvoiceDate"].min().date(), df["InvoiceDate"].max().date()),
    }


def ingresos_por_mes(df: pd.DataFrame) -> pd.Series:
    serie = df.set_index("InvoiceDate").resample("ME")["TotalPrice"].sum()
    return serie


def top_productos(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return (
        df.groupby("Description")["TotalPrice"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
    )


def ingresos_por_pais(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return (
        df.groupby("Country")["TotalPrice"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
    )


def calcular_rfm(df: pd.DataFrame) -> pd.DataFrame:
    """Recencia, Frecuencia, Monto por cliente + segmentacion simple en cuartiles."""
    fecha_referencia = df["InvoiceDate"].max() + pd.Timedelta(days=1)

    rfm = df.groupby("CustomerID").agg(
        Recencia=("InvoiceDate", lambda x: (fecha_referencia - x.max()).days),
        Frecuencia=("InvoiceNo", "nunique"),
        Monto=("TotalPrice", "sum"),
    )

    rfm["R_score"] = pd.qcut(rfm["Recencia"], 4, labels=[4, 3, 2, 1]).astype(int)
    rfm["F_score"] = pd.qcut(rfm["Frecuencia"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    rfm["M_score"] = pd.qcut(rfm["Monto"], 4, labels=[1, 2, 3, 4]).astype(int)
    rfm["RFM_score"] = rfm["R_score"] + rfm["F_score"] + rfm["M_score"]

    def segmentar(score):
        if score >= 10:
            return "Champions (clientes top)"
        elif score >= 7:
            return "Clientes leales"
        elif score >= 5:
            return "En riesgo"
        else:
            return "Perdidos / inactivos"

    rfm["Segmento"] = rfm["RFM_score"].apply(segmentar)
    return rfm


def graficar_ingresos_mensuales(serie: pd.Series):
    plt.figure(figsize=(10, 5))
    serie.plot(marker="o")
    plt.title("Ingresos mensuales (GBP)")
    plt.ylabel("Ingresos (GBP)")
    plt.xlabel("Mes")
    plt.tight_layout()
    plt.savefig(f"{CARPETA_CHARTS}/ingresos_mensuales.png", dpi=120)
    plt.close()


def graficar_top_productos(top: pd.DataFrame):
    plt.figure(figsize=(10, 6))
    top.sort_values().plot(kind="barh", color="steelblue")
    plt.title("Top 10 productos por ingresos")
    plt.xlabel("Ingresos (GBP)")
    plt.tight_layout()
    plt.savefig(f"{CARPETA_CHARTS}/top_productos.png", dpi=120)
    plt.close()


def graficar_ingresos_por_pais(paises: pd.DataFrame):
    plt.figure(figsize=(10, 6))
    paises.sort_values().plot(kind="barh", color="darkorange")
    plt.title("Top 10 paises por ingresos")
    plt.xlabel("Ingresos (GBP)")
    plt.tight_layout()
    plt.savefig(f"{CARPETA_CHARTS}/ingresos_por_pais.png", dpi=120)
    plt.close()


def graficar_segmentos_rfm(rfm: pd.DataFrame):
    conteo = rfm["Segmento"].value_counts()
    plt.figure(figsize=(8, 6))
    conteo.plot(kind="bar", color="mediumseagreen")
    plt.title("Clientes por segmento (RFM)")
    plt.ylabel("Numero de clientes")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    plt.savefig(f"{CARPETA_CHARTS}/segmentos_rfm.png", dpi=120)
    plt.close()


if __name__ == "__main__":
    import os

    os.makedirs(CARPETA_CHARTS, exist_ok=True)

    df = cargar_datos()
    kpis = kpis_generales(df)
    mensual = ingresos_por_mes(df)
    top10 = top_productos(df)
    paises10 = ingresos_por_pais(df)
    rfm = calcular_rfm(df)

    graficar_ingresos_mensuales(mensual)
    graficar_top_productos(top10)
    graficar_ingresos_por_pais(paises10)
    graficar_segmentos_rfm(rfm)

    rfm.to_csv("data/rfm_clientes.csv")

    lineas = []
    lineas.append("=== KPIs generales ===")
    lineas.append(f"Periodo analizado: {kpis['rango_fechas'][0]} a {kpis['rango_fechas'][1]}")
    lineas.append(f"Ingresos totales: GBP {kpis['ingresos_totales']:,.2f}")
    lineas.append(f"Numero de ordenes: {kpis['num_ordenes']:,}")
    lineas.append(f"Numero de clientes unicos: {kpis['num_clientes']:,}")
    lineas.append(f"Ticket promedio por orden: GBP {kpis['ticket_promedio']:,.2f}")
    lineas.append("")
    lineas.append("=== Top 5 productos por ingresos ===")
    for producto, valor in top10.head(5).items():
        lineas.append(f"{producto}: GBP {valor:,.2f}")
    lineas.append("")
    lineas.append("=== Top 5 paises por ingresos ===")
    for pais, valor in paises10.head(5).items():
        lineas.append(f"{pais}: GBP {valor:,.2f}")
    lineas.append("")
    lineas.append("=== Segmentacion RFM de clientes ===")
    for segmento, cantidad in rfm["Segmento"].value_counts().items():
        porcentaje = cantidad / len(rfm) * 100
        lineas.append(f"{segmento}: {cantidad} clientes ({porcentaje:.1f}%)")

    resumen = "\n".join(lineas)
    print(resumen)
    with open("results_summary.txt", "w", encoding="utf-8") as f:
        f.write(resumen)
