#!/usr/bin/env python3
"""
TradeSmart PowerX GUI - PyQt6 Version
Professional desktop interface for PowerX trading strategy
"""

import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QLineEdit, QPushButton, QTextEdit, QComboBox,
    QGroupBox, QMessageBox, QProgressBar, QMenuBar, QMenu, QInputDialog,
    QSplitter
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QAction, QIcon
from ts import PowerXStrategy, PowerXScanner


class AnalysisWorker(QThread):
    """Worker thread for running analysis without blocking UI"""
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, strategy, symbol, direction):
        super().__init__()
        self.strategy = strategy
        self.symbol = symbol
        self.direction = direction

    def run(self):
        try:
            results = []

            if self.direction in ['long', 'both']:
                long_signal = self.strategy.check_powerx_long_signal(self.symbol)
                results.append(self.format_signal(long_signal, 'LONG'))

            if self.direction in ['short', 'both']:
                short_signal = self.strategy.check_powerx_short_signal(self.symbol)
                results.append(self.format_signal(short_signal, 'SHORT'))

            output = f"Analysis Results for {self.symbol}\n"
            output += "=" * 80 + "\n\n"
            output += "\n".join(results)

            self.finished.emit(output)

        except Exception as e:
            self.error.emit(str(e))

    def format_signal(self, signal, direction):
        """Format signal for display"""
        if signal.get('error'):
            return f"{direction} Signal: Error - {signal['error']}\n"

        result = f"{direction} Signal: {'✓ FOUND' if signal['signal'] else '✗ Not Found'}\n"
        result += f"  Price: ${signal['price']:.2f}\n"
        result += f"  RSI: {signal['rsi']:.2f} {'✓' if signal['rsi_condition'] else '✗'}\n"
        result += f"  MACD: {signal['macd']:.4f} vs Signal: {signal['macd_signal']:.4f} {'✓' if signal['macd_condition'] else '✗'}\n"
        result += f"  SMA(20): ${signal['sma_20']:.2f} {'✓' if signal['trend_condition'] else '✗'}\n"
        result += f"  Timestamp: {signal['timestamp']}\n"

        return result


class ScannerWorker(QThread):
    """Worker thread for scanning multiple stocks"""
    finished = pyqtSignal(str)
    error = pyqtSignal(str)
    progress = pyqtSignal(int, str)

    def __init__(self, scanner, symbols, direction):
        super().__init__()
        self.scanner = scanner
        self.symbols = symbols
        self.direction = direction

    def run(self):
        try:
            results = []

            for i, symbol in enumerate(self.symbols):
                self.progress.emit(int((i / len(self.symbols)) * 100), f"Scanning {symbol}...")

                if self.direction in ['long', 'both']:
                    long_signal = self.scanner.strategy.check_powerx_long_signal(symbol)
                    if long_signal.get('signal', False):
                        results.append(long_signal)

                if self.direction in ['short', 'both']:
                    short_signal = self.scanner.strategy.check_powerx_short_signal(symbol)
                    if short_signal.get('signal', False):
                        results.append(short_signal)

            self.progress.emit(100, "Scan complete!")

            # Format results
            output = f"Scan Results - {len(results)} signals found\n"
            output += "=" * 80 + "\n\n"

            if results:
                for result in results:
                    output += f"Symbol: {result['symbol']} - {result['direction']}\n"
                    output += f"  Price: ${result['price']:.2f}\n"
                    output += f"  RSI: {result['rsi']:.2f} {'✓' if result['rsi_condition'] else '✗'}\n"
                    output += f"  MACD: {result['macd']:.4f} vs Signal: {result['macd_signal']:.4f} {'✓' if result['macd_condition'] else '✗'}\n"
                    output += f"  SMA(20): ${result['sma_20']:.2f} {'✓' if result['trend_condition'] else '✗'}\n"
                    output += f"  Timestamp: {result['timestamp']}\n"
                    output += "-" * 80 + "\n"
            else:
                output += "No PowerX setups found.\n"

            self.finished.emit(output)

        except Exception as e:
            self.error.emit(str(e))


class PowerXMainWindow(QMainWindow):
    """Main window for PowerX application"""

    def __init__(self):
        super().__init__()

        # API Key
        self.api_key = '4UDV1T91NJYW6MUP'
        self.strategy = PowerXStrategy(self.api_key, rate_limit_delay=12)
        self.scanner = PowerXScanner(self.api_key)
        self.scanner.strategy.rate_limit_delay = 12

        # Workers
        self.analysis_worker = None
        self.scanner_worker = None

        self.init_ui()

    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("TradeSmart PowerX Scanner")
        self.setGeometry(100, 100, 1000, 700)

        # Create menu bar
        self.create_menu_bar()

        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QVBoxLayout()

        # Title
        title = QLabel("TradeSmart PowerX Scanner")
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        # Create tabs
        tabs = QTabWidget()
        tabs.addTab(self.create_single_stock_tab(), "Single Stock")
        tabs.addTab(self.create_scanner_tab(), "Multi-Stock Scanner")
        tabs.addTab(self.create_info_tab(), "Information")

        main_layout.addWidget(tabs)

        # Status bar
        self.statusBar().showMessage("Ready")

        central_widget.setLayout(main_layout)

    def create_menu_bar(self):
        """Create the menu bar"""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("&File")

        exit_action = QAction("E&xit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Settings menu
        settings_menu = menubar.addMenu("&Settings")

        api_key_action = QAction("&API Key", self)
        api_key_action.setShortcut("Ctrl+K")
        api_key_action.triggered.connect(self.change_api_key)
        settings_menu.addAction(api_key_action)

        # Help menu
        help_menu = menubar.addMenu("&Help")

        about_action = QAction("&About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

        strategy_action = QAction("&PowerX Strategy", self)
        strategy_action.triggered.connect(self.show_strategy_help)
        help_menu.addAction(strategy_action)

    def create_single_stock_tab(self):
        """Create single stock analysis tab"""
        tab = QWidget()
        layout = QVBoxLayout()

        # Input group
        input_group = QGroupBox("Stock Symbol")
        input_layout = QHBoxLayout()

        input_layout.addWidget(QLabel("Symbol:"))
        self.symbol_input = QLineEdit("AAPL")
        input_layout.addWidget(self.symbol_input)

        input_layout.addWidget(QLabel("Direction:"))
        self.direction_combo = QComboBox()
        self.direction_combo.addItems(["Both", "Long", "Short"])
        input_layout.addWidget(self.direction_combo)

        self.analyze_btn = QPushButton("Analyze")
        self.analyze_btn.clicked.connect(self.analyze_single_stock)
        input_layout.addWidget(self.analyze_btn)

        input_group.setLayout(input_layout)
        layout.addWidget(input_group)

        # Results group
        results_group = QGroupBox("Analysis Results")
        results_layout = QVBoxLayout()

        self.single_results = QTextEdit()
        self.single_results.setReadOnly(True)
        self.single_results.setFont(QFont("Courier", 10))
        results_layout.addWidget(self.single_results)

        results_group.setLayout(results_layout)
        layout.addWidget(results_group)

        tab.setLayout(layout)
        return tab

    def create_scanner_tab(self):
        """Create multi-stock scanner tab"""
        tab = QWidget()
        layout = QVBoxLayout()

        # Input group
        input_group = QGroupBox("Scanner Settings")
        input_layout = QVBoxLayout()

        # Symbols input
        symbol_row = QHBoxLayout()
        symbol_row.addWidget(QLabel("Symbols (comma-separated):"))
        self.scanner_symbols_input = QLineEdit("AAPL,MSFT,GOOGL,TSLA,AMZN")
        symbol_row.addWidget(self.scanner_symbols_input)
        input_layout.addLayout(symbol_row)

        # Direction and button
        control_row = QHBoxLayout()
        control_row.addWidget(QLabel("Direction:"))
        self.scanner_direction_combo = QComboBox()
        self.scanner_direction_combo.addItems(["Both", "Long", "Short"])
        control_row.addWidget(self.scanner_direction_combo)

        self.scan_btn = QPushButton("Scan Stocks")
        self.scan_btn.clicked.connect(self.scan_stocks)
        control_row.addWidget(self.scan_btn)
        control_row.addStretch()

        input_layout.addLayout(control_row)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        input_layout.addWidget(self.progress_bar)

        input_group.setLayout(input_layout)
        layout.addWidget(input_group)

        # Results group
        results_group = QGroupBox("Scan Results")
        results_layout = QVBoxLayout()

        self.scanner_results = QTextEdit()
        self.scanner_results.setReadOnly(True)
        self.scanner_results.setFont(QFont("Courier", 10))
        results_layout.addWidget(self.scanner_results)

        results_group.setLayout(results_layout)
        layout.addWidget(results_group)

        tab.setLayout(layout)
        return tab

    def create_info_tab(self):
        """Create information tab"""
        tab = QWidget()
        layout = QVBoxLayout()

        info_text = QTextEdit()
        info_text.setReadOnly(True)
        info_text.setHtml("""
        <h2>TradeSmart PowerX Scanner</h2>
        <h3>Version 1.0 - PyQt6</h3>

        <h3>About</h3>
        <p>PowerX Trading Strategy Scanner helps identify potential trading opportunities
        using RSI, MACD, and Moving Averages.</p>

        <h3>PowerX Strategy</h3>

        <h4>LONG SIGNALS:</h4>
        <ul>
            <li>RSI between 50-70 (momentum without overbought)</li>
            <li>MACD above signal line (bullish momentum)</li>
            <li>Price above 20-period SMA (uptrend)</li>
        </ul>

        <h4>SHORT SIGNALS:</h4>
        <ul>
            <li>RSI between 30-50 (momentum without oversold)</li>
            <li>MACD below signal line (bearish momentum)</li>
            <li>Price below 20-period SMA (downtrend)</li>
        </ul>

        <h3>Key Components</h3>
        <ul>
            <li><b>RSI (14-period):</b> Measures momentum</li>
            <li><b>MACD (12,26,9):</b> Trend and momentum indicator</li>
            <li><b>SMA (20-period):</b> Trend filter</li>
        </ul>

        <h3>API Rate Limits</h3>
        <p><b>Free Tier:</b> 25 requests per day<br>
        <b>Rate Limit:</b> 1 request per second<br>
        <b>Built-in Delay:</b> 12 seconds between calls</p>

        <h3>Disclaimer</h3>
        <p style="color: red;"><b>⚠️ Important:</b> This tool is for educational purposes only.
        It does not constitute financial advice. Always do your own research and consult
        with a qualified financial advisor before making investment decisions.</p>

        <h3>Resources</h3>
        <p>
        <a href="https://www.alphavantage.co/documentation/">Alpha Vantage Documentation</a><br>
        <a href="https://rockwelltrading.com/powerx-strategy/">PowerX Strategy Guide</a>
        </p>
        """)

        layout.addWidget(info_text)
        tab.setLayout(layout)
        return tab

    def analyze_single_stock(self):
        """Analyze single stock"""
        symbol = self.symbol_input.text().strip().upper()
        if not symbol:
            QMessageBox.warning(self, "Error", "Please enter a stock symbol")
            return

        direction = self.direction_combo.currentText().lower()

        self.statusBar().showMessage(f"Analyzing {symbol}...")
        self.single_results.setText("Analyzing... Please wait.\n\nNote: This may take ~45 seconds due to API rate limits.")
        self.analyze_btn.setEnabled(False)

        # Create and start worker
        self.analysis_worker = AnalysisWorker(self.strategy, symbol, direction)
        self.analysis_worker.finished.connect(self.on_analysis_finished)
        self.analysis_worker.error.connect(self.on_analysis_error)
        self.analysis_worker.start()

    def on_analysis_finished(self, result):
        """Handle analysis completion"""
        self.single_results.setText(result)
        self.statusBar().showMessage("Analysis complete")
        self.analyze_btn.setEnabled(True)

    def on_analysis_error(self, error):
        """Handle analysis error"""
        self.single_results.setText(f"Error: {error}")
        self.statusBar().showMessage("Analysis failed")
        self.analyze_btn.setEnabled(True)
        QMessageBox.critical(self, "Error", f"Analysis failed: {error}")

    def scan_stocks(self):
        """Scan multiple stocks"""
        symbols_text = self.scanner_symbols_input.text().strip()
        if not symbols_text:
            QMessageBox.warning(self, "Error", "Please enter stock symbols")
            return

        symbols = [s.strip().upper() for s in symbols_text.split(',')]
        direction = self.scanner_direction_combo.currentText().lower()

        self.statusBar().showMessage(f"Scanning {len(symbols)} stocks...")
        self.scanner_results.setText(f"Scanning {len(symbols)} stocks... Please wait.\n\nNote: This may take several minutes.")
        self.scan_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)

        # Create and start worker
        self.scanner_worker = ScannerWorker(self.scanner, symbols, direction)
        self.scanner_worker.finished.connect(self.on_scan_finished)
        self.scanner_worker.error.connect(self.on_scan_error)
        self.scanner_worker.progress.connect(self.on_scan_progress)
        self.scanner_worker.start()

    def on_scan_progress(self, value, message):
        """Handle scan progress update"""
        self.progress_bar.setValue(value)
        self.statusBar().showMessage(message)

    def on_scan_finished(self, result):
        """Handle scan completion"""
        self.scanner_results.setText(result)
        self.statusBar().showMessage("Scan complete")
        self.scan_btn.setEnabled(True)
        self.progress_bar.setVisible(False)

    def on_scan_error(self, error):
        """Handle scan error"""
        self.scanner_results.setText(f"Error: {error}")
        self.statusBar().showMessage("Scan failed")
        self.scan_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        QMessageBox.critical(self, "Error", f"Scan failed: {error}")

    def change_api_key(self):
        """Change API key"""
        new_key, ok = QInputDialog.getText(
            self,
            "API Key Settings",
            "Enter your Alpha Vantage API Key:",
            QLineEdit.EchoMode.Password,
            self.api_key
        )

        if ok and new_key:
            self.api_key = new_key
            self.strategy = PowerXStrategy(self.api_key, rate_limit_delay=12)
            self.scanner = PowerXScanner(self.api_key)
            self.scanner.strategy.rate_limit_delay = 12
            QMessageBox.information(self, "Success", "API Key updated successfully")

    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(
            self,
            "About TradeSmart PowerX",
            "TradeSmart PowerX Scanner\nVersion 1.0\n\n"
            "PowerX Trading Strategy Scanner\n"
            "Analyzes stocks using RSI, MACD, and Moving Averages\n\n"
            "Built with PyQt6\n"
            "Powered by Alpha Vantage API"
        )

    def show_strategy_help(self):
        """Show strategy help"""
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
        QMessageBox.information(self, "PowerX Strategy Guide", help_text)


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("TradeSmart PowerX Scanner")

    window = PowerXMainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()
