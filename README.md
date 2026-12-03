# 📦 Pipeline ETL Big Data con Apache Hop 2.20 y MongoDB 7.0

> 🌐 **Presentación Interactiva Online (GitHub Pages):** https://gsittner.github.io/etl-apache-hop-mongodb/

Proyecto integral de Ingeniería de Datos (**ETL: Extract, Transform, Load**) desarrollado sobre el ecosistema real de comercio electrónico **Olist** (**553.161 registros crudos** distribuidos en 7 archivos CSV), orquestado visualmente en **Apache Hop 2.20.0** y persistido como documentos jerárquicos BSON en **MongoDB 7.0**.

---

## 🎯 Pregunta de Negocio e Hipótesis Analítica

> *En una operación masiva de E-Commerce, ¿qué factor destruye más la satisfacción del cliente (reseñas de 1★ a 5★): cobrar un costo de envío elevado respecto al producto o incumplir la fecha prometida de entrega (SLA logístico)?*

### Principales Resultados Empíricos (sobre 96.470 órdenes entregadas válidas)

| Cumplimiento de SLA | Órdenes | % Total | Flete Bajo (<15%) | Flete Medio (15–30%) | Flete Alto (>30%) | **Promedio Global** |
|---|---:|---:|---:|---:|---:|---:|
| **Antes o A Tiempo (≤ 0 días)** | 89.936 | 93,2% | **4,33 ★** | **4,29 ★** | **4,25 ★** | **4,29 ★** |
| **Demora Leve (1 a 5 días)** | 2.770 | 2,9% | 3,02 ★ | 3,04 ★ | 2,91 ★ | **2,99 ★** |
| **Demora Crítica (> 5 días)** | 3.764 | 3,9% | **1,72 ★** | **1,75 ★** | **1,74 ★** | **1,74 ★** |

- **Conclusión central:** Cuando el pedido llega en término, pasar de un envío económico a uno mayor al 30% del valor del producto apenas reduce la calificación en **`-0,08 ★`**. En cambio, incumplir la fecha prometida con demora crítica desploma la calificación en **`-2,55 ★`** (**31,8 veces más impacto negativo**), incluso cuando el envío fue barato.
- **Diagnóstico territorial:** El incumplimiento se concentra en el corredor **Nordeste** (`AL 21,4%`, `MA 17,4%`, `SE 15,2%`, `PI 13,9%`, `CE 13,8%`), cuadruplicando la tasa de atraso de `SP (4,5%)`.

---

## 🏗️ Arquitectura del Pipeline en Apache Hop

```text
[ 7 Fuentes CSV Olist — 553.161 registros ]
                     │
                     ▼  wf_master_etl.hwf (Orquestador Maestro)
┌───────────────────────────────────────────────────────────────────┐
│ Pipeline 1: p1_ingesta_limpieza_pedidos.hpl (Streaming Paralelo)  │
│  • Filter Rows ──► data/rejected/ordenes_rechazadas.csv (2.971)   │
│  • Memory Group By + Stream Lookup (×4) ──► consolidación 1:N     │
│  • If Null + String Operations ──► limpieza sin sesgar reseñas    │
│  • Calculator + Number Range ──► desvío SLA en días y % de flete  │
│  • MongoDB Output ──► bigdata_ecommerce.pedidos_enriquecidos      │
└────────────────────┬──────────────────────────────────────────────┘
                     │ (96.470 documentos BSON anidados en 7,95 s)
                     ▼
┌───────────────────────────────────────────────────────────────────┐
│ Pipeline 2: p2_agregacion_kpis_mongodb.hpl (Capa Analítica Gold)  │
│  • MongoDB Input (JSONPath) + Copy Data en paralelo:              │
│    ├─► bigdata_ecommerce.resumen_sla_regional (81 docs)           │
│    └─► bigdata_ecommerce.resumen_categorias_flete (523 docs)      │
└───────────────────────────────────────────────────────────────────┘
```

---

## 📂 Estructura del Repositorio

```text
├── hop_project/                     # Proyecto nativo de Apache Hop (pf-hop-ecommerce)
│   ├── project-config.json
│   ├── metadata/                    # Conexión reutilizable mongodb-local (27017)
│   ├── pipelines/
│   │   ├── p1_ingesta_limpieza_pedidos.hpl
│   │   └── p2_agregacion_kpis_mongodb.hpl
│   └── workflows/
│       └── wf_master_etl.hwf
├── data/
│   ├── raw/                         # 7 datasets CSV públicos de Olist (553.161 filas)
│   ├── rejected/                    # Auditoría generada por Hop (ordenes_rechazadas.csv)
│   └── etl_metrics_summary.json     # Métricas verificadas exportadas desde MongoDB
├── scripts/
│   ├── setup_hop_and_data.py        # Descarga idempotente de Apache Hop 2.20 y datos
│   ├── validate_and_export_metrics.py
│   ├── build_notebook.py
│   └── build_presentation.py
├── Trabajo_ETL_Hop.ipynb            # Notebook analítico (PyMongo + Pandas + Plotly)
├── docker-compose.yml               # Despliegue alternativo con MongoDB 7 + Mongo Express
├── 1_iniciar_mongodb.bat            # Lanzador local de MongoDB
├── 2_abrir_hop_gui.bat              # Abre Apache Hop GUI en el proyecto pf-hop-ecommerce
└── 3_ejecutar_etl_consola.bat       # Ejecuta wf_master_etl.hwf por CLI (hop-run)
```

---

## 🚀 Cómo Ejecutar el Proyecto

1. **Requisitos previos:** Java **OpenJDK 21** y Python **3.10+**.
2. **Preparar el cliente de Apache Hop 2.20 + plugin MongoDB:**
   ```bash
   python scripts/setup_hop_and_data.py
   hop-client/hop/hop.bat marketplace install hop-tech-mongodb
   ```
3. **Levantar MongoDB 7.0:**
   - Con Docker: `docker compose up -d`
   - O localmente en Windows: `1_iniciar_mongodb.bat`
4. **Ejecutar el ETL en Apache Hop:**
   - **Interfaz visual:** Ejecutar `2_abrir_hop_gui.bat`, abrir `workflows/wf_master_etl.hwf` y presionar **Run (▶)**.
   - **Consola:** Ejecutar `3_ejecutar_etl_consola.bat`.
5. **Explorar resultados, tablas y gráficos:**
   - Abrir `Trabajo_ETL_Hop.ipynb` en Jupyter / VS Code / Google Colab, o abrir la presentación HTML interactiva en el navegador.

