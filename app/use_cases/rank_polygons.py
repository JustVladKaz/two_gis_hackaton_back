# app/use_cases/rank_polygons.py

from typing import List
import pandas as pd
from sklearn.preprocessing import QuantileTransformer # <<< ИЗМЕНЕНИЕ

from app.domain.models import Polygon
from app.infrastructure.repositories import PolygonRepository
from app.api.schemas import UserChoice
from app.core.settings import settings

class RankPolygonsUseCase:
    """
    Use case для ранжирования полигонов на основе предпочтений пользователя.
    """
    def __init__(self, polygon_repo: PolygonRepository):
        self._polygon_repo = polygon_repo

    def execute(self, user_choice: UserChoice) -> List[Polygon]:
        polygons = self._polygon_repo.get_all()
        if not polygons:
            return []

        df = pd.DataFrame([p.model_dump() for p in polygons])
        user_weights = pd.Series(user_choice.dict())
        
        metric_cols = [col for col in settings.categories.keys() if col in df.columns]
        if not metric_cols:
            for p in polygons:
                p.score = 0.0
            return polygons

        raw_scores = df[metric_cols].dot(user_weights[metric_cols])

        # 4. Нормализация score с помощью QuantileTransformer
        if not raw_scores.empty and raw_scores.nunique() > 1:
            # Используем QuantileTransformer для равномерного распределения
            n_quantiles = max(min(len(raw_scores) // 10, 1000), 1) # Адаптивное кол-во квантилей
            transformer = QuantileTransformer(
                output_distribution='uniform', 
                n_quantiles=n_quantiles
            )
            normalized_scores = transformer.fit_transform(raw_scores.values.reshape(-1, 1)).flatten()
        elif not raw_scores.empty:
            normalized_scores = [1.0 if raw_scores.iloc[0] > 0 else 0.0] * len(raw_scores)
        else:
            normalized_scores = [0.0] * len(polygons)

        # 5. Обновляем score в наших доменных моделях
        for i, polygon in enumerate(polygons):
            polygon.score = normalized_scores[i]

        # 6. Сортируем доменные модели по обновленному score
        sorted_polygons = sorted(polygons, key=lambda p: p.score, reverse=True)
        
        return sorted_polygons