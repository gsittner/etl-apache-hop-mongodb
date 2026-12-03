import os
import zipfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
REJECTED_DIR = BASE_DIR / "data" / "rejected"
HOP_CLIENT_DIR = BASE_DIR / "hop-client"
HOP_ZIP_PATH = BASE_DIR / "apache-hop-client-2.20.0.zip"
HOP_URL = "https://dlcdn.apache.org/hop/2.20.0/apache-hop-client-2.20.0.zip"

OLIST_BASE_URL = "https://raw.githubusercontent.com/Ganesh7699/Brazilian-E-Commerce-OList/main/"
OLIST_FILES = [
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_products_dataset.csv",
    "product_category_name_translation.csv",
]


def download_csv(filename: str) -> tuple[str, int]:
    dest = RAW_DIR / filename
    if dest.exists() and dest.stat().st_size > 100:
        with dest.open("r", encoding="utf-8", errors="replace") as f:
            rows = sum(1 for _ in f) - 1
        return filename, rows

    url = OLIST_BASE_URL + filename
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    dest.write_bytes(resp.content)
    with dest.open("r", encoding="utf-8", errors="replace") as f:
        rows = sum(1 for _ in f) - 1
    return filename, rows


def ensure_olist_data():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    REJECTED_DIR.mkdir(parents=True, exist_ok=True)
    print("=== Descargando Dataset Olist (CSV Crudos) ===")
    total_rows = 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        for fname, rows in pool.map(download_csv, OLIST_FILES):
            total_rows += rows
            size_mb = (RAW_DIR / fname).stat().st_size / (1024 * 1024)
            print(f"  [OK] {fname:<42} -> {rows:>8,} filas ({size_mb:.2f} MB)")
    print(f"=== Total acumulado en CSVs crudos: {total_rows:,} registros ===\n")


def ensure_apache_hop():
    hop_run = HOP_CLIENT_DIR / "hop" / "hop-run.bat"
    if hop_run.exists():
        print(f"[OK] Apache Hop 2.20.0 ya está listo en: {HOP_CLIENT_DIR / 'hop'}")
        return

    HOP_CLIENT_DIR.mkdir(parents=True, exist_ok=True)
    if not HOP_ZIP_PATH.exists():
        print(f"=== Descargando Apache Hop 2.20.0 desde {HOP_URL} ===")
        with requests.get(HOP_URL, stream=True, timeout=180) as r:
            r.raise_for_status()
            total = int(r.headers.get("Content-Length", 0))
            downloaded = 0
            next_pct = 10
            with HOP_ZIP_PATH.open("wb") as f:
                for chunk in r.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total > 0:
                            pct = int(downloaded * 100 / total)
                            if pct >= next_pct:
                                print(f"  Progreso Hop: {pct}% ({downloaded // (1024*1024)} MB / {total // (1024*1024)} MB)")
                                next_pct += 20

    print("=== Descomprimiendo Apache Hop 2.20.0 ===")
    with zipfile.ZipFile(HOP_ZIP_PATH, "r") as zf:
        zf.extractall(HOP_CLIENT_DIR)

    if HOP_ZIP_PATH.exists():
        HOP_ZIP_PATH.unlink()
    print(f"[OK] Apache Hop 2.20.0 instalado en: {HOP_CLIENT_DIR / 'hop'}")


if __name__ == "__main__":
    ensure_olist_data()
    ensure_apache_hop()
