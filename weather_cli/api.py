"""Weather API clients for Open-Meteo and wttr.in."""

import json
import urllib.error
import urllib.request
import urllib.parse
from typing import Dict, Any, Optional


class WeatherAPIError(Exception):
    """Base exception for weather API errors."""

    pass


class CityNotFoundError(WeatherAPIError):
    """Raised when a city cannot be found."""

    pass


class OpenMeteoClient:
    """Client for the Open-Meteo weather API (no API key required)."""

    GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
    WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

    def fetch(self, city: str) -> Dict[str, Any]:
        """Fetch current weather for a city using Open-Meteo.

        Args:
            city: Name of the city.

        Returns:
            Dictionary with weather data.

        Raises:
            CityNotFoundError: If the city is not found.
            WeatherAPIError: For other API errors.
        """
        # 1. Geocode city to lat/lon
        geo_params = urllib.parse.urlencode({"name": city, "count": 1})
        geo_url = f"{self.GEO_URL}?{geo_params}"
        try:
            with urllib.request.urlopen(geo_url, timeout=10) as resp:
                geo_data = json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, urllib.error.HTTPError) as exc:
            raise WeatherAPIError(f"Geocoding request failed: {exc}") from exc

        results = geo_data.get("results")
        if not results:
            raise CityNotFoundError(f"City '{city}' not found.")

        lat = results[0]["latitude"]
        lon = results[0]["longitude"]
        timezone = results[0].get("timezone", "auto")

        # 2. Fetch weather data
        weather_params = urllib.parse.urlencode(
            {
                "latitude": lat,
                "longitude": lon,
                "current": (
                    "temperature_2m,relative_humidity_2m," "weather_code,wind_speed_10m"
                ),
                "timezone": timezone,
            }
        )
        weather_url = f"{self.WEATHER_URL}?{weather_params}"
        try:
            with urllib.request.urlopen(weather_url, timeout=10) as resp:
                weather_data = json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, urllib.error.HTTPError) as exc:
            raise WeatherAPIError(f"Weather request failed: {exc}") from exc

        current = weather_data.get("current", {})
        return {
            "city": city,
            "source": "Open-Meteo",
            "temperature": current.get("temperature_2m"),
            "humidity": current.get("relative_humidity_2m"),
            "wind_speed": current.get("wind_speed_10m"),
            "weather_code": current.get("weather_code"),
        }


class WttrInClient:
    """Client for the wttr.in weather service."""

    BASE_URL = "https://wttr.in"

    def fetch(self, city: str) -> Dict[str, Any]:
        """Fetch current weather for a city using wttr.in.

        Args:
            city: Name of the city.

        Returns:
            Dictionary with weather data.

        Raises:
            CityNotFoundError: If the city is not found.
            WeatherAPIError: For other API errors.
        """
        encoded_city = urllib.parse.quote(city)
        url = f"{self.BASE_URL}/{encoded_city}?format=j1"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise CityNotFoundError(f"City '{city}' not found.") from exc
            raise WeatherAPIError(f"wttr.in request failed: {exc}") from exc
        except (urllib.error.URLError, json.JSONDecodeError) as exc:
            raise WeatherAPIError(f"wttr.in request failed: {exc}") from exc

        current = data.get("current_condition", [{}])[0]
        return {
            "city": city,
            "source": "wttr.in",
            "temperature": self._to_float(current.get("temp_C")),
            "humidity": self._to_int(current.get("humidity")),
            "wind_speed": self._to_float(current.get("windspeedKmph")),
            "description": (
                current.get("weatherDesc", [{}])[0].get("value", "Unknown")
            ),
        }

    @staticmethod
    def _to_float(value: Any) -> Optional[float]:
        try:
            return float(value) if value is not None else None
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _to_int(value: Any) -> Optional[int]:
        try:
            return int(value) if value is not None else None
        except (ValueError, TypeError):
            return None


# WMO Weather interpretation codes (Open-Meteo)
WMO_CODES: Dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def get_weather_description(code: Optional[int]) -> str:
    """Return human-readable description for WMO weather code."""
    if code is None:
        return "Unknown"
    return WMO_CODES.get(code, "Unknown")
