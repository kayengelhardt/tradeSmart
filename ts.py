"""
TradeSmart PowerX Strategy Module
Implements PowerX trading strategy with RSI, MACD, and Moving Averages
"""

import pandas as pd
import numpy as np
from alpha_vantage.timeseries import TimeSeries
from alpha_vantage.techindicators import TechIndicators
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import time


class PowerXStrategy:
    """
    PowerX Trading Strategy Implementation

    Key Components:
    - RSI (Relative Strength Index)
    - MACD (Moving Average Convergence Divergence)
    - Moving Averages (10 and 20 period)
    """

    def __init__(self, api_key: str, output_format='pandas', rate_limit_delay=12):
        """
        Initialize PowerX Strategy with Alpha Vantage API

        Args:
            api_key: Alpha Vantage API key
            output_format: Output format for data (default: 'pandas')
            rate_limit_delay: Delay in seconds between API calls (default: 12 for free tier)
        """
        self.api_key = api_key
        self.ts = TimeSeries(key=api_key, output_format=output_format)
        self.ti = TechIndicators(key=api_key, output_format=output_format)
        self.rate_limit_delay = rate_limit_delay
        self.last_api_call = 0

    def _wait_for_rate_limit(self):
        """Wait to respect API rate limits"""
        elapsed = time.time() - self.last_api_call
        if elapsed < self.rate_limit_delay:
            wait_time = self.rate_limit_delay - elapsed
            print(f"  Rate limit: waiting {wait_time:.1f}s...")
            time.sleep(wait_time)
        self.last_api_call = time.time()

    def get_stock_data(self, symbol: str, interval='daily', outputsize='compact') -> Tuple[pd.DataFrame, Dict]:
        """
        Fetch stock price data from Alpha Vantage

        Args:
            symbol: Stock ticker symbol
            interval: Time interval (daily, weekly, monthly)
            outputsize: compact (100 data points) or full (20+ years)

        Returns:
            Tuple of (data_frame, metadata)
        """
        try:
            self._wait_for_rate_limit()
            if interval == 'daily':
                data, meta = self.ts.get_daily(symbol=symbol, outputsize=outputsize)
            elif interval == 'weekly':
                data, meta = self.ts.get_weekly(symbol=symbol)
            elif interval == 'monthly':
                data, meta = self.ts.get_monthly(symbol=symbol)
            else:
                raise ValueError(f"Invalid interval: {interval}")

            return data, meta
        except Exception as e:
            print(f"Error fetching stock data for {symbol}: {e}")
            return None, None

    def calculate_rsi(self, symbol: str, interval='daily', time_period=14, series_type='close') -> pd.DataFrame:
        """
        Calculate RSI (Relative Strength Index)

        Args:
            symbol: Stock ticker symbol
            interval: Time interval (1min, 5min, 15min, 30min, 60min, daily, weekly, monthly)
            time_period: Number of periods for RSI calculation (default: 14)
            series_type: Price type (close, open, high, low)

        Returns:
            DataFrame with RSI values
        """
        try:
            self._wait_for_rate_limit()
            data, meta = self.ti.get_rsi(
                symbol=symbol,
                interval=interval,
                time_period=time_period,
                series_type=series_type
            )
            return data
        except Exception as e:
            print(f"Error calculating RSI for {symbol}: {e}")
            return None

    def calculate_macd(self, symbol: str, interval='daily', series_type='close',
                       fastperiod=12, slowperiod=26, signalperiod=9) -> pd.DataFrame:
        """
        Calculate MACD (Moving Average Convergence Divergence)

        Args:
            symbol: Stock ticker symbol
            interval: Time interval
            series_type: Price type (close, open, high, low)
            fastperiod: Fast EMA period (default: 12)
            slowperiod: Slow EMA period (default: 26)
            signalperiod: Signal line period (default: 9)

        Returns:
            DataFrame with MACD, MACD_Signal, and MACD_Hist values
        """
        try:
            self._wait_for_rate_limit()
            data, meta = self.ti.get_macd(
                symbol=symbol,
                interval=interval,
                series_type=series_type,
                fastperiod=fastperiod,
                slowperiod=slowperiod,
                signalperiod=signalperiod
            )
            return data
        except Exception as e:
            print(f"Error calculating MACD for {symbol}: {e}")
            return None

    def calculate_sma(self, symbol: str, time_period: int, interval='daily', series_type='close') -> pd.DataFrame:
        """
        Calculate SMA (Simple Moving Average)

        Args:
            symbol: Stock ticker symbol
            time_period: Number of periods for SMA
            interval: Time interval
            series_type: Price type (close, open, high, low)

        Returns:
            DataFrame with SMA values
        """
        try:
            self._wait_for_rate_limit()
            data, meta = self.ti.get_sma(
                symbol=symbol,
                interval=interval,
                time_period=time_period,
                series_type=series_type
            )
            return data
        except Exception as e:
            print(f"Error calculating SMA for {symbol}: {e}")
            return None

    def calculate_macd_manual(self, price_data: pd.DataFrame, fastperiod=12, slowperiod=26, signalperiod=9) -> pd.DataFrame:
        """
        Calculate MACD manually from price data (for free tier)

        Args:
            price_data: DataFrame with price data (must have '4. close' column)
            fastperiod: Fast EMA period (default: 12)
            slowperiod: Slow EMA period (default: 26)
            signalperiod: Signal line period (default: 9)

        Returns:
            DataFrame with MACD, MACD_Signal, and MACD_Hist values
        """
        try:
            # Extract close prices and reverse to chronological order
            close_prices = price_data['4. close'].iloc[::-1]

            # Calculate EMAs
            ema_fast = close_prices.ewm(span=fastperiod, adjust=False).mean()
            ema_slow = close_prices.ewm(span=slowperiod, adjust=False).mean()

            # Calculate MACD line
            macd_line = ema_fast - ema_slow

            # Calculate signal line
            macd_signal = macd_line.ewm(span=signalperiod, adjust=False).mean()

            # Calculate histogram
            macd_hist = macd_line - macd_signal

            # Create result DataFrame (reverse back to API order - newest first)
            result = pd.DataFrame({
                'MACD': macd_line.iloc[::-1],
                'MACD_Signal': macd_signal.iloc[::-1],
                'MACD_Hist': macd_hist.iloc[::-1]
            })

            return result

        except Exception as e:
            print(f"Error calculating MACD manually: {e}")
            return None

    def calculate_ema(self, symbol: str, time_period: int, interval='daily', series_type='close') -> pd.DataFrame:
        """
        Calculate EMA (Exponential Moving Average)

        Args:
            symbol: Stock ticker symbol
            time_period: Number of periods for EMA
            interval: Time interval
            series_type: Price type (close, open, high, low)

        Returns:
            DataFrame with EMA values
        """
        try:
            self._wait_for_rate_limit()
            data, meta = self.ti.get_ema(
                symbol=symbol,
                interval=interval,
                time_period=time_period,
                series_type=series_type
            )
            return data
        except Exception as e:
            print(f"Error calculating EMA for {symbol}: {e}")
            return None

    def get_powerx_indicators(self, symbol: str, interval='daily', use_manual_macd=True) -> Dict[str, pd.DataFrame]:
        """
        Get all PowerX indicators for a symbol

        Args:
            symbol: Stock ticker symbol
            interval: Time interval
            use_manual_macd: Use manual MACD calculation (free tier) instead of API

        Returns:
            Dictionary containing all indicator DataFrames
        """
        indicators = {}

        # Get price data
        indicators['price_data'], _ = self.get_stock_data(symbol, interval)

        if indicators['price_data'] is None:
            return indicators

        # Get RSI
        indicators['rsi'] = self.calculate_rsi(symbol, interval)

        # Get MACD - use manual calculation for free tier
        if use_manual_macd:
            indicators['macd'] = self.calculate_macd_manual(indicators['price_data'])
        else:
            indicators['macd'] = self.calculate_macd(symbol, interval)

        # Get Moving Averages (10 and 20 period)
        indicators['sma_10'] = self.calculate_sma(symbol, 10, interval)
        indicators['sma_20'] = self.calculate_sma(symbol, 20, interval)

        return indicators

    def check_powerx_long_signal(self, symbol: str, interval='daily',
                                  rsi_threshold=50, rsi_upper=70) -> Dict:
        """
        Check for PowerX LONG entry signal

        Criteria:
        - RSI > threshold (typically 50) and < upper limit (typically 70)
        - MACD line above signal line (bullish)
        - Price above 20-period SMA (uptrend)

        Args:
            symbol: Stock ticker symbol
            interval: Time interval
            rsi_threshold: RSI lower threshold (default: 50)
            rsi_upper: RSI upper threshold (default: 70)

        Returns:
            Dictionary with signal status and indicator values
        """
        try:
            indicators = self.get_powerx_indicators(symbol, interval)

            if any(v is None for v in indicators.values()):
                return {'signal': False, 'error': 'Failed to fetch indicators'}

            # Get most recent values
            latest_price = indicators['price_data'].iloc[0]['4. close']
            latest_rsi = indicators['rsi'].iloc[0]['RSI']
            latest_macd = indicators['macd'].iloc[0]['MACD']
            latest_macd_signal = indicators['macd'].iloc[0]['MACD_Signal']
            latest_sma_20 = indicators['sma_20'].iloc[0]['SMA']

            # Check conditions
            rsi_condition = rsi_threshold < latest_rsi < rsi_upper
            macd_condition = latest_macd > latest_macd_signal
            trend_condition = latest_price > latest_sma_20

            signal = rsi_condition and macd_condition and trend_condition

            return {
                'signal': signal,
                'symbol': symbol,
                'direction': 'LONG',
                'price': latest_price,
                'rsi': latest_rsi,
                'rsi_condition': rsi_condition,
                'macd': latest_macd,
                'macd_signal': latest_macd_signal,
                'macd_condition': macd_condition,
                'sma_20': latest_sma_20,
                'trend_condition': trend_condition,
                'timestamp': datetime.now().isoformat()
            }

        except Exception as e:
            return {'signal': False, 'error': str(e)}

    def check_powerx_short_signal(self, symbol: str, interval='daily',
                                   rsi_threshold=50, rsi_lower=30) -> Dict:
        """
        Check for PowerX SHORT entry signal

        Criteria:
        - RSI < threshold (typically 50) and > lower limit (typically 30)
        - MACD line below signal line (bearish)
        - Price below 20-period SMA (downtrend)

        Args:
            symbol: Stock ticker symbol
            interval: Time interval
            rsi_threshold: RSI upper threshold (default: 50)
            rsi_lower: RSI lower threshold (default: 30)

        Returns:
            Dictionary with signal status and indicator values
        """
        try:
            indicators = self.get_powerx_indicators(symbol, interval)

            if any(v is None for v in indicators.values()):
                return {'signal': False, 'error': 'Failed to fetch indicators'}

            # Get most recent values
            latest_price = indicators['price_data'].iloc[0]['4. close']
            latest_rsi = indicators['rsi'].iloc[0]['RSI']
            latest_macd = indicators['macd'].iloc[0]['MACD']
            latest_macd_signal = indicators['macd'].iloc[0]['MACD_Signal']
            latest_sma_20 = indicators['sma_20'].iloc[0]['SMA']

            # Check conditions
            rsi_condition = rsi_lower < latest_rsi < rsi_threshold
            macd_condition = latest_macd < latest_macd_signal
            trend_condition = latest_price < latest_sma_20

            signal = rsi_condition and macd_condition and trend_condition

            return {
                'signal': signal,
                'symbol': symbol,
                'direction': 'SHORT',
                'price': latest_price,
                'rsi': latest_rsi,
                'rsi_condition': rsi_condition,
                'macd': latest_macd,
                'macd_signal': latest_macd_signal,
                'macd_condition': macd_condition,
                'sma_20': latest_sma_20,
                'trend_condition': trend_condition,
                'timestamp': datetime.now().isoformat()
            }

        except Exception as e:
            return {'signal': False, 'error': str(e)}


class PowerXScanner:
    """
    Scanner to find PowerX setup candidates across multiple symbols
    """

    def __init__(self, api_key: str):
        """
        Initialize PowerX Scanner

        Args:
            api_key: Alpha Vantage API key
        """
        self.strategy = PowerXStrategy(api_key)
        self.results = []

    def scan_symbols(self, symbols: List[str], direction='both', interval='daily') -> List[Dict]:
        """
        Scan multiple symbols for PowerX setups

        Args:
            symbols: List of stock ticker symbols to scan
            direction: 'long', 'short', or 'both' (default: 'both')
            interval: Time interval for analysis

        Returns:
            List of dictionaries containing signals found
        """
        self.results = []

        for symbol in symbols:
            print(f"Scanning {symbol}...")

            if direction in ['long', 'both']:
                long_signal = self.strategy.check_powerx_long_signal(symbol, interval)
                if long_signal.get('signal', False):
                    self.results.append(long_signal)

            if direction in ['short', 'both']:
                short_signal = self.strategy.check_powerx_short_signal(symbol, interval)
                if short_signal.get('signal', False):
                    self.results.append(short_signal)

        return self.results

    def get_results_summary(self) -> str:
        """
        Get a formatted summary of scan results

        Returns:
            Formatted string with scan results
        """
        if not self.results:
            return "No PowerX setups found."

        summary = f"\n{'='*60}\nPowerX Scanner Results - {len(self.results)} signals found\n{'='*60}\n\n"

        for result in self.results:
            summary += f"Symbol: {result['symbol']} - {result['direction']}\n"
            summary += f"  Price: ${result['price']:.2f}\n"
            summary += f"  RSI: {result['rsi']:.2f} ✓\n" if result['rsi_condition'] else f"  RSI: {result['rsi']:.2f} ✗\n"
            summary += f"  MACD: {result['macd']:.4f} vs Signal: {result['macd_signal']:.4f} "
            summary += "✓\n" if result['macd_condition'] else "✗\n"
            summary += f"  SMA(20): ${result['sma_20']:.2f} "
            summary += "✓\n" if result['trend_condition'] else "✗\n"
            summary += f"  Timestamp: {result['timestamp']}\n"
            summary += "-" * 60 + "\n"

        return summary


# Example usage and testing
if __name__ == "__main__":
    # Initialize with your API key
    API_KEY = '4UDV1T91NJYW6MUP'

    # Test PowerX Strategy
    print("Testing PowerX Strategy Module...\n")

    strategy = PowerXStrategy(API_KEY)

    # Test single symbol
    test_symbol = 'AAPL'
    print(f"Checking PowerX signals for {test_symbol}...")

    long_signal = strategy.check_powerx_long_signal(test_symbol)
    print(f"\nLong Signal: {long_signal}")

    # Test scanner with multiple symbols
    print("\n" + "="*60)
    print("Testing PowerX Scanner...")
    print("="*60 + "\n")

    scanner = PowerXScanner(API_KEY)
    test_symbols = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN']

    results = scanner.scan_symbols(test_symbols, direction='both')
    print(scanner.get_results_summary())
