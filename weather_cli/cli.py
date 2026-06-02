"""Command-line interface for weather-cli-tool."""

import argparse
import sys
from typing import Optional

from weather_cli.api import (
    OpenMeteoClient,
    WttrInClient,
    WeatherAPIError,
    CityNotFoundError,
    get_weather_description,
)

# ANSI color codes
COLOR_RESET = "\033[0m"
COLOR_BOLD = "\033[1m"
COLOR_CYAN = "\033[36m"
COLOR_YELLOW = "\033[33m"
COLOR_GREEN = "\033[32m"
COLOR_RED = "\033[31m"


def colored(text: str, color: str) -> str:
    """Wrap text in ANSI color codes."""
    return f"{color}{text}{COLOR_RESET}"


def print_weather(data: dict, use_color: bool = True) -> None:
    """Pretty-print weather data to terminal.

    Args:
        data: Weather data dictionary.
        use_color: Whether to use ANSI colors.
    """
    city = data.get("city", "Unknown")
    source = data.get("source", "Unknown")
    temp = data.get("temperature")
    humidity = data.get("humidity")
    wind = data.get("wind_speed")

    if use_color:

        def b(t):
            return colored(t, COLOR_BOLD)  # noqa: E731

        def c(t):
            return colored(t, COLOR_CYAN)  # noqa: E731

        def y(t):
            return colored(t, COLOR_YELLOW)  # noqa: E731

        def g(t):
            return colored(t, COLOR_GREEN)  # noqa: E731

    else:

        def b(t):
            return t  # noqa: E731

        def c(t):
            return t  # noqa: E731

        def y(t):
            return t  # noqa: E731

        def g(t):
            return t  # noqa: E731

    print()
    print(f"{b('City:')}       {c(city)}")
    print(f"{b('Source:')}     {y(source)}")
    if temp is not None:
        print(f"{b('Temperature:')} {g(f'{temp} °C')}")
    if humidity is not None:
        print(f"{b('Humidity:')}    {g(f'{humidity}%')}")
    if wind is not None:
        print(f"{b('Wind Speed:')}  {g(f'{wind} km/h')}")

    # Description
    if "description" in data:
        print(f"{b('Condition:')}  {y(data['description'])}")
    elif "weather_code" in data:
        desc = get_weather_description(data["weather_code"])
        print(f"{b('Condition:')}  {y(desc)}")
    print()


def create_parser() -> argparse.ArgumentParser:
    """Create and return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="weather",
        description="Query real-time weather by city name.",
    )
    parser.add_argument("city", help="City name (e.g., Beijing, London)")
    parser.add_argument(
        "--source",
        choices=["open-meteo", "wttr.in"],
        default="open-meteo",
        help="Weather data source (default: open-meteo)",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 1.0.0",
    )
    return parser


def main(argv: Optional[list] = None) -> int:
    """Main entry point.

    Args:
        argv: Command-line arguments (defaults to sys.argv[1:]).

    Returns:
        Exit code (0 for success, 1 for error).
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    client = OpenMeteoClient() if args.source == "open-meteo" else WttrInClient()

    try:
        data = client.fetch(args.city)
    except CityNotFoundError as exc:
        print(
            colored(f"Error: {exc}", COLOR_RED),
            file=sys.stderr,
        )
        return 1
    except WeatherAPIError as exc:
        print(
            colored(f"Error: {exc}", COLOR_RED),
            file=sys.stderr,
        )
        return 1

    print_weather(data, use_color=not args.no_color)
    return 0


if __name__ == "__main__":
    sys.exit(main())
