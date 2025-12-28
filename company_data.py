#!/usr/bin/env python3
"""
Company Data Module
Handles fetching, caching, and analyzing company fundamental data from Alpha Vantage
"""

import os
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Optional, List, Tuple
import requests


class CompanyDataManager:
    """
    Manages company fundamental data with local caching
    """

    def __init__(self, api_key: str, data_dir: str = "data", cache_days: int = 30):
        """
        Initialize Company Data Manager

        Args:
            api_key: Alpha Vantage API key
            data_dir: Base directory for storing data
            cache_days: Number of days before data is considered outdated
        """
        self.api_key = api_key
        self.data_dir = Path(data_dir)
        self.cache_days = cache_days
        self.base_url = "https://www.alphavantage.co/query"

        # Create data directory if it doesn't exist
        self.data_dir.mkdir(exist_ok=True)

    def _get_symbol_dir(self, symbol: str) -> Path:
        """Get the directory path for a symbol"""
        symbol_dir = self.data_dir / symbol.upper()
        symbol_dir.mkdir(exist_ok=True)
        return symbol_dir

    def _get_data_path(self, symbol: str, data_type: str) -> Path:
        """Get the file path for specific data type"""
        symbol_dir = self._get_symbol_dir(symbol)
        return symbol_dir / f"{data_type}.json"

    def _is_data_fresh(self, file_path: Path) -> bool:
        """Check if cached data is still fresh"""
        if not file_path.exists():
            return False

        # Check file modification time
        file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
        age = datetime.now() - file_time

        return age.days < self.cache_days

    def _load_cached_data(self, file_path: Path) -> Optional[Dict]:
        """Load data from cache"""
        if not file_path.exists():
            return None

        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            return data
        except Exception as e:
            print(f"Error loading cached data from {file_path}: {e}")
            return None

    def _save_data(self, file_path: Path, data: Dict):
        """Save data to cache"""
        try:
            with open(file_path, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"Data saved to {file_path}")
        except Exception as e:
            print(f"Error saving data to {file_path}: {e}")

    def _fetch_from_api(self, function: str, symbol: str, **kwargs) -> Optional[Dict]:
        """Fetch data from Alpha Vantage API with improved error handling"""
        params = {
            'function': function,
            'symbol': symbol,
            'apikey': self.api_key
        }
        params.update(kwargs)

        try:
            print(f"Fetching {function} for {symbol} from Alpha Vantage...")
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()

            data = response.json()

            # Check for API errors
            if 'Error Message' in data:
                print(f"⚠️  API Error: {data['Error Message']}")
                return None

            # Check for rate limit messages
            if 'Note' in data:
                print(f"⚠️  API Rate Limit: {data['Note']}")
                return None

            # Check for Information field (also indicates rate limit)
            if 'Information' in data and len(data) <= 4:
                print(f"⚠️  API Rate Limit: {data['Information']}")
                return None

            # Validate that we got actual data
            # Different endpoints have different data fields
            expected_fields = {
                'OVERVIEW': ['Symbol', 'AssetType'],
                'INCOME_STATEMENT': ['annualReports'],
                'BALANCE_SHEET': ['annualReports'],
                'CASH_FLOW': ['annualReports'],
                'EARNINGS': ['annualEarnings'],
                'TIME_SERIES_MONTHLY_ADJUSTED': ['Monthly Adjusted Time Series']
            }

            if function in expected_fields:
                has_data = any(field in data for field in expected_fields[function])
                if not has_data:
                    print(f"⚠️  No valid data received for {function}")
                    return None

            # Add metadata
            data['_cached_at'] = datetime.now().isoformat()
            data['_symbol'] = symbol.upper()
            data['_function'] = function
            data['_success'] = True

            return data

        except requests.exceptions.Timeout:
            print(f"⚠️  Request timeout for {function}")
            return None
        except requests.exceptions.RequestException as e:
            print(f"⚠️  Network error fetching from API: {e}")
            return None
        except Exception as e:
            print(f"⚠️  Error fetching from API: {e}")
            return None

    def get_overview(self, symbol: str, force_refresh: bool = False) -> Optional[Dict]:
        """
        Get company overview (includes WKN, ISIN, sector, industry, market cap, P/E, dividend, etc.)

        Args:
            symbol: Stock ticker symbol
            force_refresh: Force refresh from API even if cached data exists

        Returns:
            Company overview data
        """
        data_path = self._get_data_path(symbol, 'overview')

        # Check cache first
        if not force_refresh and self._is_data_fresh(data_path):
            print(f"Loading {symbol} overview from cache...")
            cached_data = self._load_cached_data(data_path)
            if cached_data:
                return cached_data

        # Fetch from API
        data = self._fetch_from_api('OVERVIEW', symbol)
        if data:
            self._save_data(data_path, data)
        else:
            # Try to return cached data even if outdated
            cached_data = self._load_cached_data(data_path)
            if cached_data:
                print(f"Using outdated cache for {symbol} overview")
                return cached_data

        return data

    def get_income_statement(self, symbol: str, force_refresh: bool = False) -> Optional[Dict]:
        """Get income statement (annual and quarterly)"""
        data_path = self._get_data_path(symbol, 'income_statement')

        if not force_refresh and self._is_data_fresh(data_path):
            print(f"Loading {symbol} income statement from cache...")
            return self._load_cached_data(data_path)

        data = self._fetch_from_api('INCOME_STATEMENT', symbol)
        if data:
            self._save_data(data_path, data)
        else:
            cached_data = self._load_cached_data(data_path)
            if cached_data:
                print(f"Using outdated cache for {symbol} income statement")
                return cached_data

        return data

    def get_balance_sheet(self, symbol: str, force_refresh: bool = False) -> Optional[Dict]:
        """Get balance sheet (annual and quarterly)"""
        data_path = self._get_data_path(symbol, 'balance_sheet')

        if not force_refresh and self._is_data_fresh(data_path):
            print(f"Loading {symbol} balance sheet from cache...")
            return self._load_cached_data(data_path)

        data = self._fetch_from_api('BALANCE_SHEET', symbol)
        if data:
            self._save_data(data_path, data)
        else:
            cached_data = self._load_cached_data(data_path)
            if cached_data:
                print(f"Using outdated cache for {symbol} balance sheet")
                return cached_data

        return data

    def get_cash_flow(self, symbol: str, force_refresh: bool = False) -> Optional[Dict]:
        """Get cash flow statement (annual and quarterly)"""
        data_path = self._get_data_path(symbol, 'cash_flow')

        if not force_refresh and self._is_data_fresh(data_path):
            print(f"Loading {symbol} cash flow from cache...")
            return self._load_cached_data(data_path)

        data = self._fetch_from_api('CASH_FLOW', symbol)
        if data:
            self._save_data(data_path, data)
        else:
            cached_data = self._load_cached_data(data_path)
            if cached_data:
                print(f"Using outdated cache for {symbol} cash flow")
                return cached_data

        return data

    def get_earnings(self, symbol: str, force_refresh: bool = False) -> Optional[Dict]:
        """Get earnings history (annual and quarterly)"""
        data_path = self._get_data_path(symbol, 'earnings')

        if not force_refresh and self._is_data_fresh(data_path):
            print(f"Loading {symbol} earnings from cache...")
            return self._load_cached_data(data_path)

        data = self._fetch_from_api('EARNINGS', symbol)
        if data:
            self._save_data(data_path, data)
        else:
            cached_data = self._load_cached_data(data_path)
            if cached_data:
                print(f"Using outdated cache for {symbol} earnings")
                return cached_data

        return data

    def get_dividends(self, symbol: str, force_refresh: bool = False) -> Optional[Dict]:
        """Get dividend history"""
        data_path = self._get_data_path(symbol, 'dividends')

        if not force_refresh and self._is_data_fresh(data_path):
            print(f"Loading {symbol} dividends from cache...")
            return self._load_cached_data(data_path)

        # Alpha Vantage uses TIME_SERIES_MONTHLY_ADJUSTED for dividend data
        data = self._fetch_from_api('TIME_SERIES_MONTHLY_ADJUSTED', symbol)
        if data:
            self._save_data(data_path, data)
        else:
            cached_data = self._load_cached_data(data_path)
            if cached_data:
                print(f"Using outdated cache for {symbol} dividends")
                return cached_data

        return data

    def get_all_company_data(self, symbol: str, force_refresh: bool = False, delay: int = 12) -> Dict[str, Optional[Dict]]:
        """
        Get all company data with rate limiting

        Args:
            symbol: Stock ticker symbol
            force_refresh: Force refresh all data
            delay: Delay in seconds between API calls (default: 12 to respect free tier limits)

        Returns:
            Dictionary with all company data and API call statistics
        """
        data = {}
        api_calls_made = 0
        cached_loads = 0

        print(f"\nFetching all company data for {symbol}...")
        print("=" * 60)
        print(f"Rate Limit Protection: {delay}s delay between API calls")
        print("=" * 60)

        # Helper function to track API calls
        def fetch_with_tracking(fetch_func, data_key, step_num, name):
            nonlocal api_calls_made, cached_loads
            print(f"\n{step_num}. Fetching {name}...")

            # Check if data is cached and fresh
            data_path = self._get_data_path(symbol, data_key)
            is_fresh = self._is_data_fresh(data_path)

            if not force_refresh and is_fresh:
                print(f"   ✓ Using fresh cached data (no API call needed)")
                cached_loads += 1
            elif not force_refresh and data_path.exists():
                print(f"   ⚠ Using outdated cache, will try to refresh...")
            else:
                print(f"   → API call required...")

            result = fetch_func(symbol, force_refresh)

            # Check if API call was made (result has _success flag)
            if result and result.get('_success'):
                api_calls_made += 1
                print(f"   ✓ Successfully fetched from API")
                if api_calls_made < 6:  # Don't delay after last call
                    print(f"   ⏳ Waiting {delay}s to respect rate limits...")
                    time.sleep(delay)
            elif result and not result.get('_success'):
                cached_loads += 1
                print(f"   ✓ Loaded from cache")
            else:
                print(f"   ✗ Failed to fetch (may be rate limited)")

            return result

        # Overview
        data['overview'] = fetch_with_tracking(
            self.get_overview, 'overview', 1, 'Company Overview'
        )

        # Earnings (important for rating)
        data['earnings'] = fetch_with_tracking(
            self.get_earnings, 'earnings', 2, 'Earnings History'
        )

        # Income Statement
        data['income_statement'] = fetch_with_tracking(
            self.get_income_statement, 'income_statement', 3, 'Income Statement'
        )

        # Balance Sheet
        data['balance_sheet'] = fetch_with_tracking(
            self.get_balance_sheet, 'balance_sheet', 4, 'Balance Sheet'
        )

        # Cash Flow
        data['cash_flow'] = fetch_with_tracking(
            self.get_cash_flow, 'cash_flow', 5, 'Cash Flow'
        )

        # Dividends
        data['dividends'] = fetch_with_tracking(
            self.get_dividends, 'dividends', 6, 'Dividends'
        )

        print("\n" + "=" * 60)
        print("✅ Data fetching complete!")
        print("=" * 60)
        print(f"📊 Statistics:")
        print(f"   API calls made: {api_calls_made}")
        print(f"   Cached loads: {cached_loads}")
        print(f"   Total data points: 6")

        # Calculate data completeness
        successful_fetches = sum(1 for v in data.values() if v is not None)
        print(f"   Data completeness: {successful_fetches}/6 ({successful_fetches/6*100:.1f}%)")

        if api_calls_made > 0:
            print(f"\n⚠️  Note: Free tier limit is 25 API calls per day")
            print(f"   You have used approximately {api_calls_made} calls in this session")

        return data

    def get_cache_status(self, symbol: str) -> Dict[str, Dict]:
        """Get cache status for all data types"""
        data_types = ['overview', 'income_statement', 'balance_sheet', 'cash_flow', 'earnings', 'dividends']
        status = {}

        for data_type in data_types:
            file_path = self._get_data_path(symbol, data_type)
            if file_path.exists():
                file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                age_days = (datetime.now() - file_time).days
                status[data_type] = {
                    'exists': True,
                    'fresh': age_days < self.cache_days,
                    'last_updated': file_time.isoformat(),
                    'age_days': age_days
                }
            else:
                status[data_type] = {
                    'exists': False,
                    'fresh': False,
                    'last_updated': None,
                    'age_days': None
                }

        return status


# Example usage
if __name__ == "__main__":
    API_KEY = '4UDV1T91NJYW6MUP'

    # Initialize manager
    manager = CompanyDataManager(API_KEY)

    # Test with a symbol
    test_symbol = 'AAPL'

    print(f"Testing Company Data Manager with {test_symbol}")
    print("=" * 60)

    # Check cache status
    print("\nCache Status:")
    status = manager.get_cache_status(test_symbol)
    for data_type, info in status.items():
        if info['exists']:
            freshness = "✓ Fresh" if info['fresh'] else f"⚠ Outdated ({info['age_days']} days old)"
            print(f"  {data_type}: {freshness}")
        else:
            print(f"  {data_type}: ✗ Not cached")

    # Get overview data
    print("\n\nFetching overview data...")
    overview = manager.get_overview(test_symbol)
    if overview:
        print(f"Company: {overview.get('Name', 'N/A')}")
        print(f"Sector: {overview.get('Sector', 'N/A')}")
        print(f"Industry: {overview.get('Industry', 'N/A')}")
        print(f"Market Cap: {overview.get('MarketCapitalization', 'N/A')}")
        print(f"P/E Ratio: {overview.get('PERatio', 'N/A')}")
        print(f"Dividend Yield: {overview.get('DividendYield', 'N/A')}")
