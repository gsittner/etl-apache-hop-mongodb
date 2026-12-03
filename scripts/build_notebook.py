import nbformat as nbf
from nbclient import NotebookClient
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
NB_PATH = BASE_DIR / "Trabajo_ETL_Hop.ipynb"


def build():
    nb = nbf.v4.new_notebook()
    cells = []

    cells.append(
        nbf.v4.new_markdown_cell(
            """# 📦 Proyecto Big Data ETL con Apache Hop 2.20 y MongoDB 7.0
## Auditoría de Calidad, Modelado Documental NoSQL e Impacto del SLA Logístico vs. Costo de Envío en E-Commerce Masivo

> **Ubicación:** `PF/hop`  
> **Motor ETL:** Apache Hop `2.20.0` (`wf_master_etl.hwf` → `p1_ingesta_limpieza_pedidos.hpl` + `p2_agregacion_kpis_mongodb.hpl`)  
> **Base de Datos Destino:** MongoDB `7.0` (`bigdata_ecommerce`: documentos BSON jerárquicos)  
> **Volumen Procesado:** **553.161 registros crudos** distribuidos en 7 archivos CSV reales (*Brazilian E-Commerce Olist*)

---

### 🎯 Pregunta de Investigación e Hipótesis de Negocio
En una plataforma de comercio electrónico de escala nacional, existen dos grandes fricciones logísticas frente al comprador:
1. **Fricción Económica:** El costo porcentual del envío respecto al valor del producto (`ratio_flete_pct`).
2. **Fricción Operativa (SLA):** El incumplimiento de la fecha prometida de entrega (`desvio_sla_dias = fecha_entrega_real - fecha_estimada`).

**Pregunta central:** *¿Qué factor destruye más la calificación del cliente (1★ a 5★): cobrar un envío caro o entregar tarde respecto a la fecha prometida?*"""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """import json
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.io as pio

pio.renderers.default = "notebook_connected"
pd.set_option("display.max_columns", 20)
pd.set_option("display.float_format", "{:,.2f}".format)

# Conexión en vivo a MongoDB generada por Apache Hop (con respaldo JSON portátil para Google Colab)
SUMMARY_PATH = Path("data/etl_metrics_summary.json")
USE_LIVE_MONGO = False

try:
    from pymongo import MongoClient
    client = MongoClient("mongodb://127.0.0.1:27017", serverSelectionTimeoutMS=2500)
    client.admin.command("ping")
    db = client["bigdata_ecommerce"]
    if db.pedidos_enriquecidos.count_documents({}) > 0:
        USE_LIVE_MONGO = True
        print("✅ Conectado en vivo a MongoDB 7.0 (127.0.0.1:27017 / bigdata_ecommerce)")
except Exception as e:
    print(f"ℹ️ MongoDB local no detectado ({e}). Cargando métricas pre-exportadas para portabilidad.")

summary_cache = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
print(f"📊 Colección principal 'pedidos_enriquecidos': {summary_cache['counts']['mongodb_pedidos_enriquecidos']:,} documentos BSON")
print(f"📊 Colección agregada 'resumen_sla_regional':  {summary_cache['counts']['mongodb_resumen_sla_regional']:,} documentos BSON")
print(f"📊 Colección agregada 'resumen_categorias_flete': {summary_cache['counts']['mongodb_resumen_categorias_flete']:,} documentos BSON")"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            """---
## Acto 1: Auditoría Volumétrica del Pipeline ETL y Modelado BSON en MongoDB

A diferencia de una planilla de cálculo tradicional (como Excel), **Apache Hop** procesa las 553.161 filas en *streaming* por bloques de memoria y transforma registros planos relacionales en **documentos JSON/BSON anidados** (`fechas`, `cliente`, `pedido`, `finanzas`, `logistica_sla`, `satisfaccion`), derivando los registros inválidos o cancelados hacia una rama auditable (`data/rejected/ordenes_rechazadas.csv`)."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# Inspección de un documento real generado por el transform 'MongoDB Output' de Apache Hop
if USE_LIVE_MONGO:
    doc_ejemplo = db.pedidos_enriquecidos.find_one({"satisfaccion.puntaje_resena": {"$ne": None}}, {"_id": 0})
else:
    doc_ejemplo = summary_cache["sample_bson_document"]

print("=== Ejemplo de Documento BSON Anidado en MongoDB (pedidos_enriquecidos) ===")
print(json.dumps(doc_ejemplo, indent=2, default=str, ensure_ascii=False))

# Tabla 1: Balance de Masa y Reglas de Calidad de Datos ejecutadas por Apache Hop
counts = summary_cache["counts"]
rej = counts["rejected_by_status"]

df_auditoria = pd.DataFrame([
    {"Etapa del Pipeline en Apache Hop": "1. Ingesta Cruda Total (7 archivos CSV)", "Transform Hop": "CSV File Input (x7)", "Registros": counts["raw_csv_total_rows"], "Estado / Destino": "Leídos en streaming"},
    {"Etapa del Pipeline en Apache Hop": "2. Universo de Órdenes Cabecera", "Transform Hop": "CSV Ordenes (99.4k)", "Registros": counts["raw_orders"], "Estado / Destino": "Flujo troncal de órdenes"},
    {"Etapa del Pipeline en Apache Hop": "3A. Rechazo: En tránsito sin entrega final", "Transform Hop": "Filter Rows -> TextFileOutput", "Registros": rej.get("shipped", 0), "Estado / Destino": "ordenes_rechazadas.csv"},
    {"Etapa del Pipeline en Apache Hop": "3B. Rechazo: Órdenes canceladas / indisponibles", "Transform Hop": "Filter Rows -> TextFileOutput", "Registros": rej.get("canceled", 0) + rej.get("unavailable", 0), "Estado / Destino": "ordenes_rechazadas.csv"},
    {"Etapa del Pipeline en Apache Hop": "3C. Rechazo: Facturadas / procesando / creadas", "Transform Hop": "Filter Rows -> TextFileOutput", "Registros": rej.get("invoiced", 0) + rej.get("processing", 0) + rej.get("created", 0) + rej.get("approved", 0), "Estado / Destino": "ordenes_rechazadas.csv"},
    {"Etapa del Pipeline en Apache Hop": "3D. Anomalía detectada: 'delivered' con fecha NULL", "Transform Hop": "Filter Rows (IS NOT NULL)", "Registros": rej.get("delivered", 0), "Estado / Destino": "ordenes_rechazadas.csv (Dato corrupto)"},
    {"Etapa del Pipeline en Apache Hop": "4. Carga Documental Limpia (Silver/Gold)", "Transform Hop": "MongoDB Output", "Registros": counts["mongodb_pedidos_enriquecidos"], "Estado / Destino": "MongoDB: pedidos_enriquecidos"},
    {"Etapa del Pipeline en Apache Hop": "5. Cubo Analítico Regional y Categorías", "Transform Hop": "MongoDB Input -> Memory Group By", "Registros": counts["mongodb_resumen_sla_regional"] + counts["mongodb_resumen_categorias_flete"], "Estado / Destino": "MongoDB: colecciones resumen_*"},
])

df_auditoria"""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# GRÁFICO 1: Diagrama Sankey de Trazabilidad y Calidad de Datos del ETL en Apache Hop
sla_map = {r["_id"]: r["ordenes"] for r in summary_cache["sla_stats"]}

labels = [
    "Órdenes Crudas CSV<br>(99.441)",
    "Filter Rows: Válidas<br>(96.470 | 97,0%)",
    "Filter Rows: Rechazadas<br>(2.971 | 3,0%)",
    "MongoDB: Antes o A Tiempo<br>(89.936)",
    "MongoDB: Demora Leve 1-5d<br>(2.770)",
    "MongoDB: Demora Crítica >5d<br>(3.764)",
    "Auditoría: En Tránsito / Proceso<br>(1.729)",
    "Auditoría: Canceladas / Indisp.<br>(1.234)",
    "Auditoría: Entregadas sin Fecha<br>(8 corruptas)"
]

fig_sankey = go.Figure(data=[go.Sankey(
    node=dict(
        pad=18,
        thickness=22,
        line=dict(color="#1e293b", width=1),
        label=labels,
        color=["#38bdf8", "#10b981", "#f43f5e", "#059669", "#f59e0b", "#dc2626", "#fb7185", "#e11d48", "#9f1239"]
    ),
    link=dict(
        source=[0, 0, 1, 1, 1, 2, 2, 2],
        target=[1, 2, 3, 4, 5, 6, 7, 8],
        value=[
            counts["mongodb_pedidos_enriquecidos"],
            counts["rejected_orders"],
            sla_map["ANTES_O_A_TIEMPO"],
            sla_map["DEMORA_LEVE_1_5D"],
            sla_map["DEMORA_CRITICA_MAS_5D"],
            rej["shipped"] + rej["invoiced"] + rej["processing"] + rej["created"] + rej["approved"],
            rej["canceled"] + rej["unavailable"],
            rej["delivered"],
        ],
        color=[
            "rgba(16,185,129,0.28)", "rgba(244,63,94,0.32)",
            "rgba(5,150,105,0.32)", "rgba(245,158,11,0.35)", "rgba(220,38,38,0.38)",
            "rgba(251,113,133,0.30)", "rgba(225,29,72,0.30)", "rgba(159,18,57,0.45)"
        ]
    )
)])

fig_sankey.update_layout(
    title="<b>Gráfico 1 — Trazabilidad Volumétrica del Pipeline ETL en Apache Hop</b><br><sup>Flujo desde CSV crudo hacia documentos BSON en MongoDB y archivo de auditoría de rechazos</sup>",
    template="plotly_dark",
    paper_bgcolor="#0f172a",
    plot_bgcolor="#0f172a",
    font=dict(family="Segoe UI, sans-serif", size=12, color="#f8fafc"),
    height=460
)
fig_sankey.show()"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            """---
## Acto 2: Tablas Resumen de Desempeño Logístico y Prueba de Hipótesis en MongoDB

Consultamos mediante **Aggregation Pipelines** de MongoDB cómo varían las calificaciones de los clientes según:
1. El **Tramo de SLA** calculado en Apache Hop (`Calculator` + `NumberRange`).
2. La **Matriz Cruzada (Flete × SLA)** para aislar el impacto puro del precio del envío frente al atraso en la entrega."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# Consulta en vivo a MongoDB (o cache si corre fuera del entorno local)
if USE_LIVE_MONGO:
    sla_rows = list(db.pedidos_enriquecidos.aggregate([
        {"$group": {
            "_id": "$logistica_sla.estado_sla",
            "ordenes": {"$sum": 1},
            "estrellas_prom": {"$avg": "$satisfaccion.puntaje_resena"},
            "dias_entrega_prom": {"$avg": "$logistica_sla.dias_entrega_real"},
            "desvio_sla_prom": {"$avg": "$logistica_sla.desvio_sla_dias"},
            "ratio_flete_prom": {"$avg": "$finanzas.ratio_flete_pct"},
            "facturacion_brl": {"$sum": "$finanzas.subtotal_productos_brl"},
        }},
        {"$sort": {"estrellas_prom": -1}}
    ]))
    cross_rows = list(db.pedidos_enriquecidos.aggregate([
        {"$group": {
            "_id": {"estado_sla": "$logistica_sla.estado_sla", "tramo_flete": "$finanzas.tramo_flete"},
            "ordenes": {"$sum": 1},
            "estrellas_prom": {"$avg": "$satisfaccion.puntaje_resena"},
            "flete_pct_prom": {"$avg": "$finanzas.ratio_flete_pct"},
        }}
    ]))
else:
    sla_rows = summary_cache["sla_stats"]
    cross_rows = summary_cache["matriz_flete_sla"]

total_valid = sum(r["ordenes"] for r in sla_rows)
nombres_sla = {
    "ANTES_O_A_TIEMPO": "1. Antes o A Tiempo (<= 0 días)",
    "DEMORA_LEVE_1_5D": "2. Demora Leve (1 a 5 días tarde)",
    "DEMORA_CRITICA_MAS_5D": "3. Demora Crítica (> 5 días tarde)"
}

df_sla = pd.DataFrame([
    {
        "Tramo Cumplimiento SLA": nombres_sla.get(r["_id"], r["_id"]),
        "Órdenes": r["ordenes"],
        "% Participación": (r["ordenes"] / total_valid) * 100,
        "Entrega Real (días)": r["dias_entrega_prom"],
        "Desvío vs Promesa (días)": r["desvio_sla_prom"],
        "Ratio Flete / Producto (%)": r["ratio_flete_prom"],
        "Facturación Productos (R$)": r["facturacion_brl"],
        "Puntaje Medio (★)": r["estrellas_prom"],
    }
    for r in sla_rows
]).sort_values("Tramo Cumplimiento SLA")

print("=== TABLA 2: Desempeño Integral por Cumplimiento de SLA ===")
display(df_sla)

# Tabla 3: Matriz Pivote Flete vs SLA
nombres_flete = {
    "FLETE_BAJO_MENOS_15PCT": "Flete Bajo (< 15%)",
    "FLETE_MEDIO_15_30PCT": "Flete Medio (15% - 30%)",
    "FLETE_ALTO_MAS_30PCT": "Flete Alto (> 30%)"
}
df_cross = pd.DataFrame([
    {
        "Cumplimiento SLA": nombres_sla.get(r["_id"]["estado_sla"], r["_id"]["estado_sla"]),
        "Nivel de Flete": nombres_flete.get(r["_id"]["tramo_flete"], r["_id"]["tramo_flete"]),
        "Estrellas Promedio": round(r["estrellas_prom"], 2),
        "Órdenes": r["ordenes"]
    }
    for r in cross_rows
])

piv_estrellas = df_cross.pivot(
    index="Cumplimiento SLA",
    columns="Nivel de Flete",
    values="Estrellas Promedio"
)[["Flete Bajo (< 15%)", "Flete Medio (15% - 30%)", "Flete Alto (> 30%)"]]

piv_estrellas["Diferencia Flete Alto vs Bajo"] = (
    piv_estrellas["Flete Alto (> 30%)"] - piv_estrellas["Flete Bajo (< 15%)"]
).round(2)

print("\\n=== TABLA 3: Prueba de Hipótesis — Estrellas Promedio (★) según Flete vs. Puntualidad ===")
display(piv_estrellas)"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            """---
## Acto 3: Visualización del Quiebre de Satisfacción y Prueba Empírica de Hipótesis"""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# GRÁFICO 2: Curva Diaria de Quiebre del SLA (-20 a +20 días respecto a la fecha prometida)
curva = pd.DataFrame(summary_cache["curva_desvio"]).rename(columns={"_id": "desvio_dias"})

fig_curva = make_subplots(specs=[[{"secondary_y": True}]])

colores_barras = ["#10b981" if x <= 0 else ("#f59e0b" if x <= 5 else "#ef4444") for x in curva["desvio_dias"]]

fig_curva.add_trace(
    go.Bar(
        x=curva["desvio_dias"],
        y=curva["ordenes"],
        name="Volumen de Órdenes",
        marker_color=colores_barras,
        opacity=0.45,
        hovertemplate="Desvío: %{x} días<br>Órdenes: %{y:,}<extra></extra>"
    ),
    secondary_y=False
)

fig_curva.add_trace(
    go.Scatter(
        x=curva["desvio_dias"],
        y=curva["estrellas_prom"],
        name="Calificación Promedio (★)",
        mode="lines+markers",
        line=dict(color="#38bdf8", width=3.5),
        marker=dict(size=7, color="#f8fafc", line=dict(width=2, color="#38bdf8")),
        hovertemplate="Desvío: %{x} días<br>Puntaje Medio: %{y:.2f} ★<extra></extra>"
    ),
    secondary_y=True
)

fig_curva.add_vline(
    x=0.5, line_width=2, line_dash="dash", line_color="#f43f5e",
    annotation_text="Límite Fecha Prometida (Día 0)", annotation_position="top left"
)

fig_curva.update_layout(
    title="<b>Gráfico 2 — El Precipicio del SLA: Volumen y Calificación según Días de Desvío</b><br><sup>Cruzar el Día 0 prometido desploma la satisfacción de ~4,3★ a menos de 1,8★ en pocos días</sup>",
    template="plotly_dark",
    paper_bgcolor="#0f172a",
    plot_bgcolor="#0f172a",
    height=470,
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)
fig_curva.update_xaxes(title_text="Desvío respecto a la Fecha Estimada (días negativos = llegó antes; positivos = llegó tarde)")
fig_curva.update_yaxes(title_text="Cantidad de Órdenes", secondary_y=False, showgrid=False)
fig_curva.update_yaxes(title_text="Puntaje Promedio de Reseña (1★ a 5★)", range=[1, 5], secondary_y=True)
fig_curva.show()"""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# GRÁFICO 3: Comparación Directa Flete vs. SLA (Demostración Visual de la Hipótesis)
orden_flete = ["Flete Bajo (< 15%)", "Flete Medio (15% - 30%)", "Flete Alto (> 30%)"]
colores_sla = {
    "1. Antes o A Tiempo (<= 0 días)": "#10b981",
    "2. Demora Leve (1 a 5 días tarde)": "#f59e0b",
    "3. Demora Crítica (> 5 días tarde)": "#ef4444"
}

fig_hip = go.Figure()
for sla_label, color in colores_sla.items():
    sub = df_cross[df_cross["Cumplimiento SLA"] == sla_label].set_index("Nivel de Flete").reindex(orden_flete)
    fig_hip.add_trace(go.Bar(
        name=sla_label,
        x=orden_flete,
        y=sub["Estrellas Promedio"],
        text=[f"<b>{v:.2f} ★</b><br>({n:,} ped.)" for v, n in zip(sub["Estrellas Promedio"], sub["Órdenes"])],
        textposition="outside",
        marker_color=color,
        hovertemplate="%{x}<br>" + sla_label + "<br>Promedio: %{y:.2f} ★<extra></extra>"
    ))

fig_hip.update_layout(
    title="<b>Gráfico 3 — Prueba de Hipótesis: Costo del Envío vs. Cumplimiento de Fecha Prometida</b><br><sup>Subir el flete apenas resta -0,08★ si llega a tiempo; incumplir el SLA hunde -2,55★ sin importar si el envío fue barato</sup>",
    barmode="group",
    template="plotly_dark",
    paper_bgcolor="#0f172a",
    plot_bgcolor="#0f172a",
    yaxis=dict(title="Puntaje Promedio (★)", range=[0, 5.1]),
    xaxis=dict(title="Peso del Costo de Envío respecto al Precio del Producto"),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    height=480
)
fig_hip.show()"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            """---
## Acto 4: Diagnóstico Geográfico Regional (¿Dónde están los cuellos de botella?)

Utilizando las métricas regionales consolidadas en MongoDB (`resumen_sla_regional`), identificamos qué corredores logísticos concentran el incumplimiento de SLA."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# Tabla 4: Comparativa de Estados Críticos vs Estados de Mayor Volumen
df_estados = pd.DataFrame(summary_cache["estados_kpi"]).rename(columns={"_id": "Estado"})
df_estados_top = df_estados[df_estados["ordenes"] >= 300].sort_values("tasa_atraso_pct", ascending=False)

tabla_estados = df_estados_top[[
    "Estado", "ordenes", "dias_entrega_prom", "tasa_atraso_pct", "tasa_critica_pct", "ratio_flete_prom", "estrellas_prom"
]].head(12).rename(columns={
    "ordenes": "Órdenes",
    "dias_entrega_prom": "Entrega Media (días)",
    "tasa_atraso_pct": "% Órdenes Atrasadas",
    "tasa_critica_pct": "% Demora Crítica (>5d)",
    "ratio_flete_prom": "Ratio Flete (%)",
    "estrellas_prom": "Puntaje Medio (★)"
})

print("=== TABLA 4: Top 12 Estados con Mayor Incumplimiento de SLA (mín. 300 órdenes) ===")
display(tabla_estados)

# GRÁFICO 4: Mapa de Burbujas Multivariable por Estado (Plazo Real vs % Incumplimiento SLA vs Estrellas)
df_plot_est = df_estados[df_estados["ordenes"] >= 200].copy()

fig_geo = go.Figure(go.Scatter(
    x=df_plot_est["dias_entrega_prom"],
    y=df_plot_est["tasa_atraso_pct"],
    mode="markers+text",
    text=df_plot_est["Estado"],
    textposition="top center",
    marker=dict(
        size=df_plot_est["ordenes"] ** 0.42 * 2.2,
        color=df_plot_est["estrellas_prom"],
        colorscale="RdYlGn",
        cmin=3.75,
        cmax=4.30,
        colorbar=dict(title="Estrellas (★)"),
        line=dict(width=1.5, color="#f8fafc"),
        opacity=0.88
    ),
    customdata=df_plot_est[["ordenes", "estrellas_prom", "ratio_flete_prom"]],
    hovertemplate=(
        "<b>Estado %{text}</b><br>"
        "Órdenes: %{customdata[0]:,}<br>"
        "Entrega promedio: %{x:.1f} días<br>"
        "Incumplimiento SLA: %{y:.1f}%<br>"
        "Satisfacción: %{customdata[1]:.2f} ★<br>"
        "Ratio Flete: %{customdata[2]:.1f}%<extra></extra>"
    )
))

fig_geo.update_layout(
    title="<b>Gráfico 4 — Mapa Estratégico Regional: Plazo de Entrega vs. % de Incumplimiento SLA por Estado</b><br><sup>Tamaño = Volumen de pedidos | Color = Calificación promedio (★) | Corredor Nordeste (AL, MA, SE, PI, CE) concentra el cuello de botella</sup>",
    template="plotly_dark",
    paper_bgcolor="#0f172a",
    plot_bgcolor="#0f172a",
    xaxis_title="Tiempo Real Promedio de Entrega (días corridos)",
    yaxis_title="Tasa de Incumplimiento de Fecha Prometida (%)",
    height=500
)
fig_geo.show()"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            """---
## Epílogo: Conclusiones Basadas en Datos y Decisiones de Negocio

1. **Veredicto de la Hipótesis Central (Puntualidad vs. Precio del Envío):**
   - Cuando el pedido llega **antes o en la fecha prometida** (`89.936` órdenes, `93,2%` del total entregado), la calificación media es sobresaliente (**4,29 ★**). Incluso cuando el flete supera el 30% del valor del producto (media de `58,1%`), el puntaje apenas baja de **4,33 ★** a **4,25 ★** (`-0,08 ★`).
   - Por el contrario, cruzar la fecha prometida provoca un **derrumbe inmediato**: una demora leve de 1 a 5 días hunde la calificación a **2,99 ★** (`-1,30 ★`), y superar los 5 días de atraso la desploma a **1,74 ★** (`-2,55 ★`), **incluso si el envío fue barato (`1,72 ★`)**.
   - **Conclusión cuantitativa:** El incumplimiento del SLA logístico tiene un **impacto negativo 31,8 veces mayor** sobre la reputación del marketplace que cobrar un flete elevado.

2. **Foco Geográfico del Problema:**
   - Los estados del **Nordeste** (**AL `21,4%`**, **MA `17,4%`**, **SE `15,2%`**, **PI `13,9%`**, **CE `13,8%`**, **BA `13,6%`**) sufren tasas de incumplimiento hasta **4 veces superiores** a las del eje Sudeste (**SP `5,9%`**, **PR `5,0%`**), debido a que el motor de estimación subestima los tramos inter-regionales de última milla.

3. **Recomendación Accionable:**
   - **No quemar margen subsidiando fletes masivamente** en rutas donde el cliente ya convalida el costo si recibe el paquete en fecha.
   - **Recalibrar el estimador de SLA (+4 a +6 días de margen de seguridad)** en los códigos postales de AL, MA, SE, PI, CE y RJ mientras se negocian *hubs* regionales de distribución: prometer 24 días y entregar en 21 conserva una calificación `> 4,2 ★`, mientras que prometer 18 y entregar en 21 condena la orden a `< 3,0 ★`.

4. **Valor Técnico de Apache Hop + MongoDB:**
   - **Apache Hop 2.20** procesó **553.161 filas CSV**, cruzó 6 fuentes en memoria, aisló **2.971 órdenes inválidas** (incluidas **8 órdenes marcadas como `delivered` pero con fecha de entrega nula**) y pobló **3 colecciones BSON anidadas** en **MongoDB 7.0** en apenas **10,3 segundos**."""
        )
    )

    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "version": "3.13"},
    }

    NB_PATH.write_text(nbf.writes(nb), encoding="utf-8")
    print(f"Created notebook at {NB_PATH}, executing all cells...")

    client = NotebookClient(nb, timeout=120, kernel_name="python3", resources={"metadata": {"path": str(BASE_DIR)}})
    client.execute()
    NB_PATH.write_text(nbf.writes(nb), encoding="utf-8")
    print("✅ Notebook executed and saved with all outputs and charts!")


if __name__ == "__main__":
    build()
