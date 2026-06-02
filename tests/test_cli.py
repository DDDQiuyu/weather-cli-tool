"""Unit tests for CLI module."""

import unittest
from unittest.mock import patch, MagicMock

from weather_cli.cli import main, create_parser, print_weather


class TestCLIParser(unittest.TestCase):
    """Tests for argument parser."""

    def test_parser_defaults(self) -> None:
        """Test parser default values."""
        parser = create_parser()
        args = parser.parse_args(["Beijing"])
        self.assertEqual(args.city, "Beijing")
        self.assertEqual(args.source, "open-meteo")
        self.assertFalse(args.no_color)

    def test_parser_source_wttr(self) -> None:
        """Test parser with wttr.in source."""
        parser = create_parser()
        args = parser.parse_args(["London", "--source", "wttr.in"])
        self.assertEqual(args.source, "wttr.in")

    def test_parser_no_color(self) -> None:
        """Test parser with --no-color flag."""
        parser = create_parser()
        args = parser.parse_args(["Paris", "--no-color"])
        self.assertTrue(args.no_color)


class TestPrintWeather(unittest.TestCase):
    """Tests for print_weather function."""

    @patch("builtins.print")
    def test_print_with_color(self, mock_print: MagicMock) -> None:
        """Test colored output."""
        data = {
            "city": "Beijing",
            "source": "Open-Meteo",
            "temperature": 25.0,
            "humidity": 60,
            "wind_speed": 10.5,
            "weather_code": 1,
        }
        print_weather(data, use_color=True)
        # Should print multiple lines
        self.assertTrue(mock_print.called)

    @patch("builtins.print")
    def test_print_no_color(self, mock_print: MagicMock) -> None:
        """Test plain output."""
        data = {
            "city": "London",
            "source": "wttr.in",
            "temperature": 15.0,
            "description": "Rainy",
        }
        print_weather(data, use_color=False)
        self.assertTrue(mock_print.called)


class TestMain(unittest.TestCase):
    """Tests for main entry point."""

    @patch("weather_cli.cli.OpenMeteoClient.fetch")
    def test_main_success(self, mock_fetch: MagicMock) -> None:
        """Test successful execution."""
        mock_fetch.return_value = {
            "city": "Beijing",
            "source": "Open-Meteo",
            "temperature": 25.0,
            "humidity": 60,
            "wind_speed": 10.5,
            "weather_code": 1,
        }
        exit_code = main(["Beijing"])
        self.assertEqual(exit_code, 0)

    @patch("weather_cli.cli.OpenMeteoClient.fetch")
    def test_main_city_not_found(self, mock_fetch: MagicMock) -> None:
        """Test city not found error handling."""
        from weather_cli.api import CityNotFoundError

        mock_fetch.side_effect = CityNotFoundError("City 'X' not found.")
        exit_code = main(["X"])
        self.assertEqual(exit_code, 1)

    @patch("weather_cli.cli.OpenMeteoClient.fetch")
    def test_main_api_error(self, mock_fetch: MagicMock) -> None:
        """Test WeatherAPIError (non-city-not-found) handling."""
        from weather_cli.api import WeatherAPIError

        mock_fetch.side_effect = WeatherAPIError("Network timeout")
        exit_code = main(["Beijing"])
        self.assertEqual(exit_code, 1)

    @patch("weather_cli.cli.WttrInClient.fetch")
    def test_main_wttr_source(self, mock_fetch: MagicMock) -> None:
        """Test with wttr.in source."""
        mock_fetch.return_value = {
            "city": "London",
            "source": "wttr.in",
            "temperature": 15.0,
            "humidity": 70,
            "wind_speed": 20.0,
            "description": "Cloudy",
        }
        exit_code = main(["London", "--source", "wttr.in"])
        self.assertEqual(exit_code, 0)


if __name__ == "__main__":
    unittest.main()
