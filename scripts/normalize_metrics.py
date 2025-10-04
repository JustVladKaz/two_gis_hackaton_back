# scripts/normalize_metrics.py

import pandas as pd
from sklearn.preprocessing import MinMaxScaler
import logging
import os
import sys
import yaml
from pathlib import Path

# --- НАСТРОЙКИ ---

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Загрузка конфигурации
PROJECT_ROOT = Path(__file__).parent.parent
CONFIG_FILE_PATH = PROJECT_ROOT / "config.yaml"

with open(CONFIG_FILE_PATH, 'r') as f:
    config_data = yaml.safe_load(f)

_paths = config_data.get('paths', {})
INPUT_CSV = PROJECT_ROOT / _paths.get('metrics_csv')
OUTPUT_BASE_PATH = PROJECT_ROOT / _paths.get('scaled_metrics_base')

# --- КОНЕЦ НАСТРОЕК ---

def normalize_metrics(input_csv: Path, output_base: Path):
    """
    Нормализует данные из CSV и сохраняет их в CSV и JSON.
    """
    if not input_csv.exists():
        logging.error(f"Input file not found: {input_csv}")
        return

    try:
        df = pd.read_csv(input_csv)
        logging.info(f"Successfully read {input_csv}")
    except Exception as e:
        logging.error(f"Failed to read input CSV {input_csv}: {e}")
        return

    feature_cols = df.select_dtypes(include=['float64', 'int64']).columns.tolist()

    if not feature_cols:
        logging.warning("No numeric columns found to normalize.")
        return

    logging.info(f"Normalizing columns: {feature_cols}")

    scaler = MinMaxScaler()
    df_scaled = df.copy()
    df_scaled[feature_cols] = scaler.fit_transform(df[feature_cols])

    output_csv = Path(f"{output_base}.csv")
    output_json = Path(f"{output_base}.json")

    try:
        df_scaled.to_csv(output_csv, index=False, encoding='utf-8')
        logging.info(f"Normalized data saved to {output_csv}")

        df_scaled.to_json(output_json, orient='records', force_ascii=False, indent=4)
        logging.info(f"Normalized data saved to {output_json}")
    except Exception as e:
        logging.error(f"Failed to save output files: {e}")

def main():
    """Основная функция для запуска нормализации."""
    logging.info("Starting metrics normalization.")
    if not all([INPUT_CSV, OUTPUT_BASE_PATH]):
        logging.error("Input or output paths are not defined in config.yaml. Please check the 'paths' section.")
        sys.exit(1)
    normalize_metrics(INPUT_CSV, OUTPUT_BASE_PATH)
    logging.info("Metrics normalization finished.")

if __name__ == "__main__":
    main()
