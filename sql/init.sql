-- =====================================================================
-- Esquema del Data Warehouse de clima
-- Diseño simple tipo "staging -> hechos" para reflejar buenas prácticas
-- de arquitectura ETL (separar datos crudos de datos ya validados)
-- =====================================================================

CREATE TABLE IF NOT EXISTS staging_weather_raw (
    id              SERIAL PRIMARY KEY,
    city            VARCHAR(100) NOT NULL,
    latitude        NUMERIC(9,4) NOT NULL,
    longitude       NUMERIC(9,4) NOT NULL,
    forecast_date   DATE NOT NULL,
    temp_max_c      NUMERIC(5,2),
    temp_min_c      NUMERIC(5,2),
    precipitation_mm NUMERIC(6,2),
    wind_speed_max_kmh NUMERIC(6,2),
    raw_payload     JSONB,
    extracted_at    TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS fact_weather_daily (
    id                  SERIAL PRIMARY KEY,
    city                VARCHAR(100) NOT NULL,
    forecast_date       DATE NOT NULL,
    temp_max_c          NUMERIC(5,2),
    temp_min_c          NUMERIC(5,2),
    temp_avg_c          NUMERIC(5,2),
    precipitation_mm    NUMERIC(6,2),
    wind_speed_max_kmh  NUMERIC(6,2),
    is_anomaly          BOOLEAN DEFAULT FALSE,
    quality_flag        VARCHAR(20) DEFAULT 'OK', -- OK, MISSING_DATA, OUT_OF_RANGE
    loaded_at           TIMESTAMP NOT NULL DEFAULT now(),
    UNIQUE (city, forecast_date)
);

CREATE TABLE IF NOT EXISTS ai_insights (
    id              SERIAL PRIMARY KEY,
    city            VARCHAR(100) NOT NULL,
    forecast_date   DATE NOT NULL,
    summary_es      TEXT,
    anomaly_reason  TEXT,
    generated_at    TIMESTAMP NOT NULL DEFAULT now(),
    UNIQUE (city, forecast_date)
);

-- Vista lista para conectar directo a Power BI
CREATE OR REPLACE VIEW vw_weather_dashboard AS
SELECT
    f.city,
    f.forecast_date,
    f.temp_max_c,
    f.temp_min_c,
    f.temp_avg_c,
    f.precipitation_mm,
    f.wind_speed_max_kmh,
    f.is_anomaly,
    f.quality_flag,
    a.summary_es,
    a.anomaly_reason
FROM fact_weather_daily f
LEFT JOIN ai_insights a
    ON f.city = a.city AND f.forecast_date = a.forecast_date;