"""
EXTRACT
-------
Obtiene pronósticos de clima desde Open-Meteo (API pública, sin API key)
para un set de ciudades. Diseñado para ser fácilmente extensible: agregar
una ciudad es solo agregar una fila al diccionario CITIES.

Documentación de la API: https://open-meteo.com/en/docs
"""
import logging
import requests
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)

BASE_URL = "https://api.open-meteo.com/v1/forecast"

# Puedes agregar/quitar ciudades libremente
CITIES = {
    "Santiago": (-33.4489, -70.6693),
    "Valparaiso": (-33.0472, -71.6127),
    "Concepcion": (-36.8201, -73.0444),
    "Antofagasta": (-23.6509, -70.3975),
    "Puerto Montt": (-41.4693, -72.9424),
}


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def _fetch_city(city: str, lat: float, lon: float) -> dict:
    """Llama a la API para una ciudad puntual, con reintentos ante fallas de red."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
        "timezone": "America/Santiago",
        "forecast_days": 7,
    }
    logger.info(f"Extrayendo datos para {city}...")
    resp = requests.get(BASE_URL, params=params, timeout=15)
    resp.raise_for_status()
    return resp.json()


def extract_all() -> list[dict]:
    """
    Extrae el pronóstico de todas las ciudades configuradas.
    Si una ciudad falla, se registra el error y se continúa con las demás
    (un ETL robusto no debe caer completo por una falla puntual).
    """
    results = []
    for city, (lat, lon) in CITIES.items():
        try:
            payload = _fetch_city(city, lat, lon)
            results.append({"city": city, "lat": lat, "lon": lon, "payload": payload})
        except Exception as e:
            logger.error(f"Error extrayendo {city}: {e}")
    return results


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    data = extract_all()
    print(f"Ciudades extraídas correctamente: {len(data)}")