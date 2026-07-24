"""
Configuración de conexión a la base de datos.
Centraliza el acceso para que el resto del pipeline no repita lógica de conexión.
"""
import os
from sqlalchemy import create_engine

def get_engine():
    user = os.getenv("DB_USER", "etl_user")
    password = os.getenv("DB_PASSWORD", "etl_pass")
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    db = os.getenv("DB_NAME", "weather_dw")

    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    return create_engine(url, pool_pre_ping=True)