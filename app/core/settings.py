# app/core/settings.py

import yaml
from pathlib import Path
from pydantic import BaseModel
from typing import Dict

# Определяем корень проекта
PROJECT_ROOT = Path(__file__).parent.parent.parent

class Paths(BaseModel):
    """Схема для путей в конфиг файле."""
    input_csv: str
    metrics_csv: str
    scaled_metrics_json: str
    scaled_metrics_base: str

class Settings(BaseModel):
    """Основной класс настроек."""
    paths: Paths
    categories: Dict[str, str]

    @classmethod
    def from_yaml(cls, path: Path) -> 'Settings':
        with open(path, 'r') as f:
            data = yaml.safe_load(f)
        
        # Добавляем категории в данные для валидации Pydantic
        data['categories'] = {
            "cafe_restaurants": "🍔Кафе и рестораны",
            "groceries": "🛒Продукты",
            "transport_metro": "Ⓜ️Метро",
            "parkings": "🅿️Парковки",
            "parks": "🌳Парки",
            "schools_kindergartens": "📚Школы и детсады",
            "health_pharmacies": "💊Медицина и аптеки",
            "night_life": "🕺Ночная жизнь",
            "sport": "🏋️‍♂️Фитнес и Спорт",
        }
        return cls(**data)

# --- Единственный экземпляр настроек для всего приложения ---
settings = Settings.from_yaml(PROJECT_ROOT / "config.yaml")
