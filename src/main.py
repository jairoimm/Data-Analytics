"""
MAIN
----
Orquesta el pipeline completo: Extract -> Transform -> AI Enrich -> Load.
Este es el punto de entrada que se ejecuta al levantar el contenedor,
o que puedes correr localmente con `python src/main.py`.
"""
import logging
import os
from dotenv import load_dotenv

from Extract import extract_all
from Transform import transform_all
from ai_enrich import enrich_all
from load import load_fact_weather
from Db import get_engine

load_dotenv()

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("logs/etl.log"),
    ],
)

logger = logging.getLogger("pipeline")


def run_pipeline():
    logger.info("=== Iniciando pipeline ETL de clima ===")

    logger.info("Paso 1/4: Extracción")
    raw_data = extract_all()

    logger.info("Paso 2/4: Transformación")
    clean_df = transform_all(raw_data)

    logger.info("Paso 3/4: Enriquecimiento con IA")
    enriched_df = enrich_all(clean_df)

    logger.info("Paso 4/4: Carga a PostgreSQL")
    load_fact_weather(enriched_df)

    logger.info("=== Pipeline finalizado con éxito ===")


if __name__ == "__main__":
    run_pipeline()