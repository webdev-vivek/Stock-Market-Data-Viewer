# Stock Market Data Viewer

A simple Python command-line tool to fetch and display stock market data. This tool retrieves the latest income statement summary from Financial Modeling Prep and 5-day price history from Yahoo Finance.

## Features

- **Financial Summary**: Fetches the latest income statement (Revenue, Gross Profit, Net Income, EPS).
- **Price History**: Displays the last 5 days of closing prices and trading volume.
- **Debug Mode**: Built-in environment checks for API connectivity and library availability.

## Prerequisites

- Python 3.x
- `requests` library

## Installation

1. Clone this repository.
2. Install the required Python packages:

```bash
pip install requests
```

## Usage

### Analyze a Stock
Run the script followed by the company ticker symbol (e.g., AAPL, GOOGL, MSFT).

```bash
python stock_viewer.py AAPL
```

If no symbol is provided, it will prompt you to enter one.

### Debug Mode
Run the script with the `--debug` flag to check API connectivity and environment status.

```bash
python stock_viewer.py --debug
```

## Configuration

The script currently uses a hardcoded API key for Financial Modeling Prep. In a production environment, this should be moved to an environment variable.

## Disclaimer

This tool is for educational purposes only. Do not use this data for financial trading decisions.
