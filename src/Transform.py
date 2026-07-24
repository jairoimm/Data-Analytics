"""
TRANSFORM
---------
Limpia y valida los datos crudos de la API, calcula métricas derivadas
y aplica una regla simple de detección de anomalías (ej. temperaturas
fuera de rango esperado). Aquí es donde se demuestra la capacidad de
"corregir y optimizar" procesos ETL que pide el cargo.
"""
import logging
import pandas as pd

logger = logging.getLogger(__name__)

# Rango razonable para Chile continental; fuera de esto se marca como anomalía
TEMP_MIN_VALID = -15
TEMP_MAX_VALID = 45


def transform_all(raw_results: list[dict]) -> pd.DataFrame:
    """Convierte la respuesta cruda de la API en un DataFrame limpio y validado."""
    rows = []

    for entry in raw_results:
        city = entry["city"]
        payload = entry["payload"]
        daily = payload.get("daily", {})

        dates = daily.get("time", [])
        tmax = daily.get("temperature_2m_max", [])
        tmin = daily.get("temperature_2m_min", [])
        precip = daily.get("precipitation_sum", [])
        wind = daily.get("wind_speed_10m_max", [])

        for i, date in enumerate(dates):
            row = {
                "city": city,
                "forecast_date": date,
                "temp_max_c": tmax[i] if i < len(tmax) else None,
                "temp_min_c": tmin[i] if i < len(tmin) else None,
                "precipitation_mm": precip[i] if i < len(precip) else None,
                "wind_speed_max_kmh": wind[i] if i < len(wind) else None,
            }
            rows.append(row)

    df = pd.DataFrame(rows)

    if df.empty:
        logger.warning("No se recibieron datos para transformar.")
        return df

    # --- Validación de calidad ---
    df["quality_flag"] = "OK"
    missing_mask = df[["temp_max_c", "temp_min_c"]].isna().any(axis=1)
    df.loc[missing_mask, "quality_flag"] = "MISSING_DATA"

    out_of_range_mask = (
        (df["temp_max_c"] > TEMP_MAX_VALID) | (df["temp_min_c"] < TEMP_MIN_VALID)
    )
    df.loc[out_of_range_mask, "quality_flag"] = "OUT_OF_RANGE"

    # --- Métricas derivadas ---
    df["temp_avg_c"] = (df["temp_max_c"] + df["temp_min_c"]) / 2

    # --- Regla simple de anomalía: variación diaria de temperatura muy grande ---
    df = df.sort_values(["city", "forecast_date"])
    df["temp_avg_prev"] = df.groupby("city")["temp_avg_c"].shift(1)
    df["is_anomaly"] = (df["temp_avg_c"] - df["temp_avg_prev"]).abs() > 10
    df["is_anomaly"] = df["is_anomaly"].fillna(False)
    df = df.drop(columns=["temp_avg_prev"])

    logger.info(f"Transformación completa: {len(df)} filas, "
                f"{(df['quality_flag'] != 'OK').sum()} con problemas de calidad, "
                f"{df['is_anomaly'].sum()} anomalías detectadas.")

    return df