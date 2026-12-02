"""Tests for the FastAPI Weather Forecast REST API."""

from fastapi.testclient import TestClient

from app.api.main import app
from app.services.weather_service import CityNotFoundError, UpstreamWeatherError

client = TestClient(app)

SAMPLE_FORECAST = {
    "location": {
        "name": "Pune",
        "country": "India",
        "latitude": 18.51957,
        "longitude": 73.85535,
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
        "updated_at": "2026-12-03T00:00",
    },
    "daily": [
        {
            "date": "2026-12-03",
            "weather_code": 2,
            "condition": "Partly cloudy",
            "icon": "⛅",
            "temp_max_c": 30.0,
            "temp_min_c": 19.5,
            "precipitation_probability_pct": 10,
        }
    ],
}


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert data["docs_url"] == "/docs"


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "weather-forecast-api"}


def test_service_info_endpoint():
    response = client.get("/service-info")
    assert response.status_code == 200
    data = response.json()
    assert "Open-Meteo" in data["data_provider"]
    assert "/forecast" in data["endpoints"]


def test_forecast_valid_city(monkeypatch):
    monkeypatch.setattr("app.api.main.get_city_forecast", lambda city, forecast_days=7: SAMPLE_FORECAST)
    response = client.post("/forecast", json={"city": "Pune", "forecast_days": 1})
    assert response.status_code == 200
    data = response.json()
    assert data["location"]["name"] == "Pune"
    assert data["current"]["temperature_c"] == 28.4
    assert len(data["daily"]) == 1


def test_forecast_empty_city_returns_422():
    response = client.post("/forecast", json={"city": "   ", "forecast_days": 7})
    assert response.status_code == 422


def test_forecast_invalid_days_returns_422():
    response = client.post("/forecast", json={"city": "Pune", "forecast_days": 14})
    assert response.status_code == 422


def test_forecast_city_not_found_returns_404(monkeypatch):
    def _raise_not_found(city, forecast_days=7):
        raise CityNotFoundError("City 'XyzNotReal' not found.")

    monkeypatch.setattr("app.api.main.get_city_forecast", _raise_not_found)
    response = client.post("/forecast", json={"city": "XyzNotReal", "forecast_days": 7})
    assert response.status_code == 404


def test_forecast_upstream_error_returns_502(monkeypatch):
    def _raise_upstream(city, forecast_days=7):
        raise UpstreamWeatherError("Weather request timed out.")

    monkeypatch.setattr("app.api.main.get_city_forecast", _raise_upstream)
    response = client.post("/forecast", json={"city": "Pune", "forecast_days": 7})
    assert response.status_code == 502
