#!/usr/bin/env python3
"""
TradeSmart PowerX GUI - Streamlit Version
Modern web-based interface for PowerX trading strategy
"""

import streamlit as st
from ts import PowerXStrategy, PowerXScanner
from company_data import CompanyDataManager
from company_rating import CompanyRating
import pandas as pd
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="TradeSmart PowerX Scanner",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        margin: 1rem 0;
    }
    .warning-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        color: #856404;
        margin: 1rem 0;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'api_key' not in st.session_state:
    st.session_state.api_key = '4UDV1T91NJYW6MUP'

# Sidebar configuration
with st.sidebar:
    st.header("⚙️ Settings")

    # API Key input
    api_key = st.text_input(
        "Alpha Vantage API Key",
        value=st.session_state.api_key,
        type="password",
        help="Enter your Alpha Vantage API key"
    )
    if api_key != st.session_state.api_key:
        st.session_state.api_key = api_key

    st.divider()

    # Strategy explanation
    with st.expander("📚 About PowerX Strategy"):
        st.markdown("""
        ### PowerX Trading Strategy

        The PowerX strategy identifies momentum-based trading opportunities using:

        **LONG SIGNALS:**
        - RSI between 50-70 (momentum without overbought)
        - MACD above signal line (bullish momentum)
        - Price above 20-period SMA (uptrend)

        **SHORT SIGNALS:**
        - RSI between 30-50 (momentum without oversold)
        - MACD below signal line (bearish momentum)
        - Price below 20-period SMA (downtrend)

        **KEY INDICATORS:**
        - **RSI (14-period):** Measures momentum
        - **MACD (12,26,9):** Trend indicator
        - **SMA (20-period):** Trend filter
        """)

    st.divider()

    # Rate limit info
    st.info("⏱️ Free tier: 25 requests/day\n\n~12s delay between calls")

# Main header
st.markdown('<div class="main-header">📈 TradeSmart PowerX Scanner</div>', unsafe_allow_html=True)

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs(["🔍 Single Stock Analysis", "🔬 Multi-Stock Scanner", "🏢 Company Data", "ℹ️ Info"])

# TAB 1: Single Stock Analysis
with tab1:
    st.header("Single Stock Analysis")

    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        symbol = st.text_input("Stock Symbol", value="AAPL", key="single_symbol").upper()

    with col2:
        direction = st.selectbox("Direction", ["Both", "Long", "Short"], key="single_direction")

    with col3:
        analyze_btn = st.button("🔍 Analyze", type="primary", use_container_width=True)

    if analyze_btn and symbol:
        st.divider()

        # Show loading message
        with st.spinner(f"Analyzing {symbol}... This may take ~45 seconds due to API rate limits..."):
            try:
                strategy = PowerXStrategy(st.session_state.api_key, rate_limit_delay=12)

                direction_lower = direction.lower()

                # Analyze based on direction
                if direction_lower in ['long', 'both']:
                    st.subheader(f"📊 LONG Signal Analysis for {symbol}")
                    long_signal = strategy.check_powerx_long_signal(symbol)

                    if long_signal.get('error'):
                        st.error(f"❌ Error: {long_signal['error']}")
                    else:
                        if long_signal['signal']:
                            st.success("✅ **LONG SIGNAL FOUND!**")
                        else:
                            st.warning("⚠️ No LONG signal")

                        # Display metrics
                        col1, col2, col3, col4 = st.columns(4)

                        with col1:
                            st.metric("Price", f"${long_signal['price']:.2f}")

                        with col2:
                            rsi_delta = "✅" if long_signal['rsi_condition'] else "❌"
                            st.metric("RSI", f"{long_signal['rsi']:.2f}", delta=rsi_delta)

                        with col3:
                            macd_delta = "✅" if long_signal['macd_condition'] else "❌"
                            st.metric("MACD", f"{long_signal['macd']:.4f}", delta=macd_delta)

                        with col4:
                            trend_delta = "✅" if long_signal['trend_condition'] else "❌"
                            st.metric("SMA(20)", f"${long_signal['sma_20']:.2f}", delta=trend_delta)

                        # Detailed analysis
                        with st.expander("📋 Detailed Analysis"):
                            st.write(f"**RSI Condition:** {long_signal['rsi']:.2f} (need 50-70) - {'✅ Pass' if long_signal['rsi_condition'] else '❌ Fail'}")
                            st.write(f"**MACD Condition:** {long_signal['macd']:.4f} vs Signal {long_signal['macd_signal']:.4f} - {'✅ Pass' if long_signal['macd_condition'] else '❌ Fail'}")
                            st.write(f"**Trend Condition:** Price ${long_signal['price']:.2f} vs SMA ${long_signal['sma_20']:.2f} - {'✅ Pass' if long_signal['trend_condition'] else '❌ Fail'}")
                            st.write(f"**Timestamp:** {long_signal['timestamp']}")

                if direction_lower in ['short', 'both']:
                    if direction_lower == 'both':
                        st.divider()

                    st.subheader(f"📉 SHORT Signal Analysis for {symbol}")
                    short_signal = strategy.check_powerx_short_signal(symbol)

                    if short_signal.get('error'):
                        st.error(f"❌ Error: {short_signal['error']}")
                    else:
                        if short_signal['signal']:
                            st.success("✅ **SHORT SIGNAL FOUND!**")
                        else:
                            st.warning("⚠️ No SHORT signal")

                        # Display metrics
                        col1, col2, col3, col4 = st.columns(4)

                        with col1:
                            st.metric("Price", f"${short_signal['price']:.2f}")

                        with col2:
                            rsi_delta = "✅" if short_signal['rsi_condition'] else "❌"
                            st.metric("RSI", f"{short_signal['rsi']:.2f}", delta=rsi_delta)

                        with col3:
                            macd_delta = "✅" if short_signal['macd_condition'] else "❌"
                            st.metric("MACD", f"{short_signal['macd']:.4f}", delta=macd_delta)

                        with col4:
                            trend_delta = "✅" if short_signal['trend_condition'] else "❌"
                            st.metric("SMA(20)", f"${short_signal['sma_20']:.2f}", delta=trend_delta)

                        # Detailed analysis
                        with st.expander("📋 Detailed Analysis"):
                            st.write(f"**RSI Condition:** {short_signal['rsi']:.2f} (need 30-50) - {'✅ Pass' if short_signal['rsi_condition'] else '❌ Fail'}")
                            st.write(f"**MACD Condition:** {short_signal['macd']:.4f} vs Signal {short_signal['macd_signal']:.4f} - {'✅ Pass' if short_signal['macd_condition'] else '❌ Fail'}")
                            st.write(f"**Trend Condition:** Price ${short_signal['price']:.2f} vs SMA ${short_signal['sma_20']:.2f} - {'✅ Pass' if short_signal['trend_condition'] else '❌ Fail'}")
                            st.write(f"**Timestamp:** {short_signal['timestamp']}")

            except Exception as e:
                st.error(f"❌ Error during analysis: {str(e)}")

# TAB 2: Multi-Stock Scanner
with tab2:
    st.header("Multi-Stock Scanner")

    col1, col2 = st.columns([3, 1])

    with col1:
        symbols_input = st.text_input(
            "Stock Symbols (comma-separated)",
            value="AAPL,MSFT,GOOGL,TSLA,AMZN",
            key="scanner_symbols"
        )

    with col2:
        scanner_direction = st.selectbox("Direction", ["Both", "Long", "Short"], key="scanner_direction")

    scan_btn = st.button("🔬 Scan Stocks", type="primary", use_container_width=True)

    if scan_btn and symbols_input:
        symbols = [s.strip().upper() for s in symbols_input.split(',')]

        st.divider()
        st.info(f"🔍 Scanning {len(symbols)} stocks... This will take several minutes due to API rate limits.")

        # Progress bar
        progress_bar = st.progress(0)
        status_text = st.empty()

        try:
            scanner = PowerXScanner(st.session_state.api_key)
            scanner.strategy.rate_limit_delay = 12

            # Scan with progress updates
            results = []
            direction_lower = scanner_direction.lower()

            for i, symbol in enumerate(symbols):
                status_text.text(f"Scanning {symbol}... ({i+1}/{len(symbols)})")

                if direction_lower in ['long', 'both']:
                    long_signal = scanner.strategy.check_powerx_long_signal(symbol)
                    if long_signal.get('signal', False):
                        results.append(long_signal)

                if direction_lower in ['short', 'both']:
                    short_signal = scanner.strategy.check_powerx_short_signal(symbol)
                    if short_signal.get('signal', False):
                        results.append(short_signal)

                progress_bar.progress((i + 1) / len(symbols))

            status_text.text("✅ Scan complete!")

            # Display results
            st.divider()
            st.subheader(f"📊 Scan Results - {len(results)} signals found")

            if results:
                # Create DataFrame for table view
                df_data = []
                for result in results:
                    df_data.append({
                        'Symbol': result['symbol'],
                        'Direction': result['direction'],
                        'Price': f"${result['price']:.2f}",
                        'RSI': f"{result['rsi']:.2f}",
                        'MACD': f"{result['macd']:.4f}",
                        'SMA(20)': f"${result['sma_20']:.2f}",
                        'All Conditions': '✅' if result['signal'] else '❌'
                    })

                df = pd.DataFrame(df_data)
                st.dataframe(df, use_container_width=True)

                # Detailed view
                st.divider()
                for result in results:
                    with st.expander(f"📈 {result['symbol']} - {result['direction']} Signal"):
                        col1, col2, col3, col4 = st.columns(4)

                        with col1:
                            st.metric("Price", f"${result['price']:.2f}")
                        with col2:
                            st.metric("RSI", f"{result['rsi']:.2f}",
                                    delta="✅" if result['rsi_condition'] else "❌")
                        with col3:
                            st.metric("MACD", f"{result['macd']:.4f}",
                                    delta="✅" if result['macd_condition'] else "❌")
                        with col4:
                            st.metric("SMA(20)", f"${result['sma_20']:.2f}",
                                    delta="✅" if result['trend_condition'] else "❌")
            else:
                st.warning("⚠️ No PowerX setups found in the scanned symbols.")

        except Exception as e:
            st.error(f"❌ Error during scan: {str(e)}")

# TAB 3: Company Data
with tab3:
    st.header("Company Fundamental Data & Rating")

    col1, col2 = st.columns([3, 1])

    with col1:
        company_symbol = st.text_input(
            "Stock Symbol",
            value="AAPL",
            key="company_symbol"
        ).upper()

    with col2:
        force_refresh = st.checkbox("Force Reload", value=False, key="force_refresh",
                                   help="Force refresh data from Alpha Vantage")

    # Cache status display
    if company_symbol:
        try:
            manager = CompanyDataManager(st.session_state.api_key)
            cache_status = manager.get_cache_status(company_symbol)

            with st.expander("📁 Cache Status", expanded=False):
                status_data = []
                for data_type, info in cache_status.items():
                    if info['exists']:
                        freshness = "✅ Fresh" if info['fresh'] else f"⚠️ Outdated ({info['age_days']} days)"
                        status_data.append({
                            'Data Type': data_type,
                            'Status': freshness,
                            'Last Updated': info['last_updated']
                        })
                    else:
                        status_data.append({
                            'Data Type': data_type,
                            'Status': '❌ Not Cached',
                            'Last Updated': 'Never'
                        })

                st.dataframe(pd.DataFrame(status_data), use_container_width=True, hide_index=True)
        except Exception as e:
            st.warning(f"Could not load cache status: {e}")

    # Load and Analyze button
    col1, col2 = st.columns([1, 4])
    with col1:
        load_btn = st.button("🔄 Load & Analyze", type="primary", use_container_width=True)

    if load_btn and company_symbol:
        st.divider()

        # Show loading message
        with st.spinner(f"Loading company data for {company_symbol}... This may take up to 2 minutes if data needs to be fetched."):
            try:
                manager = CompanyDataManager(st.session_state.api_key, cache_days=30)

                # Get all company data
                company_data = manager.get_all_company_data(company_symbol, force_refresh=force_refresh, delay=12)

                # Check if we got valid data
                has_data = any(v is not None for v in company_data.values())

                if not has_data:
                    st.error("❌ Failed to fetch company data. Please check the symbol and try again.")
                else:
                    st.success(f"✅ Company data loaded successfully for {company_symbol}!")

                    # Create rating
                    rating = CompanyRating(company_data)
                    rating_table = rating.generate_rating_table()
                    summary = rating.get_summary()

                    # Display summary score
                    st.subheader("📊 Rating Summary")
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.metric("Total Score", f"{summary['total_score']:.1f} / {summary['max_score']:.1f}")
                    with col2:
                        st.metric("Percentage", f"{summary['percentage']:.1f}%")
                    with col3:
                        # Simple rating interpretation
                        if summary['percentage'] >= 80:
                            rating_label = "🌟 Excellent"
                            color = "green"
                        elif summary['percentage'] >= 60:
                            rating_label = "✓ Good"
                            color = "blue"
                        elif summary['percentage'] >= 40:
                            rating_label = "○ Fair"
                            color = "orange"
                        else:
                            rating_label = "⚠ Poor"
                            color = "red"
                        st.metric("Rating", rating_label)

                    st.divider()

                    # Display detailed rating table
                    st.subheader("📋 Detailed Rating Table")
                    st.dataframe(rating_table, use_container_width=True, hide_index=True)

                    # Display score breakdown
                    st.divider()
                    st.subheader("🎯 Score Breakdown")

                    scores = summary['scores']
                    score_data = []
                    for key, value in scores.items():
                        label = key.replace('_', ' ').title()
                        status = "✅" if value >= 1.0 else "○" if value >= 0.5 else "❌"
                        score_data.append({
                            'Category': label,
                            'Score': f"{value:.1f}",
                            'Status': status
                        })

                    df_scores = pd.DataFrame(score_data)
                    st.dataframe(df_scores, use_container_width=True, hide_index=True)

                    # Raw data expandable sections
                    st.divider()
                    st.subheader("📄 Raw Company Data")

                    with st.expander("🏢 Company Overview"):
                        if company_data['overview']:
                            overview_df = pd.DataFrame([company_data['overview']]).T
                            overview_df.columns = ['Value']
                            st.dataframe(overview_df, use_container_width=True)
                        else:
                            st.warning("No overview data available")

                    with st.expander("💰 Income Statement"):
                        if company_data['income_statement'] and 'annualReports' in company_data['income_statement']:
                            st.write("**Annual Reports:**")
                            df_income = pd.DataFrame(company_data['income_statement']['annualReports'])
                            st.dataframe(df_income, use_container_width=True)
                        else:
                            st.warning("No income statement data available")

                    with st.expander("📊 Balance Sheet"):
                        if company_data['balance_sheet'] and 'annualReports' in company_data['balance_sheet']:
                            st.write("**Annual Reports:**")
                            df_balance = pd.DataFrame(company_data['balance_sheet']['annualReports'])
                            st.dataframe(df_balance, use_container_width=True)
                        else:
                            st.warning("No balance sheet data available")

                    with st.expander("💵 Cash Flow"):
                        if company_data['cash_flow'] and 'annualReports' in company_data['cash_flow']:
                            st.write("**Annual Reports:**")
                            df_cashflow = pd.DataFrame(company_data['cash_flow']['annualReports'])
                            st.dataframe(df_cashflow, use_container_width=True)
                        else:
                            st.warning("No cash flow data available")

                    with st.expander("📈 Earnings"):
                        if company_data['earnings'] and 'annualEarnings' in company_data['earnings']:
                            st.write("**Annual Earnings:**")
                            df_earnings = pd.DataFrame(company_data['earnings']['annualEarnings'])
                            st.dataframe(df_earnings, use_container_width=True)
                        else:
                            st.warning("No earnings data available")

                    with st.expander("💎 Dividends"):
                        if company_data['dividends']:
                            st.write("**Monthly Adjusted Data (includes dividends):**")
                            st.json(company_data['dividends'], expanded=False)
                        else:
                            st.warning("No dividend data available")

            except Exception as e:
                st.error(f"❌ Error loading company data: {str(e)}")
                import traceback
                with st.expander("🐛 Error Details"):
                    st.code(traceback.format_exc())

# TAB 4: Info
with tab4:
    st.header("ℹ️ Application Information")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📖 About")
        st.markdown("""
        **TradeSmart PowerX Scanner** is a trading strategy analysis tool that helps identify
        potential trading opportunities using the PowerX methodology.

        **Version:** 1.0
        **Framework:** Streamlit
        **Data Source:** Alpha Vantage API
        """)

        st.subheader("⚡ Features")
        st.markdown("""
        - Single stock PowerX analysis
        - Multi-stock scanner
        - Company fundamental data analysis
        - Automated company rating system
        - Real-time indicator calculations
        - RSI, MACD, and SMA analysis
        - Long and short signal detection
        - Local data caching to save API costs
        - Financial statements (Income, Balance, Cash Flow)
        - Earnings and dividend history
        """)

    with col2:
        st.subheader("⚠️ Disclaimer")
        st.warning("""
        This tool is for educational and informational purposes only.
        It does not constitute financial advice. Always do your own research
        and consult with a qualified financial advisor before making investment decisions.

        Trading involves risk and may not be suitable for all investors.
        """)

        st.subheader("🔗 Resources")
        st.markdown("""
        - [Alpha Vantage Documentation](https://www.alphavantage.co/documentation/)
        - [PowerX Strategy Guide](https://rockwelltrading.com/powerx-strategy/)
        """)

# Footer
st.divider()
st.markdown("""
    <div style='text-align: center; color: #666; padding: 1rem;'>
        TradeSmart PowerX Scanner | Powered by Alpha Vantage API | Built with Streamlit
    </div>
""", unsafe_allow_html=True)
