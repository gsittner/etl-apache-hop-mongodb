import base64
import json
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
HOP_DIR = BASE_DIR / "hop-client" / "hop"
SUMMARY_PATH = BASE_DIR / "data" / "etl_metrics_summary.json"
OUT_HTML = BASE_DIR / "hop_ecommerce_presentation.html"


def load_svg_data_uri(jar_rel: str, entry_name: str) -> str:
    jar_path = HOP_DIR / jar_rel
    with zipfile.ZipFile(jar_path, "r") as zf:
        raw = zf.read(entry_name)
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def load_png_data_uri(filename: str) -> str:
    raw = (BASE_DIR / filename).read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/png;base64,{b64}"


def collect_assets() -> dict:
    icons = {
        "start": load_svg_data_uri("lib/core/hop-engine-2.20.0.jar", "org/apache/hop/images/start.svg"),
        "pipeline": load_svg_data_uri("lib/core/hop-ui-2.20.0.jar", "ui/images/pipeline.svg"),
        "success": load_svg_data_uri("lib/core/hop-ui-2.20.0.jar", "ui/images/success.svg"),
        "csv": load_svg_data_uri("plugins/transforms/textfile/hop-transform-textfile-2.20.0.jar", "textfileinput.svg"),
        "textout": load_svg_data_uri("plugins/transforms/textfile/hop-transform-textfile-2.20.0.jar", "textfileoutput.svg"),
        "filter": load_svg_data_uri("plugins/transforms/filterrows/hop-transform-filterrows-2.20.0.jar", "filterrows.svg"),
        "lookup": load_svg_data_uri("plugins/transforms/streamlookup/hop-transform-streamlookup-2.20.0.jar", "streamlookup.svg"),
        "groupby": load_svg_data_uri("plugins/transforms/memgroupby/hop-transform-memgroupby-2.20.0.jar", "memorygroupby.svg"),
        "ifnull": load_svg_data_uri("plugins/transforms/ifnull/hop-transform-ifnull-2.20.0.jar", "ifnull.svg"),
        "stringops": load_svg_data_uri("plugins/transforms/stringoperations/hop-transform-stringoperations-2.20.0.jar", "stringoperations.svg"),
        "calc": load_svg_data_uri("plugins/transforms/calculator/hop-transform-calculator-2.20.0.jar", "calculator.svg"),
        "range": load_svg_data_uri("plugins/transforms/numberrange/hop-transform-numberrange-2.20.0.jar", "numberrange.svg"),
        "mongoout": load_svg_data_uri("plugins/tech/mongodb/hop-tech-mongodb-2.20.0.jar", "mongodb-output.svg"),
        "mongoin": load_svg_data_uri("plugins/tech/mongodb/hop-tech-mongodb-2.20.0.jar", "mongodb-input.svg"),
        "true": load_svg_data_uri("lib/core/hop-ui-2.20.0.jar", "ui/images/true.svg"),
        "false": load_svg_data_uri("lib/core/hop-ui-2.20.0.jar", "ui/images/false.svg"),
        "info": load_svg_data_uri("lib/core/hop-ui-2.20.0.jar", "ui/images/info.svg"),
        "copy": load_svg_data_uri("lib/core/hop-ui-2.20.0.jar", "ui/images/copy-rows.svg"),
    }
    screenshots = {
        "wf": load_png_data_uri("captura1.png"),
        "p1": load_png_data_uri("captura2.png"),
        "p2": load_png_data_uri("captura3.png"),
    }
    return {"icons": icons, "screenshots": screenshots}


def main():
    data = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    assets = collect_assets()

    embedded_data = json.dumps(data, ensure_ascii=False)
    embedded_assets = json.dumps(assets, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ETL Big Data con Apache Hop y MongoDB — Presentación Interactiva</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
    <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
    <style>
        :root {{
            --page-bg: #ffffff;
            --window-bg: #eef0f4;
            --slide-bg: #ffffff;
            --surface-muted: #f8f9fb;
            --hop-canvas: #ececec;
            --text: #111827;
            --text-secondary: #4b5563;
            --text-muted: #9ca3af;
            --border: #e5e7eb;
            --accent: #2563eb;
            --accent-soft: #eff6ff;
            --green: #059669;
            --green-soft: #ecfdf5;
            --amber: #d97706;
            --amber-soft: #fffbeb;
            --red: #dc2626;
            --red-soft: #fef2f2;
        }}

        * {{ box-sizing: border-box; margin: 0; padding: 0; }}

        html, body {{
            height: 100%;
            background: var(--page-bg);
            color: var(--text);
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            -webkit-font-smoothing: antialiased;
        }}

        body {{
            display: flex;
            flex-direction: column;
            min-height: 100vh;
            padding: 16px 26px 22px;
            gap: 12px;
        }}

        /* Barra superior minimalista */
        .topbar {{
            height: 48px;
            padding: 0 6px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-shrink: 0;
        }}

        .brand {{
            font-size: 0.88rem;
            font-weight: 600;
            color: var(--text);
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .brand-tag {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.71rem;
            font-weight: 500;
            color: var(--text-secondary);
            background: var(--window-bg);
            padding: 4px 10px;
            border-radius: 999px;
        }}

        .progress-dots {{
            display: flex;
            align-items: center;
            gap: 6px;
        }}

        .dot {{
            width: 7px;
            height: 7px;
            border-radius: 999px;
            background: #d1d5db;
            border: none;
            cursor: pointer;
            transition: all 0.22s ease;
        }}

        .dot:hover {{ background: #9ca3af; }}
        .dot.active {{ width: 22px; background: var(--accent); }}

        .controls {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .slide-counter {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.76rem;
            color: var(--text-muted);
            min-width: 58px;
            text-align: center;
        }}

        .btn-nav {{
            background: #ffffff;
            border: 1px solid var(--border);
            color: var(--text);
            padding: 6px 13px;
            border-radius: 8px;
            font-size: 0.8rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.15s;
            font-family: inherit;
        }}

        .btn-nav:hover:not(:disabled) {{
            background: var(--surface-muted);
            border-color: #cbd5e1;
        }}

        .btn-nav:disabled {{ opacity: 0.35; cursor: default; }}

        /* Gran ventana gris centrada con margen respecto al fondo blanco y sombra suave */
        .gray-window {{
            flex: 1;
            background: var(--window-bg);
            border: 1px solid #e2e6ed;
            border-radius: 22px;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
            padding: 28px 38px;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow-y: auto;
        }}

        /* Hoja blanca de la diapositiva centrada adentro */
        .slide-sheet {{
            background: var(--slide-bg);
            width: 100%;
            max-width: 1100px;
            min-height: 600px;
            border-radius: 18px;
            border: 1px solid rgba(15, 23, 42, 0.06);
            box-shadow: 0 10px 30px rgba(15, 23, 42, 0.06), 0 2px 6px rgba(15, 23, 42, 0.03);
            padding: 38px 48px;
            display: flex;
            flex-direction: column;
            justify-content: center;
        }}

        .slide {{
            display: none;
            width: 100%;
            animation: slideFade 0.26s cubic-bezier(0.22, 1, 0.36, 1);
        }}

        .slide.active {{ display: block; }}

        @keyframes slideFade {{
            from {{ opacity: 0; transform: translateY(7px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        .slide-head-row {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 16px;
        }}

        .kicker {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--accent);
            margin-bottom: 8px;
        }}

        h1 {{
            font-size: 2.3rem;
            font-weight: 700;
            letter-spacing: -0.03em;
            line-height: 1.18;
            color: var(--text);
            margin-bottom: 16px;
            max-width: 820px;
        }}

        h2 {{
            font-size: 1.55rem;
            font-weight: 600;
            letter-spacing: -0.025em;
            line-height: 1.24;
            color: var(--text);
            margin-bottom: 6px;
        }}

        .lead {{
            font-size: 0.94rem;
            line-height: 1.58;
            color: var(--text-secondary);
            max-width: 820px;
            margin-bottom: 20px;
        }}

        .btn-hop-context {{
            background: var(--surface-muted);
            border: 1px solid var(--border);
            color: var(--text-secondary);
            padding: 6px 12px;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 500;
            cursor: pointer;
            white-space: nowrap;
            display: inline-flex;
            align-items: center;
            gap: 6px;
            transition: all 0.16s;
            font-family: inherit;
        }}

        .btn-hop-context:hover {{
            background: var(--accent-soft);
            border-color: #bfdbfe;
            color: var(--accent);
        }}

        /* Métricas de portada */
        .stats-strip {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 24px;
            margin-top: 34px;
            padding-top: 26px;
            border-top: 1px solid var(--border);
        }}

        .stat-num {{
            font-size: 1.85rem;
            font-weight: 600;
            letter-spacing: -0.03em;
            color: var(--text);
        }}

        .stat-label {{
            font-size: 0.82rem;
            color: var(--text-secondary);
            margin-top: 4px;
        }}

        /* =========================================================
           SIMULADOR INTERACTIVO DE APACHE HOP GUI
           ========================================================= */
        .hop-window {{
            border: 1px solid #d1d5db;
            border-radius: 14px;
            overflow: hidden;
            background: #ffffff;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        }}

        .hop-toolbar {{
            height: 42px;
            background: #f8fafc;
            border-bottom: 1px solid #e2e8f0;
            padding: 0 14px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
        }}

        .hop-tab-group {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .hop-file-tab {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.75rem;
            font-weight: 600;
            color: #1e293b;
            background: #ffffff;
            border: 1px solid #cbd5e1;
            padding: 4px 10px;
            border-radius: 6px;
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }}

        .btn-hop-run {{
            background: #ecfdf5;
            border: 1px solid #a7f3d0;
            color: #047857;
            padding: 4px 11px;
            border-radius: 6px;
            font-size: 0.75rem;
            font-weight: 600;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 5px;
            font-family: inherit;
            transition: all 0.15s;
        }}

        .btn-hop-run:hover {{ background: #d1fae5; }}

        .hop-view-tools {{
            display: flex;
            align-items: center;
            gap: 6px;
        }}

        .btn-hop-tool {{
            background: #ffffff;
            border: 1px solid #cbd5e1;
            color: #475569;
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 0.73rem;
            font-weight: 500;
            cursor: pointer;
            font-family: inherit;
            transition: all 0.15s;
        }}

        .btn-hop-tool:hover {{ background: #f1f5f9; color: #0f172a; }}
        .btn-hop-tool.active {{
            background: var(--accent-soft);
            border-color: #93c5fd;
            color: var(--accent);
            font-weight: 600;
        }}

        .hop-canvas-area {{
            position: relative;
            background: var(--hop-canvas);
            height: 270px;
            width: 100%;
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: center;
        }}

        .hop-svg {{
            width: 100%;
            height: 100%;
            display: block;
            user-select: none;
        }}

        .hop-screenshot-wrap {{
            display: none;
            width: 100%;
            height: 100%;
            padding: 12px;
            background: var(--hop-canvas);
            align-items: center;
            justify-content: center;
        }}

        .hop-screenshot-wrap.visible {{ display: flex; }}
        .hop-screenshot-wrap img {{
            max-width: 100%;
            max-height: 100%;
            object-fit: contain;
            border-radius: 6px;
        }}

        /* Estilos SVG internos de Apache Hop */
        .hop-node-group {{
            cursor: pointer;
            transition: opacity 0.25s ease;
        }}

        .hop-node-group.dimmed {{ opacity: 0.26; }}
        .hop-node-group.dimmed:hover {{ opacity: 0.75; }}

        .hop-node-box {{
            fill: #ffffff;
            stroke: #2c4a63;
            stroke-width: 1.6;
            rx: 5;
            transition: stroke 0.2s, stroke-width 0.2s, filter 0.2s;
        }}

        .hop-node-group.selected .hop-node-box {{
            stroke: #2563eb;
            stroke-width: 2.6;
            filter: drop-shadow(0 0 6px rgba(37, 99, 235, 0.35));
        }}

        .hop-node-group.executed .hop-node-box {{
            stroke: #059669;
            stroke-width: 2.1;
        }}

        .hop-node-label {{
            font-family: 'Segoe UI', 'Inter', sans-serif;
            font-size: 11px;
            fill: #111827;
            text-anchor: middle;
        }}

        .hop-edge {{
            fill: none;
            stroke-width: 1.5;
            transition: opacity 0.25s;
        }}

        .hop-edge.dimmed {{ opacity: 0.2; }}

        .hop-packet {{
            fill: #2563eb;
            opacity: 0;
        }}

        .hop-packet.running {{
            opacity: 1;
        }}

        .hop-check-badge {{
            opacity: 0;
            transition: opacity 0.22s ease;
        }}

        .hop-node-group.executed .hop-check-badge {{
            opacity: 1;
        }}

        /* Panel inferior estilo Execution Results de Hop */
        .hop-inspector {{
            background: #ffffff;
            border-top: 1px solid #e2e8f0;
            padding: 12px 16px;
            display: grid;
            grid-template-columns: 1.05fr 1.35fr;
            gap: 18px;
            align-items: center;
            min-height: 78px;
        }}

        .insp-title {{
            font-size: 0.82rem;
            font-weight: 600;
            color: var(--text);
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 4px;
        }}

        .insp-type {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.69rem;
            color: var(--accent);
            background: var(--accent-soft);
            padding: 2px 7px;
            border-radius: 4px;
        }}

        .insp-desc {{
            font-size: 0.78rem;
            color: var(--text-secondary);
            line-height: 1.45;
        }}

        .insp-metrics-box {{
            background: var(--surface-muted);
            border: 1px solid var(--border);
            border-radius: 9px;
            padding: 9px 12px;
            display: flex;
            flex-direction: column;
            gap: 6px;
        }}

        .metrics-pills {{
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.73rem;
            color: #334155;
        }}

        .metrics-pills b {{ color: #0f172a; }}
        .metrics-ok {{ color: var(--green); font-weight: 600; }}

        .preview-mini {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            color: #475569;
            border-top: 1px dashed #cbd5e1;
            padding-top: 5px;
            white-space: nowrap;
            overflow-x: auto;
        }}

        /* Tablas y gráficos limpios */
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.89rem;
        }}

        th {{
            text-align: left;
            font-size: 0.73rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: var(--text-secondary);
            padding: 12px 14px;
            border-bottom: 1.5px solid var(--border);
        }}

        td {{
            padding: 15px 14px;
            border-bottom: 1px solid var(--border);
            color: var(--text);
        }}

        tr:last-child td {{ border-bottom: none; }}
        th.num, td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}

        .badge-sla {{
            display: inline-block;
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 500;
        }}

        .b-green {{ background: var(--green-soft); color: var(--green); }}
        .b-amber {{ background: var(--amber-soft); color: var(--amber); }}
        .b-red {{ background: var(--red-soft); color: var(--red); }}

        .chart-frame {{ width: 100%; height: 390px; }}

        .takeaways {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
            margin-top: 8px;
        }}

        .takeaway-card {{
            background: var(--surface-muted);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 24px;
        }}

        .takeaway-big {{
            font-size: 1.95rem;
            font-weight: 700;
            letter-spacing: -0.03em;
            margin-bottom: 8px;
        }}

        .takeaway-card h3 {{ font-size: 0.98rem; font-weight: 600; margin-bottom: 6px; }}
        .takeaway-card p {{ font-size: 0.87rem; line-height: 1.58; color: var(--text-secondary); }}
        .footnote {{ margin-top: 12px; font-size: 0.79rem; color: var(--text-muted); }}

        /* Modal ligero de apoyo visual en las diapositivas de resultados */
        .hop-modal-backdrop {{
            position: fixed;
            inset: 0;
            background: rgba(15, 23, 42, 0.42);
            backdrop-filter: blur(3px);
            z-index: 100;
            display: none;
            align-items: center;
            justify-content: center;
            padding: 28px;
        }}

        .hop-modal-backdrop.open {{ display: flex; }}

        .hop-modal-card {{
            background: #ffffff;
            width: 100%;
            max-width: 980px;
            border-radius: 18px;
            padding: 24px 28px;
            box-shadow: 0 20px 50px rgba(15, 23, 42, 0.2);
            animation: slideFade 0.2s ease;
        }}

        .hop-modal-head {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 14px;
        }}

        @media (max-width: 960px) {{
            body {{ padding: 10px; }}
            .gray-window {{ padding: 14px; }}
            .slide-sheet {{ padding: 24px 20px; }}
            .stats-strip, .takeaways, .hop-inspector {{ grid-template-columns: 1fr; }}
        }}
    </style>
</head>
<body>

    <header class="topbar">
        <div class="brand">
            <span>ETL Big Data · E-Commerce Olist</span>
            <span class="brand-tag">Apache Hop 2.20 + MongoDB 7.0</span>
        </div>

        <div class="progress-dots" id="dots"></div>

        <div class="controls">
            <button class="btn-nav" id="btn-prev" onclick="moveSlide(-1)">← Anterior</button>
            <span class="slide-counter" id="counter">1 / 14</span>
            <button class="btn-nav" id="btn-next" onclick="moveSlide(1)">Siguiente →</button>
        </div>
    </header>

    <main class="gray-window">
        <div class="slide-sheet">

            <!-- SLIDE 1: PORTADA -->
            <section class="slide active" data-slide="0">
                <div class="kicker">01 · Pregunta de Investigación</div>
                <h1>¿Qué destruye más la satisfacción del cliente: un envío caro o entregar tarde?</h1>
                <p class="lead">
                    Construimos y ejecutamos un flujo ETL visual en <b>Apache Hop 2.20</b> sobre 7 archivos CSV reales de comercio electrónico, modelando documentos jerárquicos en <b>MongoDB 7.0</b> para evaluar empíricamente el SLA logístico frente al costo del flete.
                </p>
                <div class="stats-strip">
                    <div>
                        <div class="stat-num">553.161</div>
                        <div class="stat-label">Registros CSV procesados</div>
                    </div>
                    <div>
                        <div class="stat-num">96.470</div>
                        <div class="stat-label">Documentos BSON limpios</div>
                    </div>
                    <div>
                        <div class="stat-num">2.971</div>
                        <div class="stat-label">Órdenes aisladas en auditoría</div>
                    </div>
                    <div>
                        <div class="stat-num">10,3 s</div>
                        <div class="stat-label">Ejecución completa en Hop</div>
                    </div>
                </div>
            </section>

            <!-- SLIDE 2: HOP WORKFLOW MAESTRO (captura1.png) -->
            <section class="slide" data-slide="1" data-sim="sim-wf">
                <div class="kicker">02 · Orquestación en Apache Hop · wf_master_etl.hwf</div>
                <h2>Workflow Maestro: ejecución secuencial condicionada al éxito</h2>
                <p class="lead">
                    El Workflow coordina el orden del ETL: primero corre el Pipeline 1 de ingesta y modelado BSON y, únicamente si finaliza sin errores (flecha verde), dispara el Pipeline 2 de agregación analítica.
                </p>
                <div id="sim-wf"></div>
            </section>

            <!-- SLIDE 3: HOP PIPELINE 1 - FASE 1 EXTRACT & CALIDAD (captura2.png) -->
            <section class="slide" data-slide="2" data-sim="sim-p1-extract">
                <div class="kicker">03 · Pipeline 1 (Paso 1 de 4) · Extracción y Calidad</div>
                <h2>Lectura CSV y separación auditable de órdenes inválidas</h2>
                <p class="lead">
                    <code>Filtrar Ordenes Entregadas Validas</code> divide el flujo en tiempo real: las 96.470 entregas completas avanzan por la rama verde y las 2.971 incompletas o canceladas suben por la rama naranja hacia <code>ordenes_rechazadas.csv</code>.
                </p>
                <div id="sim-p1-extract"></div>
            </section>

            <!-- SLIDE 4: HOP PIPELINE 1 - FASE 2A JOINS 1:N (captura2.png) -->
            <section class="slide" data-slide="3" data-sim="sim-p1-joins">
                <div class="kicker">04 · Pipeline 1 (Paso 2 de 4) · Pre-Agregación y Cruces</div>
                <h2>Consolidación 1:N y enriquecimiento en memoria</h2>
                <p class="lead">
                    Las ramas inferiores agrupan múltiples ítems, pagos y reseñas por <code>order_id</code> con <code>Memory Group By</code> e inyectan sus resultados (conectores azules <code>i</code>) en la línea principal mediante <code>Stream Lookup</code>.
                </p>
                <div id="sim-p1-joins"></div>
            </section>

            <!-- SLIDE 5: HOP PIPELINE 1 - FASE 2B LIMPIEZA Y CÁLCULO SLA (captura2.png) -->
            <section class="slide" data-slide="4" data-sim="sim-p1-calc">
                <div class="kicker">05 · Pipeline 1 (Paso 3 de 4) · Reglas de Negocio SLA</div>
                <h2>Tratamiento de nulos, normalización y cálculo de indicadores</h2>
                <p class="lead">
                    Tras depurar textos e imputar valores por defecto sin sesgar las reseñas vacías, <code>Calculator</code> y <code>Number Range</code> determinan los días reales de entrega, el desvío frente a la promesa y el tramo porcentual del envío.
                </p>
                <div id="sim-p1-calc"></div>
            </section>

            <!-- SLIDE 6: HOP PIPELINE 1 - FASE 3 MONGODB OUTPUT (captura2.png) -->
            <section class="slide" data-slide="5" data-sim="sim-p1-load">
                <div class="kicker">06 · Pipeline 1 (Paso 4 de 4) · Carga NoSQL Documental</div>
                <h2>Escritura por lotes de documentos BSON jerárquicos en MongoDB</h2>
                <p class="lead">
                    El nodo final <code>MongoDB Output</code> agrupa las 24 columnas limpias en 6 subdocumentos temáticos (<code>fechas</code>, <code>cliente</code>, <code>pedido</code>, <code>finanzas</code>, <code>logistica_sla</code> y <code>satisfaccion</code>) dentro de <code>pedidos_enriquecidos</code>.
                </p>
                <div id="sim-p1-load"></div>
            </section>

            <!-- SLIDE 7: HOP PIPELINE 2 - CAPA GOLD (captura3.png) -->
            <section class="slide" data-slide="6" data-sim="sim-p2-gold">
                <div class="kicker">07 · Pipeline 2 · p2_agregacion_kpis_mongodb.hpl</div>
                <h2>Lectura con JSONPath y bifurcación paralela hacia la Capa Gold</h2>
                <p class="lead">
                    Lee los documentos anidados desde MongoDB, clona el flujo simultáneamente hacia dos ramas (ícono de doble hoja <i>Copy Data</i>) y construye las dos colecciones resumidas en 1,95 segundos.
                </p>
                <div id="sim-p2-gold"></div>
            </section>

            <!-- SLIDE 8: GRÁFICO 1 — SANKEY DE CALIDAD -->
            <section class="slide" data-slide="7">
                <div class="slide-head-row">
                    <div>
                        <div class="kicker">08 · Gobernanza y Calidad de Datos</div>
                        <h2>Trazabilidad volumétrica de las 99.441 órdenes cabecera</h2>
                    </div>
                    <button class="btn-hop-context" onclick="openHopModal('p1_extract', 'filter_ord')">⚡ Ver paso en Hop</button>
                </div>
                <p class="lead">
                    El 97,0% supera las validaciones hacia MongoDB; el 3,0% restante queda registrado en <code>ordenes_rechazadas.csv</code> (incluyendo 8 órdenes marcadas como entregadas pero con fecha nula).
                </p>
                <div id="chart-sankey" class="chart-frame"></div>
            </section>

            <!-- SLIDE 9: TABLA 1 — RESUMEN POR TRAMO SLA -->
            <section class="slide" data-slide="8">
                <div class="slide-head-row">
                    <div>
                        <div class="kicker">09 · Desempeño General por SLA</div>
                        <h2>Síntesis operativa según cumplimiento de la fecha prometida</h2>
                    </div>
                    <button class="btn-hop-context" onclick="openHopModal('p1_calc', 'range_sla')">⚡ Ver paso en Hop</button>
                </div>
                <p class="lead">
                    El peso porcentual del flete se mantiene prácticamente constante (~31%) en los tres grupos, mientras que la calificación cae abruptamente frente al atraso.
                </p>
                <table id="table-sla"></table>
            </section>

            <!-- SLIDE 10: GRÁFICO 2 — CURVA DE QUIEBRE DIARIO -->
            <section class="slide" data-slide="9">
                <div class="slide-head-row">
                    <div>
                        <div class="kicker">10 · Sensibilidad Temporal</div>
                        <h2>El precipicio del Día 0: calificación según días de desvío</h2>
                    </div>
                    <button class="btn-hop-context" onclick="openHopModal('p1_calc', 'calc_sla')">⚡ Ver paso en Hop</button>
                </div>
                <p class="lead">
                    Entregar antes de lo prometido sostiene una meseta estable de ~4,3 ★; cruzar un solo día la fecha estimada inicia una caída continua hasta perforar las 2,0 ★.
                </p>
                <div id="chart-curva" class="chart-frame"></div>
            </section>

            <!-- SLIDE 11: GRÁFICO 3 — PRUEBA DE HIPÓTESIS FLETE VS SLA -->
            <section class="slide" data-slide="10">
                <div class="slide-head-row">
                    <div>
                        <div class="kicker">11 · Prueba Empírica de Hipótesis</div>
                        <h2>Costo relativo del envío frente al cumplimiento de entrega</h2>
                    </div>
                    <button class="btn-hop-context" onclick="openHopModal('p2_gold', 'p2_grp_cat')">⚡ Ver paso en Hop</button>
                </div>
                <p class="lead">
                    Dentro de cada estado logístico, las barras casi no cambian aunque el envío supere el 30% del precio del producto. El escalón real lo define exclusivamente cumplir la fecha prometida.
                </p>
                <div id="chart-hipotesis" class="chart-frame"></div>
            </section>

            <!-- SLIDE 12: TABLA 2 — MATRIZ PIVOTE 3x3 -->
            <section class="slide" data-slide="11">
                <div class="slide-head-row">
                    <div>
                        <div class="kicker">12 · Matriz de Contraste Directo</div>
                        <h2>Calificación promedio (★) en los 9 cuadrantes Flete × SLA</h2>
                    </div>
                    <button class="btn-hop-context" onclick="openHopModal('p2_gold', 'p2_out_cat')">⚡ Ver paso en Hop</button>
                </div>
                <p class="lead">
                    Encarecer el envío apenas resta <b>-0,08 ★</b> cuando se entrega en fecha, mientras que la demora crítica resta <b>-2,55 ★</b> incluso cuando el flete fue barato.
                </p>
                <table id="table-pivot"></table>
                <div class="footnote">Nota: El segmento Flete Alto (&gt; 30%) presenta un costo medio real de envío equivalente al 58,1% del valor del producto.</div>
            </section>

            <!-- SLIDE 13: GRÁFICO 4 — MAPA REGIONAL -->
            <section class="slide" data-slide="12">
                <div class="slide-head-row">
                    <div>
                        <div class="kicker">13 · Diagnóstico Territorial</div>
                        <h2>Concentración del incumplimiento logístico por Estado</h2>
                    </div>
                    <button class="btn-hop-context" onclick="openHopModal('p2_gold', 'p2_grp_reg')">⚡ Ver paso en Hop</button>
                </div>
                <p class="lead">
                    El corredor Nordeste (AL, MA, SE, PI, CE y BA) registra tasas de atraso hasta cuatro veces superiores a las de São Paulo (4,5%), impactando directamente en su reputación.
                </p>
                <div id="chart-geo" class="chart-frame"></div>
            </section>

            <!-- SLIDE 14: CONCLUSIONES -->
            <section class="slide" data-slide="13">
                <div class="kicker">14 · Conclusión y Recomendación</div>
                <h2>La previsibilidad logística pesa mucho más que la tarifa de envío</h2>
                <p class="lead">
                    El pipeline construido en Apache Hop y MongoDB demuestra que el comprador tolera costos de envío elevados si recibe su compra en término, habilitando una mejora inmediata sin subsidiar tarifas.
                </p>
                <div class="takeaways">
                    <div class="takeaway-card">
                        <div class="takeaway-big" style="color:var(--red);">31,8×</div>
                        <h3>Mayor impacto del atraso</h3>
                        <p>Superar por más de 5 días la fecha prometida reduce <b>-2,55 ★</b> (de 4,29 a 1,74), frente a solo <b>-0,08 ★</b> por cobrar un flete alto entregando a tiempo.</p>
                    </div>
                    <div class="takeaway-card">
                        <div class="takeaway-big" style="color:var(--amber);">14% – 21%</div>
                        <h3>Foco en el Nordeste</h3>
                        <p>Alagoas (21,4%), Maranhão (17,4%) y Sergipe (15,2%) concentran los desvíos porque el algoritmo subestima el tránsito inter-regional.</p>
                    </div>
                    <div class="takeaway-card">
                        <div class="takeaway-big" style="color:var(--green);">+4 a +6 d</div>
                        <h3>Ajuste de buffer SLA</h3>
                        <p>Sumar margen preventivo a la fecha prometida en rutas críticas convierte entregas tardías (&lt;3,0 ★) en entregas cumplidas (&gt;4,2 ★) a costo cero.</p>
                    </div>
                </div>
            </section>

        </div>
    </main>

    <!-- MODAL DE APOYO VISUAL HOP PARA LAS DIAPOSITIVAS DE RESULTADOS -->
    <div class="hop-modal-backdrop" id="hop-modal" onclick="if(event.target===this) closeHopModal()">
        <div class="hop-modal-card">
            <div class="hop-modal-head">
                <div>
                    <div class="kicker" style="margin-bottom:2px;">Trazabilidad hacia Apache Hop</div>
                    <h3 style="font-size:1.05rem;">Nodo del pipeline que genera este resultado</h3>
                </div>
                <button class="btn-nav" onclick="closeHopModal()">✕ Cerrar</button>
            </div>
            <div id="sim-modal-container"></div>
        </div>
    </div>

    <script>
        const DATA = {embedded_data};
        const ASSETS = {embedded_assets};

        /* =========================================================================
           DEFINICIÓN DE GRAFOS FIELES A LOS 3 ARCHIVOS DE APACHE HOP
           ========================================================================= */
        const HOP_MODELS = {{
            wf: {{
                file: "wf_master_etl.hwf",
                screenshotKey: "wf",
                fullViewBox: "0 0 980 250",
                notepads: [
                    {{ x: 185, y: 20, w: 620, h: 64, bg: "#c9e8fb", border: "#0e3a5a", color: "#0e3a5a", lines: [
                        "WORKFLOW ORQUESTADOR MAESTRO (wf_master_etl.hwf)",
                        "Ejecuta secuencialmente el Pipeline 1 (Ingesta + Limpieza + Modelado BSON en MongoDB)",
                        "y, solo si finaliza con éxito (flecha verde), dispara el Pipeline 2 (Agregaciones Gold)."
                    ]}}
                ],
                nodes: [
                    {{ id: "wf_start", x: 110, y: 155, label: "Start", icon: "start", type: "SPECIAL", desc: "Punto de entrada del Workflow orquestador.", metrics: "Estado: Iniciado · Modo: Secuencial local", preview: "Variables cargadas: ${{RAW_DATA_DIR}}, ${{REJECTED_DATA_DIR}}" }},
                    {{ id: "wf_p1", x: 355, y: 155, label: "Pipeline 1 - Ingesta Limpieza y Carga MongoDB", icon: "pipeline", type: "PIPELINE", desc: "Procesa en streaming paralelo las 7 fuentes CSV (553.161 filas) y escribe pedidos_enriquecidos.", metrics: "R: 553.161 · W: 96.470 docs BSON · Rechazados: 2.971 · Tiempo: 7,95 s", preview: "Resultado = true (0 errores) ➔ habilita disparo de Pipeline 2" }},
                    {{ id: "wf_p2", x: 660, y: 155, label: "Pipeline 2 - Agregacion Analitica MongoDB", icon: "pipeline", type: "PIPELINE", desc: "Lee pedidos_enriquecidos con JSONPath y construye las 2 colecciones Gold agregadas.", metrics: "R: 96.470 · W: 81 regionales + 523 categorías · Tiempo: 1,95 s", preview: "Resultado = true (0 errores) ➔ encadena hacia Success" }},
                    {{ id: "wf_ok", x: 890, y: 155, label: "Success", icon: "success", type: "SUCCESS", desc: "Confirmación de cierre limpio del proceso ETL de extremo a extremo.", metrics: "Duración total Workflow: 10,31 s · Código salida: 0", preview: "3 colecciones MongoDB actualizadas + 1 CSV de auditoría generado" }}
                ],
                edges: [
                    {{ from: "wf_start", to: "wf_p1", kind: "unconditional" }},
                    {{ from: "wf_p1", to: "wf_p2", kind: "true" }},
                    {{ from: "wf_p2", to: "wf_ok", kind: "true" }}
                ]
            }},

            p1: {{
                file: "p1_ingesta_limpieza_pedidos.hpl",
                screenshotKey: "p1",
                fullViewBox: "20 10 2320 660",
                notepads: [
                    {{ x: 55, y: 22, w: 430, h: 52, bg: "#c9e8fb", border: "#0e3a5a", color: "#0e3a5a", lines: [
                        "FASE 1 - EXTRACT (Fuentes CSV Crudas: 553.161 registros totales)",
                        "Lee órdenes, clientes, ítems, productos, categorías, pagos y reseñas."
                    ]}},
                    {{ x: 560, y: 22, w: 510, h: 68, bg: "#fff3cd", border: "#b48214", color: "#55370a", lines: [
                        "FASE 2 - TRANSFORM (Calidad, Joins y Reglas de Negocio SLA)",
                        "1. Desvía órdenes canceladas/incompletas a archivo CSV de auditoría.",
                        "2. Une dimensiones y métricas pre-agrupadas + calcula desvío SLA."
                    ]}},
                    {{ x: 1850, y: 22, w: 440, h: 58, bg: "#d1e7dd", border: "#0f5132", color: "#0f5132", lines: [
                        "FASE 3 - LOAD NoSQL (MongoDB Output)",
                        "Modela documentos BSON jerárquicos con 6 subdocumentos anidados."
                    ]}}
                ],
                nodes: [
                    {{ id: "csv_ord", x: 112, y: 256, label: "CSV Ordenes (99.4k)", icon: "csv", type: "CSVInput", desc: "Lee las 99.441 órdenes cabecera convirtiendo las 5 columnas de fecha a formato Date.", metrics: "I: 99.441 · W: 99.441 · E: 0", preview: "order_id: e481f51c... | status: delivered | compra: 2017-10-02 | entrega: 2017-10-10" }},
                    {{ id: "filter_ord", x: 336, y: 256, label: "Filtrar Ordenes Entregadas Validas", icon: "filter", type: "FilterRows", desc: "Exige status = 'delivered' y fechas de compra, entrega real y promesa NO nulas.", metrics: "R: 99.441 · True: 96.470 · False: 2.971 · E: 0", preview: "✓ 96.470 válidas siguen al Join | ✕ 2.971 derivadas a auditoría (incluye 8 sin fecha)" }},
                    {{ id: "out_rej", x: 336, y: 120, label: "Exportar Rechazados Auditoria", icon: "textout", type: "TextFileOutput", desc: "Guarda en ordenes_rechazadas.csv todas las órdenes canceladas, en tránsito o incompletas.", metrics: "R: 2.971 · O: 2.972 (con encabezado) · E: 0", preview: "shipped: 1.107 | canceled: 625 | unavailable: 609 | invoiced: 314 | delivered sin fecha: 8" }},

                    {{ id: "csv_cli", x: 560, y: 120, label: "CSV Clientes (99.4k)", icon: "csv", type: "CSVInput", desc: "Carga dimensión geográfica de compradores (ciudad, código postal y estado).", metrics: "I: 99.441 · W: 99.441 · E: 0", preview: "customer_id: 9ef432eb... | city: sao paulo | state: SP" }},
                    {{ id: "lkp_cli", x: 560, y: 256, label: "Cruzar Cliente Geografia", icon: "lookup", type: "StreamLookup", desc: "Incorpora en memoria la ciudad y el estado del cliente a cada orden válida.", metrics: "R: 195.911 · W: 96.470 · E: 0", preview: "+ ciudad_cliente: sao paulo | + estado_cliente: SP" }},

                    {{ id: "csv_prod", x: 112, y: 420, label: "CSV Productos (32.9k)", icon: "csv", type: "CSVInput", desc: "Lee catálogo de productos con categoría original en portugués y peso en gramos.", metrics: "I: 32.951 · W: 32.951 · E: 0", preview: "product_id: 87285b34... | category: utilidades_domesticas | weight_g: 500" }},
                    {{ id: "csv_trad", x: 112, y: 545, label: "CSV Traduccion Categorias", icon: "csv", type: "CSVInput", desc: "Diccionario de equivalencias de las 73 categorías hacia nombres estándar.", metrics: "I: 73 · W: 73 · E: 0", preview: "utilidades_domesticas ➔ housewares | beleza_saude ➔ health_beauty" }},
                    {{ id: "lkp_trad", x: 336, y: 420, label: "Traducir Categoria Producto", icon: "lookup", type: "StreamLookup", desc: "Traduce el nombre del rubro de cada producto antes de unirlo a los ítems.", metrics: "R: 33.024 · W: 32.951 · E: 0", preview: "product_id: 87285b34... ➔ categoria_en: housewares" }},
                    {{ id: "csv_itm", x: 336, y: 545, label: "CSV Items (112.6k)", icon: "csv", type: "CSVInput", desc: "Lee las 112.650 líneas de detalle con precio unitario y valor de flete.", metrics: "I: 112.650 · W: 112.650 · E: 0", preview: "order_id: e481f51c... | item: 1 | price: 29.99 | freight_value: 8.72" }},
                    {{ id: "lkp_itm", x: 560, y: 470, label: "Enriquecer Item con Producto", icon: "lookup", type: "StreamLookup", desc: "Asocia a cada línea vendida su rubro traducido y su peso físico.", metrics: "R: 145.601 · W: 112.650 · E: 0", preview: "item 1 ➔ price: 29.99 | freight: 8.72 | categoria: housewares | peso: 500g" }},
                    {{ id: "grp_itm", x: 760, y: 470, label: "Agrupar Items por Orden", icon: "groupby", type: "MemoryGroupBy", desc: "Consolida múltiples líneas en 1 registro único por order_id (SUM precios, fletes y peso).", metrics: "R: 112.650 · W: 98.666 órdenes únicas · E: 0", preview: "cantidad_items: 1 | total_productos_brl: 29.99 | total_flete_brl: 8.72" }},
                    {{ id: "lkp_ord_itm", x: 760, y: 256, label: "Cruzar Metricas Items", icon: "lookup", type: "StreamLookup", desc: "Une subtotales de producto, flete, peso y categoría principal al flujo de órdenes.", metrics: "R: 195.136 · W: 96.470 · E: 0", preview: "+ total_productos_brl: 29.99 | + total_flete_brl: 8.72 | + categoria: housewares" }},

                    {{ id: "csv_pag", x: 760, y: 595, label: "CSV Pagos (103.8k)", icon: "csv", type: "CSVInput", desc: "Lee transacciones de pago (tarjeta, boleto, voucher) y cantidad de cuotas.", metrics: "I: 103.886 · W: 103.886 · E: 0", preview: "order_id: e481f51c... | type: credit_card | installments: 1 | value: 38.71" }},
                    {{ id: "grp_pag", x: 960, y: 470, label: "Agrupar Pagos por Orden", icon: "groupby", type: "MemoryGroupBy", desc: "Suma pagos combinados y obtiene el máximo de cuotas por pedido.", metrics: "R: 103.886 · W: 99.440 · E: 0", preview: "total_pagado_brl: 38.71 | metodo_pago: credit_card | cuotas_max: 1" }},
                    {{ id: "lkp_pag", x: 960, y: 256, label: "Cruzar Pagos", icon: "lookup", type: "StreamLookup", desc: "Integra monto abonado, medio de pago y financiación al pedido.", metrics: "R: 195.910 · W: 96.470 · E: 0", preview: "+ total_pagado_brl: 38.71 | + metodo_pago_principal: credit_card" }},

                    {{ id: "csv_res", x: 960, y: 595, label: "CSV Resenas (99.2k)", icon: "csv", type: "CSVInput", desc: "Lee encuestas de 1★ a 5★ con soporte multilínea activado (3.852 comentarios largos).", metrics: "I: 99.224 · W: 99.224 · E: 0", preview: "order_id: e481f51c... | review_score: 4.0" }},
                    {{ id: "grp_res", x: 1160, y: 470, label: "Agrupar Resenas por Orden", icon: "groupby", type: "MemoryGroupBy", desc: "Promedia calificaciones cuando una misma orden recibió más de una encuesta.", metrics: "R: 99.224 · W: 98.673 · E: 0", preview: "puntaje_resena (AVG): 4.0 | cantidad_resenas: 1" }},
                    {{ id: "lkp_res", x: 1160, y: 256, label: "Cruzar Resenas", icon: "lookup", type: "StreamLookup", desc: "Añade el puntaje de satisfacción del comprador al registro consolidado.", metrics: "R: 195.143 · W: 96.470 · E: 0", preview: "+ puntaje_resena: 4.0 | + cantidad_resenas: 1" }},

                    {{ id: "flt_pos", x: 1360, y: 256, label: "Filtrar Montos Positivos", icon: "filter", type: "FilterRows", desc: "Verifica integridad comercial exigiendo total_productos_brl > 0.", metrics: "R: 96.470 · W: 96.470 · E: 0", preview: "total_productos_brl = 29.99 > 0 ➔ Válido" }},
                    {{ id: "if_null", x: 1545, y: 256, label: "Imputar Nulos Controlados", icon: "ifnull", type: "IfNull", desc: "Asigna 'sin_categoria' a rubros faltantes pero preserva null en reseñas vacías para no sesgar medias.", metrics: "R: 96.470 · W: 96.470 · E: 0", preview: "categoria nula ➔ 'sin_categoria' | puntaje_resena nulo ➔ se mantiene null" }},
                    {{ id: "str_ops", x: 1725, y: 256, label: "Normalizar Textos", icon: "stringops", type: "StringOperations", desc: "Limpia espacios y estandariza estados en mayúsculas (SP) y ciudades en formato título.", metrics: "R: 96.470 · W: 96.470 · E: 0", preview: "' sp ' ➔ 'SP' | 'sao paulo' ➔ 'Sao Paulo'" }},
                    {{ id: "calc_sla", x: 1905, y: 256, label: "Calcular KPIs SLA y Flete", icon: "calc", type: "Calculator", desc: "Trunca horas y calcula días reales de entrega, desvío contra promesa (DATE_DIFF) y % flete.", metrics: "R: 96.470 · W: 96.470 · E: 0", preview: "dias_entrega_real: 8.0 | desvio_sla_dias: -8.0 | ratio_flete_pct: 29.08%" }},
                    {{ id: "range_sla", x: 2085, y: 256, label: "Clasificar Estado SLA", icon: "range", type: "NumberRange", desc: "Segmenta el desvío en ANTES_O_A_TIEMPO (≤0d), DEMORA_LEVE_1_5D y DEMORA_CRITICA_MAS_5D.", metrics: "R: 96.470 · W: 96.470 · E: 0", preview: "desvio -8.0d ➔ estado_sla: ANTES_O_A_TIEMPO (89.936 órdenes)" }},
                    {{ id: "range_flt", x: 2085, y: 410, label: "Clasificar Nivel Flete", icon: "range", type: "NumberRange", desc: "Clasifica el peso del envío en Bajo (<15%), Medio (15–30%) y Alto (>30%).", metrics: "R: 96.470 · W: 96.470 · E: 0", preview: "ratio 29.08% ➔ tramo_flete: FLETE_MEDIO_15_30PCT" }},
                    {{ id: "mongo_out", x: 2260, y: 410, label: "MongoDB Output - pedidos_enriquecidos", icon: "mongoout", type: "MongoDbOutput", desc: "Inserta lotes de 2.000 documentos BSON anidados usando notación de punto.", metrics: "R: 96.470 · O: 96.470 docs BSON · Tiempo: 7,95 s · E: 0", preview: "{{ fechas:{{...}}, cliente:{{estado:'SP'}}, finanzas:{{...}}, logistica_sla:{{desvio:-8}}, satisfaccion:{{★:4}} }}" }}
                ],
                edges: [
                    {{ from: "csv_ord", to: "filter_ord", kind: "normal" }},
                    {{ from: "filter_ord", to: "out_rej", kind: "false" }},
                    {{ from: "filter_ord", to: "lkp_cli", kind: "true" }},
                    {{ from: "csv_cli", to: "lkp_cli", kind: "info" }},
                    {{ from: "csv_prod", to: "lkp_trad", kind: "normal" }},
                    {{ from: "csv_trad", to: "lkp_trad", kind: "info" }},
                    {{ from: "lkp_trad", to: "lkp_itm", kind: "info" }},
                    {{ from: "csv_itm", to: "lkp_itm", kind: "normal" }},
                    {{ from: "lkp_itm", to: "grp_itm", kind: "normal" }},
                    {{ from: "grp_itm", to: "lkp_ord_itm", kind: "info" }},
                    {{ from: "lkp_cli", to: "lkp_ord_itm", kind: "normal" }},
                    {{ from: "csv_pag", to: "grp_pag", kind: "normal" }},
                    {{ from: "grp_pag", to: "lkp_pag", kind: "info" }},
                    {{ from: "lkp_ord_itm", to: "lkp_pag", kind: "normal" }},
                    {{ from: "csv_res", to: "grp_res", kind: "normal" }},
                    {{ from: "grp_res", to: "lkp_res", kind: "info" }},
                    {{ from: "lkp_pag", to: "lkp_res", kind: "normal" }},
                    {{ from: "lkp_res", to: "flt_pos", kind: "normal" }},
                    {{ from: "flt_pos", to: "if_null", kind: "true" }},
                    {{ from: "if_null", to: "str_ops", kind: "normal" }},
                    {{ from: "str_ops", to: "calc_sla", kind: "normal" }},
                    {{ from: "calc_sla", to: "range_sla", kind: "normal" }},
                    {{ from: "range_sla", to: "range_flt", kind: "normal" }},
                    {{ from: "range_flt", to: "mongo_out", kind: "normal" }}
                ]
            }},

            p2: {{
                file: "p2_agregacion_kpis_mongodb.hpl",
                screenshotKey: "p2",
                fullViewBox: "40 15 880 390",
                notepads: [
                    {{ x: 80, y: 24, w: 740, h: 60, bg: "#c9e8fb", border: "#0e3a5a", color: "#0e3a5a", lines: [
                        "CAPA GOLD / ANALÍTICA EN APACHE HOP",
                        "Lee los documentos anidados desde MongoDB usando JSONPath ($.cliente.estado, $.logistica_sla.estado_sla)",
                        "y bifurca el flujo en paralelo (Copy Data) para poblar dos colecciones resumidas."
                    ]}}
                ],
                nodes: [
                    {{ id: "p2_in", x: 165, y: 235, label: "MongoDB Input - pedidos_enriquecidos", icon: "mongoin", type: "MongoDbInput", desc: "Extrae métricas de los subdocumentos BSON con JSONPath y duplica el stream hacia ambas ramas.", metrics: "Lectura MongoDB: 96.470 docs ➔ W: 192.940 (×2 ramas) · E: 0", preview: "$.cliente.estado: 'SP' | $.logistica_sla.estado_sla: 'ANTES_O_A_TIEMPO' | ★: 4.0" }},
                    {{ id: "p2_grp_reg", x: 475, y: 155, label: "Agrupar KPIs por Estado y SLA", icon: "groupby", type: "MemoryGroupBy", desc: "Calcula volumen, facturación, plazo real medio y estrellas promedio por Estado y tramo SLA.", metrics: "R: 96.470 · W: 81 combinaciones (27 estados × 3 tramos) · E: 0", preview: "Estado: SP + A_TIEMPO ➔ 38.674 órdenes | entrega: 8.3d | promedio: 4.31 ★" }},
                    {{ id: "p2_out_reg", x: 775, y: 155, label: "MongoDB Output - resumen_sla_regional", icon: "mongoout", type: "MongoDbOutput", desc: "Escribe la colección Gold regional consumida por el diagnóstico geográfico.", metrics: "O: 81 documentos BSON · Truncate = Y · E: 0", preview: "Colección bigdata_ecommerce.resumen_sla_regional actualizada" }},
                    {{ id: "p2_grp_cat", x: 475, y: 315, label: "Agrupar KPIs por Categoria y Flete", icon: "groupby", type: "MemoryGroupBy", desc: "Cruza categoría, tramo porcentual de envío y cumplimiento SLA para testear la hipótesis.", metrics: "R: 96.470 · W: 523 combinaciones · E: 0", preview: "housewares + FLETE_ALTO + A_TIEMPO ➔ promedio: 4.26 ★" }},
                    {{ id: "p2_out_cat", x: 775, y: 315, label: "MongoDB Output - resumen_categorias_flete", icon: "mongoout", type: "MongoDbOutput", desc: "Guarda el cubo cruzado Flete × SLA por rubro en MongoDB.", metrics: "O: 523 documentos BSON · Tiempo total Pipeline 2: 1,95 s · E: 0", preview: "Colección bigdata_ecommerce.resumen_categorias_flete actualizada" }}
                ],
                edges: [
                    {{ from: "p2_in", to: "p2_grp_reg", kind: "copy" }},
                    {{ from: "p2_grp_reg", to: "p2_out_reg", kind: "normal" }},
                    {{ from: "p2_in", to: "p2_grp_cat", kind: "copy" }},
                    {{ from: "p2_grp_cat", to: "p2_out_cat", kind: "normal" }}
                ]
            }}
        }};

        /* Configuración de cada simulador por diapositiva */
        const SIM_CONFIGS = {{
            "sim-wf": {{
                modelKey: "wf",
                focusViewBox: "0 0 980 250",
                activeNodes: ["wf_start", "wf_p1", "wf_p2", "wf_ok"],
                defaultSelected: "wf_p1",
                canZoomFull: false
            }},
            "sim-p1-extract": {{
                modelKey: "p1",
                focusViewBox: "20 10 680 340",
                activeNodes: ["csv_ord", "filter_ord", "out_rej", "csv_cli", "lkp_cli"],
                defaultSelected: "filter_ord",
                canZoomFull: true
            }},
            "sim-p1-joins": {{
                modelKey: "p1",
                focusViewBox: "30 95 1260 560",
                activeNodes: ["csv_cli", "lkp_cli", "csv_prod", "csv_trad", "lkp_trad", "csv_itm", "lkp_itm", "grp_itm", "lkp_ord_itm", "csv_pag", "grp_pag", "lkp_pag", "csv_res", "grp_res", "lkp_res"],
                defaultSelected: "grp_itm",
                canZoomFull: true
            }},
            "sim-p1-calc": {{
                modelKey: "p1",
                focusViewBox: "1260 15 960 470",
                activeNodes: ["flt_pos", "if_null", "str_ops", "calc_sla", "range_sla", "range_flt"],
                defaultSelected: "calc_sla",
                canZoomFull: true
            }},
            "sim-p1-load": {{
                modelKey: "p1",
                focusViewBox: "1780 15 580 480",
                activeNodes: ["calc_sla", "range_sla", "range_flt", "mongo_out"],
                defaultSelected: "mongo_out",
                canZoomFull: true
            }},
            "sim-p2-gold": {{
                modelKey: "p2",
                focusViewBox: "40 15 880 390",
                activeNodes: ["p2_in", "p2_grp_reg", "p2_out_reg", "p2_grp_cat", "p2_out_cat"],
                defaultSelected: "p2_in",
                canZoomFull: false
            }}
        }};

        const simInstances = {{}};

        function createHopSimulator(containerId, cfg) {{
            const container = document.getElementById(containerId);
            if (!container) return;
            const model = HOP_MODELS[cfg.modelKey];
            const nodeMap = Object.fromEntries(model.nodes.map(n => [n.id, n]));
            const activeSet = new Set(cfg.activeNodes);

            const state = {{
                zoomMode: "focus",
                showScreenshot: false,
                selectedNodeId: cfg.defaultSelected,
                timers: []
            }};

            const zoomButtonsHtml = cfg.canZoomFull ? `
                <button class="btn-hop-tool active" data-role="btn-focus">🔍 Enfocar etapa</button>
                <button class="btn-hop-tool" data-role="btn-full">🗺️ Pipeline completo</button>
            ` : "";

            container.innerHTML = `
                <div class="hop-window">
                    <div class="hop-toolbar">
                        <div class="hop-tab-group">
                            <span class="hop-file-tab">⚡ ${{model.file}}</span>
                            <button class="btn-hop-run" data-role="btn-run">▶ Simular ejecución</button>
                        </div>
                        <div class="hop-view-tools">
                            ${{zoomButtonsHtml}}
                            <button class="btn-hop-tool" data-role="btn-shot">🖼️ Ver captura real</button>
                        </div>
                    </div>
                    <div class="hop-canvas-area">
                        <svg class="hop-svg" viewBox="${{cfg.focusViewBox}}" preserveAspectRatio="xMidYMid meet"></svg>
                        <div class="hop-screenshot-wrap">
                            <img src="${{ASSETS.screenshots[model.screenshotKey]}}" alt="Captura real de ${{model.file}} en Apache Hop">
                        </div>
                    </div>
                    <div class="hop-inspector">
                        <div>
                            <div class="insp-title">
                                <span data-role="insp-name"></span>
                                <span class="insp-type" data-role="insp-type"></span>
                            </div>
                            <div class="insp-desc" data-role="insp-desc"></div>
                        </div>
                        <div class="insp-metrics-box">
                            <div class="metrics-pills">
                                <span data-role="insp-metrics"></span>
                                <span class="metrics-ok">● Ejecución OK</span>
                            </div>
                            <div class="preview-mini" data-role="insp-preview"></div>
                        </div>
                    </div>
                </div>
            `;

            const svg = container.querySelector(".hop-svg");
            const shotWrap = container.querySelector(".hop-screenshot-wrap");

            // Construcción de elementos SVG del lienzo Apache Hop
            let svgParts = [];

            // 1. Notepads
            for (const np of model.notepads) {{
                const tspans = np.lines.map((line, idx) =>
                    `<tspan x="${{np.x + 10}}" dy="${{idx === 0 ? 17 : 15}}" font-weight="${{idx === 0 ? '700' : '600'}}">${{line}}</tspan>`
                ).join("");
                svgParts.push(`
                    <g>
                        <rect x="${{np.x}}" y="${{np.y}}" width="${{np.w}}" height="${{np.h}}" rx="5"
                              fill="${{np.bg}}" stroke="${{np.border}}" stroke-width="1"/>
                        <text y="${{np.y}}" fill="${{np.color}}" font-family="Segoe UI, Inter, sans-serif" font-size="10.5">${{tspans}}</text>
                    </g>
                `);
            }}

            // 2. Hops (aristas dirigidas + íconos oficiales + partículas animadas)
            model.edges.forEach((e, idx) => {{
                const n1 = nodeMap[e.from];
                const n2 = nodeMap[e.to];
                const isEdgeActive = activeSet.has(e.from) && activeSet.has(e.to);
                const strokeColor = e.kind === "true" ? "#16a34a" : (e.kind === "false" ? "#ea580c" : "#2c4a63");
                const pathId = `${{containerId}}-edge-${{idx}}`;

                const dx = n2.x - n1.x;
                const dy = n2.y - n1.y;
                const len = Math.hypot(dx, dy) || 1;
                const ux = dx / len;
                const uy = dy / len;
                const startX = n1.x + ux * 20;
                const startY = n1.y + uy * 20;
                const endX = n2.x - ux * 22;
                const endY = n2.y - uy * 22;

                // Flecha intermedia estilo Hop
                const arrowPos = 0.68;
                const ax = startX + (endX - startX) * arrowPos;
                const ay = startY + (endY - startY) * arrowPos;
                const angle = Math.atan2(dy, dx) * 180 / Math.PI;

                // Ícono intermedio (true / false / info / copy)
                const mx = (startX + endX) / 2;
                const my = (startY + endY) / 2;
                let badgeSvg = "";
                if (e.kind === "true" || e.kind === "false" || e.kind === "info" || e.kind === "copy") {{
                    badgeSvg = `<image href="${{ASSETS.icons[e.kind]}}" x="${{mx - 7}}" y="${{my - 7}}" width="14" height="14"/>`;
                }} else if (e.kind === "unconditional") {{
                    badgeSvg = `<circle cx="${{mx * 0.85 + startX * 0.15}}" cy="${{my}}" r="5" fill="#ffffff" stroke="#2c4a63" stroke-width="1.5"/>`;
                }}

                const packetsSvg = isEdgeActive ? [0, 0.45].map(delay => `
                    <circle r="3.6" class="hop-packet" data-edge-packet="1" fill="${{e.kind === 'false' ? '#ea580c' : '#2563eb'}}">
                        <animateMotion dur="1.15s" begin="${{delay}}s" repeatCount="indefinite">
                            <mpath href="#${{pathId}}"/>
                        </animateMotion>
                    </circle>
                `).join("") : "";

                svgParts.push(`
                    <g class="hop-edge ${{isEdgeActive ? '' : 'dimmed'}}">
                        <path id="${{pathId}}" d="M ${{startX}} ${{startY}} L ${{endX}} ${{endY}}" stroke="${{strokeColor}}" stroke-width="1.5" fill="none"/>
                        <polygon points="-5,-3.5 5,0 -5,3.5" fill="${{strokeColor}}" transform="translate(${{ax}},${{ay}}) rotate(${{angle}})"/>
                        ${{badgeSvg}}
                        ${{packetsSvg}}
                    </g>
                `);
            }});

            // 3. Nodos (cajas redondeadas estilo Hop + ícono oficial + tilde de ejecución)
            for (const n of model.nodes) {{
                const isActive = activeSet.has(n.id);
                svgParts.push(`
                    <g class="hop-node-group ${{isActive ? '' : 'dimmed'}}" data-node-id="${{n.id}}" transform="translate(${{n.x}}, ${{n.y}})">
                        <rect class="hop-node-box" x="-19" y="-19" width="38" height="38" rx="5"/>
                        <image href="${{ASSETS.icons[n.icon]}}" x="-13" y="-13" width="26" height="26"/>
                        <circle cx="-18" cy="-18" r="6" fill="#e5e7eb"/>
                        <text x="-18" y="-15" text-anchor="middle" font-size="8" font-family="serif" font-weight="700" fill="#6b7280">i</text>
                        <g class="hop-check-badge" transform="translate(17, -17)">
                            <circle r="6.5" fill="#16a34a" stroke="#ffffff" stroke-width="1.2"/>
                            <path d="M -3 0 L -1 2.3 L 3.3 -2.3" stroke="#ffffff" stroke-width="1.6" fill="none" stroke-linecap="round"/>
                        </g>
                        <text class="hop-node-label" x="0" y="33">${{n.label}}</text>
                    </g>
                `);
            }}

            svg.innerHTML = svgParts.join("");

            function selectNode(nodeId) {{
                state.selectedNodeId = nodeId;
                const info = nodeMap[nodeId];
                svg.querySelectorAll(".hop-node-group").forEach(g => {{
                    g.classList.toggle("selected", g.dataset.nodeId === nodeId);
                }});
                container.querySelector('[data-role="insp-name"]').textContent = info.label;
                container.querySelector('[data-role="insp-type"]').textContent = info.type;
                container.querySelector('[data-role="insp-desc"]').textContent = info.desc;
                container.querySelector('[data-role="insp-metrics"]').textContent = info.metrics;
                container.querySelector('[data-role="insp-preview"]').textContent = "Preview ➔ " + info.preview;
            }}

            function clearTimers() {{
                state.timers.forEach(t => clearTimeout(t));
                state.timers = [];
            }}

            function runSimulation() {{
                clearTimers();
                if (state.showScreenshot) toggleScreenshot(false);
                svg.querySelectorAll(".hop-node-group").forEach(g => g.classList.remove("executed"));
                svg.querySelectorAll("[data-edge-packet]").forEach(p => p.classList.add("running"));

                cfg.activeNodes.forEach((nid, i) => {{
                    const t = setTimeout(() => {{
                        const g = svg.querySelector(`.hop-node-group[data-node-id="${{nid}}"]`);
                        if (g) g.classList.add("executed");
                    }}, 160 + i * 150);
                    state.timers.push(t);
                }});

                const stopT = setTimeout(() => {{
                    svg.querySelectorAll("[data-edge-packet]").forEach(p => p.classList.remove("running"));
                }}, 2400 + cfg.activeNodes.length * 140);
                state.timers.push(stopT);
            }}

            function animateViewBox(targetStr) {{
                const cur = (svg.getAttribute("viewBox") || cfg.focusViewBox).split(" ").map(Number);
                const tgt = targetStr.split(" ").map(Number);
                const steps = 16;
                let frame = 0;
                const iv = setInterval(() => {{
                    frame++;
                    const k = 1 - Math.pow(1 - frame / steps, 3);
                    const now = cur.map((v, idx) => (v + (tgt[idx] - v) * k).toFixed(1));
                    svg.setAttribute("viewBox", now.join(" "));
                    if (frame >= steps) clearInterval(iv);
                }}, 16);
            }}

            function toggleScreenshot(forceVal) {{
                state.showScreenshot = typeof forceVal === "boolean" ? forceVal : !state.showScreenshot;
                shotWrap.classList.toggle("visible", state.showScreenshot);
                svg.style.display = state.showScreenshot ? "none" : "block";
                const btnShot = container.querySelector('[data-role="btn-shot"]');
                btnShot.classList.toggle("active", state.showScreenshot);
                btnShot.textContent = state.showScreenshot ? "⚡ Volver a simulación" : "🖼️ Ver captura real";
            }}

            // Eventos interactivos
            svg.querySelectorAll(".hop-node-group").forEach(g => {{
                g.addEventListener("click", () => selectNode(g.dataset.nodeId));
            }});

            container.querySelector('[data-role="btn-run"]').addEventListener("click", runSimulation);
            container.querySelector('[data-role="btn-shot"]').addEventListener("click", () => toggleScreenshot());

            if (cfg.canZoomFull) {{
                const btnFocus = container.querySelector('[data-role="btn-focus"]');
                const btnFull = container.querySelector('[data-role="btn-full"]');
                btnFocus.addEventListener("click", () => {{
                    if (state.showScreenshot) toggleScreenshot(false);
                    btnFocus.classList.add("active");
                    btnFull.classList.remove("active");
                    animateViewBox(cfg.focusViewBox);
                }});
                btnFull.addEventListener("click", () => {{
                    if (state.showScreenshot) toggleScreenshot(false);
                    btnFull.classList.add("active");
                    btnFocus.classList.remove("active");
                    animateViewBox(model.fullViewBox);
                }});
            }}

            selectNode(cfg.defaultSelected);
            const instance = {{ runSimulation, selectNode }};
            simInstances[containerId] = instance;
            return instance;
        }}

        /* Modal contextual desde las diapositivas de resultados */
        const MODAL_PRESETS = {{
            p1_extract: SIM_CONFIGS["sim-p1-extract"],
            p1_calc: SIM_CONFIGS["sim-p1-calc"],
            p2_gold: SIM_CONFIGS["sim-p2-gold"]
        }};

        function openHopModal(presetKey, nodeId) {{
            const baseCfg = MODAL_PRESETS[presetKey];
            const cfg = {{ ...baseCfg, defaultSelected: nodeId }};
            const modal = document.getElementById("hop-modal");
            modal.classList.add("open");
            const inst = createHopSimulator("sim-modal-container", cfg);
            inst.runSimulation();
        }}

        function closeHopModal() {{
            document.getElementById("hop-modal").classList.remove("open");
        }}

        /* Navegación de diapositivas */
        let currentSlide = 0;
        const slides = () => document.querySelectorAll(".slide");

        function goTo(idx) {{
            const all = slides();
            currentSlide = Math.max(0, Math.min(all.length - 1, idx));
            all.forEach((s, i) => s.classList.toggle("active", i === currentSlide));
            document.querySelectorAll(".dot").forEach((d, i) => d.classList.toggle("active", i === currentSlide));
            document.getElementById("counter").textContent = `${{currentSlide + 1}} / ${{all.length}}`;
            document.getElementById("btn-prev").disabled = currentSlide === 0;
            document.getElementById("btn-next").disabled = currentSlide === all.length - 1;

            const activeEl = all[currentSlide];
            const simId = activeEl.dataset.sim;
            if (simId && simInstances[simId]) {{
                simInstances[simId].runSimulation();
            }}
            setTimeout(() => window.dispatchEvent(new Event("resize")), 40);
        }}

        function moveSlide(delta) {{ goTo(currentSlide + delta); }}

        document.addEventListener("keydown", e => {{
            if (e.key === "Escape") closeHopModal();
            if (document.getElementById("hop-modal").classList.contains("open")) return;
            if (e.key === "ArrowRight") moveSlide(1);
            if (e.key === "ArrowLeft") moveSlide(-1);
        }});

        function init() {{
            const total = slides().length;
            const dotsWrap = document.getElementById("dots");
            for (let i = 0; i < total; i++) {{
                const b = document.createElement("button");
                b.className = "dot" + (i === 0 ? " active" : "");
                b.title = `Ir a diapositiva ${{i + 1}}`;
                b.onclick = () => goTo(i);
                dotsWrap.appendChild(b);
            }}

            // Inicializar todos los simuladores de las diapositivas 2 a 7
            Object.entries(SIM_CONFIGS).forEach(([id, cfg]) => createHopSimulator(id, cfg));

            const baseLayout = {{
                paper_bgcolor: "#ffffff",
                plot_bgcolor: "#ffffff",
                font: {{ family: "Inter, sans-serif", color: "#374151", size: 12 }},
                margin: {{ t: 18, r: 24, b: 46, l: 52 }}
            }};
            const plotCfg = {{ responsive: true, displayModeBar: false }};

            // Gráfico 1: Sankey
            const rej = DATA.counts.rejected_by_status;
            const slaMap = Object.fromEntries(DATA.sla_stats.map(r => [r._id, r.ordenes]));
            Plotly.newPlot("chart-sankey", [{{
                type: "sankey",
                node: {{
                    pad: 22,
                    thickness: 18,
                    line: {{ color: "#ffffff", width: 1 }},
                    label: [
                        "Órdenes CSV (99.441)",
                        "Válidas en MongoDB (96.470)",
                        "Auditoría Rechazos (2.971)",
                        "Antes o A Tiempo (89.936)",
                        "Demora Leve 1–5d (2.770)",
                        "Demora Crítica >5d (3.764)",
                        "En tránsito / proceso (1.729)",
                        "Canceladas / indisp. (1.234)",
                        "Sin fecha entrega (8)"
                    ],
                    color: ["#2563eb", "#059669", "#dc2626", "#10b981", "#f59e0b", "#ef4444", "#fca5a5", "#f87171", "#b91c1c"]
                }},
                link: {{
                    source: [0, 0, 1, 1, 1, 2, 2, 2],
                    target: [1, 2, 3, 4, 5, 6, 7, 8],
                    value: [
                        DATA.counts.mongodb_pedidos_enriquecidos,
                        DATA.counts.rejected_orders,
                        slaMap.ANTES_O_A_TIEMPO,
                        slaMap.DEMORA_LEVE_1_5D,
                        slaMap.DEMORA_CRITICA_MAS_5D,
                        rej.shipped + rej.invoiced + rej.processing + rej.created + rej.approved,
                        rej.canceled + rej.unavailable,
                        rej.delivered
                    ],
                    color: [
                        "rgba(5,150,105,0.16)", "rgba(220,38,38,0.18)",
                        "rgba(16,185,129,0.18)", "rgba(245,158,11,0.22)", "rgba(239,68,68,0.22)",
                        "rgba(239,68,68,0.14)", "rgba(239,68,68,0.14)", "rgba(185,28,28,0.25)"
                    ]
                }}
            }}], baseLayout, plotCfg);

            // Tabla 1: Resumen SLA
            const slaMeta = {{
                ANTES_O_A_TIEMPO: ["Antes o A Tiempo (≤ 0 días)", "b-green"],
                DEMORA_LEVE_1_5D: ["Demora Leve (1 a 5 días)", "b-amber"],
                DEMORA_CRITICA_MAS_5D: ["Demora Crítica (> 5 días)", "b-red"]
            }};
            const totalOrd = DATA.sla_stats.reduce((a, r) => a + r.ordenes, 0);
            const orderedSla = ["ANTES_O_A_TIEMPO", "DEMORA_LEVE_1_5D", "DEMORA_CRITICA_MAS_5D"]
                .map(k => DATA.sla_stats.find(r => r._id === k));

            document.getElementById("table-sla").innerHTML = `
                <thead>
                    <tr>
                        <th>Cumplimiento de SLA</th>
                        <th class="num">Órdenes</th>
                        <th class="num">Participación</th>
                        <th class="num">Entrega Real Media</th>
                        <th class="num">Desvío vs. Promesa</th>
                        <th class="num">Peso Flete Medio</th>
                        <th class="num">Reseña Promedio</th>
                    </tr>
                </thead>
                <tbody>
                    ${{orderedSla.map(r => `
                        <tr>
                            <td><span class="badge-sla ${{slaMeta[r._id][1]}}">${{slaMeta[r._id][0]}}</span></td>
                            <td class="num">${{r.ordenes.toLocaleString("es-AR")}}</td>
                            <td class="num">${{(r.ordenes * 100 / totalOrd).toFixed(1)}}%</td>
                            <td class="num">${{r.dias_entrega_prom.toFixed(1)}} días</td>
                            <td class="num">${{r.desvio_sla_prom > 0 ? "+" : ""}}${{r.desvio_sla_prom.toFixed(1)}} días</td>
                            <td class="num">${{r.ratio_flete_prom.toFixed(1)}}%</td>
                            <td class="num"><b>${{r.estrellas_prom.toFixed(2)}} ★</b></td>
                        </tr>
                    `).join("")}}
                </tbody>`;

            // Gráfico 2: Curva Diaria SLA
            const curva = DATA.curva_desvio;
            Plotly.newPlot("chart-curva", [
                {{
                    type: "bar",
                    x: curva.map(d => d._id),
                    y: curva.map(d => d.ordenes),
                    name: "Volumen de órdenes",
                    marker: {{
                        color: curva.map(d => d._id <= 0 ? "rgba(5,150,105,0.22)" : (d._id <= 5 ? "rgba(217,119,6,0.28)" : "rgba(220,38,38,0.28)"))
                    }},
                    hovertemplate: "Desvío: %{{x}} días<br>Órdenes: %{{y:,}}<extra></extra>"
                }},
                {{
                    type: "scatter",
                    mode: "lines+markers",
                    x: curva.map(d => d._id),
                    y: curva.map(d => d.estrellas_prom),
                    yaxis: "y2",
                    name: "Puntaje promedio (★)",
                    line: {{ color: "#111827", width: 2.8 }},
                    marker: {{ size: 6, color: "#2563eb" }},
                    hovertemplate: "Desvío: %{{x}} días<br>Calificación: %{{y:.2f}} ★<extra></extra>"
                }}
            ], {{
                ...baseLayout,
                margin: {{ t: 28, r: 58, b: 50, l: 58 }},
                xaxis: {{ title: "Días respecto a la fecha prometida (negativo = antes · positivo = atraso)", gridcolor: "#f3f4f6", zeroline: false }},
                yaxis: {{ title: "Cantidad de órdenes", showgrid: false }},
                yaxis2: {{ title: "Puntaje medio (1★ a 5★)", overlaying: "y", side: "right", range: [1, 5], gridcolor: "#e5e7eb" }},
                shapes: [{{ type: "line", x0: 0.5, x1: 0.5, y0: 0, y1: 1, yref: "paper", line: {{ color: "#dc2626", width: 1.5, dash: "dot" }} }}],
                legend: {{ orientation: "h", y: 1.12, x: 0 }}
            }}, plotCfg);

            // Gráfico 3: Barras Agrupadas Hipótesis
            const fleteKeys = ["FLETE_BAJO_MENOS_15PCT", "FLETE_MEDIO_15_30PCT", "FLETE_ALTO_MAS_30PCT"];
            const fleteLabels = ["Flete Bajo (< 15%)", "Flete Medio (15% – 30%)", "Flete Alto (> 30%)"];
            const paletteSla = {{ ANTES_O_A_TIEMPO: "#059669", DEMORA_LEVE_1_5D: "#d97706", DEMORA_CRITICA_MAS_5D: "#dc2626" }};

            const tracesHip = ["ANTES_O_A_TIEMPO", "DEMORA_LEVE_1_5D", "DEMORA_CRITICA_MAS_5D"].map(sk => {{
                const cells = fleteKeys.map(fk => DATA.matriz_flete_sla.find(m => m._id.estado_sla === sk && m._id.tramo_flete === fk));
                return {{
                    type: "bar",
                    name: slaMeta[sk][0],
                    x: fleteLabels,
                    y: cells.map(c => c.estrellas_prom),
                    text: cells.map(c => c.estrellas_prom.toFixed(2) + " ★"),
                    textposition: "outside",
                    marker: {{ color: paletteSla[sk], cornerradius: 6 }},
                    hovertemplate: "%{{x}}<br>" + slaMeta[sk][0] + ": <b>%{{y:.2f}} ★</b><extra></extra>"
                }};
            }});

            Plotly.newPlot("chart-hipotesis", tracesHip, {{
                ...baseLayout,
                margin: {{ t: 28, r: 24, b: 48, l: 52 }},
                barmode: "group",
                bargap: 0.28,
                bargroupgap: 0.12,
                yaxis: {{ title: "Calificación promedio (★)", range: [0, 5.1], gridcolor: "#e5e7eb" }},
                xaxis: {{ title: "Costo del envío en proporción al valor del producto" }},
                legend: {{ orientation: "h", y: 1.12, x: 0 }}
            }}, plotCfg);

            // Tabla 2: Matriz Pivote 3x3
            document.getElementById("table-pivot").innerHTML = `
                <thead>
                    <tr>
                        <th>Estado de Entrega (SLA)</th>
                        <th class="num">Flete Bajo (&lt; 15%)</th>
                        <th class="num">Flete Medio (15% – 30%)</th>
                        <th class="num">Flete Alto (&gt; 30%)</th>
                        <th class="num">Efecto Flete (Alto − Bajo)</th>
                    </tr>
                </thead>
                <tbody>
                    ${{["ANTES_O_A_TIEMPO", "DEMORA_LEVE_1_5D", "DEMORA_CRITICA_MAS_5D"].map(sk => {{
                        const low = DATA.matriz_flete_sla.find(m => m._id.estado_sla === sk && m._id.tramo_flete === "FLETE_BAJO_MENOS_15PCT");
                        const mid = DATA.matriz_flete_sla.find(m => m._id.estado_sla === sk && m._id.tramo_flete === "FLETE_MEDIO_15_30PCT");
                        const high = DATA.matriz_flete_sla.find(m => m._id.estado_sla === sk && m._id.tramo_flete === "FLETE_ALTO_MAS_30PCT");
                        const delta = (high.estrellas_prom - low.estrellas_prom).toFixed(2);
                        return `
                            <tr>
                                <td><span class="badge-sla ${{slaMeta[sk][1]}}">${{slaMeta[sk][0]}}</span></td>
                                <td class="num"><b>${{low.estrellas_prom.toFixed(2)}} ★</b> <span style="color:var(--text-muted);font-size:0.8rem;">(${{low.ordenes.toLocaleString("es-AR")}})</span></td>
                                <td class="num"><b>${{mid.estrellas_prom.toFixed(2)}} ★</b> <span style="color:var(--text-muted);font-size:0.8rem;">(${{mid.ordenes.toLocaleString("es-AR")}})</span></td>
                                <td class="num"><b>${{high.estrellas_prom.toFixed(2)}} ★</b> <span style="color:var(--text-muted);font-size:0.8rem;">(${{high.ordenes.toLocaleString("es-AR")}})</span></td>
                                <td class="num" style="color:var(--text-secondary);">${{delta}} ★</td>
                            </tr>
                        `;
                    }}).join("")}}
                </tbody>`;

            // Gráfico 4: Mapa Regional de Burbujas
            const geo = DATA.estados_kpi.filter(e => e.ordenes >= 200);
            Plotly.newPlot("chart-geo", [{{
                type: "scatter",
                mode: "markers+text",
                x: geo.map(e => e.dias_entrega_prom),
                y: geo.map(e => e.tasa_atraso_pct),
                text: geo.map(e => e._id),
                textposition: "top center",
                textfont: {{ size: 11, color: "#374151" }},
                marker: {{
                    size: geo.map(e => Math.pow(e.ordenes, 0.4) * 2.1),
                    color: geo.map(e => e.tasa_atraso_pct > 12 ? "#dc2626" : (e.tasa_atraso_pct > 8 ? "#d97706" : "#059669")),
                    opacity: 0.78,
                    line: {{ color: "#ffffff", width: 1.5 }}
                }},
                customdata: geo.map(e => [e.ordenes, e.estrellas_prom]),
                hovertemplate: "<b>Estado %{{text}}</b><br>Órdenes: %{{customdata[0]:,}}<br>Plazo medio: %{{x:.1f}} días<br>Incumplimiento SLA: %{{y:.1f}}%<br>Calificación: %{{customdata[1]:.2f}} ★<extra></extra>"
            }}], {{
                ...baseLayout,
                xaxis: {{ title: "Tiempo real promedio de entrega (días corridos)", gridcolor: "#e5e7eb", zeroline: false }},
                yaxis: {{ title: "Tasa de incumplimiento de fecha prometida (%)", gridcolor: "#e5e7eb", zeroline: false }}
            }}, plotCfg);

            goTo(0);
        }}

        window.addEventListener("DOMContentLoaded", init);
    </script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"✅ Interactive Hop presentation generated at: {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
