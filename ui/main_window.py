"""
Main window for Stock Dashboard - Enhanced PyQt6 version with better UX
Includes navigation, search bar, keyboard shortcuts, and auto-refresh
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QCheckBox, QFrame, QScrollArea, QMenu, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QShortcut, QKeySequence, QAction
import config
from api_client import APIClient
from ui.widgets import SearchBar, StatusBar, CollapsibleFrame
from ui.components.charts_view import ChartsView
from ui.components.news_view import NewsView
from ui.components.screener_view import ScreenerView


class StockDashboard(QMainWindow):
    """Main dashboard window with enhanced features"""
    
    logoutRequested = pyqtSignal()
    
    def __init__(self, session_manager=None):
        super().__init__()
        
        # Session manager
        self.session_manager = session_manager
        
        # Initialize API client
        self.api_client = APIClient()
        
        # State variables
        self.current_symbol = 'AAPL'
        self.current_view = None
        self.current_view_name = 'charts'
        
        # Auto-refresh configuration
        self.auto_refresh = False
        self.refresh_interval = config.DEFAULT_REFRESH_INTERVAL
        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.start_refresh_timer)
        
        # Sidebar state
        self.sidebar_collapsed = False
        
        # Navigation buttons
        self.nav_buttons = {}
        
        # Load user preferences
        if self.session_manager:
            self.auto_refresh = self.session_manager.get_preference('auto_refresh', False)
        
        # Setup UI
        self.setup_ui()
        self.setup_keyboard_shortcuts()
        
        # Show default view
        default_view = 'charts'
        if self.session_manager:
            default_view = self.session_manager.get_preference('default_view', 'charts')
        
        if default_view == 'news':
            self.show_news()
        elif default_view == 'screener':
            self.show_screener()
        else:
            self.show_charts()
        
        # Start refresh timer
        if self.auto_refresh:
            self.refresh_timer.start(self.refresh_interval * 1000)
    
    def setup_ui(self):
        """Create the user interface"""
        # Window settings
        self.setWindowTitle(config.WINDOW_TITLE)
        self.resize(config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        self.setMinimumSize(config.WINDOW_MIN_WIDTH, config.WINDOW_MIN_HEIGHT)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(16, 16, 16, 0)
        main_layout.setSpacing(16)
        
        # Top toolbar
        toolbar = QWidget()
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(0, 0, 0, 0)
        
        # Logo/Title
        title_label = QLabel(config.WINDOW_TITLE)
        title_label.setProperty("class", "title")
        font = title_label.font()
        font.setPointSize(20)
        font.setBold(True)
        title_label.setFont(font)
        title_label.setStyleSheet(f"color: {config.COLORS['accent']};")
        toolbar_layout.addWidget(title_label)
        
        toolbar_layout.addSpacing(50)
        
        # Search bar
        self.search_bar = SearchBar()
        self.search_bar.searchRequested.connect(self.on_search)
        toolbar_layout.addWidget(self.search_bar)
        
        toolbar_layout.addStretch()
        
        # Auto-refresh toggle
        self.refresh_check = QCheckBox(f"Auto-refresh ({config.DEFAULT_REFRESH_INTERVAL}s)")
        self.refresh_check.setChecked(self.auto_refresh)
        self.refresh_check.stateChanged.connect(self.toggle_auto_refresh)
        self.refresh_check.setToolTip(f"Automatically refresh data every {config.DEFAULT_REFRESH_INTERVAL} seconds")
        toolbar_layout.addWidget(self.refresh_check)
        
        # Manual refresh button
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.manual_refresh)
        refresh_btn.setToolTip(f"Manual refresh ({config.SHORTCUTS['refresh']})")
        toolbar_layout.addWidget(refresh_btn)
        
        # User profile section
        if self.session_manager:
            username = self.session_manager.get_username()
            self.user_menu_btn = QPushButton(f"👤 {username}")
            
            user_menu = QMenu(self)
            user_menu.addAction("⚙️ Settings", self.show_settings)
            user_menu.addAction("❤️ Favorites", self.show_favorites_manager)
            user_menu.addSeparator()
            user_menu.addAction("🚪 Logout", self.handle_logout)
            
            self.user_menu_btn.setMenu(user_menu)
            self.user_menu_btn.setToolTip(f"Account: {username}")
            toolbar_layout.addWidget(self.user_menu_btn)
        
        main_layout.addWidget(toolbar)
        
        # Navigation bar
        nav_frame = QWidget()
        nav_layout = QHBoxLayout(nav_frame)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(8)
        
        nav_items = [
            ('charts', '📊 Charts', self.show_charts, config.SHORTCUTS['charts']),
            ('news', '📰 News', self.show_news, config.SHORTCUTS['news']),
            ('screener', '🔍 Stock Screener', self.show_screener, config.SHORTCUTS['screener'])
        ]
        
        for name, text, command, shortcut in nav_items:
            btn = QPushButton(text)
            btn.setProperty("class", "nav")
            btn.clicked.connect(command)
            btn.setToolTip(f"{text} ({shortcut})")
            nav_layout.addWidget(btn)
            self.nav_buttons[name] = btn
        
        nav_layout.addStretch()
        main_layout.addWidget(nav_frame)
        
        # Main container with sidebar
        main_container = QWidget()
        main_container_layout = QHBoxLayout(main_container)
        main_container_layout.setContentsMargins(0, 0, 0, 0)
        main_container_layout.setSpacing(16)
        
        # Left sidebar
        self.sidebar_container = QWidget()
        sidebar_layout = QVBoxLayout(self.sidebar_container)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        
        # Sidebar toggle button
        self.sidebar_toggle_btn = QPushButton("◀")
        self.sidebar_toggle_btn.setFixedWidth(30)
        self.sidebar_toggle_btn.clicked.connect(self.toggle_sidebar)
        sidebar_layout.addWidget(self.sidebar_toggle_btn)
        
        # Sidebar content with scrolling
        sidebar_scroll = QScrollArea()
        sidebar_scroll.setWidgetResizable(True)
        sidebar_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sidebar_scroll.setMaximumWidth(200)
        sidebar_scroll.setMinimumWidth(180)
        
        self.sidebar = QWidget()
        self.sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_scroll.setWidget(self.sidebar)
        sidebar_layout.addWidget(sidebar_scroll, 1)
        
        self.populate_sidebar()
        
        main_container_layout.addWidget(self.sidebar_container)
        
        # Right content area
        self.content_frame = QWidget()
        self.content_layout = QVBoxLayout(self.content_frame)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        main_container_layout.addWidget(self.content_frame, 1)
        
        main_layout.addWidget(main_container, 1)
        
        # Status bar
        self.status_bar = StatusBar()
        main_layout.addWidget(self.status_bar)
    
    def populate_sidebar(self):
        """Populate sidebar with favorites and popular stocks"""
        # Clear existing widgets
        while self.sidebar_layout.count():
            child = self.sidebar_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Show favorites if user is logged in
        if self.session_manager:
            favorites = self.session_manager.get_favorite_stocks()
            
            if favorites:
                fav_section = CollapsibleFrame("⭐ My Favorites")
                fav_content_layout = fav_section.get_content_layout()
                
                for symbol in favorites:
                    btn = QPushButton(symbol)
                    btn.clicked.connect(lambda checked, s=symbol: self.load_stock(s))
                    fav_content_layout.addWidget(btn)
                
                self.sidebar_layout.addWidget(fav_section)
                
                # Separator
                separator = QFrame()
                separator.setFrameShape(QFrame.Shape.HLine)
                separator.setStyleSheet(f"background-color: {config.COLORS['border']};")
                self.sidebar_layout.addWidget(separator)
        
        # Popular stocks section
        popular_section = CollapsibleFrame("📈 Popular Stocks")
        popular_content_layout = popular_section.get_content_layout()
        
        for symbol in config.POPULAR_STOCKS:
            btn = QPushButton(symbol)
            btn.clicked.connect(lambda checked, s=symbol: self.load_stock(s))
            popular_content_layout.addWidget(btn)
        
        self.sidebar_layout.addWidget(popular_section)
        self.sidebar_layout.addStretch()
    
    def toggle_sidebar(self):
        """Toggle sidebar visibility"""
        if self.sidebar_collapsed:
            self.sidebar_container.show()
            self.sidebar_toggle_btn.setText("◀")
            self.sidebar_collapsed = False
        else:
            self.sidebar_container.hide()
            self.sidebar_toggle_btn.setText("▶")
            self.sidebar_collapsed = True
    
    def setup_keyboard_shortcuts(self):
        """Setup keyboard shortcuts"""
        QShortcut(QKeySequence(config.SHORTCUTS['search'].replace('<', '').replace('>', '').replace('-', '+')), self).activated.connect(lambda: self.search_bar.entry.setFocus())
        QShortcut(QKeySequence(config.SHORTCUTS['refresh'].replace('<', '').replace('>', '').replace('-', '+')), self).activated.connect(self.manual_refresh)
        QShortcut(QKeySequence(config.SHORTCUTS['charts'].replace('<', '').replace('>', '').replace('-', '+')), self).activated.connect(self.show_charts)
        QShortcut(QKeySequence(config.SHORTCUTS['news'].replace('<', '').replace('>', '').replace('-', '+')), self).activated.connect(self.show_news)
        QShortcut(QKeySequence(config.SHORTCUTS['screener'].replace('<', '').replace('>', '').replace('-', '+')), self).activated.connect(self.show_screener)
        QShortcut(QKeySequence(config.SHORTCUTS['settings'].replace('<', '').replace('>', '').replace('-', '+')), self).activated.connect(self.show_settings)
        QShortcut(QKeySequence(config.SHORTCUTS['quit'].replace('<', '').replace('>', '').replace('-', '+')), self).activated.connect(self.close)
    
    def set_active_nav(self, view_name):
        """Set active navigation button"""
        for name, btn in self.nav_buttons.items():
            if name == view_name:
                btn.setProperty("class", "nav-active")
                btn.setStyleSheet("")  # Force style refresh
                btn.style().unpolish(btn)
                btn.style().polish(btn)
            else:
                btn.setProperty("class", "nav")
                btn.setStyleSheet("")
                btn.style().unpolish(btn)
                btn.style().polish(btn)
    
    def on_search(self, query):
        """Handle stock search"""
        query = query.strip().upper()
        
        if not query:
            self.update_status('error', "Please enter a stock symbol")
            return
        
        # Load the stock in charts view
        self.show_charts()
        self.load_stock(query)
    
    def load_stock(self, symbol):
        """Load stock data in charts view"""
        self.current_symbol = symbol.upper()
        
        # Switch to charts view if not already there
        if not isinstance(self.current_view, ChartsView):
            self.show_charts()
        
        # Load the stock
        if isinstance(self.current_view, ChartsView):
            self.current_view.load_stock(self.current_symbol)
    
    def show_charts(self):
        """Show charts view"""
        if self.current_view_name == 'charts':
            return
        
        self.clear_content()
        self.current_view_name = 'charts'
        self.set_active_nav('charts')
        
        self.current_view = ChartsView(
            self.api_client,
            status_callback=self.update_status,
            session_manager=self.session_manager
        )
        self.content_layout.addWidget(self.current_view)
        self.current_view.load_stock(self.current_symbol)
    
    def show_news(self):
        """Show news view"""
        if self.current_view_name == 'news':
            return
        
        self.clear_content()
        self.current_view_name = 'news'
        self.set_active_nav('news')
        
        self.current_view = NewsView(
            self.api_client,
            status_callback=self.update_status,
            session_manager=self.session_manager
        )
        self.content_layout.addWidget(self.current_view)
    
    def show_screener(self):
        """Show stock screener view"""
        if self.current_view_name == 'screener':
            return
        
        self.clear_content()
        self.current_view_name = 'screener'
        self.set_active_nav('screener')
        
        self.current_view = ScreenerView(
            self.api_client,
            status_callback=self.update_status,
            on_stock_select=self.on_screener_stock_select
        )
        self.content_layout.addWidget(self.current_view)
    
    def show_settings(self):
        """Show settings dialog"""
        from ui.components.settings_view import SettingsDialog
        
        dialog = SettingsDialog(
            self,
            self.session_manager,
            on_settings_changed=self.on_settings_changed
        )
        dialog.exec()
    
    def show_favorites_manager(self):
        """Show favorites manager dialog"""
        QMessageBox.information(
            self,
            "Favorites",
            "Use the sidebar to manage your favorite stocks.\n\n"
            "Click any stock in Popular Stocks to view it,\n"
            "and use the ⭐ button in the charts view to add favorites."
        )
    
    def on_settings_changed(self):
        """Handle settings changes"""
        # Reload preferences
        if self.session_manager:
            self.auto_refresh = self.session_manager.get_preference('auto_refresh', False)
            self.refresh_check.setChecked(self.auto_refresh)
        
        # Refresh sidebar
        self.populate_sidebar()
        
        self.update_status('success', "Settings updated")
    
    def on_screener_stock_select(self, symbol):
        """Handle stock selection from screener"""
        self.show_charts()
        self.load_stock(symbol)
    
    def clear_content(self):
        """Clear current content frame"""
        while self.content_layout.count():
            child = self.content_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        self.current_view = None
    
    def update_status(self, status_type, message):
        """Update status bar"""
        if status_type == 'loading':
            self.status_bar.set_loading(message)
        elif status_type == 'success':
            self.status_bar.set_success(message)
        elif status_type == 'error':
            self.status_bar.set_error(message)
        else:
            self.status_bar.set_info(message)
    
    def manual_refresh(self):
        """Manually refresh current view"""
        if self.current_view and hasattr(self.current_view, 'refresh'):
            self.current_view.refresh()
            self.update_status('info', "Refreshing...")
        else:
            self.update_status('error', "Cannot refresh this view")
    
    def toggle_auto_refresh(self, state):
        """Toggle auto-refresh"""
        self.auto_refresh = bool(state)
        status = "enabled" if self.auto_refresh else "disabled"
        self.update_status('info', f"Auto-refresh {status}")
        
        # Save preference
        if self.session_manager:
            self.session_manager.update_preference(auto_refresh=self.auto_refresh)
        
        # Start/stop timer
        if self.auto_refresh:
            self.refresh_timer.start(self.refresh_interval * 1000)
        else:
            self.refresh_timer.stop()
    
    def start_refresh_timer(self):
        """Background refresh timer"""
        if self.auto_refresh:
            self.manual_refresh()
    
    def handle_logout(self):
        """Handle user logout"""
        if self.session_manager:
            reply = QMessageBox.question(
                self,
                "Logout",
                "Are you sure you want to logout?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self.refresh_timer.stop()
                self.session_manager.logout()
                self.logoutRequested.emit()
                self.close()
    
    def closeEvent(self, event):
        """Handle window close event"""
        self.refresh_timer.stop()
        event.accept()


def create_dashboard(session_manager=None):
    """Create and return the dashboard instance"""
    return StockDashboard(session_manager)
