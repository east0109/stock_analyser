# Stock Analyzer Module (Polygon.io)

A reliable and fast Python module for fetching stock data and calculating Simple Moving Averages (SMA) using the Polygon.io API.

## Features

- **Fetch Stock Data**: Get historical OHLCV data for any stock ticker
- **Calculate SMA**: Compute Simple Moving Averages with customizable windows
- **Recent Price Data**: Get latest stock prices and market data
- **Stock Information**: Get comprehensive company information
- **Error Handling**: Robust error handling with informative messages
- **Logging**: Built-in logging for debugging and monitoring
- **Fast API**: Polygon.io provides reliable and quick data access

## Installation

1. **Clone or download** the module files
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Dependencies

- `requests` - HTTP requests for API communication
- `pandas` - Data manipulation and calculations

## API Key Setup

This module uses Polygon.io API. You'll need to:

1. **Get a free API key** from [Polygon.io](https://polygon.io/)
2. **Update the API key** in `stock_analyzer_polygon.py`:
   ```python
   API_KEY = "YOUR_API_KEY_HERE"
   ```

**Note**: Polygon.io free tier allows 5 requests per minute and 100 requests per day.

## Quick Start

### Interactive Mode (Recommended)

Run the analyzer in interactive mode to analyze stocks with user input:

```bash
python3 stock_analyzer_polygon.py
```

This will start an interactive session where you can:
- Enter any stock ticker symbol
- Get complete analysis including company info, recent prices, and moving averages
- Handle errors gracefully for invalid tickers
- Type 'quit' to exit

### Basic Usage (Import Mode)

```python
from stock_analyzer_polygon import fetch_stock_data, calculate_sma, analyze_stock

# Quick analysis of a stock
results = analyze_stock("AAPL")
if results['success']:
    print(f"Company: {results['info']['name']}")
    print(f"Latest Price: ${results['quote']['price']}")
    print(f"20-day SMA: ${results['sma']['latest_sma']:.2f}")

# Manual data fetching
stock_data = fetch_stock_data("AAPL", period="1mo")
sma_20 = calculate_sma(stock_data, window=20)
```

### Get Recent Price Data

```python
from stock_analyzer_polygon import get_realtime_price

quote = get_realtime_price("MSFT")
print(f"Latest Close: ${quote['price']}")
print(f"Volume: {quote['volume']}")
```

### Get Stock Information

```python
from stock_analyzer_polygon import get_stock_info

info = get_stock_info("TSLA")
print(f"Company: {info['name']}")
print(f"Market: {info['market']}")
print(f"Type: {info['type']}")
```

## API Reference

### `analyze_stock(ticker, period="1mo", sma_window=20)`

Complete stock analysis for a given ticker (recommended function).

**Parameters:**
- `ticker` (str): Stock ticker symbol to analyze
- `period` (str): Time period for historical data (default: '1mo')
- `sma_window` (int): Window for SMA calculation (default: 20)

**Returns:**
- `dict`: Complete analysis results with success status and error handling

**Example:**
```python
results = analyze_stock("TSLA", period="3mo", sma_window=50)
if results['success']:
    print(f"Analysis complete for {results['ticker']}")
    print(f"Company: {results['info']['name']}")
    print(f"Latest Price: ${results['quote']['price']}")
else:
    print(f"Error: {results['error']}")
```

### `fetch_stock_data(ticker, period="1y")`

Fetches historical stock data from Polygon.io.

**Parameters:**
- `ticker` (str): Stock ticker symbol (e.g., 'AAPL', 'MSFT', 'TSLA')
- `period` (str): Time period for data
  - Options: '1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max'
  - Default: '1y'

**Returns:**
- `pd.DataFrame`: DataFrame with OHLCV data (Open, High, Low, Close, Volume)

**Example:**
```python
# Get 3 months of Tesla data
tesla_data = fetch_stock_data("TSLA", period="3mo")
```

### `calculate_sma(data, window=20, column='Close')`

Calculates Simple Moving Average for stock data.

**Parameters:**
- `data` (pd.DataFrame): Stock data from `fetch_stock_data()`
- `window` (int): Number of periods for SMA calculation (default: 20)
- `column` (str): Column to calculate SMA on (default: 'Close')

**Returns:**
- `pd.Series`: Series containing SMA values

**Example:**
```python
# Calculate 50-day SMA on closing prices
sma_50 = calculate_sma(stock_data, window=50, column='Close')

# Calculate 10-day SMA on volume
volume_sma = calculate_sma(stock_data, window=10, column='Volume')
```

### `get_realtime_price(ticker)`

Gets the most recent available price for a stock.

**Parameters:**
- `ticker` (str): Stock ticker symbol

**Returns:**
- `dict`: Dictionary with recent price information

**Example:**
```python
quote = get_realtime_price("GOOGL")
print(f"Price: ${quote['price']}")
print(f"Volume: {quote['volume']}")
```

### `get_stock_info(ticker)`

Gets comprehensive company information.

**Parameters:**
- `ticker` (str): Stock ticker symbol

**Returns:**
- `dict`: Dictionary with company information

**Example:**
```python
info = get_stock_info("NVDA")
print(f"Company: {info['name']}")
print(f"Market: {info['market']}")
```

## Input Format

**Stock Ticker Symbols** are used as the primary input:
- **Format**: Uppercase letters (e.g., "AAPL", "MSFT", "TSLA")
- **Examples**:
  - "AAPL" for Apple Inc.
  - "MSFT" for Microsoft Corporation
  - "TSLA" for Tesla, Inc.

**Why Ticker Symbols?**
- Unique identifiers for stocks
- What financial APIs expect
- Shorter and more precise than company names
- Avoids ambiguity (e.g., "Apple" vs "Apple Inc.")

## Available Data Columns

The fetched data includes:
- **Open**: Opening price for the period
- **High**: Highest price during the period
- **Low**: Lowest price during the period
- **Close**: Closing price for the period
- **Volume**: Number of shares traded

## Error Handling

The module includes comprehensive error handling:
- Invalid ticker symbols
- Network connectivity issues
- API rate limiting
- Data availability problems
- Invalid parameters

All errors include descriptive messages to help with debugging.

## Examples

### Complete Analysis Example

```python
from stock_analyzer_polygon import fetch_stock_data, calculate_sma, get_stock_info, get_realtime_price

def analyze_stock(ticker, period="1mo"):
    """Complete stock analysis."""

    # Get recent price
    quote = get_realtime_price(ticker)
    print(f"Latest Close: ${quote['price']}")

    # Get stock info
    info = get_stock_info(ticker)
    print(f"Analyzing {info['name']} ({ticker})")

    # Fetch data
    data = fetch_stock_data(ticker, period=period)

    # Calculate multiple SMAs
    sma_10 = calculate_sma(data, window=10)
    sma_20 = calculate_sma(data, window=20)
    sma_50 = calculate_sma(data, window=50)

    # Analysis
    current_price = float(quote['price'])
    current_sma_20 = sma_20.iloc[-1]

    print(f"20-day SMA: ${current_sma_20:.2f}")

    if current_price > current_sma_20:
        print("Price is above 20-day SMA (Bullish)")
    else:
        print("Price is below 20-day SMA (Bearish)")

    return data, sma_10, sma_20, sma_50

# Run analysis
data, sma_10, sma_20, sma_50 = analyze_stock("NVDA")
```

## Running the Analyzer

### Interactive Mode

Run the analyzer to interactively analyze stocks:

```bash
python3 stock_analyzer_polygon.py
```

**Features:**
- Enter any stock ticker symbol (e.g., AAPL, MSFT, TSLA)
- Comprehensive error handling for invalid tickers
- Complete analysis including company info, prices, and technical indicators
- Type 'quit', 'exit', or 'q' to exit
- Graceful handling of network issues and API errors

## API Rate Limits

**Polygon.io Free Tier:**
- **Per Minute**: 5 requests per minute
- **Daily Limit**: 100 requests per day
- **Request Types**:
  - Historical data: 1 request per call
  - Company info: 1 request per call
  - Recent price: 1 request per call

**Tips for staying within limits:**
- Use shorter periods when possible
- Cache data for repeated analysis
- Implement delays between multiple requests
- Monitor your daily usage

## Notes

- **Data Source**: Polygon.io (reliable financial data provider)
- **Data Frequency**: Daily data for historical periods
- **Market Hours**: Data reflects market trading hours
- **Delays**: Data may have slight delays (typically 1-2 minutes)
- **Rate Limits**: Free tier allows 100 requests per day

## Troubleshooting

**Common Issues:**
1. **"Polygon API Error"**: Check if your API key is valid
2. **"Network error"**: Verify internet connectivity
3. **Import errors**: Ensure all dependencies are installed
4. **Data gaps**: Some stocks may have missing data on certain dates
5. **Rate limiting**: Check your Polygon.io dashboard for usage

**Getting Help:**
- Check the error messages for specific details
- Verify ticker symbols on Polygon.io
- Ensure you have the latest version of dependencies
- Monitor your API usage on Polygon.io dashboard
