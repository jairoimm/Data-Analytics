"""
LOAD
----
Carga los datos transformados y enriquecidos a PostgreSQL.
Usa UPSERT (INSERT ... ON CONFLICT) para que el pipeline sea idempotente:
correrlo varias veces el mismo día no genera duplicados, lo cual es clave
para un ETL productivo y confiable.
"""
import logging
import pandas as pd
from sqlalchemy import text
from Db import get_engine

logger = logging.getLogger(__name__)


def load_fact_weather(df: pd.DataFrame):
    if df.empty:
        logger.warning("DataFrame vacío, no hay nada que cargar.")
        return

    engine = get_engine()

    upsert_fact = text("""
        INSERT INTO fact_weather_daily
            (city, forecast_date, temp_max_c, temp_min_c, temp_avg_c,
             precipitation_mm, wind_speed_max_kmh, is_anomaly, quality_flag)
        VALUES
            (:city, :forecast_date, :temp_max_c, :temp_min_c, :temp_avg_c,
             :precipitation_mm, :wind_speed_max_kmh, :is_anomaly, :quality_flag)
        ON CONFLICT (city, forecast_date) DO UPDATE SET
            temp_max_c = EXCLUDED.temp_max_c,
            temp_min_c = EXCLUDED.temp_min_c,
            temp_avg_c = EXCLUDED.temp_avg_c,
            precipitation_mm = EXCLUDED.precipitation_mm,
            wind_speed_max_kmh = EXCLUDED.wind_speed_max_kmh,
            is_anomaly = EXCLUDED.is_anomaly,
            quality_flag = EXCLUDED.quality_flag,
            loaded_at = now();
    """)

    upsert_insight = text("""
        INSERT INTO ai_insights (city, forecast_date, summary_es, anomaly_reason)
        VALUES (:city, :forecast_date, :summary_es, :anomaly_reason)
        ON CONFLICT (city, forecast_date) DO UPDATE SET
            summary_es = EXCLUDED.summary_es,
            anomaly_reason = EXCLUDED.anomaly_reason,
            generated_at = now();
    """)

    with engine.begin() as conn:
        for _, row in df.iterrows():
            conn.execute(upsert_fact, {
                "city": row["city"],
                "forecast_date": row["forecast_date"],
                "temp_max_c": row["temp_max_c"],
                "temp_min_c": row["temp_min_c"],
                "temp_avg_c": row["temp_avg_c"],
                "precipitation_mm": row["precipitation_mm"],
                "wind_speed_max_kmh": row["wind_speed_max_kmh"],
                "is_anomaly": bool(row["is_anomaly"]),
                "quality_flag": row["quality_flag"],
            })

            if row.get("summary_es") is not None:
                conn.execute(upsert_insight, {
                    "city": row["city"],
                    "forecast_date": row["forecast_date"],
                    "summary_es": row.get("summary_es"),
                    "anomaly_reason": row.get("anomaly_reason"),
                })

    logger.info(f"Carga completa: {len(df)} filas en fact_weather_daily.")