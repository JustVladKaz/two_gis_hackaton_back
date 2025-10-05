# app/infrastructure/repositories.py

import logging
import pandas as pd
from abc import ABC, abstractmethod
from typing import List

from app.domain.models import Polygon
from app.core.settings import PROJECT_ROOT, settings

class PolygonRepository(ABC):
    """Абстрактный репозиторий для доступа к данным полигонов."""
    @abstractmethod
    def get_all(self) -> List[Polygon]:
        pass

class InMemoryPolygonRepository(PolygonRepository):
    """Реализация репозитория в памяти."""
    def __init__(self):
        self._polygons: List[Polygon] = []
        self._is_loaded = False

    def load_data(self):
        """Загружает данные из файла в память, создавая типизированные доменные модели."""
        if self._is_loaded:
            return

        file_path = PROJECT_ROOT / settings.paths.scaled_metrics_json
        if not file_path.exists():
            logging.error(f"Data file not found at {file_path}. Cannot load polygons.")
            return

        logging.info(f"Loading data from {file_path} into repository...")
        df = pd.read_json(file_path)
        
        polygons = []
        # Получаем список полей метрик из самой модели Polygon, исключая 'wkt' и 'score'
        metric_fields = {f for f in Polygon.model_fields if f not in ('wkt', 'score')}

        for _, row in df.iterrows():
            # Собираем метрики, которые есть и в данных, и в модели
            polygon_data = {
                'wkt': row.get('wkt_latlon'),
            }
            for field in metric_fields:
                if field in row:
                    polygon_data[field] = row[field]
            
            polygons.append(Polygon(**polygon_data))
        
        self._polygons = polygons
        self._is_loaded = True
        logging.info(f"Successfully loaded {len(self._polygons)} polygons into repository.")

    def get_all(self) -> List[Polygon]:
        """Возвращает все полигоны из памяти."""
        if not self._is_loaded:
            logging.warning("Repository accessed before data was loaded.")
        return self._polygons