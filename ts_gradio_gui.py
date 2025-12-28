#!/usr/bin/env python3
"""
TradeSmart PowerX GUI - Gradio Version
Simple, clean interface for PowerX trading strategy
"""

import gradio as gr
from ts import PowerXStrategy, PowerXScanner
import pandas as pd

# Global API key
API_KEY = '4UDV1T91NJYW6MUP'


def format_signal_output(signal, direction):
    """Format signal data for display"""
    if signal.get('error'):
        return f"❌ Error: {signal['error']}"

    signal_status = "✅ SIGNAL FOUND!" if signal['signal'] else "⚠️ No signal"

    output = f"""
## {direction} Signal Analysis
### {signal_status}

**Price:** ${signal['price']:.2f}

**RSI:** {signal['rsi']:.2f} {'✅' if signal['rsi_condition'] else '❌'}
- Target: {f"50-70" if direction == "LONG" else "30-50"}

**MACD:** {signal['macd']:.4f} vs Signal: {signal['macd_signal']:.4f} {'✅' if signal['macd_condition'] else '❌'}
- Required: {f"MACD > Signal" if direction == "LONG" else "MACD < Signal"}

**SMA(20):** ${signal['sma_20']:.2f} {'✅' if signal['trend_condition'] else '❌'}
- Price position: {f"Above SMA" if signal['price'] > signal['sma_20'] else "Below SMA"}

**Timestamp:** {signal['timestamp']}

---
"""
    return output


def analyze_single_stock(symbol, direction, api_key):
    """Analyze a single stock for PowerX signals"""
    if not symbol:
        return "❌ Please enter a stock symbol"

    symbol = symbol.upper().strip()
    output = f"# Analysis for {symbol}\n\n"
    output += "⏳ Analyzing... This may take ~45 seconds due to API rate limits.\n\n"

    try:
        strategy = PowerXStrategy(api_key or API_KEY, rate_limit_delay=12)

        if direction in ['Long', 'Both']:
            long_signal = strategy.check_powerx_long_signal(symbol)
            output += format_signal_output(long_signal, 'LONG')

        if direction in ['Short', 'Both']:
            short_signal = strategy.check_powerx_short_signal(symbol)
            output += format_signal_output(short_signal, 'SHORT')

        return output

    except Exception as e:
        return f"❌ Error during analysis: {str(e)}"


def scan_multiple_stocks(symbols_input, direction, api_key):
    """Scan multiple stocks for PowerX signals"""
    if not symbols_input:
        return "❌ Please enter stock symbols", None

    symbols = [s.strip().upper() for s in symbols_input.split(',')]

    output = f"# Scanning {len(symbols)} stocks\n\n"
    output += "⏳ This may take several minutes due to API rate limits...\n\n"

    try:
        scanner = PowerXScanner(api_key or API_KEY)
        scanner.strategy.rate_limit_delay = 12

        results = []
        direction_lower = direction.lower()

        for i, symbol in enumerate(symbols):
            output += f"Scanning {symbol}... ({i+1}/{len(symbols)})\n"

            if direction_lower in ['long', 'both']:
                long_signal = scanner.strategy.check_powerx_long_signal(symbol)
                if long_signal.get('signal', False):
                    results.append(long_signal)

            if direction_lower in ['short', 'both']:
                short_signal = scanner.strategy.check_powerx_short_signal(symbol)
                if short_signal.get('signal', False):
                    results.append(short_signal)

        output += f"\n✅ Scan complete!\n\n"
        output += f"## Results: {len(results)} signals found\n\n"

        # Create results table
        if results:
            df_data = []
            for result in results:
                df_data.append({
                    'Symbol': result['symbol'],
                    'Direction': result['direction'],
                    'Price': f"${result['price']:.2f}",
                    'RSI': f"{result['rsi']:.2f}",
                    'MACD': f"{result['macd']:.4f}",
                    'Signal': f"{result['macd_signal']:.4f}",
                    'SMA(20)': f"${result['sma_20']:.2f}",
                    'Status': '✅ All Pass' if result['signal'] else '⚠️ Partial'
                })

            df = pd.DataFrame(df_data)

            # Detailed results
            for result in results:
                output += f"\n### {result['symbol']} - {result['direction']}\n"
                output += f"- **Price:** ${result['price']:.2f}\n"
                output += f"- **RSI:** {result['rsi']:.2f} {'✅' if result['rsi_condition'] else '❌'}\n"
                output += f"- **MACD:** {result['macd']:.4f} vs {result['macd_signal']:.4f} {'✅' if result['macd_condition'] else '❌'}\n"
                output += f"- **SMA(20):** ${result['sma_20']:.2f} {'✅' if result['trend_condition'] else '❌'}\n"
                output += "---\n"

            return output, df
        else:
            output += "⚠️ No PowerX setups found.\n"
            return output, None

    except Exception as e:
        return f"❌ Error during scan: {str(e)}", None


# Create Gradio interface
with gr.Blocks(title="TradeSmart PowerX Scanner", theme=gr.themes.Soft()) as demo:

    gr.Markdown("""
    # 📈 TradeSmart PowerX Scanner
    ### Identify trading opportunities using the PowerX strategy
    """)

    # Global API key setting
    with gr.Accordion("⚙️ Settings", open=False):
        api_key_input = gr.Textbox(
            label="Alpha Vantage API Key",
            value=API_KEY,
            type="password",
            info="Enter your API key (optional - will use default if empty)"
        )

    # PowerX Strategy Info
    with gr.Accordion("📚 About PowerX Strategy", open=False):
        gr.Markdown("""
        ### PowerX Trading Strategy

        The PowerX strategy identifies momentum-based trading opportunities using three key indicators:

        **LONG SIGNALS:**
        - ✅ RSI between 50-70 (momentum without overbought)
        - ✅ MACD above signal line (bullish momentum)
        - ✅ Price above 20-period SMA (uptrend confirmation)

        **SHORT SIGNALS:**
        - ✅ RSI between 30-50 (momentum without oversold)
        - ✅ MACD below signal line (bearish momentum)
        - ✅ Price below 20-period SMA (downtrend confirmation)

        **Key Components:**
        - **RSI (14-period):** Relative Strength Index - measures momentum
        - **MACD (12,26,9):** Moving Average Convergence Divergence - trend and momentum
        - **SMA (20-period):** Simple Moving Average - trend filter

        **Risk Management:**
        Always use stop losses, proper position sizing, and follow your trading plan.
        """)

    with gr.Tabs():
        # Tab 1: Single Stock Analysis
        with gr.Tab("🔍 Single Stock Analysis"):
            gr.Markdown("### Analyze a single stock for PowerX signals")

            with gr.Row():
                single_symbol = gr.Textbox(
                    label="Stock Symbol",
                    value="AAPL",
                    placeholder="Enter symbol (e.g., AAPL)",
                    scale=2
                )
                single_direction = gr.Radio(
                    choices=["Long", "Short", "Both"],
                    value="Both",
                    label="Direction",
                    scale=1
                )

            single_analyze_btn = gr.Button("🔍 Analyze", variant="primary", size="lg")

            single_output = gr.Markdown(label="Analysis Results")

            single_analyze_btn.click(
                fn=analyze_single_stock,
                inputs=[single_symbol, single_direction, api_key_input],
                outputs=single_output
            )

        # Tab 2: Multi-Stock Scanner
        with gr.Tab("🔬 Multi-Stock Scanner"):
            gr.Markdown("### Scan multiple stocks for PowerX setups")

            with gr.Row():
                scanner_symbols = gr.Textbox(
                    label="Stock Symbols (comma-separated)",
                    value="AAPL,MSFT,GOOGL,TSLA,AMZN",
                    placeholder="Enter symbols separated by commas",
                    scale=3
                )
                scanner_direction = gr.Radio(
                    choices=["Long", "Short", "Both"],
                    value="Both",
                    label="Direction",
                    scale=1
                )

            scanner_scan_btn = gr.Button("🔬 Scan Stocks", variant="primary", size="lg")

            scanner_output = gr.Markdown(label="Scan Results")
            scanner_table = gr.Dataframe(label="Results Table", wrap=True)

            scanner_scan_btn.click(
                fn=scan_multiple_stocks,
                inputs=[scanner_symbols, scanner_direction, api_key_input],
                outputs=[scanner_output, scanner_table]
            )

        # Tab 3: Info
        with gr.Tab("ℹ️ Information"):
            gr.Markdown("""
            ## About TradeSmart PowerX Scanner

            **Version:** 1.0
            **Framework:** Gradio
            **Data Source:** Alpha Vantage API

            ### Features
            - ✅ Single stock analysis
            - ✅ Multi-stock scanner
            - ✅ Real-time indicator calculations
            - ✅ RSI, MACD, and SMA analysis
            - ✅ Long and short signal detection

            ### API Rate Limits
            - **Free Tier:** 25 requests per day
            - **Rate Limit:** ~1 request per second
            - **Delay:** 12 seconds between calls (built-in)

            ### Disclaimer
            ⚠️ **Important:** This tool is for educational and informational purposes only.
            It does not constitute financial advice. Always do your own research and consult
            with a qualified financial advisor before making investment decisions.

            Trading involves risk and may not be suitable for all investors.

            ### Resources
            - [Alpha Vantage Documentation](https://www.alphavantage.co/documentation/)
            - [PowerX Strategy Guide](https://rockwelltrading.com/powerx-strategy/)
            """)

    gr.Markdown("""
    ---
    <div style='text-align: center; color: #666;'>
        TradeSmart PowerX Scanner | Powered by Alpha Vantage API | Built with Gradio
    </div>
    """)


if __name__ == "__main__":
    demo.launch(share=False, server_name="127.0.0.1", server_port=7860)
