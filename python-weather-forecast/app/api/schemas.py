"""Pydantic schemas for the Weather Forecast REST API."""

from typing import List
from pydantic import BaseModel, Field, field_validator


class ForecastRequest(BaseModel):
    city: str = Field(..., min_length=1, max_length=120, description="City name to look up")
    forecast_days: int = Field(
        default=7,
        ge=1,
        le=7,
        description="Number of daily forecast days to return (1-7)",
    )

    @field_validator("city")
    @classmethod
    def validate_city_not_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("City name must not be empty or whitespace.")
        return cleaned


class LocationInfo(BaseModel):
    name: str
    country: str
    latitude: float
    longitude: float


class CurrentWeather(BaseModel):
    temperature_c: float
    feels_like_c: float
    humidity_pct: int
    wind_speed_kmh: float
    weather_code: int
    condition: str
    icon: str
    updated_at: str


class DailyForecastItem(BaseModel):
    date: str
    weather_code: int
    condition: str
    icon: str
    temp_max_c: float
    temp_min_c: float
    precipitation_probability_pct: int


class ForecastResponse(BaseModel):
    location: LocationInfo
    timezone: str
    current: CurrentWeather
    daily: List[DailyForecastItem]


class HealthResponse(BaseModel):
    status: str
    service: str


class ServiceInfoResponse(BaseModel):
    service: str
    data_provider: str
    description: str
    supported_inputs: dict
    endpoints: List[str]
    limitations: List[str]
