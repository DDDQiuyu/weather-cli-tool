"""Unit tests for weather API clients."""

import json
import unittest
from unittest.mock import patch, MagicMock

from weather_cli.api import (
    OpenMeteoClient,
    WttrInClient,
    WeatherAPIError,
    CityNotFoundError,
    get_weather_description,
)


class TestOpenMeteoClient(unittest.TestCase):
    """Tests for OpenMeteoClient."""

    def setUp(self) -> None:
        self.client = OpenMeteoClient()

    @patch("weather_cli.api.urllib.request.urlopen")
    def test_fetch_success(self, mock_urlopen: MagicMock) -> None:
        """Test successful weather fetch."""
        # Mock geocoding response
        geo_response = MagicMock()
        geo_response.read.return_value = json.dumps({
            "results": [{
                "latitude": 39.9042,
                "longitude": 116.4074,
                "timezone": "Asia/Shanghai",
            }]
        }).encode("utf-8")
        geo_response.__enter__ = MagicMock(return_value=geo_response)
        geo_response.__exit__ = MagicMock(return_value=False)

        # Mock weather response
        weather_response = MagicMock()
        weather_response.read.return_value = json.dumps({
            "current": {
                "temperature_2m": 25.0,
                "relative_humidity_2m": 60,
                "weather_code": 1,
                "wind_speed_10m": 10.5,
            }
        }).encode("utf-8")
        weather_response.__enter__ = MagicMock(return_value=weather_response)
        weather_response.__exit__ = MagicMock(return_value=False)

        mock_urlopen.side_effect = [geo_response, weather_response]

        result = self.client.fetch("Beijing")
        self.assertEqual(result["city"], "Beijing")
        self.assertEqual(result["source"], "Open-Meteo")
        self.assertEqual(result["temperature"], 25.0)
        self.assertEqual(result["humidity"], 60)
        self.assertEqual(result["wind_speed"], 10.5)
        self.assertEqual(result["weather_code"], 1)

    @patch("weather_cli.api.urllib.request.urlopen")
    def test_city_not_found(self, mock_urlopen: MagicMock) -> None:
        """Test CityNotFoundError when geocoding returns no results."""
        response = MagicMock()
        response.read.return_value = json.dumps({"results": None}).encode("utf-8")
        response.__enter__ = MagicMock(return_value=response)
        response.__exit__ = MagicMock(return_value=False)
        mock_urlopen.return_value = response

        with self.assertRaises(CityNotFoundError):
            self.client.fetch("UnknownCity12345")

    @patch("weather_cli.api.urllib.request.urlopen")
    def test_api_error(self, mock_urlopen: MagicMock) -> None:
        """Test WeatherAPIError on network failure."""
        mock_urlopen.side_effect = Exception("Network error")

        with self.assertRaises(WeatherAPIError):
            self.client.fetch("Beijing")


class TestWttrInClient(unittest.TestCase):
    """Tests for WttrInClient."""

    def setUp(self) -> None:
        self.client = WttrInClient()

    @patch("weather_cli.api.urllib.request.urlopen")
    def test_fetch_success(self, mock_urlopen: MagicMock) -> None:
        """Test successful weather fetch."""
        response = MagicMock()
        response.read.return_value = json.dumps({
            "current_condition": [{
                "temp_C": "22",
                "humidity": "55",
                "windspeedKmph": "15",
                "weatherDesc": [{"value": "Partly cloudy"}],
            }]
        }).encode("utf-8")
        response.__enter__ = MagicMock(return_value=response)
        response.__exit__ = MagicMock(return_value=False)
        mock_urlopen.return_value = response

        result = self.client.fetch("London")
        self.assertEqual(result["city"], "London")
        self.assertEqual(result["source"], "wttr.in")
        self.assertEqual(result["temperature"], 22.0)
        self.assertEqual(result["humidity"], 55)
        self.assertEqual(result["wind_speed"], 15.0)
        self.assertEqual(result["description"], "Partly cloudy")

    @patch("weather_cli.api.urllib.request.urlopen")
    def test_city_not_found(self, mock_urlopen: MagicMock) -> None:
        """Test CityNotFoundError on 404."""
        from urllib.error import HTTPError
        mock_urlopen.side_effect = HTTPError(
            "https://wttr.in/UnknownCity12345?format=j1",
            404, "Not Found", {}, None  # type: ignore[arg-type]
        )

        with self.assertRaises(CityNotFoundError):
            self.client.fetch("UnknownCity12345")


class TestHelpers(unittest.TestCase):
    """Tests for helper functions."""

    def test_get_weather_description_known(self) -> None:
        """Test known WMO code."""
        self.assertEqual(get_weather_description(0), "Clear sky")
        self.assertEqual(get_weather_description(1), "Mainly clear")

    def test_get_weather_description_unknown(self) -> None:
        """Test unknown WMO code."""
        self.assertEqual(get_weather_description(999), "Unknown")

    def test_get_weather_description_none(self) -> None:
        """Test None input."""
        self.assertEqual(get_weather_description(None), "Unknown")


if __name__ == "__main__":
    unittest.main()
