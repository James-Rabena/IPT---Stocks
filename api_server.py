"""
API Server for Stock Dashboard
Handles HTTP requests and fetches data from external APIs
"""

import http.server
import socketserver
import urllib.request
import urllib.parse
import json
import time
from datetime import datetime
from collections import defaultdict
import config

# Cache storage
cache = defaultdict(lambda: {'data': None, 'timestamp': 0})


def fetch_api_data(url, api_name="API", cache_key=None):
    """Fetch data with caching support"""
    # Check cache first
    if cache_key:
        cached = cache[cache_key]
        if cached['data'] and (time.time() - cached['timestamp']) < config.CACHE_DURATION:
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
    """HTTP request handler for stock API endpoints"""
    
    def log_message(self, format, *args):
        """Suppress default logging"""
        pass
    
    def do_GET(self):
        """Handle GET requests"""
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
        """Route API requests to appropriate handlers"""
        try:
            if path == "/api/quote":
                self._handle_quote(params)
            elif path == "/api/profile2":
                self._handle_profile(params)
            elif path == "/api/news":
                self._handle_news(params)
            elif path == "/api/screener":
                self._handle_screener(params)
            elif path == "/api/stock/candle":
                self._handle_candle(params)
            elif path == "/api/search":
                self._handle_search(params)
            else:
                self.send_error_response(404, "Endpoint not found")
        except Exception as e:
            self.send_error_response(500, str(e))
    
    def _handle_quote(self, params):
        """Handle stock quote request"""
        symbol = self.get_param(params, 'symbol')
        if not symbol:
            self.send_error_response(400, "Symbol required")
            return
        
        cache_key = f"quote_{symbol}"
        url = f"https://finnhub.io/api/v1/quote?symbol={symbol}&token={config.FINNHUB_API_KEY}"
        data = fetch_api_data(url, "Finnhub", cache_key)
        
        if 'error' not in data:
            data['symbol'] = symbol.upper()
            data['timestamp'] = int(time.time())
        
        self.send_json_response(data)
    
    def _handle_profile(self, params):
        """Handle company profile request"""
        symbol = self.get_param(params, 'symbol')
        if not symbol:
            self.send_error_response(400, "Symbol required")
            return
        
        cache_key = f"profile_{symbol}"
        url = f"https://finnhub.io/api/v1/stock/profile2?symbol={symbol}&token={config.FINNHUB_API_KEY}"
        data = fetch_api_data(url, "Finnhub", cache_key)
        
        self.send_json_response(data)
    
    def _handle_news(self, params):
        """Handle news request"""
        category = self.get_param(params, 'category', 'general')
        cache_key = f"news_{category}"
        url = f"https://finnhub.io/api/v1/news?category={category}&token={config.FINNHUB_API_KEY}"
        data = fetch_api_data(url, "Finnhub", cache_key)
        self.send_json_response(data if isinstance(data, list) else [])
    
    def _handle_screener(self, params):
        """Handle stock screener request"""
        results = []
        for symbol in config.SCREENER_STOCKS:
            cache_key = f"quote_{symbol}"
            url = f"https://finnhub.io/api/v1/quote?symbol={symbol}&token={config.FINNHUB_API_KEY}"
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
    
    def _handle_candle(self, params):
        """Handle candlestick/price history request"""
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
            'apikey': config.TWELVE_DATA_API_KEY,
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
    
    def _handle_search(self, params):
        """Handle stock symbol search request"""
        query = self.get_param(params, 'query')
        if not query:
            self.send_error_response(400, "Query required")
            return
        
        cache_key = f"search_{query}"
        url = f"https://finnhub.io/api/v1/search?q={query}&token={config.FINNHUB_API_KEY}"
        data = fetch_api_data(url, "Finnhub", cache_key)
        
        self.send_json_response(data)
    
    def get_param(self, params, key, default=None):
        """Get parameter value from query string"""
        values = params.get(key, [])
        return values[0] if values else default
    
    def send_json_response(self, data):
        """Send JSON response"""
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def send_error_response(self, status_code, message):
        """Send error response"""
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"error": message}).encode())


def start_server():
    """Start the API server"""
    try:
        with socketserver.TCPServer(("", config.SERVER_PORT), StockAPIHandler) as httpd:
            print(f"✅ API Server running on port {config.SERVER_PORT}")
            httpd.serve_forever()
    except Exception as e:
        print(f"❌ Server error: {e}")


if __name__ == "__main__":
    start_server()

