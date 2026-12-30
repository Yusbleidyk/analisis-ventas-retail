# Analisis de Ventas - Online Retail (datos reales)

Proyecto de analisis de datos de principio a fin sobre transacciones **reales**
de una tienda online del Reino Unido (2010-2011): limpieza de datos, SQL,
analisis de negocio, segmentacion de clientes (RFM), un reporte ejecutivo en
Excel y un dashboard interactivo. La idea no es un ejercicio de juguete, sino
simular el tipo de entregable que un analista de datos le daria a una empresa
de retail: KPIs claros, hallazgos accionables y recomendaciones.

Como nota personal: vengo de varios anos trabajando en logistica y control de
gestion en retail (Walmart Chile), asi que este proyecto conecta ese
conocimiento de negocio con herramientas de ciencia de datos (Python, SQL,
Excel) para resolver el mismo tipo de preguntas que resolvia antes de forma
manual.

## Fuente de datos

Dataset real **"Online Retail"** del [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/352/online+retail):
transacciones de una tienda online del Reino Unido entre diciembre 2010 y
diciembre 2011. 541,909 filas originales, de uso academico/educativo libre.
No es informacion sintetica ni generada artificialmente.

## Estructura del proyecto

```
analisis-ventas-retail/
├── data/
│   └── online_retail_raw.csv       # dataset original (se incluye en el repo)
├── src/
│   ├── clean_data.py               # limpieza -> data/online_retail_clean.csv
│   ├── analysis.py                 # KPIs, graficos y segmentacion RFM
│   ├── build_sqlite_db.py          # arma data/ventas.db para consultar con SQL
│   ├── run_sql_queries.py          # ejecuta sql/consultas_negocio.sql
│   └── export_excel_report.py      # genera el reporte ejecutivo en Excel
├── sql/
│   ├── consultas_negocio.sql       # 5 preguntas de negocio resueltas en SQL
│   └── resultados/                 # resultados reales de cada consulta (CSV)
├── charts/                         # graficos generados por analysis.py
├── reportes/
│   └── Reporte_Ejecutivo_Ventas.xlsx
├── app.py                          # dashboard interactivo (Streamlit)
└── requirements.txt
```

`data/online_retail_clean.csv` y `data/ventas.db` NO se incluyen en el repo
a proposito (estan en `.gitignore`): son artefactos regenerables, se crean
corriendo los scripts. No tiene sentido duplicar el dato limpio en git cuando
se puede reconstruir con un comando.

## Como reproducirlo

```bash
python -m venv .venv
.venv\Scripts\activate          # en Windows
pip install -r requirements.txt

python src/clean_data.py            # limpia el dataset crudo
python src/analysis.py              # genera KPIs, graficos y RFM
python src/build_sqlite_db.py       # arma la base SQLite
python src/run_sql_queries.py       # corre las consultas de negocio
python src/export_excel_report.py   # genera el Excel ejecutivo

streamlit run app.py                # dashboard interactivo
```

## Limpieza de datos (resumen real)

| Paso | Filas restantes |
|---|---|
| Original | 541,909 |
| Sin CustomerID nulo | 406,829 |
| Sin facturas canceladas (devoluciones) | 397,924 |
| Sin cantidad/precio invalido (<= 0) | 397,884 |

**73.4% de los datos originales se conservaron** tras la limpieza; el resto
eran devoluciones, compras sin cliente identificado o errores de carga.

## Resultados (numeros reales, no inventados)

### KPIs generales (periodo: dic 2010 - dic 2011)
- **Ingresos totales:** GBP 8,911,407.90
- **Ordenes:** 18,532
- **Clientes unicos:** 4,338
- **Ticket promedio por orden:** GBP 480.87

### Top 5 productos por ingresos
1. PAPER CRAFT, LITTLE BIRDIE - GBP 168,469.60
2. REGENCY CAKESTAND 3 TIER - GBP 142,592.95
3. WHITE HANGING HEART T-LIGHT HOLDER - GBP 100,448.15
4. JUMBO BAG RED RETROSPOT - GBP 85,220.78
5. MEDIUM CERAMIC TOP STORAGE JAR - GBP 81,416.73

### Concentracion geografica
El **Reino Unido representa el 82% de los ingresos totales** (GBP 7.3M de
GBP 8.9M). Los siguientes 4 paises (Paises Bajos, Irlanda, Alemania, Francia)
juntos no llegan al 11%.

### Segmentacion de clientes (RFM: Recencia, Frecuencia, Monto)
| Segmento | Clientes | % |
|---|---|---|
| Clientes leales | 1,275 | 29.4% |
| Champions (clientes top) | 1,268 | 29.2% |
| En riesgo | 988 | 22.8% |
| Perdidos / inactivos | 807 | 18.6% |

**41.4% de la base de clientes esta "en riesgo" o "perdida"** — son clientes
identificables uno por uno (ver `reportes/Reporte_Ejecutivo_Ventas.xlsx`,
hoja "Detalle RFM por cliente") a quienes se les podria dirigir una campana
de reactivacion.

### Fidelizacion
De 4,338 clientes, **2,845 (65.6%) volvieron a comprar** mas de una vez.
1,493 clientes (34.4%) solo compraron una vez — una oportunidad concreta de
seguimiento post-primera-compra.

## Recomendaciones de negocio (lo que le serviria a la empresa)

1. **Campana de reactivacion dirigida**: usar el listado de clientes en
   segmento "En riesgo" (988 clientes) del reporte RFM para una campana de
   email/descuento antes de que pasen a "perdidos".
2. **Reducir la dependencia del Reino Unido**: con 82% de los ingresos
   concentrados en un solo pais, vale la pena invertir en marketing en los
   mercados secundarios que ya muestran tracción (Paises Bajos, Irlanda).
3. **Planificacion de inventario por estacionalidad**: los ingresos mensuales
   muestran un salto fuerte en septiembre (ver `charts/ingresos_mensuales.png`),
   consistente con el ramp-up de temporada alta — util para anticipar compras
   a proveedores con el tiempo suficiente (conexion directa con experiencia
   en control de inventario y logistica).
4. **Seguimiento a compradores de una sola vez**: 1,493 clientes nunca
   volvieron a comprar. Una campana de "segunda compra" (cupon post-venta)
   es una palanca de bajo costo para subir la tasa de recurrencia.

## Stack tecnico usado

- **Python**: pandas (limpieza y analisis), matplotlib/seaborn (visualizacion)
- **SQL**: SQLite, 5 consultas de negocio documentadas en `sql/consultas_negocio.sql`
- **Excel**: reporte ejecutivo multi-hoja generado con openpyxl
- **Dashboard**: Streamlit (filtros por pais y fecha, KPIs en vivo)

## Limitaciones (honestidad primero)

- El dataset cubre un (1) ano de una sola tienda; las conclusiones no se
  pueden generalizar a otros negocios o periodos.
- La segmentacion RFM usa cuartiles simples; en un entorno productivo real
  se ajustarian los puntos de corte con el equipo de negocio.
- No se incluye analisis de rentabilidad (el dataset no trae costos, solo
  precio de venta), por lo que "ingresos" no es lo mismo que "ganancia".
