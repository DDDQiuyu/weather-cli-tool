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
        geo_response.read.return_value = json.dumps(
            {
                "results": [
                    {
                        "latitude": 39.9042,
                        "longitude": 116.4074,
                        "timezone": "Asia/Shanghai",
                    }
                ]
            }
        ).encode("utf-8")
        geo_response.__enter__ = MagicMock(return_value=geo_response)
        geo_response.__exit__ = MagicMock(return_value=False)

        # Mock weather response
        weather_response = MagicMock()
        weather_response.read.return_value = json.dumps(
            {
                "current": {
                    "temperature_2m": 25.0,
                    "relative_humidity_2m": 60,
                    "weather_code": 1,
                    "wind_speed_10m": 10.5,
                }
            }
        ).encode("utf-8")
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
        import urllib.error

        mock_urlopen.side_effect = urllib.error.URLError("Network error")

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
        response.read.return_value = json.dumps(
            {
                "current_condition": [
                    {
                        "temp_C": "22",
                        "humidity": "55",
                        "windspeedKmph": "15",
                        "weatherDesc": [{"value": "Partly cloudy"}],
                    }
                ]
            }
        ).encode("utf-8")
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
            404,
            "Not Found",
            {},
            None,
        )  # fmt: skip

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


class TestWttrInClientErrors(unittest.TestCase):
    """Tests for WttrInClient error handling."""

    def setUp(self) -> None:
        self.client = WttrInClient()

    @patch("weather_cli.api.urllib.request.urlopen")
    def test_http_500_error(self, mock_urlopen: MagicMock) -> None:
        """Test WeatherAPIError on HTTP 500."""
        from urllib.error import HTTPError

        mock_urlopen.side_effect = HTTPError(
            "https://wttr.in/London?format=j1",
            500,
            "Internal Server Error",
            {},
            None,
        )

        with self.assertRaises(WeatherAPIError) as ctx:
            self.client.fetch("London")
        self.assertIn("500", str(ctx.exception))

    @patch("weather_cli.api.urllib.request.urlopen")
    def test_http_503_error(self, mock_urlopen: MagicMock) -> None:
        """Test WeatherAPIError on HTTP 503."""
        from urllib.error import HTTPError

        mock_urlopen.side_effect = HTTPError(
            "https://wttr.in/London?format=j1",
            503,
            "Service Unavailable",
            {},
            None,
        )

        with self.assertRaises(WeatherAPIError) as ctx:
            self.client.fetch("London")
        self.assertIn("503", str(ctx.exception))


class TestConverters(unittest.TestCase):
    """Tests for _to_float and _to_int converters."""

    def test_to_float_empty_string(self) -> None:
        """Test _to_float with empty string."""
        self.assertIsNone(WttrInClient._to_float(""))

    def test_to_float_non_numeric(self) -> None:
        """Test _to_float with non-numeric string."""
        self.assertIsNone(WttrInClient._to_float("abc"))
        self.assertIsNone(WttrInClient._to_float("N/A"))

    def test_to_float_none(self) -> None:
        """Test _to_float with None."""
        self.assertIsNone(WttrInClient._to_float(None))

    def test_to_float_valid(self) -> None:
        """Test _to_float with valid input."""
        self.assertEqual(WttrInClient._to_float("22.5"), 22.5)
        self.assertEqual(WttrInClient._to_float(10), 10.0)

    def test_to_int_empty_string(self) -> None:
        """Test _to_int with empty string."""
        self.assertIsNone(WttrInClient._to_int(""))

    def test_to_int_non_numeric(self) -> None:
        """Test _to_int with non-numeric string."""
        self.assertIsNone(WttrInClient._to_int("abc"))
        self.assertIsNone(WttrInClient._to_int("N/A"))

    def test_to_int_none(self) -> None:
        """Test _to_int with None."""
        self.assertIsNone(WttrInClient._to_int(None))

    def test_to_int_valid(self) -> None:
        """Test _to_int with valid input."""
        self.assertEqual(WttrInClient._to_int("55"), 55)
        self.assertEqual(WttrInClient._to_int(10), 10)


if __name__ == "__main__":
    unittest.main()
