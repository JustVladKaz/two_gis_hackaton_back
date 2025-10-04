# app/core/lifespan.py

import logging
import os
import pandas as pd
from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.core.config import SCALED_METRICS_PATH, CATEGORIES

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Контекстный менеджер для управления жизненным циклом приложения.
    Загружает данные в app.state при старте.
    """
    logging.info("Application startup: loading data...")
    
    if not os.path.exists(SCALED_METRICS_PATH):
        logging.error(f"Data file not found at {SCALED_METRICS_PATH}. The API will not be able to serve polygon data.")
        app.state.hex_grid_data = pd.DataFrame()
    else:
        # Загружаем данные и сохраняем их в состоянии приложения
        df = pd.read_json(SCALED_METRICS_PATH)
        app.state.hex_grid_data = df
        
        # Проверяем наличие колонок
        for category in CATEGORIES.keys():
            if category not in df.columns:
                logging.warning(f"Category '{category}' not found in loaded data. It will be ignored in scoring.")
        
        logging.info(f"Successfully loaded {len(df)} polygons from {SCALED_METRICS_PATH}")
    
    yield
    
    # Код для очистки при остановке приложения
    app.state.hex_grid_data = pd.DataFrame()
    logging.info("Application shutdown: data cleared.")