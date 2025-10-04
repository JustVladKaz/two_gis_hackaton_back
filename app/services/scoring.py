# app/services/scoring.py

import pandas as pd
from sklearn.preprocessing import MinMaxScaler

from app.core.config import CATEGORIES

def score_tiles(user_input: pd.DataFrame, hex_grid: pd.DataFrame) -> pd.DataFrame:
    """Рассчитывает и нормализует 'score' для каждого полигона, затем сортирует результат."""
    # Выбираем только те колонки, которые есть и в гриде, и в категориях
    valid_columns = [col for col in CATEGORIES.keys() if col in hex_grid.columns]
    if not valid_columns:
        # Если нет валидных колонок, возвращаем пустой DataFrame с нужными столбцами
        return pd.DataFrame(columns=['wkt_latlon', 'score'])
        
    df_numeric = hex_grid[valid_columns].copy()
    user_numeric = user_input[valid_columns].copy()

    hex_grid_scored = hex_grid.copy()
    raw_scores = df_numeric.dot(user_numeric.transpose().iloc[:, 0])

    scaler = MinMaxScaler()
    if not raw_scores.empty and raw_scores.nunique() > 1:
        normalized_scores = scaler.fit_transform(raw_scores.values.reshape(-1, 1))
        hex_grid_scored['score'] = normalized_scores
    elif not raw_scores.empty:
        hex_grid_scored['score'] = 1.0 if raw_scores.iloc[0] > 0 else 0.0
    else:
        hex_grid_scored['score'] = 0.0

    return hex_grid_scored.sort_values(by='score', ascending=False)[['wkt_latlon', 'score']]
