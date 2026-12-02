# Python Weather Forecast System

## Project Overview

**Python Weather Forecast System** is a weather forecasting application powered by the free [Open-Meteo](https://open-meteo.com/) Geocoding and Forecast APIs. It includes:

1. **CLI Application** (`main.py`) — original interactive terminal weather lookup.
2. **FastAPI REST API** (`app/api/main.py`) — HTTP endpoints with Pydantic validation and Swagger UI (`/docs`).
3. **Streamlit Dashboard** (`app/streamlit_app.py`) — editorial-style web interface that communicates with the FastAPI backend.

It does not require an Open-Meteo API key.

## Architecture

```text
Streamlit UI (app/streamlit_app.py)
        │
        │  HTTP POST /forecast
        ▼
FastAPI REST API (app/api/main.py)
        │
        │  get_city_forecast()
        ▼
Weather Service (app/services/weather_service.py)
        │
        ├──► Open-Meteo Geocoding API
        └──► Open-Meteo Forecast API
```

## Project Structure

```text
python-weather-forecast/
├── app/
│   ├── __init__.py
│   ├── streamlit_app.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   └── schemas.py
│   └── services/
│       ├── __init__.py
│       └── weather_service.py
├── tests/
│   └── test_api.py
├── main.py
├── requirements.txt
├── .env.example
└── README.md
```

## Installation and Setup (Windows)

### 1. Open the project directory

```powershell
cd "python-weather-forecast"
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Environment variables

Copy `.env.example` to `.env` if you want to customize the API URL used by Streamlit:

```powershell
Copy-Item .env.example .env
```

- `WEATHER_API_URL` (optional, default: `http://127.0.0.1:8000`)

## Running the Applications

### Start the FastAPI Backend

```powershell
uvicorn app.api.main:app --reload --port 8000
```

- API root: `http://127.0.0.1:8000/`
- Swagger UI docs: `http://127.0.0.1:8000/docs`

### Start the Streamlit Frontend

In a second terminal (with `.venv` activated):

```powershell
streamlit run app/streamlit_app.py
```

### Run the Original CLI

```powershell
python main.py
```

## API Endpoints

- `GET /` — API welcome message and links.
- `GET /health` — Health check (`{"status": "ok", "service": "weather-forecast-api"}`).
- `GET /service-info` — Service metadata, supported inputs, and limitations.
- `POST /forecast` — Fetch current weather and 1–7 day forecast for a city.

### Example `POST /forecast` Request

```json
{
  "city": "Pune",
  "forecast_days": 7
}
```

### Example `POST /forecast` Response

```json
{
  "location": {
    "name": "Pune",
    "country": "India",
    "latitude": 18.51957,
    "longitude": 73.85535
  },
  "timezone": "Asia/Kolkata",
  "current": {
    "temperature_c": 28.4,
    "feels_like_c": 30.1,
    "humidity_pct": 62,
    "wind_speed_kmh": 10.2,
    "weather_code": 2,
    "condition": "Partly cloudy",
    "icon": "⛅",
    "updated_at": "2026-12-03T00:00"
  },
  "daily": [
    {
      "date": "2026-12-03",
      "weather_code": 2,
      "condition": "Partly cloudy",
      "icon": "⛅",
      "temp_max_c": 30.0,
      "temp_min_c": 19.5,
      "precipitation_probability_pct": 10
    }
  ]
}
```

## Running Tests

```powershell
pytest
```

## Known Limitations

- Geocoding selects the top matching city for a given name; ambiguous city names may resolve to the most prominent match.
- Active internet access is required to reach Open-Meteo APIs.
- Forecast accuracy depends on Open-Meteo's upstream numerical weather prediction models.
