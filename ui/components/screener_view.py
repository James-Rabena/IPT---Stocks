"""
Stock screener view component - Enhanced with PyQt6
Displays a filterable table of stocks with export functionality
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QTableWidget, QTableWidgetItem, QHeaderView,
    QFileDialog, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor
import threading
import csv
import config


class ScreenerView(QWidget):
    """Enhanced view for stock screener with advanced filtering"""
    
    stockSelected = pyqtSignal(str)
    
    def __init__(self, api_client, status_callback=None, on_stock_select=None):
        super().__init__()
        self.api_client = api_client
        self.status_callback = status_callback
        self.on_stock_select_callback = on_stock_select
        
        self.raw_data = []
        self.filtered_data = []
        self.sort_column = None
        self.sort_reverse = False
        
        self.setup_ui()
        self.load_screener()
    
    def setup_ui(self):
        """Setup the screener view UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        
        # Header
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title = QLabel("🔍 Stock Screener")
        font = title.font()
        font.setPointSize(18)
        font.setBold(True)
        title.setFont(font)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Export button
        if config.FEATURES['export_data']:
            export_btn = QPushButton("📥 Export")
            export_btn.clicked.connect(self.export_data)
            export_btn.setToolTip("Export to CSV")
            header_layout.addWidget(export_btn)
        
        # Refresh button
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.refresh)
        refresh_btn.setToolTip("Refresh data")
        header_layout.addWidget(refresh_btn)
        
        layout.addWidget(header)
        
        # Preset filters
        preset_frame = QWidget()
        preset_layout = QHBoxLayout(preset_frame)
        preset_layout.setContentsMargins(0, 0, 0, 0)
        
        preset_label = QLabel("Quick Filters:")
        font = preset_label.font()
        font.setBold(True)
        preset_label.setFont(font)
        preset_layout.addWidget(preset_label)
        
        for preset_name in config.SCREENER_PRESETS.keys():
            btn = QPushButton(preset_name)
            btn.clicked.connect(lambda checked, p=preset_name: self.apply_preset(p))
            btn.setToolTip(f"Apply {preset_name} filter")
            preset_layout.addWidget(btn)
        
        preset_layout.addStretch()
        layout.addWidget(preset_frame)
        
        # Advanced filter frame
        filter_container = QWidget()
        filter_layout = QVBoxLayout(filter_container)
        filter_layout.setContentsMargins(0, 0, 0, 0)
        
        # Price filters
        price_frame = QWidget()
        price_layout = QHBoxLayout(price_frame)
        price_layout.setContentsMargins(0, 0, 0, 0)
        
        price_label = QLabel("Price Range:")
        font = price_label.font()
        font.setBold(True)
        price_label.setFont(font)
        price_layout.addWidget(price_label)
        
        price_layout.addWidget(QLabel("Min:"))
        self.min_price_entry = QLineEdit("0")
        self.min_price_entry.setFixedWidth(100)
        price_layout.addWidget(self.min_price_entry)
        
        price_layout.addWidget(QLabel("Max:"))
        self.max_price_entry = QLineEdit("10000")
        self.max_price_entry.setFixedWidth(100)
        price_layout.addWidget(self.max_price_entry)
        
        price_layout.addStretch()
        filter_layout.addWidget(price_frame)
        
        # Change % filters
        change_frame = QWidget()
        change_layout = QHBoxLayout(change_frame)
        change_layout.setContentsMargins(0, 0, 0, 0)
        
        change_label = QLabel("Change % Range:")
        font = change_label.font()
        font.setBold(True)
        change_label.setFont(font)
        change_layout.addWidget(change_label)
        
        change_layout.addWidget(QLabel("Min:"))
        self.min_change_entry = QLineEdit("-100")
        self.min_change_entry.setFixedWidth(100)
        change_layout.addWidget(self.min_change_entry)
        
        change_layout.addWidget(QLabel("Max:"))
        self.max_change_entry = QLineEdit("100")
        self.max_change_entry.setFixedWidth(100)
        change_layout.addWidget(self.max_change_entry)
        
        change_layout.addStretch()
        filter_layout.addWidget(change_frame)
        
        # Filter action buttons
        action_frame = QWidget()
        action_layout = QHBoxLayout(action_frame)
        action_layout.setContentsMargins(0, 0, 0, 0)
        
        apply_btn = QPushButton("🔍 Apply Filters")
        apply_btn.setProperty("class", "accent")
        apply_btn.clicked.connect(self._apply_filter)
        action_layout.addWidget(apply_btn)
        
        clear_btn = QPushButton("Clear Filters")
        clear_btn.clicked.connect(self._clear_filters)
        action_layout.addWidget(clear_btn)
        
        action_layout.addStretch()
        
        self.results_label = QLabel("")
        self.results_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        action_layout.addWidget(self.results_label)
        
        filter_layout.addWidget(action_frame)
        
        layout.addWidget(filter_container)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            'Symbol', 'Price', 'Change', 'Change %', 'Open', 'High', 'Low', 'Prev Close'
        ])
        
        # Table settings
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.verticalHeader().setVisible(False)
        
        # Column widths
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 100)
        
        for i in range(1, 8):
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
        
        # Double-click handler
        self.table.cellDoubleClicked.connect(self._on_double_click)
        
        layout.addWidget(self.table, 1)
    
    def load_screener(self):
        """Load stock screener data"""
        if self.status_callback:
            self.status_callback('loading', "Loading stock screener...")
        
        # Show loading message
        self.table.setRowCount(1)
        self.table.setItem(0, 0, QTableWidgetItem("⏳ Loading..."))
        
        # Fetch in background
        def fetch_screener():
            data = self.api_client.get_screener()
            QTimer.singleShot(0, lambda: self._populate_table(data))
        
        threading.Thread(target=fetch_screener, daemon=True).start()
    
    def _populate_table(self, data):
        """Populate the screener table"""
        self.raw_data = data if data and not isinstance(data, dict) else []
        
        if not self.raw_data:
            if self.status_callback:
                self.status_callback('error', "Error loading screener data")
            
            QMessageBox.critical(
                self,
                "Error",
                "Failed to load stock data.\nPlease check your internet connection and try again."
            )
            return
        
        self._apply_filter()
    
    def apply_preset(self, preset_name):
        """Apply a filter preset"""
        preset = config.SCREENER_PRESETS.get(preset_name, {})
        
        # Reset filters
        self._clear_filters()
        
        # Apply preset values
        if 'min_price' in preset:
            self.min_price_entry.setText(str(preset['min_price']))
        
        if 'max_price' in preset:
            self.max_price_entry.setText(str(preset['max_price']))
        
        if 'min_change_pct' in preset:
            self.min_change_entry.setText(str(preset['min_change_pct']))
        
        if 'max_change_pct' in preset:
            self.max_change_entry.setText(str(preset['max_change_pct']))
        
        self._apply_filter()
        
        if self.status_callback:
            self.status_callback('info', f"Applied {preset_name} preset")
    
    def _apply_filter(self):
        """Apply filters"""
        if not self.raw_data:
            return
        
        # Get filter values
        try:
            min_price = float(self.min_price_entry.text())
            max_price = float(self.max_price_entry.text())
            min_change = float(self.min_change_entry.text())
            max_change = float(self.max_change_entry.text())
        except ValueError:
            if self.status_callback:
                self.status_callback('error', "Invalid filter values. Using defaults.")
            min_price = 0
            max_price = 10000
            min_change = -100
            max_change = 100
        
        # Filter data
        self.filtered_data = []
        for stock in self.raw_data:
            price = stock['price']
            change_pct = stock['change_pct']
            
            if (min_price <= price <= max_price and
                min_change <= change_pct <= max_change):
                self.filtered_data.append(stock)
        
        # Display
        self._display_stocks(self.filtered_data)
        
        # Update count
        self.results_label.setText(
            f"Showing {len(self.filtered_data)} of {len(self.raw_data)} stocks"
        )
        
        if self.status_callback:
            self.status_callback('success', f"Loaded {len(self.filtered_data)} stocks")
    
    def _display_stocks(self, stocks):
        """Display stocks in table"""
        self.table.setRowCount(len(stocks))
        self.table.setSortingEnabled(False)
        
        for row, stock in enumerate(stocks):
            change = stock['change']
            change_pct = stock['change_pct']
            
            # Set items
            items = [
                stock["symbol"],
                f"${stock['price']:.2f}",
                f"${change:+.2f}",
                f"{change_pct:+.2f}%",
                f"${stock['open']:.2f}",
                f"${stock['high']:.2f}",
                f"${stock['low']:.2f}",
                f"${stock['prev']:.2f}"
            ]
            
            for col, text in enumerate(items):
                item = QTableWidgetItem(text)
                
                # Color coding for change columns
                if col in [2, 3]:  # Change and Change % columns
                    color = config.COLORS['positive'] if change >= 0 else config.COLORS['negative']
                    item.setForeground(QColor(color))
                
                self.table.setItem(row, col, item)
        
        self.table.setSortingEnabled(True)
    
    def _clear_filters(self):
        """Clear all filters"""
        self.min_price_entry.setText("0")
        self.max_price_entry.setText("10000")
        self.min_change_entry.setText("-100")
        self.max_change_entry.setText("100")
        self._apply_filter()
    
    def _on_double_click(self, row, column):
        """Handle double-click"""
        symbol_item = self.table.item(row, 0)
        if symbol_item:
            symbol = symbol_item.text()
            if self.on_stock_select_callback:
                self.on_stock_select_callback(symbol)
            self.stockSelected.emit(symbol)
    
    def export_data(self):
        """Export data to CSV"""
        if not self.filtered_data:
            QMessageBox.warning(
                self,
                "No Data",
                "No data to export. Please load the screener first."
            )
            return
        
        try:
            filename, _ = QFileDialog.getSaveFileName(
                self,
                "Export Stock Data",
                "stock_screener.csv",
                "CSV files (*.csv);;All files (*.*)"
            )
            
            if filename:
                with open(filename, 'w', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow([
                        'Symbol', 'Price', 'Change', 'Change %',
                        'Open', 'High', 'Low', 'Previous Close'
                    ])
                    
                    for stock in self.filtered_data:
                        writer.writerow([
                            stock['symbol'],
                            f"{stock['price']:.2f}",
                            f"{stock['change']:.2f}",
                            f"{stock['change_pct']:.2f}",
                            f"{stock['open']:.2f}",
                            f"{stock['high']:.2f}",
                            f"{stock['low']:.2f}",
                            f"{stock['prev']:.2f}"
                        ])
                
                if self.status_callback:
                    self.status_callback('success', f"Exported {len(self.filtered_data)} stocks to {filename}")
                
                QMessageBox.information(
                    self,
                    "Export Successful",
                    f"Exported {len(self.filtered_data)} stocks to:\n{filename}"
                )
        except Exception as e:
            if self.status_callback:
                self.status_callback('error', f"Export failed: {str(e)}")
            
            QMessageBox.critical(
                self,
                "Export Error",
                f"Failed to export data:\n{str(e)}"
            )
    
    def refresh(self):
        """Refresh screener data"""
        self.load_screener()
