"""FastAPI REST API for the Open-Meteo Weather Forecast service."""

from fastapi import FastAPI, HTTPException, status

from app.api.schemas import (
    ForecastRequest,
    ForecastResponse,
    HealthResponse,
    ServiceInfoResponse,
)
from app.services.weather_service import (
    CityNotFoundError,
    UpstreamWeatherError,
    get_city_forecast,
)

app = FastAPI(
    title="Weather Forecast API",
    description="REST API exposing city geocoding, current weather, and 7-day forecasts via Open-Meteo.",
    version="1.0.0",
)


@app.get("/", tags=["General"])
def root() -> dict:
    """API welcome message and basic information."""
    return {
        "message": "Welcome to the Weather Forecast API.",
        "docs_url": "/docs",
        "health_url": "/health",
        "service_info_url": "/service-info",
    }


@app.get("/health", response_model=HealthResponse, tags=["General"])
def health_check() -> HealthResponse:
    """Application health status."""
    return HealthResponse(status="ok", service="weather-forecast-api")


@app.get("/service-info", response_model=ServiceInfoResponse, tags=["Metadata"])
@app.get("/model-info", response_model=ServiceInfoResponse, tags=["Metadata"], include_in_schema=False)
def service_info() -> ServiceInfoResponse:
    """Provide weather service information and supported input parameters."""
    return ServiceInfoResponse(
        service="Open-Meteo Weather Forecast Service",
        data_provider="Open-Meteo Geocoding & Forecast APIs",
        description=(
            "Resolves a city name to geographic coordinates and fetches live current "
            "conditions plus a multi-day forecast (1-7 days)."
        ),
        supported_inputs={
            "city": "Non-empty city name string (e.g. 'Pune', 'London', 'Tokyo')",
            "forecast_days": "Integer between 1 and 7 (default: 7)",
        },
        endpoints=["/", "/health", "/service-info", "/forecast"],
        limitations=[
            "Selects the top geocoding match for a city name; ambiguous names may resolve to the largest city.",
            "Requires active internet access to reach Open-Meteo APIs.",
            "Forecast accuracy depends on Open-Meteo upstream numerical weather prediction models.",
        ],
    )


@app.post("/forecast", response_model=ForecastResponse, tags=["Forecast"])
@app.post("/predict", response_model=ForecastResponse, tags=["Forecast"], include_in_schema=False)
def forecast_weather(payload: ForecastRequest) -> ForecastResponse:
    """Generate a current weather report and daily forecast for the requested city."""
    try:
        result = get_city_forecast(city=payload.city, forecast_days=payload.forecast_days)
        return ForecastResponse(**result)
    except CityNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except UpstreamWeatherError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
