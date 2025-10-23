"""
Charts view component - Enhanced with PyQt6
Displays stock price information and interactive charts
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QRadioButton, QButtonGroup, QFileDialog, QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QPainter, QColor, QPen, QFont
from datetime import datetime, timedelta
import threading
import csv
import config
from ui.widgets import LoadingIndicator, MetricCard


class ChartsView(QWidget):
    """Enhanced view for displaying stock charts and metrics"""
    
    def __init__(self, api_client, status_callback=None, session_manager=None):
        super().__init__()
        self.api_client = api_client
        self.status_callback = status_callback
        self.session_manager = session_manager
        self.current_symbol = 'AAPL'
        self.current_quote = None
        self.retry_count = 0
        self.max_retries = 3
        self.chart_data = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the charts view UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        
        # Header frame
        header_frame = QWidget()
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        # Company info header
        self.company_label = QLabel("Loading...")
        font = self.company_label.font()
        font.setPointSize(16)
        font.setBold(True)
        self.company_label.setFont(font)
        header_layout.addWidget(self.company_label)
        
        header_layout.addStretch()
        
        # Favorite button
        if self.session_manager:
            self.favorite_btn = QPushButton("⭐")
            self.favorite_btn.setFixedWidth(40)
            self.favorite_btn.clicked.connect(self.toggle_favorite)
            self.favorite_btn.setToolTip("Add to favorites")
            header_layout.addWidget(self.favorite_btn)
        
        layout.addWidget(header_frame)
        
        # Metrics frame
        metrics_frame = QWidget()
        metrics_layout = QHBoxLayout(metrics_frame)
        metrics_layout.setContentsMargins(0, 0, 0, 0)
        metrics_layout.setSpacing(8)
        
        # Create metric cards
        self.metric_cards = {}
        metrics = [
            ('price', '💰 Price', '', None),
            ('change', '📈 Change', '', None),
            ('open', '🔓 Open', '', None),
            ('high', '⬆️ High', '', 'up'),
            ('low', '⬇️ Low', '', 'down'),
            ('prev', '◀️ Previous', '', None)
        ]
        
        for key, label, icon, trend in metrics:
            card = MetricCard(label, "--", icon, trend)
            metrics_layout.addWidget(card)
            self.metric_cards[key] = card
        
        metrics_layout.addStretch()
        layout.addWidget(metrics_frame)
        
        # Chart container
        chart_container = QFrame()
        chart_container.setFrameShape(QFrame.Shape.StyledPanel)
        chart_container_layout = QVBoxLayout(chart_container)
        
        # Chart header
        chart_header = QWidget()
        chart_header_layout = QHBoxLayout(chart_header)
        chart_header_layout.setContentsMargins(0, 0, 0, 0)
        
        chart_title = QLabel("📊 Price Chart")
        font = chart_title.font()
        font.setPointSize(14)
        font.setBold(True)
        chart_title.setFont(font)
        chart_header_layout.addWidget(chart_title)
        
        chart_header_layout.addStretch()
        
        # Export button
        if config.FEATURES['export_data']:
            export_btn = QPushButton("📥 Export")
            export_btn.clicked.connect(self.export_chart_data)
            export_btn.setToolTip("Export chart data to CSV")
            chart_header_layout.addWidget(export_btn)
        
        chart_container_layout.addWidget(chart_header)
        
        # Chart canvas
        self.chart_canvas = ChartCanvas()
        chart_container_layout.addWidget(self.chart_canvas, 1)
        
        layout.addWidget(chart_container, 1)
        
        # Period selector
        period_frame = QWidget()
        period_layout = QHBoxLayout(period_frame)
        period_layout.setContentsMargins(0, 0, 0, 0)
        
        period_label = QLabel("Time Period:")
        font = period_label.font()
        font.setBold(True)
        period_label.setFont(font)
        period_layout.addWidget(period_label)
        
        self.period_buttons = {}
        self.period_group = QButtonGroup(self)
        
        for i, period in enumerate(config.CHART_PERIODS.keys()):
            btn = QRadioButton(period)
            btn.setToolTip(f"Show {period} data")
            btn.toggled.connect(self.update_chart)
            self.period_group.addButton(btn, i)
            self.period_buttons[period] = btn
            period_layout.addWidget(btn)
            
            if period == '1M':
                btn.setChecked(True)
        
        period_layout.addStretch()
        layout.addWidget(period_frame)
    
    def load_stock(self, symbol):
        """Load stock data for given symbol"""
        self.current_symbol = symbol.upper()
        self.retry_count = 0
        
        if self.status_callback:
            self.status_callback('loading', f"Loading {self.current_symbol}...")
        
        # Update favorite button state
        self._update_favorite_button()
        
        # Show loading state
        for card in self.metric_cards.values():
            card.set_value("⏳")
        
        # Fetch in background thread
        threading.Thread(target=self._fetch_stock_data, daemon=True).start()
    
    def _fetch_stock_data(self):
        """Background thread to fetch stock data"""
        try:
            # Get quote
            quote = self.api_client.get_quote(self.current_symbol)
            
            # Get profile
            profile = self.api_client.get_profile(self.current_symbol)
            
            # Update UI in main thread
            QTimer.singleShot(0, lambda: self._update_ui(quote, profile))
        except Exception as e:
            QTimer.singleShot(0, lambda: self._handle_fetch_error(str(e)))
    
    def _handle_fetch_error(self, error_message):
        """Handle fetch error with retry option"""
        if self.retry_count < self.max_retries:
            self.retry_count += 1
            if self.status_callback:
                self.status_callback(
                    'error',
                    f"Error loading data. Retrying ({self.retry_count}/{self.max_retries})..."
                )
            QTimer.singleShot(2000, lambda: threading.Thread(target=self._fetch_stock_data, daemon=True).start())
        else:
            if self.status_callback:
                self.status_callback('error', f"Failed to load {self.current_symbol}: {error_message}")
            
            for card in self.metric_cards.values():
                card.set_value("--")
    
    def _update_ui(self, quote, profile):
        """Update UI with fetched data"""
        self.current_quote = quote
        
        # Update company name
        if profile and profile.get('name'):
            company_text = f"{profile['name']} ({self.current_symbol})"
            if profile.get('exchange'):
                company_text += f" • {profile['exchange']}"
            if profile.get('industry'):
                company_text += f" • {profile['industry']}"
            self.company_label.setText(company_text)
        else:
            self.company_label.setText(self.current_symbol)
        
        # Update metrics
        if quote and 'error' not in quote:
            current_price = quote.get('c', 0)
            
            self.metric_cards['price'].set_value(
                f"${current_price:.2f}",
                config.COLORS['text_primary']
            )
            
            change = quote.get('d', 0)
            change_pct = quote.get('dp', 0)
            change_text = f"${change:.2f} ({change_pct:.2f}%)"
            change_color = config.COLORS['positive'] if change >= 0 else config.COLORS['negative']
            trend = 'up' if change >= 0 else 'down'
            self.metric_cards['change'].set_value(change_text, change_color)
            self.metric_cards['change'].set_trend(trend)
            
            self.metric_cards['open'].set_value(f"${quote.get('o', 0):.2f}")
            self.metric_cards['high'].set_value(f"${quote.get('h', 0):.2f}")
            self.metric_cards['low'].set_value(f"${quote.get('l', 0):.2f}")
            self.metric_cards['prev'].set_value(f"${quote.get('pc', 0):.2f}")
            
            if self.status_callback:
                self.status_callback('success', 
                    f"Updated {self.current_symbol} at {datetime.now().strftime('%H:%M:%S')}")
        else:
            error_msg = quote.get('error', 'Unknown error') if quote else 'No data'
            if self.status_callback:
                self.status_callback('error', f"Error loading {self.current_symbol}: {error_msg}")
            
            for card in self.metric_cards.values():
                card.set_value("--")
        
        self.update_chart()
    
    def update_chart(self):
        """Update price chart"""
        # Get selected period
        period = '1M'
        for p, btn in self.period_buttons.items():
            if btn.isChecked():
                period = p
                break
        
        period_config = config.CHART_PERIODS.get(period, config.CHART_PERIODS['1M'])
        
        # Calculate date range
        now = datetime.now()
        from_date = now - timedelta(days=period_config['days'])
        resolution = period_config['resolution']
        
        # Show loading
        self.chart_canvas.set_loading(True)
        
        # Fetch candles in background
        def fetch_candles():
            try:
                candles = self.api_client.get_candles(
                    self.current_symbol,
                    resolution,
                    int(from_date.timestamp()),
                    int(now.timestamp())
                )
                QTimer.singleShot(0, lambda: self._draw_chart(candles))
            except Exception as e:
                QTimer.singleShot(0, lambda: self._handle_chart_error(str(e)))
        
        threading.Thread(target=fetch_candles, daemon=True).start()
    
    def _handle_chart_error(self, error_message):
        """Handle chart loading error"""
        self.chart_canvas.set_loading(False)
        self.chart_canvas.set_error(f"Chart error: {error_message}")
    
    def _draw_chart(self, candles):
        """Draw chart with data"""
        self.chart_data = candles
        self.chart_canvas.set_loading(False)
        
        if not candles or 'error' in candles or candles.get('s') != 'ok':
            self.chart_canvas.set_error("No chart data available")
            return
        
        prices = candles.get('c', [])
        if not prices or len(prices) < 2:
            self.chart_canvas.set_error("Not enough data points")
            return
        
        self.chart_canvas.set_chart_data(prices, self.current_quote)
    
    def toggle_favorite(self):
        """Toggle favorite status"""
        if not self.session_manager:
            return
        
        favorites = self.session_manager.get_favorite_stocks()
        
        if self.current_symbol in favorites:
            favorites.remove(self.current_symbol)
            self.favorite_btn.setText("☆")
            self.favorite_btn.setToolTip("Add to favorites")
            if self.status_callback:
                self.status_callback('info', f"Removed {self.current_symbol} from favorites")
        else:
            favorites.append(self.current_symbol)
            self.favorite_btn.setText("⭐")
            self.favorite_btn.setToolTip("Remove from favorites")
            if self.status_callback:
                self.status_callback('success', f"Added {self.current_symbol} to favorites")
        
        self.session_manager.update_preference(favorite_stocks=favorites)
    
    def _update_favorite_button(self):
        """Update favorite button state"""
        if not self.session_manager:
            return
        
        favorites = self.session_manager.get_favorite_stocks()
        if self.current_symbol in favorites:
            self.favorite_btn.setText("⭐")
        else:
            self.favorite_btn.setText("☆")
    
    def export_chart_data(self):
        """Export chart data to CSV"""
        if not self.chart_data:
            if self.status_callback:
                self.status_callback('error', "No chart data to export")
            return
        
        try:
            filename, _ = QFileDialog.getSaveFileName(
                self,
                "Export Chart Data",
                f"{self.current_symbol}_chart.csv",
                "CSV files (*.csv);;All files (*.*)"
            )
            
            if filename:
                with open(filename, 'w', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(['Timestamp', 'Open', 'High', 'Low', 'Close', 'Volume'])
                    
                    timestamps = self.chart_data.get('t', [])
                    opens = self.chart_data.get('o', [])
                    highs = self.chart_data.get('h', [])
                    lows = self.chart_data.get('l', [])
                    closes = self.chart_data.get('c', [])
                    volumes = self.chart_data.get('v', [])
                    
                    for i in range(len(timestamps)):
                        writer.writerow([
                            datetime.fromtimestamp(timestamps[i]).strftime('%Y-%m-%d %H:%M:%S'),
                            opens[i] if i < len(opens) else '',
                            highs[i] if i < len(highs) else '',
                            lows[i] if i < len(lows) else '',
                            closes[i] if i < len(closes) else '',
                            volumes[i] if i < len(volumes) else ''
                        ])
                
                if self.status_callback:
                    self.status_callback('success', f"Chart data exported to {filename}")
        except Exception as e:
            if self.status_callback:
                self.status_callback('error', f"Export failed: {str(e)}")
    
    def refresh(self):
        """Refresh current stock data"""
        self.load_stock(self.current_symbol)


class ChartCanvas(QWidget):
    """Custom canvas widget for drawing charts"""
    
    def __init__(self, parent=None):
        super().__init__()
        self.setMinimumHeight(400)
        self.is_loading = False
        self.error_message = None
        self.prices = []
        self.current_quote = None
        
    def set_loading(self, loading):
        """Set loading state"""
        self.is_loading = loading
        self.error_message = None
        self.update()
    
    def set_error(self, message):
        """Set error message"""
        self.error_message = message
        self.is_loading = False
        self.update()
    
    def set_chart_data(self, prices, current_quote=None):
        """Set chart data"""
        self.prices = prices
        self.current_quote = current_quote
        self.error_message = None
        self.is_loading = False
        self.update()
    
    def paintEvent(self, event):
        """Paint the chart"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Fill background
        painter.fillRect(self.rect(), QColor(config.COLORS['bg_secondary']))
        
        if self.is_loading:
            self._draw_loading(painter)
        elif self.error_message:
            self._draw_error(painter)
        elif self.prices and len(self.prices) >= 2:
            self._draw_chart(painter)
        else:
            self._draw_empty(painter)
    
    def _draw_loading(self, painter):
        """Draw loading indicator"""
        font = painter.font()
        font.setPointSize(14)
        painter.setFont(font)
        painter.setPen(QColor(config.COLORS['text_secondary']))
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Loading chart...")
    
    def _draw_error(self, painter):
        """Draw error message"""
        font = painter.font()
        font.setPointSize(14)
        painter.setFont(font)
        painter.setPen(QColor(config.COLORS['negative']))
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, f"⚠️ {self.error_message}")
    
    def _draw_empty(self, painter):
        """Draw empty state"""
        font = painter.font()
        font.setPointSize(14)
        painter.setFont(font)
        painter.setPen(QColor(config.COLORS['text_secondary']))
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "📊 No chart data available")
    
    def _draw_chart(self, painter):
        """Draw the price chart"""
        width = self.width()
        height = self.height()
        
        if width < 100 or height < 100:
            return
        
        # Calculate scaling
        min_price = min(self.prices)
        max_price = max(self.prices)
        price_range = max_price - min_price
        
        if price_range == 0:
            price_range = 1
        
        padding = 60
        chart_width = width - 2 * padding
        chart_height = height - 2 * padding
        
        # Draw axes
        pen = QPen(QColor(config.COLORS['border']))
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawLine(padding, height - padding, width - padding, height - padding)
        painter.drawLine(padding, padding, padding, height - padding)
        
        # Draw grid lines
        pen.setWidth(1)
        pen.setStyle(Qt.PenStyle.DashLine)
        painter.setPen(pen)
        
        for i in range(1, 5):
            y = padding + (chart_height / 5) * i
            painter.drawLine(padding, int(y), width - padding, int(y))
        
        # Draw price line
        pen = QPen(QColor(config.COLORS['accent']))
        pen.setWidth(3)
        painter.setPen(pen)
        
        for i in range(len(self.prices) - 1):
            x1 = padding + (i / (len(self.prices) - 1)) * chart_width
            y1 = height - padding - ((self.prices[i] - min_price) / price_range) * chart_height
            
            x2 = padding + ((i + 1) / (len(self.prices) - 1)) * chart_width
            y2 = height - padding - ((self.prices[i + 1] - min_price) / price_range) * chart_height
            
            painter.drawLine(int(x1), int(y1), int(x2), int(y2))
        
        # Draw price labels
        font = painter.font()
        font.setPointSize(9)
        painter.setFont(font)
        painter.setPen(QColor(config.COLORS['text_primary']))
        
        for i in range(6):
            price = min_price + (price_range / 5) * i
            y = height - padding - (chart_height / 5) * i
            painter.drawText(5, int(y + 5), f"${price:.2f}")
        
        # Draw current price indicator
        if self.current_quote:
            current_price = self.current_quote.get('c', 0)
            if min_price <= current_price <= max_price:
                y = height - padding - ((current_price - min_price) / price_range) * chart_height
                
                pen = QPen(QColor(config.COLORS['warning']))
                pen.setWidth(2)
                pen.setStyle(Qt.PenStyle.DashLine)
                painter.setPen(pen)
                painter.drawLine(padding, int(y), width - padding, int(y))
                
                font.setBold(True)
                painter.setFont(font)
                painter.setPen(QColor(config.COLORS['warning']))
                painter.drawText(width - padding + 5, int(y + 5), f"${current_price:.2f}")
