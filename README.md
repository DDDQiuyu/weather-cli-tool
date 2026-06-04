# weather-cli-tool

A lightweight Python CLI tool for querying real-time weather by city name.

[![CI](https://github.com/DDDQiuyu/weather-cli-tool/actions/workflows/ci.yml/badge.svg)](https://github.com/DDDQiuyu/weather-cli-tool/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Features

- 🌤️ Query real-time weather by city name
- 🔌 Dual data sources: [Open-Meteo](https://open-meteo.com/) (default) and [wttr.in](https://wttr.in/)
- 🎨 Colored terminal output
- 🧪 Full test coverage with pytest
- ⚙️ CI/CD with GitHub Actions

## Installation

```bash
# Clone the repository
git clone https://github.com/DDDQiuyu/weather-cli-tool.git
cd weather-cli-tool

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .
```

## Usage

```bash
# Query weather using default source (Open-Meteo)
weather Beijing

# Use wttr.in as data source
weather London --source wttr.in

# Disable colored output
weather Tokyo --no-color

# Show version
weather --version
```

## Development

```bash
# Install development dependencies
pip install -r requirements.txt

# Run tests
pytest

# Run tests with coverage
pytest --cov=weather_cli

# Check code style
flake8 weather_cli tests
black --check weather_cli tests

# Format code
black weather_cli tests
```

## Project Structure

```
weather-cli-tool/
├── weather_cli/          # Main package
│   ├── __init__.py
│   ├── api.py            # API clients
│   └── cli.py            # CLI entry point
├── tests/                # Unit tests
│   ├── __init__.py
│   ├── test_api.py
│   └── test_cli.py
├── .github/
│   └── workflows/
│       └── ci.yml        # GitHub Actions CI
├── pyproject.toml        # Build & tool config
├── setup.py              # Package setup
├── README.md
├── CHANGELOG.md
├── requirements.txt      # Runtime deps (none, stdlib only)
├── requirements-dev.txt  # Dev dependencies
├── .flake8               # Flake8 config
├── .gitignore
└── LICENSE
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
