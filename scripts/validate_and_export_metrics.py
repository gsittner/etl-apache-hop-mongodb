import csv
import json
from pathlib import Path
from pymongo import MongoClient

BASE_DIR = Path(__file__).resolve().parent.parent
REJECTED_CSV = BASE_DIR / "data" / "rejected" / "ordenes_rechazadas.csv"
SUMMARY_JSON = BASE_DIR / "data" / "etl_metrics_summary.json"


def main():
    client = MongoClient("mongodb://127.0.0.1:27017", serverSelectionTimeoutMS=5000)
    db = client["bigdata_ecommerce"]

    n_pedidos = db.pedidos_enriquecidos.count_documents({})
    n_regional = db.resumen_sla_regional.count_documents({})
    n_cat_flete = db.resumen_categorias_flete.count_documents({})

    with REJECTED_CSV.open("r", encoding="utf-8") as f:
        r = csv.DictReader(f)
        rejected_rows = list(r)
    n_rejected = len(rejected_rows)
    rejected_by_status = {}
    for row in rejected_rows:
        st = row["order_status"]
        rejected_by_status[st] = rejected_by_status.get(st, 0) + 1

    # 1. KPIs por Tramo SLA
    sla_stats = list(
        db.pedidos_enriquecidos.aggregate(
            [
                {
                    "$group": {
                        "_id": "$logistica_sla.estado_sla",
                        "ordenes": {"$sum": 1},
                        "estrellas_prom": {"$avg": "$satisfaccion.puntaje_resena"},
                        "dias_entrega_prom": {"$avg": "$logistica_sla.dias_entrega_real"},
                        "desvio_sla_prom": {"$avg": "$logistica_sla.desvio_sla_dias"},
                        "ratio_flete_prom": {"$avg": "$finanzas.ratio_flete_pct"},
                        "facturacion_brl": {"$sum": "$finanzas.subtotal_productos_brl"},
                        "flete_brl": {"$sum": "$finanzas.costo_flete_brl"},
                    }
                },
                {"$sort": {"estrellas_prom": -1}},
            ]
        )
    )

    # 2. Curva detallada por días de desvío (-15 a +15)
    curva_desvio = list(
        db.pedidos_enriquecidos.aggregate(
            [
                {
                    "$match": {
                        "logistica_sla.desvio_sla_dias": {"$gte": -20, "$lte": 20},
                        "satisfaccion.puntaje_resena": {"$ne": None},
                    }
                },
                {
                    "$group": {
                        "_id": "$logistica_sla.desvio_sla_dias",
                        "ordenes": {"$sum": 1},
                        "estrellas_prom": {"$avg": "$satisfaccion.puntaje_resena"},
                    }
                },
                {"$sort": {"_id": 1}},
            ]
        )
    )

    # 3. Matriz Flete vs SLA (Prueba de Hipótesis Central)
    matriz_flete_sla = list(
        db.pedidos_enriquecidos.aggregate(
            [
                {
                    "$group": {
                        "_id": {
                            "estado_sla": "$logistica_sla.estado_sla",
                            "tramo_flete": "$finanzas.tramo_flete",
                        },
                        "ordenes": {"$sum": 1},
                        "estrellas_prom": {"$avg": "$satisfaccion.puntaje_resena"},
                        "flete_pct_prom": {"$avg": "$finanzas.ratio_flete_pct"},
                        "ticket_prom_brl": {"$avg": "$finanzas.subtotal_productos_brl"},
                    }
                },
                {"$sort": {"_id.estado_sla": 1, "_id.tramo_flete": 1}},
            ]
        )
    )

    # 4. Ranking Geográfico por Estado (Top 15 por volumen + tasa de atraso)
    estados_kpi = list(
        db.pedidos_enriquecidos.aggregate(
            [
                {
                    "$group": {
                        "_id": "$cliente.estado",
                        "ordenes": {"$sum": 1},
                        "atrasados": {
                            "$sum": {
                                "$cond": [
                                    {"$gt": ["$logistica_sla.desvio_sla_dias", 0]},
                                    1,
                                    0,
                                ]
                            }
                        },
                        "criticos_mas_5d": {
                            "$sum": {
                                "$cond": [
                                    {"$gt": ["$logistica_sla.desvio_sla_dias", 5]},
                                    1,
                                    0,
                                ]
                            }
                        },
                        "dias_entrega_prom": {"$avg": "$logistica_sla.dias_entrega_real"},
                        "ratio_flete_prom": {"$avg": "$finanzas.ratio_flete_pct"},
                        "estrellas_prom": {"$avg": "$satisfaccion.puntaje_resena"},
                        "facturacion_brl": {"$sum": "$finanzas.subtotal_productos_brl"},
                    }
                },
                {
                    "$addFields": {
                        "tasa_atraso_pct": {
                            "$multiply": [{"$divide": ["$atrasados", "$ordenes"]}, 100]
                        },
                        "tasa_critica_pct": {
                            "$multiply": [{"$divide": ["$criticos_mas_5d", "$ordenes"]}, 100]
                        },
                    }
                },
                {"$sort": {"tasa_atraso_pct": -1}},
            ]
        )
    )

    # 5. Top 10 Categorías por Volumen
    top_categorias = list(
        db.pedidos_enriquecidos.aggregate(
            [
                {
                    "$group": {
                        "_id": "$pedido.categoria_principal",
                        "ordenes": {"$sum": 1},
                        "atrasados": {
                            "$sum": {
                                "$cond": [
                                    {"$gt": ["$logistica_sla.desvio_sla_dias", 0]},
                                    1,
                                    0,
                                ]
                            }
                        },
                        "estrellas_prom": {"$avg": "$satisfaccion.puntaje_resena"},
                        "ratio_flete_prom": {"$avg": "$finanzas.ratio_flete_pct"},
                        "facturacion_brl": {"$sum": "$finanzas.subtotal_productos_brl"},
                    }
                },
                {
                    "$addFields": {
                        "tasa_atraso_pct": {
                            "$multiply": [{"$divide": ["$atrasados", "$ordenes"]}, 100]
                        }
                    }
                },
                {"$sort": {"ordenes": -1}},
                {"$limit": 10},
            ]
        )
    )

    sample_doc = db.pedidos_enriquecidos.find_one(
        {"satisfaccion.puntaje_resena": {"$ne": None}}, {"_id": 0}
    )

    summary = {
        "counts": {
            "raw_csv_total_rows": 553161,
            "raw_orders": 99441,
            "rejected_orders": n_rejected,
            "rejected_by_status": rejected_by_status,
            "mongodb_pedidos_enriquecidos": n_pedidos,
            "mongodb_resumen_sla_regional": n_regional,
            "mongodb_resumen_categorias_flete": n_cat_flete,
        },
        "sample_bson_document": sample_doc,
        "sla_stats": sla_stats,
        "curva_desvio": curva_desvio,
        "matriz_flete_sla": matriz_flete_sla,
        "estados_kpi": estados_kpi,
        "top_categorias": top_categorias,
    }

    SUMMARY_JSON.write_text(
        json.dumps(summary, indent=2, default=str, ensure_ascii=False), encoding="utf-8"
    )

    print("=== RESUMEN AUDITORÍA ETL ===")
    print(json.dumps(summary["counts"], indent=2, ensure_ascii=False))
    print("\n=== IMPACTO SLA ===")
    for s in sla_stats:
        print(
            f"  {s['_id']:<24} | Órdenes: {s['ordenes']:>6,} | ★ Prom: {s['estrellas_prom']:.2f} | "
            f"Entrega: {s['dias_entrega_prom']:.1f}d | Desvío: {s['desvio_sla_prom']:+.1f}d | Flete%: {s['ratio_flete_prom']:.1f}%"
        )
    print("\n=== PRUEBA DE HIPÓTESIS: FLETE VS SLA ===")
    for m in matriz_flete_sla:
        print(
            f"  {m['_id']['estado_sla']:<24} x {m['_id']['tramo_flete']:<24} -> "
            f"Órdenes: {m['ordenes']:>6,} | ★ Prom: {m['estrellas_prom']:.2f} | Flete medio: {m['flete_pct_prom']:.1f}%"
        )
    print("\n=== TOP 5 ESTADOS CON MAYOR INCUMPLIMIENTO SLA ===")
    for e in estados_kpi[:5]:
        print(
            f"  Estado {e['_id']} | Órdenes: {e['ordenes']:>5,} | Atraso: {e['tasa_atraso_pct']:.1f}% | "
            f"Entrega: {e['dias_entrega_prom']:.1f}d | ★ Prom: {e['estrellas_prom']:.2f}"
        )


if __name__ == "__main__":
    main()
