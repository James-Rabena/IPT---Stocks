"""
Advanced charting with matplotlib (optional)
Provides enhanced charts with technical indicators when matplotlib is available
"""

import tkinter as tk
from tkinter import ttk
import config

# Try to import matplotlib
try:
    import matplotlib
    matplotlib.use('TkAgg')
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
    from matplotlib.figure import Figure
    import matplotlib.pyplot as plt
    from matplotlib.dates import DateFormatter
    import matplotlib.dates as mdates
    from datetime import datetime
    
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False


class AdvancedChartWidget(ttk.Frame):
    """Advanced chart widget using matplotlib"""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        if not MATPLOTLIB_AVAILABLE:
            # Show fallback message
            ttk.Label(
                self,
                text="📊 Install matplotlib for advanced charts:\npip install matplotlib",
                font=config.TYPOGRAPHY['body_large'],
                foreground=config.COLORS['text_secondary'],
                justify='center'
            ).pack(expand=True)
            return
        
        self.figure = None
        self.canvas = None
        self.toolbar = None
        self.ax = None
        
        self.setup_chart()
    
    def setup_chart(self):
        """Setup matplotlib chart"""
        # Create figure with dark theme
        self.figure = Figure(figsize=(10, 6), dpi=100)
        self.figure.patch.set_facecolor(config.COLORS['bg_secondary'])
        
        self.ax = self.figure.add_subplot(111)
        self.ax.set_facecolor(config.COLORS['bg_primary'])
        
        # Style axes
        self.ax.spines['bottom'].set_color(config.COLORS['border'])
        self.ax.spines['top'].set_color(config.COLORS['border'])
        self.ax.spines['left'].set_color(config.COLORS['border'])
        self.ax.spines['right'].set_color(config.COLORS['border'])
        self.ax.tick_params(colors=config.COLORS['text_secondary'])
        self.ax.xaxis.label.set_color(config.COLORS['text_primary'])
        self.ax.yaxis.label.set_color(config.COLORS['text_primary'])
        self.ax.title.set_color(config.COLORS['text_primary'])
        
        # Create canvas
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.draw()
        
        # Add toolbar
        toolbar_frame = ttk.Frame(self)
        toolbar_frame.pack(side='bottom', fill='x')
        
        self.toolbar = NavigationToolbar2Tk(self.canvas, toolbar_frame)
        self.toolbar.update()
        
        # Pack canvas
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def plot_candlestick(self, timestamps, opens, highs, lows, closes, symbol):
        """Plot candlestick chart"""
        if not MATPLOTLIB_AVAILABLE or not self.ax:
            return
        
        self.ax.clear()
        
        # Convert timestamps to datetime
        dates = [datetime.fromtimestamp(ts) for ts in timestamps]
        
        # Create candlestick-like visualization
        for i in range(len(dates)):
            date = mdates.date2num(dates[i])
            open_price = opens[i]
            close_price = closes[i]
            high_price = highs[i]
            low_price = lows[i]
            
            # Determine color
            color = config.COLORS['positive'] if close_price >= open_price else config.COLORS['negative']
            
            # Draw high-low line
            self.ax.plot([date, date], [low_price, high_price], 
                        color=color, linewidth=1, alpha=0.8)
            
            # Draw open-close bar
            height = abs(close_price - open_price)
            bottom = min(open_price, close_price)
            self.ax.bar(date, height, bottom=bottom, width=0.6, 
                       color=color, alpha=0.6, edgecolor=color)
        
        # Format x-axis
        self.ax.xaxis.set_major_formatter(DateFormatter('%Y-%m-%d'))
        self.figure.autofmt_xdate()
        
        # Labels
        self.ax.set_xlabel('Date', color=config.COLORS['text_primary'])
        self.ax.set_ylabel('Price ($)', color=config.COLORS['text_primary'])
        self.ax.set_title(f'{symbol} Price Chart', color=config.COLORS['text_primary'])
        
        # Grid
        self.ax.grid(True, alpha=0.2, color=config.COLORS['border'])
        
        # Update colors
        self.ax.spines['bottom'].set_color(config.COLORS['border'])
        self.ax.spines['top'].set_color(config.COLORS['border'])
        self.ax.spines['left'].set_color(config.COLORS['border'])
        self.ax.spines['right'].set_color(config.COLORS['border'])
        self.ax.tick_params(colors=config.COLORS['text_secondary'])
        
        self.canvas.draw()
    
    def plot_line(self, timestamps, prices, symbol, moving_average=None):
        """Plot line chart with optional moving average"""
        if not MATPLOTLIB_AVAILABLE or not self.ax:
            return
        
        self.ax.clear()
        
        # Convert timestamps to datetime
        dates = [datetime.fromtimestamp(ts) for ts in timestamps]
        
        # Plot price line
        self.ax.plot(dates, prices, 
                    color=config.COLORS['accent'], 
                    linewidth=2, 
                    label='Price',
                    alpha=0.9)
        
        # Fill under curve
        self.ax.fill_between(dates, prices, 
                            alpha=0.2, 
                            color=config.COLORS['accent'])
        
        # Plot moving average if provided
        if moving_average:
            self.ax.plot(dates, moving_average,
                        color=config.COLORS['warning'],
                        linewidth=1.5,
                        linestyle='--',
                        label='MA',
                        alpha=0.7)
        
        # Format x-axis
        self.ax.xaxis.set_major_formatter(DateFormatter('%Y-%m-%d'))
        self.figure.autofmt_xdate()
        
        # Labels
        self.ax.set_xlabel('Date', color=config.COLORS['text_primary'])
        self.ax.set_ylabel('Price ($)', color=config.COLORS['text_primary'])
        self.ax.set_title(f'{symbol} Price Chart', color=config.COLORS['text_primary'])
        
        # Legend
        self.ax.legend(facecolor=config.COLORS['bg_secondary'], 
                      edgecolor=config.COLORS['border'],
                      labelcolor=config.COLORS['text_primary'])
        
        # Grid
        self.ax.grid(True, alpha=0.2, color=config.COLORS['border'])
        
        # Update colors
        self.ax.spines['bottom'].set_color(config.COLORS['border'])
        self.ax.spines['top'].set_color(config.COLORS['border'])
        self.ax.spines['left'].set_color(config.COLORS['border'])
        self.ax.spines['right'].set_color(config.COLORS['border'])
        self.ax.tick_params(colors=config.COLORS['text_secondary'])
        
        self.canvas.draw()
    
    def plot_volume(self, timestamps, volumes, prices):
        """Plot volume bars with price overlay"""
        if not MATPLOTLIB_AVAILABLE or not self.ax:
            return
        
        self.ax.clear()
        
        # Create second y-axis for price
        ax2 = self.ax.twinx()
        
        # Convert timestamps to datetime
        dates = [datetime.fromtimestamp(ts) for ts in timestamps]
        
        # Plot volume bars
        colors = [config.COLORS['positive'] if prices[i] >= prices[i-1] else config.COLORS['negative'] 
                 for i in range(len(prices))]
        colors[0] = config.COLORS['positive']  # First bar default
        
        self.ax.bar(dates, volumes, width=0.6, color=colors, alpha=0.6, label='Volume')
        
        # Plot price line on second axis
        ax2.plot(dates, prices, color=config.COLORS['accent'], linewidth=2, label='Price')
        
        # Format
        self.ax.xaxis.set_major_formatter(DateFormatter('%Y-%m-%d'))
        self.figure.autofmt_xdate()
        
        # Labels
        self.ax.set_xlabel('Date', color=config.COLORS['text_primary'])
        self.ax.set_ylabel('Volume', color=config.COLORS['text_primary'])
        ax2.set_ylabel('Price ($)', color=config.COLORS['text_primary'])
        
        # Update colors for both axes
        for ax in [self.ax, ax2]:
            ax.spines['bottom'].set_color(config.COLORS['border'])
            ax.spines['top'].set_color(config.COLORS['border'])
            ax.spines['left'].set_color(config.COLORS['border'])
            ax.spines['right'].set_color(config.COLORS['border'])
            ax.tick_params(colors=config.COLORS['text_secondary'])
        
        self.ax.grid(True, alpha=0.2, color=config.COLORS['border'])
        
        self.canvas.draw()
    
    def clear(self):
        """Clear the chart"""
        if self.ax:
            self.ax.clear()
            if self.canvas:
                self.canvas.draw()


def calculate_moving_average(prices, period=20):
    """Calculate simple moving average"""
    if len(prices) < period:
        return None
    
    ma = []
    for i in range(len(prices)):
        if i < period - 1:
            ma.append(None)
        else:
            avg = sum(prices[i-period+1:i+1]) / period
            ma.append(avg)
    
    return ma


def is_matplotlib_available():
    """Check if matplotlib is available"""
    return MATPLOTLIB_AVAILABLE

