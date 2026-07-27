# 🌤️ ETL Pipeline & Modern Data Stack (Weather Data)

Pipeline de ingeniería de datos e infraestructura analítica contenerizada para la ingesta, procesamiento y visualización de datos climáticos, diseñado con un enfoque de producción y arquitectura moderna.

---

## 🏗️ Arquitectura del Proyecto

El sistema está completamente orquestado mediante **Docker Compose**, levantando un entorno multinodo que separa el almacenamiento, la administración y la capa de visualización de datos:

* **Base de Datos (Data Warehouse):** PostgreSQL 16 (Alpine) optimizado para consultas analíticas (`weather_db`).
* **Administración de BD:** PgAdmin 4 para la gestión visual del esquema y control de accesos (`weather_pgadmin`).
* **Business Intelligence:** Metabase integrado para la creación de dashboards y analítica visual (`weather_metabase`).
* **Capa de Procesamiento:** Scripts en Python gestionados dentro de un entorno virtual (`venv`) dedicados a la extracción, transformación y carga (ETL).

---

## 🚀 Despliegue Rápido

Para levantar todo el ecosistema de servicios localmente, asegúrate de tener instalado [Docker](https://www.docker.com/) y ejecuta el siguiente comando en la raíz del proyecto:

```bash
docker-compose up -d

Una vez iniciado el entorno, puedes acceder a las interfaces web:

PgAdmin: http://localhost:8080

Metabase: http://localhost:3000

PostgreSQL: localhost:5432

🛠️ Retos Técnicos y Resolución
Orquestación de Contenedores: Gestión de dependencias de inicio y políticas de salud (healthcheck) en Docker para asegurar que el motor de base de datos esté completamente operativo antes de recibir conexiones de la capa de BI o ETL.

Seguridad y Redes: Configuración de mapeo de puertos y políticas de control de acceso local para garantizar una comunicación estable entre los contenedores y las herramientas externas de análisis.

📦 Estructura del Repositorio

etl-weather-ai/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
├── sql/
│   └── schema.sql          # staging, hechos, insights de IA, vista para Power BI
├── src/
│   ├── db.py               # conexión a la BD
│   ├── extract.py          # llamada a la API de clima
│   ├── transform.py        # limpieza, validación, detección de anomalías
│   ├── ai_enrich.py        # resúmenes y explicaciones generadas por Claude
│   ├── load.py             # upsert a PostgreSQL
│   └── main.py             # orquestador del pipeline
└── powerbi/
    └── README.md           # cómo conectar Power BI (alternativa)
```

## Próximos pasos sugeridos (para seguir ampliándolo)

- Agregar tests unitarios (`pytest`) para `transform.py`
- Agregar un Dashboard adicional con Streamlit como alternativa rápida a Power BI
- Programar el pipeline con Airflow en vez de un cron simple (para mostrar
  conocimiento de orquestadores más avanzados)
- Agregar CI/CD con GitHub Actions que corra los tests en cada push

## Despliegue en la nube (para mostrar "optimización de servicios en la nube")

Ideas de bajo costo/gratis para desplegar esto y decir "esto corre en producción":

- **Base de datos**: Supabase o Neon (Postgres gestionado, free tier)
- **Contenedor ETL programado**: GitHub Actions (cron) ejecutando `docker run`,
  o Railway/Render con un cron job
- **Automatización**: agregar un `schedule` en GitHub Actions para correr el
  pipeline todas las mañanas