#!/usr/bin/env python
"""
TradeSmart PowerX GUI
GUI application for PowerX trading strategy scanner
"""

import wx
import wx.grid as gridlib
from ts import PowerXStrategy, PowerXScanner
import threading


class PowerXFrame(wx.Frame):
    """
    Main frame for PowerX trading strategy application
    """

    def __init__(self, *args, **kw):
        super(PowerXFrame, self).__init__(*args, **kw)

        # API Key (in production, should be stored securely)
        self.api_key = '4UDV1T91NJYW6MUP'
        self.scanner = PowerXScanner(self.api_key)
        self.strategy = PowerXStrategy(self.api_key)

        # Initialize UI
        self.init_ui()

        # Create status bar
        self.CreateStatusBar()
        self.SetStatusText("Ready")

    def init_ui(self):
        """Initialize the user interface"""
        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        # Title
        title = wx.StaticText(panel, label="TradeSmart PowerX Scanner")
        title_font = title.GetFont()
        title_font.PointSize = 16
        title_font = title_font.Bold()
        title.SetFont(title_font)
        main_sizer.Add(title, 0, wx.ALL | wx.CENTER, 10)

        # Create notebook for tabs
        notebook = wx.Notebook(panel)

        # Tab 1: Single Stock Analysis
        self.single_panel = self.create_single_stock_panel(notebook)
        notebook.AddPage(self.single_panel, "Single Stock")

        # Tab 2: Multi-Stock Scanner
        self.scanner_panel = self.create_scanner_panel(notebook)
        notebook.AddPage(self.scanner_panel, "Scanner")

        main_sizer.Add(notebook, 1, wx.EXPAND | wx.ALL, 5)

        panel.SetSizer(main_sizer)

        # Create menu bar
        self.make_menu_bar()

    def create_single_stock_panel(self, parent):
        """Create panel for single stock analysis"""
        panel = wx.Panel(parent)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Input section
        input_box = wx.StaticBox(panel, label="Stock Symbol")
        input_sizer = wx.StaticBoxSizer(input_box, wx.HORIZONTAL)

        self.symbol_input = wx.TextCtrl(panel, value="AAPL")
        input_sizer.Add(wx.StaticText(panel, label="Symbol:"), 0, wx.ALL | wx.CENTER, 5)
        input_sizer.Add(self.symbol_input, 1, wx.ALL | wx.EXPAND, 5)

        # Direction selection
        self.direction_choice = wx.Choice(panel, choices=["Long", "Short", "Both"])
        self.direction_choice.SetSelection(2)  # Default to "Both"
        input_sizer.Add(wx.StaticText(panel, label="Direction:"), 0, wx.ALL | wx.CENTER, 5)
        input_sizer.Add(self.direction_choice, 0, wx.ALL, 5)

        # Analyze button
        analyze_btn = wx.Button(panel, label="Analyze")
        analyze_btn.Bind(wx.EVT_BUTTON, self.on_analyze_single)
        input_sizer.Add(analyze_btn, 0, wx.ALL, 5)

        sizer.Add(input_sizer, 0, wx.ALL | wx.EXPAND, 5)

        # Results section
        results_box = wx.StaticBox(panel, label="Analysis Results")
        results_sizer = wx.StaticBoxSizer(results_box, wx.VERTICAL)

        self.single_results_text = wx.TextCtrl(
            panel,
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_WORDWRAP,
            size=(600, 400)
        )
        results_sizer.Add(self.single_results_text, 1, wx.ALL | wx.EXPAND, 5)

        sizer.Add(results_sizer, 1, wx.ALL | wx.EXPAND, 5)

        panel.SetSizer(sizer)
        return panel

    def create_scanner_panel(self, parent):
        """Create panel for multi-stock scanner"""
        panel = wx.Panel(parent)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Input section
        input_box = wx.StaticBox(panel, label="Scanner Settings")
        input_sizer = wx.StaticBoxSizer(input_box, wx.VERTICAL)

        # Symbol input
        symbol_row = wx.BoxSizer(wx.HORIZONTAL)
        symbol_row.Add(wx.StaticText(panel, label="Symbols (comma-separated):"), 0, wx.ALL | wx.CENTER, 5)
        self.scanner_symbols_input = wx.TextCtrl(panel, value="AAPL,MSFT,GOOGL,TSLA,AMZN", size=(400, -1))
        symbol_row.Add(self.scanner_symbols_input, 1, wx.ALL | wx.EXPAND, 5)
        input_sizer.Add(symbol_row, 0, wx.ALL | wx.EXPAND, 5)

        # Direction and scan button
        control_row = wx.BoxSizer(wx.HORIZONTAL)
        control_row.Add(wx.StaticText(panel, label="Direction:"), 0, wx.ALL | wx.CENTER, 5)
        self.scanner_direction_choice = wx.Choice(panel, choices=["Long", "Short", "Both"])
        self.scanner_direction_choice.SetSelection(2)  # Default to "Both"
        control_row.Add(self.scanner_direction_choice, 0, wx.ALL, 5)

        scan_btn = wx.Button(panel, label="Scan Stocks")
        scan_btn.Bind(wx.EVT_BUTTON, self.on_scan_stocks)
        control_row.Add(scan_btn, 0, wx.ALL | wx.LEFT, 20)

        input_sizer.Add(control_row, 0, wx.ALL, 5)

        sizer.Add(input_sizer, 0, wx.ALL | wx.EXPAND, 5)

        # Results section
        results_box = wx.StaticBox(panel, label="Scan Results")
        results_sizer = wx.StaticBoxSizer(results_box, wx.VERTICAL)

        self.scanner_results_text = wx.TextCtrl(
            panel,
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_WORDWRAP,
            size=(600, 400)
        )
        results_sizer.Add(self.scanner_results_text, 1, wx.ALL | wx.EXPAND, 5)

        sizer.Add(results_sizer, 1, wx.ALL | wx.EXPAND, 5)

        panel.SetSizer(sizer)
        return panel

    def make_menu_bar(self):
        """Create the menu bar"""
        file_menu = wx.Menu()
        exit_item = file_menu.Append(wx.ID_EXIT, "E&xit\tCtrl-Q", "Exit the application")

        settings_menu = wx.Menu()
        api_key_item = settings_menu.Append(wx.ID_ANY, "&API Key...\tCtrl-K", "Set Alpha Vantage API Key")

        help_menu = wx.Menu()
        about_item = help_menu.Append(wx.ID_ABOUT, "&About", "About TradeSmart PowerX")
        strategy_help = help_menu.Append(wx.ID_ANY, "&PowerX Strategy", "Learn about PowerX strategy")

        menu_bar = wx.MenuBar()
        menu_bar.Append(file_menu, "&File")
        menu_bar.Append(settings_menu, "&Settings")
        menu_bar.Append(help_menu, "&Help")

        self.SetMenuBar(menu_bar)

        # Bind menu events
        self.Bind(wx.EVT_MENU, self.on_exit, exit_item)
        self.Bind(wx.EVT_MENU, self.on_about, about_item)
        self.Bind(wx.EVT_MENU, self.on_strategy_help, strategy_help)
        self.Bind(wx.EVT_MENU, self.on_api_key_settings, api_key_item)

    def on_analyze_single(self, event):
        """Handle single stock analysis"""
        symbol = self.symbol_input.GetValue().strip().upper()
        if not symbol:
            wx.MessageBox("Please enter a stock symbol", "Error", wx.OK | wx.ICON_ERROR)
            return

        direction = self.direction_choice.GetStringSelection().lower()

        self.SetStatusText(f"Analyzing {symbol}...")
        self.single_results_text.SetValue("Analyzing... Please wait.\n\nNote: API calls may take a few seconds per indicator.")

        # Run analysis in thread to prevent GUI freeze
        thread = threading.Thread(target=self.analyze_single_threaded, args=(symbol, direction))
        thread.start()

    def analyze_single_threaded(self, symbol, direction):
        """Run single stock analysis in separate thread"""
        try:
            results = []

            if direction in ['long', 'both']:
                long_signal = self.strategy.check_powerx_long_signal(symbol)
                results.append(self.format_signal_result(long_signal, 'LONG'))

            if direction in ['short', 'both']:
                short_signal = self.strategy.check_powerx_short_signal(symbol)
                results.append(self.format_signal_result(short_signal, 'SHORT'))

            output = f"Analysis Results for {symbol}\n"
            output += "=" * 60 + "\n\n"
            output += "\n".join(results)

            wx.CallAfter(self.update_single_results, output)
            wx.CallAfter(self.SetStatusText, "Analysis complete")

        except Exception as e:
            wx.CallAfter(self.update_single_results, f"Error: {str(e)}")
            wx.CallAfter(self.SetStatusText, "Analysis failed")

    def format_signal_result(self, signal, direction):
        """Format signal result for display"""
        if signal.get('error'):
            return f"{direction} Signal: Error - {signal['error']}\n"

        result = f"{direction} Signal: {'✓ FOUND' if signal['signal'] else '✗ Not Found'}\n"
        result += f"  Price: ${signal['price']:.2f}\n"
        result += f"  RSI: {signal['rsi']:.2f} {'✓' if signal['rsi_condition'] else '✗'}\n"
        result += f"  MACD: {signal['macd']:.4f} vs Signal: {signal['macd_signal']:.4f} {'✓' if signal['macd_condition'] else '✗'}\n"
        result += f"  SMA(20): ${signal['sma_20']:.2f} {'✓' if signal['trend_condition'] else '✗'}\n"
        result += f"  Timestamp: {signal['timestamp']}\n"

        return result

    def update_single_results(self, text):
        """Update single stock results text (called from thread)"""
        self.single_results_text.SetValue(text)

    def on_scan_stocks(self, event):
        """Handle multi-stock scanner"""
        symbols_text = self.scanner_symbols_input.GetValue().strip()
        if not symbols_text:
            wx.MessageBox("Please enter stock symbols", "Error", wx.OK | wx.ICON_ERROR)
            return

        symbols = [s.strip().upper() for s in symbols_text.split(',')]
        direction = self.scanner_direction_choice.GetStringSelection().lower()

        self.SetStatusText(f"Scanning {len(symbols)} stocks...")
        self.scanner_results_text.SetValue(f"Scanning {len(symbols)} stocks... Please wait.\n\nNote: This may take several minutes due to API rate limits.")

        # Run scanner in thread
        thread = threading.Thread(target=self.scan_stocks_threaded, args=(symbols, direction))
        thread.start()

    def scan_stocks_threaded(self, symbols, direction):
        """Run stock scanner in separate thread"""
        try:
            results = self.scanner.scan_symbols(symbols, direction=direction)
            summary = self.scanner.get_results_summary()

            wx.CallAfter(self.update_scanner_results, summary)
            wx.CallAfter(self.SetStatusText, f"Scan complete - {len(results)} signals found")

        except Exception as e:
            wx.CallAfter(self.update_scanner_results, f"Error: {str(e)}")
            wx.CallAfter(self.SetStatusText, "Scan failed")

    def update_scanner_results(self, text):
        """Update scanner results text (called from thread)"""
        self.scanner_results_text.SetValue(text)

    def on_exit(self, event):
        """Handle exit"""
        self.Close(True)

    def on_about(self, event):
        """Display about dialog"""
        info = wx.adv.AboutDialogInfo()
        info.SetName("TradeSmart PowerX")
        info.SetVersion("1.0")
        info.SetDescription(
            "PowerX Trading Strategy Scanner\n\n"
            "Analyzes stocks using RSI, MACD, and Moving Averages\n"
            "to identify potential trading setups."
        )
        info.SetWebSite("https://www.alphavantage.co")
        info.AddDeveloper("TradeSmart Team")
        wx.adv.AboutBox(info)

    def on_strategy_help(self, event):
        """Display PowerX strategy help"""
        help_text = """PowerX Trading Strategy

The PowerX strategy identifies momentum-based trading opportunities using:

LONG SIGNALS:
• RSI between 50-70 (momentum without overbought)
• MACD above signal line (bullish momentum)
• Price above 20-period SMA (uptrend confirmation)

SHORT SIGNALS:
• RSI between 30-50 (momentum without oversold)
• MACD below signal line (bearish momentum)
• Price below 20-period SMA (downtrend confirmation)

KEY COMPONENTS:
• RSI (14-period): Measures momentum
• MACD (12,26,9): Trend and momentum indicator
• SMA (20-period): Trend filter

RISK MANAGEMENT:
• Always use stop losses
• Position size appropriately
• Follow your trading plan
"""
        wx.MessageBox(help_text, "PowerX Strategy Guide", wx.OK | wx.ICON_INFORMATION)

    def on_api_key_settings(self, event):
        """Handle API key settings"""
        dlg = wx.TextEntryDialog(
            self,
            "Enter your Alpha Vantage API Key:",
            "API Key Settings",
            self.api_key
        )

        if dlg.ShowModal() == wx.ID_OK:
            new_key = dlg.GetValue().strip()
            if new_key:
                self.api_key = new_key
                self.scanner = PowerXScanner(self.api_key)
                self.strategy = PowerXStrategy(self.api_key)
                wx.MessageBox("API Key updated successfully", "Success", wx.OK | wx.ICON_INFORMATION)

        dlg.Destroy()


if __name__ == '__main__':
    app = wx.App()
    frame = PowerXFrame(None, title='TradeSmart PowerX Scanner', size=(800, 700))
    frame.Show()
    app.MainLoop()
