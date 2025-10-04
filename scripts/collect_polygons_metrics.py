# scripts/collect_polygons_metrics.py

import requests
import time
import os
import sys
import logging
import yaml
from pathlib import Path
import pandas as pd

# --- НАСТРОЙКИ ---

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Загрузка конфигурации
PROJECT_ROOT = Path(__file__).parent.parent
CONFIG_FILE_PATH = PROJECT_ROOT / "config.yaml"

with open(CONFIG_FILE_PATH, 'r') as f:
    config_data = yaml.safe_load(f)

_paths = config_data.get('paths', {})
INPUT_CSV = PROJECT_ROOT / _paths.get('input_csv')
OUTPUT_CSV = PROJECT_ROOT / _paths.get('metrics_csv')

# Категории для запросов
CATEGORIES = {
    "cafe_restaurants": "Кафе и рестораны",
    "groceries": "Продукты / супермаркеты",
    "transport_metro": "Транспорт / метро",
    "parkings": "Парковки",
    "parks": "Парки",
    "schools_kindergartens": "Школы и детсады",
    "health_pharmacies": "Медицина и аптеки",
    "night_life": "Ночная жизнь",
    "sport": "Фитнес и Спорт",
}

# Опции запросов
PAGE_SIZE = 1
SLEEP_BETWEEN_REQUESTS = 0.1
MAX_RETRIES = 5
RETRY_BACKOFF = 2
# --- КОНЕЦ НАСТРОЕК ---

def get_api_key():
    """Получает ключ API из переменной окружения."""
    api_key = os.getenv("API_KEY")
    if not api_key:
        logging.error("API_KEY environment variable not set.")
        sys.exit(1)
    return api_key

def fetch_count(q: str, polygon_wkt: str, api_key: str) -> int:
    """Выполняет запрос к API с обработкой ошибок и повторными попытками."""
    pk = polygon_wkt.strip().strip('"')
    params = {
        "key": api_key,
        "page": 1,
        "page_size": PAGE_SIZE,
        "q": q,
        "polygon": pk
    }
    for attempt in range(MAX_RETRIES):
        try:
            resp = requests.get("https://catalog.api.2gis.com/3.0/items", params=params, timeout=15)
            resp.raise_for_status()
            data = resp.json()
            if data.get("meta", {}).get("code") == 404:
                return 0
            return data.get("result", {}).get("total", 0)
        except requests.RequestException as e:
            logging.warning(f"Request failed (attempt {attempt + 1}/{MAX_RETRIES}): {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_BACKOFF ** attempt)
            else:
                logging.error("Max retries exceeded. Failing.")
                raise
    return 0

def process_all_polygons(input_csv: Path, output_csv: Path, api_key: str):
    """Обрабатывает все полигоны из входного файла и сохраняет результат."""
    if not input_csv.exists():
        logging.error(f"Input file not found: {input_csv}")
        return

    try:
        df = pd.read_csv(input_csv)
    except Exception as e:
        logging.error(f"Failed to read input CSV {input_csv}: {e}")
        return

    if "wkt_latlon" not in df.columns:
        logging.error("Input CSV must contain 'wkt_latlon' column.")
        return

    results = []
    total_polygons = len(df)
    logging.info(f"Polygons to process: {total_polygons}")

    for idx, row in df.iterrows():
        wkt = row["wkt_latlon"]
        out_row = {"wkt_latlon": wkt}
        logging.info(f"[{idx + 1}/{total_polygons}] Processing polygon...")

        for cat_key, q in CATEGORIES.items():
            time.sleep(SLEEP_BETWEEN_REQUESTS)
            try:
                total = fetch_count(q, wkt, api_key)
                out_row[cat_key] = total
                logging.info(f"  {cat_key}: {total}")
            except requests.RequestException:
                logging.error(f"Failed to fetch data for category {cat_key}. Skipping polygon.")
                break

        results.append(out_row)

        if (idx + 1) % 20 == 0:
            pd.DataFrame(results).to_csv(output_csv, index=False, encoding="utf-8")
            logging.info(f"Saved intermediate results to {output_csv}")

    pd.DataFrame(results).to_csv(output_csv, index=False, encoding="utf-8")
    logging.info(f"Done. Results saved to {output_csv}")

def main():
    """Основная функция для запуска обработки."""
    logging.info("Starting polygon metrics collection.")
    if not all([INPUT_CSV, OUTPUT_CSV]):
        logging.error("Input or output paths are not defined in config.yaml. Please check the 'paths' section.")
        sys.exit(1)
    api_key = get_api_key()
    process_all_polygons(INPUT_CSV, OUTPUT_CSV, api_key)
    logging.info("Polygon metrics collection finished.")

if __name__ == "__main__":
    main()