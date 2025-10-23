"""
Fast Stock Dashboard - Pure Python Desktop App
Uses tkinter GUI with API backend and smart caching


"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time
import http.server
import socketserver
import urllib.request
import urllib.parse
import json
from datetime import datetime, timedelta
from collections import defaultdict

# API Configuration
FINNHUB_API_KEY = "d2v9gehr01qq994ipof0d2v9gehr01qq994ipofg"
TWELVE_DATA_API_KEY = "3db6851a978049e092a036a4c6b7210d"
SERVER_PORT = 8000

# Cache Configuration
CACHE_DURATION = 30  # seconds
cache = defaultdict(lambda: {'data': None, 'timestamp': 0})

# ============================================================================
# API SERVER CODE
# ============================================================================

def fetch_api_data(url, api_name="API", cache_key=None):
    """Fetch data with caching support"""
    # Check cache first
    if cache_key:
        cached = cache[cache_key]
        if cached['data'] and (time.time() - cached['timestamp']) < CACHE_DURATION:
            return cached['data']
    
    try:
        req = urllib.request.Request(url)
        req.add_header('User-Agent', 'Stock-Dashboard/2.0')
        
        with urllib.request.urlopen(req, timeout=15) as response:
            if response.status == 200:
                data = json.loads(response.read().decode())
                
                if isinstance(data, dict):
                    if "Error Message" in data:
                        return {"error": data["Error Message"]}
                    elif "Note" in data and "call frequency" in data["Note"]:
                        return {"error": "API rate limit reached. Please wait."}
                    elif "error" in data:
                        return {"error": data["error"]}
                
                # Cache successful response
                if cache_key and 'error' not in data:
                    cache[cache_key] = {'data': data, 'timestamp': time.time()}
                
                return data
            else:
                return {"error": f"{api_name} returned status {response.status}"}
                
    except Exception as e:
        return {"error": f"{api_name} error: {str(e)}"}

class StockAPIHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass
    
    def do_GET(self):
        if '?' in self.path:
            path, query_string = self.path.split('?', 1)
            params = urllib.parse.parse_qs(query_string)
        else:
            path = self.path
            params = {}
        
        if path.startswith("/api/"):
            self.handle_api_request(path, params)
        else:
            self.send_error(404)
    
    def handle_api_request(self, path, params):
        try:
            if path == "/api/quote":
                symbol = self.get_param(params, 'symbol')
                if not symbol:
                    self.send_error_response(400, "Symbol required")
                    return
                
                cache_key = f"quote_{symbol}"
                url = f"https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}"
                data = fetch_api_data(url, "Finnhub", cache_key)
                
                if 'error' not in data:
                    data['symbol'] = symbol.upper()
                    data['timestamp'] = int(time.time())
                
                self.send_json_response(data)
            
            elif path == "/api/profile2":
                symbol = self.get_param(params, 'symbol')
                if not symbol:
                    self.send_error_response(400, "Symbol required")
                    return
                
                cache_key = f"profile_{symbol}"
                url = f"https://finnhub.io/api/v1/stock/profile2?symbol={symbol}&token={FINNHUB_API_KEY}"
                data = fetch_api_data(url, "Finnhub", cache_key)
                
                self.send_json_response(data)
            
            elif path == "/api/news":
                category = self.get_param(params, 'category', 'general')
                cache_key = f"news_{category}"
                url = f"https://finnhub.io/api/v1/news?category={category}&token={FINNHUB_API_KEY}"
                data = fetch_api_data(url, "Finnhub", cache_key)
                self.send_json_response(data if isinstance(data, list) else [])
            
            elif path == "/api/screener":
                # Get multiple stock quotes for screener
                symbols = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'META', 'NFLX', 
                          'NVDA', 'AMD', 'INTC', 'JPM', 'BAC', 'WFC', 'GS', 'MS',
                          'JNJ', 'PFE', 'UNH', 'ABBV', 'MRK', 'XOM', 'CVX', 'COP',
                          'KO', 'PEP', 'WMT', 'HD', 'DIS', 'NFLX', 'CMCSA']
                
                results = []
                for symbol in symbols:
                    cache_key = f"quote_{symbol}"
                    url = f"https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}"
                    quote = fetch_api_data(url, "Finnhub", cache_key)
                    
                    if quote and 'error' not in quote and quote.get('c', 0) > 0:
                        results.append({
                            'symbol': symbol,
                            'price': quote.get('c', 0),
                            'change': quote.get('d', 0),
                            'change_pct': quote.get('dp', 0),
                            'high': quote.get('h', 0),
                            'low': quote.get('l', 0),
                            'open': quote.get('o', 0),
                            'prev': quote.get('pc', 0)
                        })
                
                self.send_json_response(results)
            
            elif path == "/api/stock/candle":
                symbol = self.get_param(params, 'symbol')
                resolution = self.get_param(params, 'resolution', 'D')
                from_ts = self.get_param(params, 'from')
                to_ts = self.get_param(params, 'to')
                
                if not symbol:
                    self.send_error_response(400, "Symbol required")
                    return
                
                interval_map = {
                    '1': '1min', '5': '5min', '15': '15min', '30': '30min',
                    '60': '1h', 'D': '1day', 'W': '1week', 'M': '1month'
                }
                interval = interval_map.get(resolution, '1day')
                
                cache_key = f"candle_{symbol}_{resolution}_{from_ts}_{to_ts}"
                
                url_params = {
                    'symbol': symbol,
                    'interval': interval,
                    'apikey': TWELVE_DATA_API_KEY,
                    'format': 'JSON',
                    'outputsize': '100'
                }
                
                if from_ts and to_ts:
                    try:
                        start_date = datetime.fromtimestamp(int(from_ts)).strftime('%Y-%m-%d')
                        end_date = datetime.fromtimestamp(int(to_ts)).strftime('%Y-%m-%d')
                        url_params['start_date'] = start_date
                        url_params['end_date'] = end_date
                    except:
                        pass
                
                query_string = urllib.parse.urlencode(url_params)
                url = f"https://api.twelvedata.com/time_series?{query_string}"
                
                data = fetch_api_data(url, "Twelve Data", cache_key)
                
                if 'error' not in data and 'values' in data:
                    values = sorted(data['values'], key=lambda x: x['datetime'])
                    
                    timestamps, opens, highs, lows, closes, volumes = [], [], [], [], [], []
                    
                    for item in values:
                        try:
                            dt = datetime.fromisoformat(item['datetime'].replace('Z', ''))
                            timestamps.append(int(dt.timestamp()))
                            opens.append(float(item['open']))
                            highs.append(float(item['high']))
                            lows.append(float(item['low']))
                            closes.append(float(item['close']))
                            volumes.append(int(float(item.get('volume', 0))))
                        except:
                            continue
                    
                    converted_data = {
                        's': 'ok', 't': timestamps, 'o': opens, 'h': highs,
                        'l': lows, 'c': closes, 'v': volumes
                    }
                    self.send_json_response(converted_data)
                else:
                    self.send_json_response({"error": "No data available"})
            
            else:
                self.send_error_response(404, "Endpoint not found")
        except Exception as e:
            self.send_error_response(500, str(e))
    
    def get_param(self, params, key, default=None):
        values = params.get(key, [])
        return values[0] if values else default
    
    def send_json_response(self, data):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def send_error_response(self, status_code, message):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"error": message}).encode())

def start_api_server():
    """Start API server in background"""
    try:
        with socketserver.TCPServer(("", SERVER_PORT), StockAPIHandler) as httpd:
            print(f"✅ API Server running on port {SERVER_PORT}")
            httpd.serve_forever()
    except Exception as e:
        print(f"❌ Server error: {e}")

# ============================================================================
# TKINTER GUI APPLICATION
# ============================================================================

class StockDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("📈 InvStock Dashboard")
        self.root.geometry("1200x800")
        self.root.configure(bg='#1e1e2e')
        
        self.current_symbol = 'AAPL'
        self.auto_refresh = False
        self.refresh_interval = 30
        self.popular_stocks = ['AAPL', 'GOOGL', 'TSLA', 'AMZN', 'MSFT', 'META', 'NFLX']
        
        self.setup_ui()
        self.start_refresh_timer()
    
    def setup_ui(self):
        """Create the user interface"""
        # Style configuration
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TFrame', background='#1e1e2e')
        style.configure('TLabel', background='#1e1e2e', foreground='#ffffff', font=('Arial', 10))
        style.configure('Title.TLabel', font=('Arial', 20, 'bold'))
        style.configure('Metric.TLabel', font=('Arial', 14, 'bold'))
        style.configure('TButton', font=('Arial', 10, 'bold'))
        style.configure('Nav.TButton', font=('Arial', 11, 'bold'), padding=10)
        
        # Top toolbar
        toolbar = ttk.Frame(self.root, style='TFrame')
        toolbar.pack(fill='x', padx=10, pady=10)
        
        # Center - Logo/Title
        self.title_label = ttk.Label(toolbar, text="📈 Stock Dashboard", style='Title.TLabel')
        self.title_label.pack(side='left')
        
        # Navigation bar
        nav_frame = ttk.Frame(self.root, style='TFrame')
        nav_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        nav_buttons = [
            ('📰 News', self.show_news),
            ('📊 Charts', self.show_charts),
            ('🔍 Stock Screener', self.show_screener)
        ]
        
        for text, command in nav_buttons:
            btn = ttk.Button(nav_frame, text=text, style='Nav.TButton', command=command)
            btn.pack(side='left', padx=5)
        
        # Main container with current stock view
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Left sidebar - Popular stocks
        sidebar = ttk.Frame(self.main_container, width=200)
        sidebar.pack(side='left', fill='y', padx=(0, 10))
        
        ttk.Label(sidebar, text="Popular Stocks", font=('Arial', 12, 'bold')).pack(pady=10)
        
        for symbol in self.popular_stocks:
            btn = ttk.Button(sidebar, text=symbol, 
                           command=lambda s=symbol: self.load_stock(s))
            btn.pack(fill='x', pady=2, padx=5)
        
        # Right content area
        self.content_frame = ttk.Frame(self.main_container)
        self.content_frame.pack(side='left', fill='both', expand=True)
        
        # Status bar
        self.status_label = ttk.Label(self.root, text="Ready", relief='sunken', anchor='w')
        self.status_label.pack(side='bottom', fill='x')
        
        # Create the default charts view
        self.show_charts()
    
    def fetch_data(self, endpoint, params):
        """Fetch data from API"""
        try:
            query = urllib.parse.urlencode(params)
            url = f"http://localhost:{SERVER_PORT}/api/{endpoint}?{query}"
            
            with urllib.request.urlopen(url, timeout=10) as response:
                return json.loads(response.read().decode())
        except Exception as e:
            return {"error": str(e)}
    
    def load_stock(self, symbol):
        """Load stock data"""
        self.current_symbol = symbol.upper()
        self.status_label.config(text=f"Loading {self.current_symbol}...")
        
        # Fetch in background thread
        threading.Thread(target=self._fetch_stock_data, daemon=True).start()
    
    def _fetch_stock_data(self):
        """Background data fetching"""
        # Get quote
        quote = self.fetch_data('quote', {'symbol': self.current_symbol})
        
        # Get profile
        profile = self.fetch_data('profile2', {'symbol': self.current_symbol})
        
        # Update UI in main thread
        self.root.after(0, self._update_ui, quote, profile)
    
    def _update_ui(self, quote, profile):
        """Update UI with fetched data"""
        # Update company name
        if profile and profile.get('name'):
            company_text = f"{profile['name']} ({self.current_symbol})"
            if profile.get('exchange'):
                company_text += f" • {profile['exchange']}"
            self.company_label.config(text=company_text)
        else:
            self.company_label.config(text=self.current_symbol)
        
        # Update metrics
        if quote and 'error' not in quote:
            self.metric_labels['price'].config(text=f"${quote.get('c', 0):.2f}")
            
            change = quote.get('d', 0)
            change_pct = quote.get('dp', 0)
            change_text = f"${change:.2f} ({change_pct:.2f}%)"
            change_color = '#00ff00' if change >= 0 else '#ff0000'
            self.metric_labels['change'].config(text=change_text, foreground=change_color)
            
            self.metric_labels['open'].config(text=f"${quote.get('o', 0):.2f}")
            self.metric_labels['high'].config(text=f"${quote.get('h', 0):.2f}")
            self.metric_labels['low'].config(text=f"${quote.get('l', 0):.2f}")
            self.metric_labels['prev'].config(text=f"${quote.get('pc', 0):.2f}")
            
            self.status_label.config(text=f"✅ Updated {self.current_symbol} at {datetime.now().strftime('%H:%M:%S')}")
        else:
            self.status_label.config(text=f"⚠️ Error loading {self.current_symbol}")
        
        # Update chart
        self.update_chart()
    
    def update_chart(self):
        """Update price chart"""
        period = self.period_var.get()
        
        # Calculate date range
        now = datetime.now()
        ranges = {
            '1D': (1, '5'), '5D': (5, '15'), '1M': (30, 'D'),
            '3M': (90, 'D'), '1Y': (365, 'W')
        }
        days, resolution = ranges.get(period, (30, 'D'))
        from_date = now - timedelta(days=days)
        
        # Fetch candles in background
        def fetch_candles():
            params = {
                'symbol': self.current_symbol,
                'resolution': resolution,
                'from': int(from_date.timestamp()),
                'to': int(now.timestamp())
            }
            candles = self.fetch_data('stock/candle', params)
            self.root.after(0, self._draw_chart, candles)
        
        threading.Thread(target=fetch_candles, daemon=True).start()
    
    def _draw_chart(self, candles):
        """Draw simple line chart"""
        self.chart_canvas.delete('all')
        
        if not candles or 'error' in candles or candles.get('s') != 'ok':
            self.chart_canvas.create_text(
                self.chart_canvas.winfo_width() / 2,
                self.chart_canvas.winfo_height() / 2,
                text="No chart data available",
                fill='#888888',
                font=('Arial', 14)
            )
            return
        
        width = self.chart_canvas.winfo_width()
        height = self.chart_canvas.winfo_height()
        
        if width < 10 or height < 10:
            return
        
        prices = candles['c']
        if not prices:
            return
        
        # Calculate scaling
        min_price = min(prices)
        max_price = max(prices)
        price_range = max_price - min_price
        
        if price_range == 0:
            return
        
        padding = 50
        chart_width = width - 2 * padding
        chart_height = height - 2 * padding
        
        # Draw axes
        self.chart_canvas.create_line(padding, height - padding, 
                                      width - padding, height - padding,
                                      fill='#555555', width=2)
        self.chart_canvas.create_line(padding, padding,
                                      padding, height - padding,
                                      fill='#555555', width=2)
        
        # Draw price line
        points = []
        for i, price in enumerate(prices):
            x = padding + (i / (len(prices) - 1)) * chart_width if len(prices) > 1 else padding + chart_width / 2
            y = height - padding - ((price - min_price) / price_range) * chart_height
            points.extend([x, y])
        
        if len(points) >= 4:
            self.chart_canvas.create_line(points, fill='#00aaff', width=2, smooth=True)
        
        # Draw labels
        self.chart_canvas.create_text(padding - 10, padding, 
                                      text=f"${max_price:.2f}",
                                      fill='#ffffff', anchor='e', font=('Arial', 9))
        self.chart_canvas.create_text(padding - 10, height - padding,
                                      text=f"${min_price:.2f}",
                                      fill='#ffffff', anchor='e', font=('Arial', 9))
        
        # Data point count
        self.chart_canvas.create_text(width - padding, height - padding + 20,
                                      text=f"{len(prices)} data points",
                                      fill='#888888', anchor='e', font=('Arial', 9))
    
    def show_news(self):
        """Show news view"""
        self.clear_content()
        self.status_label.config(text="Loading market news...")
        
        # Title
        ttk.Label(self.content_frame, text="📰 Market News", 
                 font=('Arial', 18, 'bold')).pack(pady=10, anchor='w')
        
        # News container with scrollbar
        news_container = ttk.Frame(self.content_frame)
        news_container.pack(fill='both', expand=True)
        
        # Create canvas and scrollbar
        canvas = tk.Canvas(news_container, bg='#1e1e2e', highlightthickness=0)
        scrollbar = ttk.Scrollbar(news_container, orient='vertical', command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Fetch news in background
        def fetch_news():
            news_data = self.fetch_data('news', {'category': 'general'})
            self.root.after(0, lambda: self._display_news(scrollable_frame, news_data))
        
        threading.Thread(target=fetch_news, daemon=True).start()
    
    def _display_news(self, parent, news_data):
        """Display news articles"""
        if not news_data or isinstance(news_data, dict):
            ttk.Label(parent, text="No news available", 
                     font=("Arial", 12)).pack(pady=20)
            self.status_label.config(text="⚠️ No news available")
            return
        
        for article in news_data[:20]:  # Show first 20 articles
            article_frame = ttk.Frame(parent, relief='solid', borderwidth=1)
            article_frame.pack(fill='x', padx=5, pady=5)
            
            # Title
            title = article.get("headline", "No title")
            title_label = ttk.Label(article_frame, text=title, 
                                   font=("Arial", 11, "bold"), 
                                   foreground="#00aaff", wraplength=800)
            title_label.pack(anchor="w", padx=10, pady=(10, 5))
            
            # Summary
            summary = article.get("summary", "")[:200] + "..." if article.get("summary") else ""
            if summary:
                summary_label = ttk.Label(article_frame, text=summary, 
                                        wraplength=800, justify="left")
                summary_label.pack(anchor="w", padx=10, pady=5)
            
            # Source and date
            source = article.get("source", "Unknown")
            date = datetime.fromtimestamp(article.get("datetime", 0)).strftime("%Y-%m-%d %H:%M")
            info_label = ttk.Label(article_frame, 
                                  text=f"Source: {source} | {date}",
                                  foreground="#888888", font=("Arial", 9))
            info_label.pack(anchor="w", padx=10, pady=(0, 10))
            
            # Click to open URL
            url = article.get("url", "")
            if url:
                title_label.bind("<Button-1>", lambda e, link=url: self._open_url(link))
                title_label.configure(cursor="hand2")
        
        self.status_label.config(text=f"✅ Loaded {len(news_data)} news articles")
    
    def _open_url(self, url):
        """Open URL in browser"""
        import webbrowser
        webbrowser.open(url)
    
    def show_charts(self):
        """Show charts view (default stock view)"""
        self.clear_content()
        self.setup_stock_view()
        self.load_stock(self.current_symbol)
    
    def show_screener(self):
        """Show stock screener view"""
        self.clear_content()
        self.status_label.config(text="Loading stock screener...")
        
        # Title
        ttk.Label(self.content_frame, text="🔍 Stock Screener", 
                 font=('Arial', 18, 'bold')).pack(pady=10, anchor='w')
        
        # Filter frame
        filter_frame = ttk.Frame(self.content_frame)
        filter_frame.pack(fill='x', pady=10)
        
        ttk.Label(filter_frame, text="Min Price:").pack(side='left', padx=5)
        self.min_price_entry = ttk.Entry(filter_frame, width=10)
        self.min_price_entry.pack(side='left', padx=5)
        self.min_price_entry.insert(0, "0")
        
        ttk.Label(filter_frame, text="Max Price:").pack(side='left', padx=5)
        self.max_price_entry = ttk.Entry(filter_frame, width=10)
        self.max_price_entry.pack(side='left', padx=5)
        self.max_price_entry.insert(0, "10000")
        
        ttk.Button(filter_frame, text="🔄 Refresh", 
                  command=self._refresh_screener).pack(side='left', padx=10)
        
        # Table frame with scrollbar
        table_frame = ttk.Frame(self.content_frame)
        table_frame.pack(fill='both', expand=True)
        
        # Create Treeview
        columns = ('Symbol', 'Price', 'Change', 'Change %', 'Open', 'High', 'Low', 'Prev Close')
        self.screener_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=20)
        
        # Define headings
        for col in columns:
            self.screener_tree.heading(col, text=col, 
                                      command=lambda c=col: self._sort_screener(c))
            self.screener_tree.column(col, width=100, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.screener_tree.yview)
        self.screener_tree.configure(yscrollcommand=scrollbar.set)
        
        self.screener_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Double-click to view stock
        self.screener_tree.bind("<Double-1>", self._on_screener_double_click)
        
        # Load screener data
        self._refresh_screener()
    
    def _refresh_screener(self):
        """Refresh screener data"""
        self.status_label.config(text="Loading stocks...")
        
        def fetch_screener():
            data = self.fetch_data('screener', {})
            self.root.after(0, lambda: self._populate_screener(data))
        
        threading.Thread(target=fetch_screener, daemon=True).start()
    
    def _populate_screener(self, data):
        """Populate screener table"""
        # Clear existing data
        for item in self.screener_tree.get_children():
            self.screener_tree.delete(item)
        
        if not data or isinstance(data, dict):
            self.status_label.config(text="⚠️ Error loading screener data")
            return
        
        # Get filter values
        try:
            min_price = float(self.min_price_entry.get())
            max_price = float(self.max_price_entry.get())
        except:
            min_price = 0
            max_price = 10000
        
        # Add filtered data
        count = 0
        for stock in data:
            price = stock['price']
            if min_price <= price <= max_price:
                change = stock['change']
                change_pct = stock['change_pct']
                
                # Color coding for change
                tag = "positive" if change >= 0 else "negative"
                
                self.screener_tree.insert("", "end", values=(
                    stock["symbol"],
                    f"${price:.2f}",
                    f"${change:.2f}",
                    f"{change_pct:.2f}%",
                    f"${stock['open']:.2f}",
                    f"${stock['high']:.2f}",
                    f"${stock['low']:.2f}",
                    f"${stock['prev']:.2f}"
                ), tags=(tag,))
                count += 1
        
        # Configure tag colors
        self.screener_tree.tag_configure("positive", foreground="#00ff00")
        self.screener_tree.tag_configure("negative", foreground="#ff0000")
        
        self.status_label.config(text=f"✅ Loaded {count} stocks")
    
    def _sort_screener(self, col):
        """Sort screener by column"""
        items = [(self.screener_tree.set(item, col), item) 
                 for item in self.screener_tree.get_children('')]
        
        # Try to sort numerically
        try:
            # Clean value by removing common formatting characters then convert to float
            def _clean_num(s):
                return float(s.replace(',', '').replace('%', '').replace('$', ''))

            items.sort(key=lambda x: _clean_num(x[0]), reverse=False)
        except:
            items.sort()
        
        # Rearrange items
        for index, (val, item) in enumerate(items):
            self.screener_tree.move(item, '', index)
    
    def _on_screener_double_click(self, event):
        """Handle double-click on screener row"""
        selection = self.screener_tree.selection()
        if selection:
            item = self.screener_tree.item(selection[0])
            symbol = item['values'][0]
            self.show_charts()
            self.load_stock(symbol)
    
    def clear_content(self):
        """Clear current content frame"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def setup_stock_view(self):
        """Setup the stock chart view"""
        # Company info
        self.company_label = ttk.Label(self.content_frame, text="Loading...", font=('Arial', 14))
        self.company_label.pack(anchor='w', pady=5)
        
        # Metrics frame
        metrics_frame = ttk.Frame(self.content_frame)
        metrics_frame.pack(fill='x', pady=10)
        
        self.metric_labels = {}
        metrics = [
            ('price', '💰 Price'),
            ('change', '📈 Change'),
            ('open', '🔓 Open'),
            ('high', '⬆️ High'),
            ('low', '⬇️ Low'),
            ('prev', '◀️ Previous')
        ]
        
        for i, (key, label) in enumerate(metrics):
            frame = ttk.Frame(metrics_frame)
            frame.grid(row=0, column=i, padx=10, pady=5, sticky='w')
            
            ttk.Label(frame, text=label, font=('Arial', 9)).pack(anchor='w')
            value_label = ttk.Label(frame, text="--", style='Metric.TLabel')
            value_label.pack(anchor='w')
            self.metric_labels[key] = value_label
        
        # Chart area
        chart_frame = ttk.Frame(self.content_frame, relief='solid', borderwidth=1)
        chart_frame.pack(fill='both', expand=True, pady=10)
        
        ttk.Label(chart_frame, text="📊 Price Chart", font=('Arial', 12, 'bold')).pack(pady=10)
        
        self.chart_canvas = tk.Canvas(chart_frame, bg='#2a2a3e', highlightthickness=0)
        self.chart_canvas.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Chart period selector
        period_frame = ttk.Frame(self.content_frame)
        period_frame.pack(fill='x', pady=5)
        
        ttk.Label(period_frame, text="Period:").pack(side='left', padx=5)
        
        self.period_var = tk.StringVar(value='1M')
        for period in ['1D', '5D', '1M', '3M', '1Y']:
            ttk.Radiobutton(period_frame, text=period, variable=self.period_var,
                          value=period, command=self.update_chart).pack(side='left', padx=5)
    
    def refresh_data(self):
        """Manually refresh data"""
        self.load_stock(self.current_symbol)
    
    def toggle_auto_refresh(self):
        """Toggle auto-refresh"""
        self.auto_refresh = self.auto_refresh_var.get()
        status = "enabled" if self.auto_refresh else "disabled"
        self.status_label.config(text=f"Auto-refresh {status}")
    
    def start_refresh_timer(self):
        """Background refresh timer"""
        if self.auto_refresh:
            self.refresh_data()
        
        # Check again in 1 second
        self.root.after(self.refresh_interval * 1000, self.start_refresh_timer)

# ============================================================================
# MAIN
# ============================================================================

def main():
    print("=" * 70)
    print("🚀 InvStock Dashboard")
    print("=" * 70)
    
    # Start API server
    print("🔧 Starting API server...")
    server_thread = threading.Thread(target=start_api_server, daemon=True)
    server_thread.start()
    time.sleep(1)
    
    # Start GUI
    print("🎨 Launching dashboard...")
    print("=" * 70)
    
    root = tk.Tk()
    app = StockDashboard(root)
    root.mainloop()

if __name__ == "__main__":
    main()