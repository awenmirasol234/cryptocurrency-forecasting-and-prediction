# Cryptocurrency Forecasting and Prediction

A Windows desktop Python application that retrieves live cryptocurrency prices from the CryptoCompare API, plots them in continuously updating matplotlib windows, and applies time-series forecasting to each coin. Seven cryptocurrencies are covered: Binance Coin (BNB), Bitcoin (BTC), Dogecoin (DOGE), Ethereum (ETH), Solana (SOL), Toncoin (TON), and Tron (TRX), all priced in USD.

## Features

- Live USD price retrieval every 30 seconds for seven cryptocurrencies.
- Continuously redrawn matplotlib charts with per-coin brand colours and a faded logo overlay.
- Augmented Dickey-Fuller stationarity test with automatic first-order differencing.
- ARIMA(5, 1, 0) short-horizon forecasting, refitted on every price tick.
- On-demand 1, 3, and 5 step forecasts labelled high or low against the current price.
- Five-year price projection from CryptoCompare history data using linear regression.
- CSV logging of every price tick with a timestamp, price, and directional indicator.
- Retry with exponential backoff and Tkinter error dialogs when the API call fails.
- Console launcher that runs, closes, and restarts any coin script as a separate process.

## Technologies

| Area | Technology |
| --- | --- |
| Language | Python, verified on 3.12.10 |
| HTTP client | aiohttp |
| Data handling | pandas, numpy |
| Statistics and forecasting | statsmodels (ARIMA, ADF test) |
| Machine learning | scikit-learn (LinearRegression) |
| Plotting | matplotlib |
| Dialogs | tkinter |
| Process control | subprocess (standard library) |
| Data source | CryptoCompare API |

## Installation

```bash
pip install -r requirements.txt
```

An internet connection is required at run time because prices are fetched live.

## Usage

Start the console menu:

```bash
python main.py
```

Or run a single coin script directly:

```bash
python crypto-compare-bitcoin.py
```

Each coin script opens its own window. The Show Prediction and Historical Data buttons inside that window trigger the short-horizon and five-year forecasts.

## Repository Structure

```text
main.py                   Console launcher for the seven coin scripts
crypto-compare-*.py       One self-contained script per cryptocurrency
images/                   Eight coin logo images; seven are used
requirements.txt          Eight declared Python dependencies
.gitignore                Excludes research-paper-imrad, historical-data, datasets
research-paper-imrad.pdf  Companion IMRaD paper
project-documentation.md  Full technical audit
```

## Status

The seven coin scripts do not currently compile, and the launcher refers to them under different filenames, so the project cannot run as committed. `project-documentation.md` records the verified defects with file and line references, alongside the full architecture, technology, and design-decision audit.
