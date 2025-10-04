# app/core/config.py

import os
import yaml
from pathlib import Path

# --- Загрузка конфигурации --- 

# 1. Определяем корень проекта
# Path(__file__) -> /app/core/config.py -> .parent -> /app/core -> .parent -> /app -> .parent -> /
PROJECT_ROOT = Path(__file__).parent.parent.parent

# 2. Загружаем YAML файл
CONFIG_FILE_PATH = PROJECT_ROOT / "config.yaml"
with open(CONFIG_FILE_PATH, 'r') as f:
    try:
        config_data = yaml.safe_load(f)
    except yaml.YAMLError as e:
        # В реальном приложении здесь должно быть более серьезное логирование
        print(f"Error loading config.yaml: {e}")
        raise

# 3. Создаем абсолютные пути на основе конфига
_paths = config_data.get('paths', {})
SCALED_METRICS_PATH = PROJECT_ROOT / _paths.get('scaled_metrics_json', 'data/output/hex_metrics_scaled.json')

# --- Экспорт констант --- 

# Категории, используемые в приложении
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