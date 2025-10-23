"""
API Client for Stock Dashboard GUI
Handles communication with the local API server
"""

import urllib.request
import urllib.parse
import json
import config


class APIClient:
    """Client for making requests to the local API server"""
    
    def __init__(self):
        self.base_url = f"http://{config.SERVER_HOST}:{config.SERVER_PORT}/api"
    
    def _fetch(self, endpoint, params):
        """Make a request to the API server"""
        try:
            query = urllib.parse.urlencode(params)
            url = f"{self.base_url}/{endpoint}?{query}"
            
            with urllib.request.urlopen(url, timeout=10) as response:
                return json.loads(response.read().decode())
        except Exception as e:
            return {"error": str(e)}
    
    def get_quote(self, symbol):
        """Get stock quote"""
        return self._fetch('quote', {'symbol': symbol})
    
    def get_profile(self, symbol):
        """Get company profile"""
        return self._fetch('profile2', {'symbol': symbol})
    
    def get_news(self, category='general'):
        """Get market news"""
        return self._fetch('news', {'category': category})
    
    def get_screener(self):
        """Get stock screener data"""
        return self._fetch('screener', {})
    
    def get_candles(self, symbol, resolution, from_ts, to_ts):
        """Get candlestick/price history data"""
        return self._fetch('stock/candle', {
            'symbol': symbol,
            'resolution': resolution,
            'from': from_ts,
            'to': to_ts
        })
    
    def search_stocks(self, query):
        """Search for stocks by symbol or name"""
        return self._fetch('search', {'query': query})

