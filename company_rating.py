#!/usr/bin/env python3
"""
Company Rating Module
Calculates company ratings based on fundamental data
"""

from typing import Dict, Optional, List, Tuple
from datetime import datetime
import pandas as pd


class CompanyRating:
    """
    Calculates company rating scores based on fundamental analysis
    """

    def __init__(self, company_data: Dict):
        """
        Initialize rating calculator with company data

        Args:
            company_data: Dictionary containing all company data
        """
        self.data = company_data
        self.overview = company_data.get('overview') or {}
        self.income_statement = company_data.get('income_statement') or {}
        self.balance_sheet = company_data.get('balance_sheet') or {}
        self.cash_flow = company_data.get('cash_flow') or {}
        self.earnings = company_data.get('earnings') or {}
        self.dividends = company_data.get('dividends') or {}

    def get_basic_info(self) -> Dict:
        """Get basic company information"""
        return {
            'Symbol': self.overview.get('Symbol', 'N/A'),
            'Name': self.overview.get('Name', 'N/A'),
            'WKN': 'N/A',  # Not provided by Alpha Vantage
            'ISIN': 'N/A',  # Not provided by Alpha Vantage
            'Sector': self.overview.get('Sector', 'N/A'),
            'Industry': self.overview.get('Industry', 'N/A'),
            'Date': datetime.now().strftime('%Y-%m-%d')
        }

    def get_market_cap(self) -> Tuple[Optional[float], str]:
        """Get market capitalization"""
        try:
            market_cap = float(self.overview.get('MarketCapitalization', 0))
            return market_cap, f"{market_cap:,.0f}"
        except (ValueError, TypeError):
            return None, "N/A"

    def get_pe_ratio(self) -> Tuple[Optional[float], str]:
        """Get current P/E ratio"""
        try:
            pe = float(self.overview.get('PERatio', 0))
            return pe, f"{pe:.2f}"
        except (ValueError, TypeError):
            return None, "N/A"

    def calculate_avg_pe_6years(self) -> Tuple[Optional[float], str]:
        """Calculate average P/E ratio over 6 years"""
        # This would require historical P/E data which Alpha Vantage doesn't provide directly
        # As an approximation, we can use current P/E
        # In production, you'd need to calculate this from historical earnings and prices
        return None, "N/A (requires historical data)"

    def rate_pe_1(self) -> Tuple[float, str]:
        """
        Rate P/E Ratio I
        1 point: P/E < 30
        KO: P/E > 30
        """
        pe, _ = self.get_pe_ratio()
        if pe is None:
            return 0.0, "N/A - No P/E data"

        if pe < 30:
            return 1.0, f"✓ P/E {pe:.2f} < 30"
        else:
            return 0.0, f"✗ KO: P/E {pe:.2f} > 30"

    def rate_pe_2(self) -> Tuple[float, str]:
        """
        Rate P/E Ratio II (vs 6-year average)
        1 point: current P/E < 6-year average
        0.5 points: current P/E slightly above average (≤2 points)
        0 points: current P/E > average (>2 points)
        """
        # Would need historical P/E data
        return 0.0, "N/A (requires 6-year historical P/E data)"

    def get_dividend_data(self) -> Dict:
        """Extract dividend information"""
        try:
            dividend_per_share = float(self.overview.get('DividendPerShare', 0))
            dividend_yield = float(self.overview.get('DividendYield', 0)) * 100  # Convert to percentage

            return {
                'dividend_per_share': dividend_per_share,
                'dividend_yield': dividend_yield,
                'formatted': f"${dividend_per_share:.2f} ({dividend_yield:.2f}%)"
            }
        except (ValueError, TypeError):
            return {
                'dividend_per_share': 0,
                'dividend_yield': 0,
                'formatted': "N/A"
            }

    def rate_dividend_history(self) -> Tuple[float, str]:
        """
        Rate dividend history over 10 years
        1 point: increased over 10 years, no cuts
        0.5 points: increased over 10 years, but with cuts
        0 points: decreased
        KO: went to 0 at least once
        """
        # This requires historical dividend data parsing
        # For now, return placeholder
        div_data = self.get_dividend_data()
        if div_data['dividend_per_share'] > 0:
            return 0.5, f"Current dividend: {div_data['formatted']} (needs 10-year history)"
        else:
            return 0.0, "✗ No dividend"

    def calculate_equity_ratio(self) -> Tuple[Optional[float], str]:
        """
        Calculate equity ratio (Eigenkapitalquote)
        Equity Ratio = Total Equity / Total Assets * 100
        """
        try:
            if not self.balance_sheet or 'annualReports' not in self.balance_sheet:
                return None, "N/A - No balance sheet data"

            latest_report = self.balance_sheet['annualReports'][0]
            total_equity = float(latest_report.get('totalShareholderEquity', 0))
            total_assets = float(latest_report.get('totalAssets', 0))

            if total_assets > 0:
                equity_ratio = (total_equity / total_assets) * 100
                return equity_ratio, f"{equity_ratio:.1f}%"
            else:
                return None, "N/A - Invalid data"

        except (ValueError, TypeError, KeyError, IndexError):
            return None, "N/A - Data unavailable"

    def rate_equity_ratio(self) -> Tuple[float, str]:
        """
        Rate equity ratio
        1 point: > 45%
        0.5 points: 25% - 45%
        0 points: < 25%
        """
        ratio, formatted = self.calculate_equity_ratio()
        if ratio is None:
            return 0.0, f"N/A - {formatted}"

        if ratio > 45:
            return 1.0, f"✓ Equity ratio {formatted} > 45%"
        elif ratio >= 25:
            return 0.5, f"○ Equity ratio {formatted} (25-45%)"
        else:
            return 0.0, f"✗ Equity ratio {formatted} < 25%"

    def get_eps_data(self) -> Dict:
        """Get earnings per share data with historical analysis"""
        try:
            if not self.earnings or 'annualEarnings' not in self.earnings:
                return {
                    'current': None,
                    'previous': None,
                    'next': None,
                    'formatted_current': 'N/A',
                    'formatted_previous': 'N/A',
                    'formatted_next': 'N/A (need estimates)',
                    'history': []
                }

            annual = self.earnings['annualEarnings']

            # Get current and previous year EPS
            if len(annual) >= 2:
                current_eps = float(annual[0].get('reportedEPS', 0))
                previous_eps = float(annual[1].get('reportedEPS', 0))

                # Get historical EPS for trend analysis
                history = []
                for item in annual[:10]:  # Last 10 years
                    try:
                        year = item.get('fiscalDateEnding', 'Unknown')
                        eps = float(item.get('reportedEPS', 0))
                        history.append({'year': year, 'eps': eps})
                    except (ValueError, TypeError):
                        continue

                return {
                    'current': current_eps,
                    'previous': previous_eps,
                    'next': None,  # Would need estimates from another source
                    'formatted_current': f"${current_eps:.2f}",
                    'formatted_previous': f"${previous_eps:.2f}",
                    'formatted_next': 'N/A (need estimates)',
                    'history': history,
                    'growth_yoy': ((current_eps - previous_eps) / previous_eps * 100) if previous_eps != 0 else 0
                }
            elif len(annual) >= 1:
                current_eps = float(annual[0].get('reportedEPS', 0))
                return {
                    'current': current_eps,
                    'previous': None,
                    'next': None,
                    'formatted_current': f"${current_eps:.2f}",
                    'formatted_previous': 'N/A',
                    'formatted_next': 'N/A (need estimates)',
                    'history': [{'year': annual[0].get('fiscalDateEnding', 'Unknown'), 'eps': current_eps}],
                    'growth_yoy': 0
                }
            else:
                return {
                    'current': None,
                    'previous': None,
                    'next': None,
                    'formatted_current': 'N/A',
                    'formatted_previous': 'N/A',
                    'formatted_next': 'N/A',
                    'history': [],
                    'growth_yoy': 0
                }

        except (ValueError, TypeError, KeyError, IndexError) as e:
            return {
                'current': None,
                'previous': None,
                'next': None,
                'formatted_current': 'N/A',
                'formatted_previous': 'N/A',
                'formatted_next': 'N/A',
                'history': [],
                'growth_yoy': 0
            }

    def rate_earnings_growth(self) -> Tuple[float, str]:
        """
        Rate earnings growth
        1 point: current year EPS > previous year EPS (positive YoY growth)
        0 points: current year EPS > 0 but not growing
        KO: negative earnings
        """
        eps = self.get_eps_data()

        # If we have next year estimate, use that
        if eps['current'] is not None and eps['next'] is not None:
            if eps['next'] > eps['current']:
                growth_pct = ((eps['next'] - eps['current']) / eps['current'] * 100)
                return 1.0, f"✓ EPS growth: {eps['formatted_current']} → {eps['formatted_next']} (+{growth_pct:.1f}%)"
            elif eps['next'] > 0:
                return 0.0, f"○ Positive but declining: {eps['formatted_current']} → {eps['formatted_next']}"
            else:
                return 0.0, f"✗ KO: Negative forecast"

        # Otherwise use year-over-year growth
        if eps['current'] is not None and eps['previous'] is not None:
            if eps['current'] > eps['previous'] and eps['current'] > 0:
                growth_pct = eps.get('growth_yoy', 0)
                return 1.0, f"✓ YoY EPS growth: {eps['formatted_previous']} → {eps['formatted_current']} (+{growth_pct:.1f}%)"
            elif eps['current'] > 0:
                growth_pct = eps.get('growth_yoy', 0)
                return 0.0, f"○ Positive but declining: {eps['formatted_previous']} → {eps['formatted_current']} ({growth_pct:.1f}%)"
            else:
                return 0.0, f"✗ KO: Negative earnings"

        # Fallback - no comparison data
        if eps['current'] is not None:
            if eps['current'] > 0:
                return 0.0, f"○ Current EPS: {eps['formatted_current']} (no comparison data)"
            else:
                return 0.0, f"✗ Negative earnings: {eps['formatted_current']}"

        return 0.0, f"N/A: No earnings data available"

    def calculate_10year_performance(self) -> Tuple[Optional[float], str]:
        """Calculate 10-year performance (requires price history)"""
        # This requires historical price data
        return None, "N/A (requires 10-year price history)"

    def rate_10year_performance(self) -> Tuple[float, str]:
        """
        Rate 10-year performance
        KO: < 0%
        0 points: < 50%
        0.5 points: 50% - 100%
        1 point: > 100%
        """
        return 0.0, "N/A (requires 10-year price history)"

    def calculate_max_drawdown(self) -> Tuple[Optional[float], str]:
        """Calculate maximum drawdown (requires price history)"""
        # This requires historical price data
        return None, "N/A (requires price history)"

    def rate_max_drawdown(self) -> Tuple[float, str]:
        """
        Rate maximum drawdown
        1 point: < 35%
        0.5 points: < 50%
        KO: > 60%
        """
        return 0.0, "N/A (requires price history)"

    def generate_rating_table(self) -> pd.DataFrame:
        """Generate complete rating table"""
        basic_info = self.get_basic_info()
        market_cap_val, market_cap_str = self.get_market_cap()
        pe_val, pe_str = self.get_pe_ratio()
        avg_pe_val, avg_pe_str = self.calculate_avg_pe_6years()
        pe1_score, pe1_reason = self.rate_pe_1()
        pe2_score, pe2_reason = self.rate_pe_2()
        dividend = self.get_dividend_data()
        div_score, div_reason = self.rate_dividend_history()
        equity_val, equity_str = self.calculate_equity_ratio()
        equity_score, equity_reason = self.rate_equity_ratio()
        dd_val, dd_str = self.calculate_max_drawdown()
        dd_score, dd_reason = self.rate_max_drawdown()
        perf_val, perf_str = self.calculate_10year_performance()
        perf_score, perf_reason = self.rate_10year_performance()
        eps = self.get_eps_data()
        eps_score, eps_reason = self.rate_earnings_growth()

        # Create rating table
        data = {
            'Metric': [
                'WKN',
                'ISIN',
                'Sector',
                'Industry',
                'Date',
                'Market Cap',
                'P/E Ratio (Current)',
                'P/E Ratio (6yr Avg)',
                'P/E Rating I',
                'P/E Rating II',
                'Dividend',
                'Dividend History Rating',
                'Equity Ratio',
                'Equity Ratio Rating',
                'Max Drawdown (10yr)',
                'Max Drawdown Rating',
                '10yr Performance',
                '10yr Performance Rating',
                'EPS Current Year',
                'EPS Next Year',
                'Earnings Growth Rating'
            ],
            'Value': [
                basic_info['WKN'],
                basic_info['ISIN'],
                basic_info['Sector'],
                basic_info['Industry'],
                basic_info['Date'],
                market_cap_str,
                pe_str,
                avg_pe_str,
                f"{pe1_score:.1f}",
                f"{pe2_score:.1f}",
                dividend['formatted'],
                f"{div_score:.1f}",
                equity_str,
                f"{equity_score:.1f}",
                dd_str,
                f"{dd_score:.1f}",
                perf_str,
                f"{perf_score:.1f}",
                eps['formatted_current'],
                eps['formatted_next'],
                f"{eps_score:.1f}"
            ],
            'Details': [
                'Not provided by Alpha Vantage',
                'Not provided by Alpha Vantage',
                '',
                '',
                '',
                '',
                '',
                '',
                pe1_reason,
                pe2_reason,
                '',
                div_reason,
                '',
                equity_reason,
                '',
                dd_reason,
                '',
                perf_reason,
                '',
                '',
                eps_reason
            ]
        }

        df = pd.DataFrame(data)

        # Calculate total score
        total_score = pe1_score + pe2_score + div_score + equity_score + dd_score + perf_score + eps_score
        max_score = 7.0  # Maximum possible points

        # Add summary row
        summary_df = pd.DataFrame({
            'Metric': ['TOTAL SCORE'],
            'Value': [f"{total_score:.1f} / {max_score:.1f}"],
            'Details': [f"({(total_score/max_score*100):.1f}%)"]
        })

        df = pd.concat([df, summary_df], ignore_index=True)

        return df

    def get_summary(self) -> Dict:
        """Get summary of ratings"""
        pe1_score, _ = self.rate_pe_1()
        pe2_score, _ = self.rate_pe_2()
        div_score, _ = self.rate_dividend_history()
        equity_score, _ = self.rate_equity_ratio()
        dd_score, _ = self.rate_max_drawdown()
        perf_score, _ = self.rate_10year_performance()
        eps_score, _ = self.rate_earnings_growth()

        total_score = pe1_score + pe2_score + div_score + equity_score + dd_score + perf_score + eps_score
        max_score = 7.0

        return {
            'total_score': total_score,
            'max_score': max_score,
            'percentage': (total_score / max_score * 100) if max_score > 0 else 0,
            'scores': {
                'pe_ratio_1': pe1_score,
                'pe_ratio_2': pe2_score,
                'dividend_history': div_score,
                'equity_ratio': equity_score,
                'max_drawdown': dd_score,
                'performance_10yr': perf_score,
                'earnings_growth': eps_score
            }
        }


# Example usage
if __name__ == "__main__":
    from company_data import CompanyDataManager

    API_KEY = '4UDV1T91NJYW6MUP'
    test_symbol = 'AAPL'

    # Get company data
    manager = CompanyDataManager(API_KEY)
    data = manager.get_all_company_data(test_symbol)

    # Calculate rating
    rating = CompanyRating(data)
    table = rating.generate_rating_table()

    print("\nCompany Rating Table:")
    print("=" * 80)
    print(table.to_string(index=False))

    print("\n\nRating Summary:")
    summary = rating.get_summary()
    print(f"Total Score: {summary['total_score']:.1f} / {summary['max_score']:.1f} ({summary['percentage']:.1f}%)")
