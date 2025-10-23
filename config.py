"""
Configuration file for Stock Dashboard (PyQt6 Version)
Manages API keys, application settings, and modern PyQt6 stylesheets
"""

import os
from datetime import timedelta

# API Configuration
FINNHUB_API_KEY = os.getenv('FINNHUB_API_KEY', 'd2v9gehr01qq994ipof0d2v9gehr01qq994ipofg')
TWELVE_DATA_API_KEY = os.getenv('TWELVE_DATA_API_KEY', '3db6851a978049e092a036a4c6b7210d')

# Server Configuration
SERVER_HOST = "localhost"
SERVER_PORT = 8000
CACHE_DURATION = 30

# Window Configuration
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 900
WINDOW_MIN_WIDTH = 1000
WINDOW_MIN_HEIGHT = 700
WINDOW_TITLE = "📈 InvStock Dashboard"

# Colors
COLORS = {
    'bg_primary': '#1e1e2e',
    'bg_secondary': '#2a2a3e',
    'bg_tertiary': '#343447',
    'bg_hover': '#35354a',
    'text_primary': '#ffffff',
    'text_secondary': '#b4b4b4',
    'accent': '#00aaff',
    'accent_hover': '#0099ee',
    'accent_active': '#0088dd',
    'positive': '#4ade80',
    'positive_dark': '#22c55e',
    'negative': '#f87171',
    'negative_dark': '#ef4444',
    'warning': '#fbbf24',
    'info': '#60a5fa',
    'border': '#555555',
    'border_light': '#666666',
    'focus': '#00aaff',
    'disabled': '#555555',
    'disabled_text': '#888888'
}

# Typography
TYPOGRAPHY = {
    'h1': ('Arial', 24, 'bold'),
    'h2': ('Arial', 20, 'bold'),
    'h3': ('Arial', 16, 'bold'),
    'h4': ('Arial', 14, 'bold'),
    'body': ('Arial', 11, 'normal'),
    'body_bold': ('Arial', 11, 'bold'),
    'body_large': ('Arial', 12, 'normal'),
    'caption': ('Arial', 9, 'normal'),
    'button': ('Arial', 11, 'bold'),
    'title': ('Arial', 20, 'bold')
}

# Spacing
SPACING = {
    'xs': 4,
    'sm': 8,
    'md': 16,
    'lg': 24,
    'xl': 32,
    'xxl': 48
}

# Stock Configuration
POPULAR_STOCKS = ['AAPL', 'GOOGL', 'TSLA', 'AMZN', 'MSFT', 'META', 'NFLX']
SCREENER_STOCKS = [
    'AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'META', 'NFLX', 
    'NVDA', 'AMD', 'INTC', 'JPM', 'BAC', 'WFC', 'GS', 'MS',
    'JNJ', 'PFE', 'UNH', 'ABBV', 'MRK', 'XOM', 'CVX', 'COP',
    'KO', 'PEP', 'WMT', 'HD', 'DIS', 'NFLX', 'CMCSA'
]

# Chart Configuration
CHART_PERIODS = {
    '1D': {'days': 1, 'resolution': '5'},
    '5D': {'days': 5, 'resolution': '15'},
    '1M': {'days': 30, 'resolution': 'D'},
    '3M': {'days': 90, 'resolution': 'D'},
    '1Y': {'days': 365, 'resolution': 'W'}
}

# Other Settings
DEFAULT_REFRESH_INTERVAL = 30
AUTH_ENABLED = True
SESSION_EXPIRY_DAYS = 7
DATABASE_PATH = "users.db"

# Keyboard Shortcuts
SHORTCUTS = {
    'search': '<Control-f>',
    'refresh': '<Control-r>',
    'charts': '<Control-1>',
    'news': '<Control-2>',
    'screener': '<Control-3>',
    'settings': '<Control-comma>',
    'quit': '<Control-q>'
}

# Screener Presets
SCREENER_PRESETS = {
    'All Stocks': {},
    'Top Gainers': {'min_change_pct': 3},
    'Top Losers': {'max_change_pct': -3},
    'Under $50': {'max_price': 50},
    'Over $100': {'min_price': 100},
    'High Volume': {'min_volume': 1000000}
}

# Feature Flags
FEATURES = {
    'search_autocomplete': True,
    'news_images': True,
    'advanced_charts': True,
    'export_data': True,
    'bookmarks': True
}

# Animation Settings
ANIMATION_DURATION = 200
HOVER_DELAY = 100
TOOLTIP_DELAY = 500

# PyQt6 Modern Stylesheet
QT_STYLESHEET = f"""
/* Global Application Style */
QWidget {{
    background-color: {COLORS['bg_primary']};
    color: {COLORS['text_primary']};
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 11pt;
}}

/* Main Window */
QMainWindow {{
    background-color: {COLORS['bg_primary']};
}}

/* Frames and Containers */
QFrame {{
    background-color: {COLORS['bg_primary']};
    border: none;
}}

QFrame[frameShape="4"] {{ /* StyledPanel */
    background-color: {COLORS['bg_secondary']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 8px;
}}

/* Buttons */
QPushButton {{
    background-color: {COLORS['bg_tertiary']};
    color: {COLORS['text_primary']};
    border: none;
    border-radius: 6px;
    padding: 10px 20px;
    font-weight: bold;
    font-size: 11pt;
}}

QPushButton:hover {{
    background-color: {COLORS['bg_hover']};
}}

QPushButton:pressed {{
    background-color: {COLORS['bg_secondary']};
}}

QPushButton:disabled {{
    background-color: {COLORS['disabled']};
    color: {COLORS['disabled_text']};
}}

QPushButton[class="accent"] {{
    background-color: {COLORS['accent']};
    color: white;
}}

QPushButton[class="accent"]:hover {{
    background-color: {COLORS['accent_hover']};
}}

QPushButton[class="accent"]:pressed {{
    background-color: {COLORS['accent_active']};
}}

QPushButton[class="nav"] {{
    background-color: {COLORS['bg_secondary']};
    border-radius: 6px;
    padding: 12px 24px;
}}

QPushButton[class="nav"]:hover {{
    background-color: {COLORS['bg_tertiary']};
}}

QPushButton[class="nav-active"] {{
    background-color: {COLORS['bg_tertiary']};
    color: {COLORS['accent']};
    border-left: 3px solid {COLORS['accent']};
}}

/* Labels */
QLabel {{
    background: transparent;
    color: {COLORS['text_primary']};
}}

QLabel[class="title"] {{
    font-size: 20pt;
    font-weight: bold;
    color: {COLORS['accent']};
}}

QLabel[class="heading"] {{
    font-size: 16pt;
    font-weight: bold;
}}

QLabel[class="caption"] {{
    font-size: 9pt;
    color: {COLORS['text_secondary']};
}}

/* Line Edits (Input Fields) */
QLineEdit {{
    background-color: {COLORS['bg_secondary']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 11pt;
}}

QLineEdit:focus {{
    border: 2px solid {COLORS['focus']};
    background-color: {COLORS['bg_tertiary']};
}}

QLineEdit:disabled {{
    background-color: {COLORS['disabled']};
    color: {COLORS['disabled_text']};
}}

/* Text Edits */
QTextEdit, QPlainTextEdit {{
    background-color: {COLORS['bg_secondary']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 8px;
}}

QTextEdit:focus, QPlainTextEdit:focus {{
    border: 2px solid {COLORS['focus']};
}}

/* Combo Boxes (Dropdowns) */
QComboBox {{
    background-color: {COLORS['bg_secondary']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 6px 12px;
    min-width: 100px;
}}

QComboBox:hover {{
    border: 1px solid {COLORS['border_light']};
}}

QComboBox:focus {{
    border: 2px solid {COLORS['focus']};
}}

QComboBox::drop-down {{
    border: none;
    padding-right: 10px;
}}

QComboBox::down-arrow {{
    image: url(none);
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 5px solid {COLORS['text_primary']};
    margin-right: 5px;
}}

QComboBox QAbstractItemView {{
    background-color: {COLORS['bg_secondary']};
    color: {COLORS['text_primary']};
    selection-background-color: {COLORS['accent']};
    selection-color: white;
    border: 1px solid {COLORS['border']};
    border-radius: 4px;
}}

/* Spin Boxes */
QSpinBox, QDoubleSpinBox {{
    background-color: {COLORS['bg_secondary']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 6px;
}}

QSpinBox:focus, QDoubleSpinBox:focus {{
    border: 2px solid {COLORS['focus']};
}}

/* Checkboxes */
QCheckBox {{
    spacing: 8px;
    color: {COLORS['text_primary']};
}}

QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid {COLORS['border']};
    background-color: {COLORS['bg_secondary']};
}}

QCheckBox::indicator:hover {{
    border-color: {COLORS['accent']};
}}

QCheckBox::indicator:checked {{
    background-color: {COLORS['accent']};
    border-color: {COLORS['accent']};
    image: url(none);
}}

/* Radio Buttons */
QRadioButton {{
    spacing: 8px;
    color: {COLORS['text_primary']};
}}

QRadioButton::indicator {{
    width: 18px;
    height: 18px;
    border-radius: 9px;
    border: 2px solid {COLORS['border']};
    background-color: {COLORS['bg_secondary']};
}}

QRadioButton::indicator:hover {{
    border-color: {COLORS['accent']};
}}

QRadioButton::indicator:checked {{
    background-color: {COLORS['accent']};
    border: 2px solid {COLORS['accent']};
}}

QRadioButton::indicator:checked::after {{
    width: 8px;
    height: 8px;
    border-radius: 4px;
    background-color: white;
}}

/* Sliders */
QSlider::groove:horizontal {{
    height: 6px;
    background: {COLORS['bg_secondary']};
    border-radius: 3px;
}}

QSlider::handle:horizontal {{
    background: {COLORS['accent']};
    width: 16px;
    height: 16px;
    border-radius: 8px;
    margin: -5px 0;
}}

QSlider::handle:horizontal:hover {{
    background: {COLORS['accent_hover']};
}}

/* Progress Bars */
QProgressBar {{
    background-color: {COLORS['bg_secondary']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    text-align: center;
    color: {COLORS['text_primary']};
    height: 20px;
}}

QProgressBar::chunk {{
    background-color: {COLORS['accent']};
    border-radius: 5px;
}}

/* Scroll Bars */
QScrollBar:vertical {{
    background-color: {COLORS['bg_secondary']};
    width: 12px;
    border-radius: 6px;
}}

QScrollBar::handle:vertical {{
    background-color: {COLORS['bg_hover']};
    border-radius: 6px;
    min-height: 30px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: {COLORS['border_light']};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QScrollBar:horizontal {{
    background-color: {COLORS['bg_secondary']};
    height: 12px;
    border-radius: 6px;
}}

QScrollBar::handle:horizontal {{
    background-color: {COLORS['bg_hover']};
    border-radius: 6px;
    min-width: 30px;
}}

QScrollBar::handle:horizontal:hover {{
    background-color: {COLORS['border_light']};
}}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0px;
}}

/* Tab Widgets */
QTabWidget::pane {{
    background-color: {COLORS['bg_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    top: -1px;
}}

QTabBar::tab {{
    background-color: {COLORS['bg_secondary']};
    color: {COLORS['text_secondary']};
    padding: 10px 20px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 2px;
}}

QTabBar::tab:selected {{
    background-color: {COLORS['bg_tertiary']};
    color: {COLORS['accent']};
    border-bottom: 2px solid {COLORS['accent']};
}}

QTabBar::tab:hover {{
    background-color: {COLORS['bg_hover']};
}}

/* Table/Tree Views */
QTableView, QTreeView {{
    background-color: {COLORS['bg_secondary']};
    alternate-background-color: {COLORS['bg_primary']};
    color: {COLORS['text_primary']};
    gridline-color: {COLORS['border']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
}}

QTableView::item, QTreeView::item {{
    padding: 8px;
    border: none;
}}

QTableView::item:selected, QTreeView::item:selected {{
    background-color: {COLORS['accent']};
    color: white;
}}

QTableView::item:hover, QTreeView::item:hover {{
    background-color: {COLORS['bg_hover']};
}}

QHeaderView::section {{
    background-color: {COLORS['bg_tertiary']};
    color: {COLORS['text_primary']};
    padding: 8px;
    border: none;
    border-right: 1px solid {COLORS['border']};
    border-bottom: 1px solid {COLORS['border']};
    font-weight: bold;
}}

QHeaderView::section:hover {{
    background-color: {COLORS['bg_hover']};
}}

/* List Views */
QListView {{
    background-color: {COLORS['bg_secondary']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
}}

QListView::item {{
    padding: 8px;
    border-radius: 4px;
}}

QListView::item:selected {{
    background-color: {COLORS['accent']};
    color: white;
}}

QListView::item:hover {{
    background-color: {COLORS['bg_hover']};
}}

/* Menus */
QMenu {{
    background-color: {COLORS['bg_secondary']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 4px;
}}

QMenu::item {{
    padding: 8px 30px 8px 20px;
    border-radius: 4px;
}}

QMenu::item:selected {{
    background-color: {COLORS['accent']};
    color: white;
}}

QMenu::separator {{
    height: 1px;
    background-color: {COLORS['border']};
    margin: 4px 10px;
}}

/* Menu Bar */
QMenuBar {{
    background-color: {COLORS['bg_secondary']};
    color: {COLORS['text_primary']};
}}

QMenuBar::item {{
    padding: 6px 12px;
    background-color: transparent;
}}

QMenuBar::item:selected {{
    background-color: {COLORS['bg_hover']};
    border-radius: 4px;
}}

QMenuBar::item:pressed {{
    background-color: {COLORS['accent']};
    color: white;
}}

/* Tool Bar */
QToolBar {{
    background-color: {COLORS['bg_secondary']};
    border: none;
    padding: 4px;
    spacing: 4px;
}}

QToolButton {{
    background-color: transparent;
    color: {COLORS['text_primary']};
    border: none;
    border-radius: 6px;
    padding: 8px;
}}

QToolButton:hover {{
    background-color: {COLORS['bg_hover']};
}}

QToolButton:pressed {{
    background-color: {COLORS['accent']};
    color: white;
}}

/* Status Bar */
QStatusBar {{
    background-color: {COLORS['bg_secondary']};
    color: {COLORS['text_primary']};
    border-top: 1px solid {COLORS['border']};
}}

QStatusBar::item {{
    border: none;
}}

/* Tool Tips */
QToolTip {{
    background-color: {COLORS['bg_tertiary']};
    color: {COLORS['text_primary']};
    border: 1px solid {COLORS['accent']};
    border-radius: 4px;
    padding: 6px;
    opacity: 230;
}}

/* Dialog Boxes */
QDialog {{
    background-color: {COLORS['bg_primary']};
}}

QMessageBox {{
    background-color: {COLORS['bg_primary']};
}}

/* Group Box */
QGroupBox {{
    background-color: transparent;
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    margin-top: 10px;
    padding-top: 10px;
    font-weight: bold;
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
    color: {COLORS['accent']};
}}

/* Splitter */
QSplitter::handle {{
    background-color: {COLORS['border']};
}}

QSplitter::handle:horizontal {{
    width: 2px;
}}

QSplitter::handle:vertical {{
    height: 2px;
}}

QSplitter::handle:hover {{
    background-color: {COLORS['accent']};
}}
"""
