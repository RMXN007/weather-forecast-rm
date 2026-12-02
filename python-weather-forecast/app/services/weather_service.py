"""Reusable weather service wrapping Open-Meteo Geocoding and Forecast APIs."""

from typing import Any, Dict, List, Optional
import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

WMO_DESCRIPTIONS: Dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    80: "Rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Thunderstorm with heavy hail",
}

WMO_ICONS: Dict[int, str] = {
    0: "☀️",
    1: "🌤️",
    2: "⛅",
    3: "☁️",
    45: "🌫️",
    48: "🌫️",
    51: "🌦️",
    53: "🌦️",
    55: "🌧️",
    61: "🌦️",
    63: "🌧️",
    65: "🌧️",
    71: "🌨️",
    73: "🌨️",
    75: "❄️",
    80: "🌦️",
    81: "🌧️",
    82: "⛈️",
    95: "⛈️",
    96: "⛈️",
    99: "⛈️",
}


class WeatherServiceError(Exception):
    """Base exception for weather service failures."""


class CityNotFoundError(WeatherServiceError):
    """Raised when no matching city is found by the geocoding API."""


class UpstreamWeatherError(WeatherServiceError):
    """Raised when Open-Meteo returns an HTTP, timeout, or connection error."""


def describe_weather(code: Optional[int]) -> str:
    """Convert a WMO weather code into a readable description."""
    if code is None:
        return "Unknown conditions"
    return WMO_DESCRIPTIONS.get(int(code), "Unknown conditions")


def weather_icon(code: Optional[int]) -> str:
    """Return a simple weather icon for a WMO weather code."""
    if code is None:
        return "🌡️"
    return WMO_ICONS.get(int(code), "🌡️")


def get_city_coordinates(city: str) -> Dict[str, Any]:
    """Find a city's latitude, longitude, name, and country."""
    cleaned = city.strip()
    if not cleaned:
        raise ValueError("City name must not be empty.")

    try:
        response = requests.get(
            GEOCODING_URL,
            params={
                "name": cleaned,
                "count": 1,
                "language": "en",
                "format": "json",
            },
            timeout=15,
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.Timeout as exc:
        raise UpstreamWeatherError("Geocoding request timed out. Please try again.") from exc
    except requests.exceptions.ConnectionError as exc:
        raise UpstreamWeatherError("Connection failed while reaching geocoding service.") from exc
    except requests.exceptions.HTTPError as exc:
        raise UpstreamWeatherError(f"Geocoding service returned an HTTP error: {exc}") from exc
    except ValueError as exc:
        raise UpstreamWeatherError("Invalid JSON received from geocoding service.") from exc

    results = data.get("results", [])
    if not results:
        raise CityNotFoundError(f"City '{cleaned}' not found. Please check the spelling.")

    location = results[0]
    return {
        "name": location["name"],
        "country": location.get("country", "Unknown"),
        "latitude": float(location["latitude"]),
        "longitude": float(location["longitude"]),
    }


def get_weather(latitude: float, longitude: float, forecast_days: int = 7) -> Dict[str, Any]:
    """Fetch current weather and daily forecast from Open-Meteo."""
    try:
        response = requests.get(
            WEATHER_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "apparent_temperature,"
                    "weather_code,"
                    "wind_speed_10m"
                ),
                "daily": (
                    "weather_code,"
                    "temperature_2m_max,"
                    "temperature_2m_min,"
                    "precipitation_probability_max"
                ),
                "timezone": "auto",
                "forecast_days": forecast_days,
            },
            timeout=20,
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout as exc:
        raise UpstreamWeatherError("Weather request timed out. Please try again.") from exc
    except requests.exceptions.ConnectionError as exc:
        raise UpstreamWeatherError("Connection failed while reaching weather service.") from exc
    except requests.exceptions.HTTPError as exc:
        raise UpstreamWeatherError(f"Weather service returned an HTTP error: {exc}") from exc
    except ValueError as exc:
        raise UpstreamWeatherError("Invalid JSON received from weather service.") from exc


def get_city_forecast(city: str, forecast_days: int = 7) -> Dict[str, Any]:
    """Resolve city coordinates and return structured current + daily forecast."""
    location = get_city_coordinates(city)
    raw = get_weather(location["latitude"], location["longitude"], forecast_days=forecast_days)

    try:
        current_raw = raw["current"]
        daily_raw = raw["daily"]

        current_code = int(current_raw["weather_code"])
        current = {
            "temperature_c": float(current_raw["temperature_2m"]),
            "feels_like_c": float(current_raw["apparent_temperature"]),
            "humidity_pct": int(current_raw["relative_humidity_2m"]),
            "wind_speed_kmh": float(current_raw["wind_speed_10m"]),
            "weather_code": current_code,
            "condition": describe_weather(current_code),
            "icon": weather_icon(current_code),
            "updated_at": str(current_raw["time"]),
        }

        daily: List[Dict[str, Any]] = []
        for i, date_str in enumerate(daily_raw["time"]):
            code = int(daily_raw["weather_code"][i])
            rain_prob = daily_raw["precipitation_probability_max"][i]
            daily.append(
                {
                    "date": str(date_str),
                    "weather_code": code,
                    "condition": describe_weather(code),
                    "icon": weather_icon(code),
                    "temp_max_c": float(daily_raw["temperature_2m_max"][i]),
                    "temp_min_c": float(daily_raw["temperature_2m_min"][i]),
                    "precipitation_probability_pct": int(rain_prob) if rain_prob is not None else 0,
                }
            )
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise UpstreamWeatherError(f"Could not process weather data: {exc}") from exc

    return {
        "location": location,
        "timezone": raw.get("timezone", "auto"),
        "current": current,
        "daily": daily,
    }
