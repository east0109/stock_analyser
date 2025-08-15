"""
Stock Data Analyzer Module using Polygon.io API

A reliable and fast module for fetching stock data and calculating Simple Moving Averages (SMA).
Uses Polygon.io for data fetching and pandas for calculations.
"""

import requests
import pandas as pd
import logging
from typing import Optional, Union
from datetime import datetime, timedelta
import warnings

# Suppress SSL warnings
warnings.filterwarnings('ignore', category=UserWarning, module='urllib3')

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Polygon.io API configuration
API_KEY = "6unU43gbFkkwjBp1kZtBmI9qHZpTxpr0"
BASE_URL = "https://api.polygon.io"


def fetch_stock_data(ticker: str, period: str = "1y") -> pd.DataFrame:
    """
    Fetch stock data for a given ticker symbol using Polygon.io.

    Args:
        ticker (str): Stock ticker symbol (e.g., 'AAPL', 'MSFT', 'TSLA')
        period (str): Time period for data (default: '1y')
                     Options: '1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max'

    Returns:
        pd.DataFrame: DataFrame with OHLCV (Open, High, Low, Close, Volume) data

    Raises:
        ValueError: If ticker is invalid or data cannot be fetched
    """
    try:
        # Validate ticker input
        if not ticker or not isinstance(ticker, str):
            raise ValueError("Ticker must be a non-empty string")

        ticker = ticker.upper().strip()
        logger.info(f"Fetching data for ticker: {ticker}")

        # Calculate date range based on period
        end_date = datetime.now()

        days_map = {
            '1d': 1, '5d': 5, '1mo': 30, '3mo': 90,
            '6mo': 180, '1y': 365, '2y': 730, '5y': 1825
        }

        days_to_fetch = days_map.get(period, 365)  # Default to 1 year
        start_date = end_date - timedelta(days=days_to_fetch)

        # Format dates for Polygon.io API
        start_str = start_date.strftime('%Y-%m-%d')
        end_str = end_date.strftime('%Y-%m-%d')

        # Make API request to Polygon.io
        url = f"{BASE_URL}/v2/aggs/ticker/{ticker}/range/1/day/{start_str}/{end_str}"
        params = {
            'apiKey': API_KEY,
            'adjusted': 'true',  # Get adjusted prices
            'sort': 'asc'        # Sort by date ascending
        }

        response = requests.get(url, params=params)
        response.raise_for_status()

        data = response.json()

        # Check for API errors
        if data.get('status') not in ['OK', 'DELAYED']:
            error_msg = data.get('error', 'Unknown error')
            raise ValueError(f"Polygon API Error: {error_msg}")

        # Extract results
        results = data.get('results', [])
        if not results:
            raise ValueError(f"No data found for ticker: {ticker}")

        # Convert to DataFrame
        df_data = []
        for item in results:
            df_data.append({
                'Date': pd.to_datetime(item['t'], unit='ms'),
                'Open': item['o'],
                'High': item['h'],
                'Low': item['l'],
                'Close': item['c'],
                'Volume': item['v']
            })

        # Create DataFrame and set index
        stock_df = pd.DataFrame(df_data)
        stock_df.set_index('Date', inplace=True)

        logger.info(f"Successfully fetched {len(stock_df)} data points for {ticker}")
        return stock_df

    except requests.exceptions.RequestException as e:
        logger.error(f"Network error fetching data for {ticker}: {str(e)}")
        raise ValueError(f"Network error: {str(e)}")
    except Exception as e:
        logger.error(f"Error fetching data for {ticker}: {str(e)}")
        raise ValueError(f"Failed to fetch data for {ticker}: {str(e)}")


def calculate_sma(data: pd.DataFrame, window: int = 20, column: str = 'Close') -> pd.Series:
    """
    Calculate Simple Moving Average (SMA) for stock data.

    Args:
        data (pd.DataFrame): Stock data DataFrame (from fetch_stock_data)
        window (int): Number of periods for SMA calculation (default: 20)
        column (str): Column to calculate SMA on (default: 'Close')

    Returns:
        pd.Series: Series containing SMA values

    Raises:
        ValueError: If data is invalid or window is invalid
    """
    try:
        # Validate inputs
        if not isinstance(data, pd.DataFrame) or data.empty:
            raise ValueError("Data must be a non-empty pandas DataFrame")

        if not isinstance(window, int) or window <= 0:
            raise ValueError("Window must be a positive integer")

        if column not in data.columns:
            raise ValueError(f"Column '{column}' not found in data. Available columns: {list(data.columns)}")

        if window > len(data):
            raise ValueError(f"Window size ({window}) cannot be larger than data length ({len(data)})")

        # Calculate SMA
        sma = data[column].rolling(window=window).mean()

        logger.info(f"Calculated {window}-period SMA for {column} column")
        return sma

    except Exception as e:
        logger.error(f"Error calculating SMA: {str(e)}")
        raise ValueError(f"Failed to calculate SMA: {str(e)}")


def get_stock_info(ticker: str) -> dict:
    """
    Get basic information about a stock using Polygon.io.

    Args:
        ticker (str): Stock ticker symbol

    Returns:
        dict: Dictionary containing stock information
    """
    try:
        ticker = ticker.upper().strip()
        logger.info(f"Getting info for ticker: {ticker}")

        # Make API request for ticker details
        url = f"{BASE_URL}/v3/reference/tickers/{ticker}"
        params = {'apiKey': API_KEY}

        response = requests.get(url, params=params)
        response.raise_for_status()

        data = response.json()

        # Check for API errors
        if data.get('status') not in ['OK', 'DELAYED']:
            error_msg = data.get('error', 'Unknown error')
            raise ValueError(f"Polygon API Error: {error_msg}")

        result = data.get('results', {})

        # Extract key information
        basic_info = {
            'ticker': ticker,
            'name': result.get('name', 'N/A'),
            'market': result.get('market', 'N/A'),
            'locale': result.get('locale', 'N/A'),
            'type': result.get('type', 'N/A'),
            'currency': result.get('currency_name', 'N/A'),
            'active': result.get('active', 'N/A')
        }

        logger.info(f"Retrieved info for {ticker}")
        return basic_info

    except requests.exceptions.RequestException as e:
        logger.error(f"Network error getting info for {ticker}: {str(e)}")
        return {'ticker': ticker, 'error': f"Network error: {str(e)}"}
    except Exception as e:
        logger.error(f"Error getting info for {ticker}: {str(e)}")
        return {'ticker': ticker, 'error': str(e)}


def get_realtime_price(ticker: str) -> dict:
    """
    Get the most recent available price for a stock using Polygon.io.
    Note: This uses the last available data point, not real-time streaming.

    Args:
        ticker (str): Stock ticker symbol

    Returns:
        dict: Dictionary with recent price information
    """
    try:
        ticker = ticker.upper().strip()
        logger.info(f"Getting recent price for {ticker}")

        # Get the most recent day's data to get the latest price
        end_date = datetime.now()
        start_date = end_date - timedelta(days=5)  # Get last 5 days to ensure we have data

        start_str = start_date.strftime('%Y-%m-%d')
        end_str = end_date.strftime('%Y-%m-%d')

        url = f"{BASE_URL}/v2/aggs/ticker/{ticker}/range/1/day/{start_str}/{end_str}"
        params = {
            'apiKey': API_KEY,
            'adjusted': 'true',
            'sort': 'desc'  # Sort descending to get most recent first
        }

        response = requests.get(url, params=params)
        response.raise_for_status()

        data = response.json()

        # Check for API errors
        if data.get('status') not in ['OK', 'DELAYED']:
            error_msg = data.get('error', 'Unknown error')
            raise ValueError(f"Polygon API Error: {error_msg}")

        results = data.get('results', [])
        if not results:
            raise ValueError(f"No price data found for {ticker}")

        # Get the most recent data point
        latest = results[0]

        quote_info = {
            'ticker': ticker,
            'price': latest.get('c', 'N/A'),  # Close price
            'open': latest.get('o', 'N/A'),   # Open price
            'high': latest.get('h', 'N/A'),   # High price
            'low': latest.get('l', 'N/A'),    # Low price
            'volume': latest.get('v', 'N/A'), # Volume
            'date': pd.to_datetime(latest.get('t', 0), unit='ms').strftime('%Y-%m-%d')
        }

        logger.info(f"Retrieved recent price for {ticker}")
        return quote_info

    except requests.exceptions.RequestException as e:
        logger.error(f"Network error getting price for {ticker}: {str(e)}")
        return {'ticker': ticker, 'error': f"Network error: {str(e)}"}
    except Exception as e:
        logger.error(f"Error getting price for {ticker}: {str(e)}")
        return {'ticker': ticker, 'error': str(e)}


def get_market_status() -> dict:
    """
    Get current market status (open/closed).

    Returns:
        dict: Dictionary with market status information
    """
    try:
        logger.info("Getting market status...")

        url = f"{BASE_URL}/v1/marketstatus/now"
        params = {'apiKey': API_KEY}

        response = requests.get(url, params=params)
        response.raise_for_status()

        data = response.json()

        if data.get('status') != 'OK':
            error_msg = data.get('error', 'Unknown error')
            raise ValueError(f"Polygon API Error: {error_msg}")

        result = data.get('results', {})

        market_info = {
            'market': result.get('market', 'N/A'),
            'server_time': result.get('serverTime', 'N/A'),
            'exchanges': result.get('exchanges', {}),
            'currencies': result.get('currencies', {})
        }

        logger.info("Retrieved market status")
        return market_info

    except Exception as e:
        logger.error(f"Error getting market status: {str(e)}")
        return {'error': str(e)}


# Example usage and testing
if __name__ == "__main__":
    # Example: Fetch AAPL data and calculate 20-day SMA
    try:
        print("=== Polygon.io Stock Analyzer Demo ===")
        print(f"API Key: {API_KEY[:8]}...{API_KEY[-4:]}")
        print("=" * 60)

        # Test with a popular stock
        ticker = "AAPL"

        # Get recent price
        print(f"\n1. Getting recent price for {ticker}...")
        quote = get_realtime_price(ticker)
        if 'error' not in quote:
            print(f"   Latest Close: ${quote['price']}")
            print(f"   Open: ${quote['open']}")
            print(f"   High: ${quote['high']}")
            print(f"   Low: ${quote['low']}")
            print(f"   Volume: {quote['volume']}")
            print(f"   Date: {quote['date']}")
        else:
            print(f"   Error: {quote['error']}")

        # Get stock info
        print(f"\n2. Getting stock information for {ticker}...")
        info = get_stock_info(ticker)
        if 'error' not in info:
            print(f"   Company: {info['name']}")
            print(f"   Market: {info['market']}")
            print(f"   Type: {info['type']}")
            print(f"   Currency: {info['currency']}")
        else:
            print(f"   Error: {info['error']}")

        # Fetch historical data
        print(f"\n3. Fetching 1 month of data for {ticker}...")
        stock_data = fetch_stock_data(ticker, period="1mo")
        print(f"   Data shape: {stock_data.shape}")
        print(f"   Date range: {stock_data.index[0].date()} to {stock_data.index[-1].date()}")

        # Calculate SMA
        print(f"\n4. Calculating 20-day SMA...")
        sma_20 = calculate_sma(stock_data, window=20)
        print(f"   SMA values: {len(sma_20.dropna())} calculated")

        # Show recent data
        print(f"\n5. Recent data and SMA:")
        recent_data = stock_data[['Close']].tail(5)
        recent_data['SMA_20'] = sma_20.tail(5)
        print(recent_data.round(2))

        print(f"\n✓ Demo completed successfully!")

    except Exception as e:
        print(f"✗ Demo failed: {str(e)}")
        print("This might be due to API rate limits or network issues.")
