import os
import logging
import pandas as pd
from groq import Groq  # Usamos Groq en lugar de anthropic

logger = logging.getLogger(__name__)

def _get_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return None
    return Groq(api_key=api_key)

def _generate_insight(client, row: pd.Series) -> dict:
    prompt = f"""Eres un analista de datos climáticos. Con estos datos, responde en JSON puro
(sin texto adicional, sin markdown):

Ciudad: {row['city']}
Fecha: {row['forecast_date']}
Temp. máxima: {row['temp_max_c']} °C
Temp. mínima: {row['temp_min_c']} °C
Precipitación: {row['precipitation_mm']} mm
Viento máximo: {row['wind_speed_max_kmh']} km/h
¿Es anomalía respecto al día anterior?: {row['is_anomaly']}

Responde con este esquema exacto:
{{"summary_es": "resumen de 1 frase del clima de ese día",
  "anomaly_reason": "explicación breve si es anomalía, o null si no lo es"}}
"""
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",  # Modelo gratuito y extremadamente rápido en Groq
        messages=[{"role": "user", "content": prompt}],
        max_tokens=200,
        temperature=0.3
    )
    text = response.choices[0].message.content.strip()
    text = text.replace("```json", "").replace("```", "").strip()

    import json
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        logger.warning(f"No se pudo parsear respuesta de IA para {row['city']} {row['forecast_date']}")
        return {"summary_es": None, "anomaly_reason": None}

def enrich_all(df: pd.DataFrame) -> pd.DataFrame:
    client = _get_client()
    if client is None:
        logger.warning("GROQ_API_KEY no configurada: se omite el enriquecimiento con IA.")
        df["summary_es"] = None
        df["anomaly_reason"] = None
        return df

    summaries, reasons = [], []
    for _, row in df.iterrows():
        insight = _generate_insight(client, row)
        summaries.append(insight.get("summary_es"))
        reasons.append(insight.get("anomaly_reason"))

    df["summary_es"] = summaries
    df["anomaly_reason"] = reasons
    logger.info(f"Enriquecimiento con IA completo para {len(df)} registros.")
    return df