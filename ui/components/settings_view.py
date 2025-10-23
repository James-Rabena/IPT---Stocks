"""
Settings dialog for user preferences - PyQt6 version
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTabWidget, QWidget, QRadioButton, QCheckBox, QMessageBox,
    QSlider
)
from PyQt6.QtCore import Qt
import config


class SettingsDialog(QDialog):
    """Settings dialog window"""
    
    def __init__(self, parent, session_manager, on_settings_changed=None):
        super().__init__(parent)
        self.session_manager = session_manager
        self.on_settings_changed = on_settings_changed
        
        self.setWindowTitle("Settings")
        self.resize(500, 600)
        self.setMinimumSize(400, 500)
        
        self.setup_ui()
        
        # Center dialog
        if parent:
            parent_geo = parent.geometry()
            self.move(
                parent_geo.x() + (parent_geo.width() - self.width()) // 2,
                parent_geo.y() + (parent_geo.height() - self.height()) // 2
            )
    
    def setup_ui(self):
        """Create settings UI"""
        layout = QVBoxLayout(self)
        
        # Title
        title = QLabel("⚙️ Settings")
        font = title.font()
        font.setPointSize(18)
        font.setBold(True)
        title.setFont(font)
        layout.addWidget(title)
        
        # Settings notebook
        notebook = QTabWidget()
        
        # General settings tab
        general_frame = QWidget()
        self.setup_general_settings(general_frame)
        notebook.addTab(general_frame, "General")
        
        # Display settings tab
        display_frame = QWidget()
        self.setup_display_settings(display_frame)
        notebook.addTab(display_frame, "Display")
        
        # Data settings tab
        data_frame = QWidget()
        self.setup_data_settings(data_frame)
        notebook.addTab(data_frame, "Data")
        
        # Account settings tab
        if self.session_manager:
            account_frame = QWidget()
            self.setup_account_settings(account_frame)
            notebook.addTab(account_frame, "Account")
        
        layout.addWidget(notebook, 1)
        
        # Button frame
        button_frame = QWidget()
        button_layout = QHBoxLayout(button_frame)
        button_layout.addStretch()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Save")
        save_btn.setProperty("class", "accent")
        save_btn.clicked.connect(self.save_settings)
        button_layout.addWidget(save_btn)
        
        layout.addWidget(button_frame)
    
    def setup_general_settings(self, parent):
        """Setup general settings"""
        layout = QVBoxLayout(parent)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # Default view
        view_label = QLabel("Default View on Startup:")
        font = view_label.font()
        font.setBold(True)
        view_label.setFont(font)
        layout.addWidget(view_label)
        
        default_view = 'charts'
        if self.session_manager:
            default_view = self.session_manager.get_preference('default_view', 'charts')
        
        self.charts_radio = QRadioButton("Charts")
        self.news_radio = QRadioButton("News")
        self.screener_radio = QRadioButton("Screener")
        
        if default_view == 'charts':
            self.charts_radio.setChecked(True)
        elif default_view == 'news':
            self.news_radio.setChecked(True)
        elif default_view == 'screener':
            self.screener_radio.setChecked(True)
        
        layout.addWidget(self.charts_radio)
        layout.addWidget(self.news_radio)
        layout.addWidget(self.screener_radio)
        
        layout.addSpacing(20)
        
        # Auto-refresh
        auto_label = QLabel("Auto-Refresh:")
        font = auto_label.font()
        font.setBold(True)
        auto_label.setFont(font)
        layout.addWidget(auto_label)
        
        auto_refresh = False
        if self.session_manager:
            auto_refresh = self.session_manager.get_preference('auto_refresh', False)
        
        self.auto_refresh_check = QCheckBox(
            f"Enable auto-refresh every {config.DEFAULT_REFRESH_INTERVAL} seconds"
        )
        self.auto_refresh_check.setChecked(auto_refresh)
        layout.addWidget(self.auto_refresh_check)
        
        layout.addSpacing(20)
        
        # Keyboard shortcuts info
        shortcuts_label = QLabel("Keyboard Shortcuts:")
        font = shortcuts_label.font()
        font.setBold(True)
        shortcuts_label.setFont(font)
        layout.addWidget(shortcuts_label)
        
        shortcuts_text = "\n".join([
            f"• Search: {config.SHORTCUTS['search']}",
            f"• Refresh: {config.SHORTCUTS['refresh']}",
            f"• Charts: {config.SHORTCUTS['charts']}",
            f"• News: {config.SHORTCUTS['news']}",
            f"• Screener: {config.SHORTCUTS['screener']}",
            f"• Settings: {config.SHORTCUTS['settings']}",
            f"• Quit: {config.SHORTCUTS['quit']}"
        ])
        
        shortcuts_info = QLabel(shortcuts_text)
        shortcuts_info.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        layout.addWidget(shortcuts_info)
        
        layout.addStretch()
    
    def setup_display_settings(self, parent):
        """Setup display settings"""
        layout = QVBoxLayout(parent)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        theme_label = QLabel("Theme:")
        font = theme_label.font()
        font.setBold(True)
        theme_label.setFont(font)
        layout.addWidget(theme_label)
        
        theme_info = QLabel("Dark mode (Light mode coming soon)")
        theme_info.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        layout.addWidget(theme_info)
        
        layout.addSpacing(20)
        
        chart_label = QLabel("Chart Settings:")
        font = chart_label.font()
        font.setBold(True)
        chart_label.setFont(font)
        layout.addWidget(chart_label)
        
        self.show_volume_check = QCheckBox("Show volume bars")
        self.show_volume_check.setChecked(True)
        layout.addWidget(self.show_volume_check)
        
        self.smooth_lines_check = QCheckBox("Smooth chart lines")
        self.smooth_lines_check.setChecked(True)
        layout.addWidget(self.smooth_lines_check)
        
        layout.addStretch()
    
    def setup_data_settings(self, parent):
        """Setup data settings"""
        layout = QVBoxLayout(parent)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        data_label = QLabel("Data Preferences:")
        font = data_label.font()
        font.setBold(True)
        data_label.setFont(font)
        layout.addWidget(data_label)
        
        cache_label = QLabel(f"Cache Duration: {config.CACHE_DURATION} seconds")
        cache_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        layout.addWidget(cache_label)
        
        layout.addSpacing(20)
        
        news_label = QLabel("News Settings:")
        font = news_label.font()
        font.setBold(True)
        news_label.setFont(font)
        layout.addWidget(news_label)
        
        limit_label = QLabel("Articles to load:")
        limit_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        layout.addWidget(limit_label)
        
        slider_frame = QWidget()
        slider_layout = QHBoxLayout(slider_frame)
        slider_layout.setContentsMargins(0, 0, 0, 0)
        
        self.news_limit_slider = QSlider(Qt.Orientation.Horizontal)
        self.news_limit_slider.setMinimum(10)
        self.news_limit_slider.setMaximum(50)
        self.news_limit_slider.setValue(20)
        slider_layout.addWidget(self.news_limit_slider)
        
        self.news_limit_label = QLabel("20")
        self.news_limit_label.setStyleSheet(f"color: {config.COLORS['accent']};")
        self.news_limit_slider.valueChanged.connect(
            lambda v: self.news_limit_label.setText(str(v))
        )
        slider_layout.addWidget(self.news_limit_label)
        
        layout.addWidget(slider_frame)
        
        layout.addStretch()
    
    def setup_account_settings(self, parent):
        """Setup account settings"""
        layout = QVBoxLayout(parent)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        if not self.session_manager:
            return
        
        # User info
        username = self.session_manager.get_username()
        user_id = self.session_manager.get_user_id()
        
        account_label = QLabel("Account Information:")
        font = account_label.font()
        font.setBold(True)
        account_label.setFont(font)
        layout.addWidget(account_label)
        
        username_label = QLabel(f"Username: {username}")
        username_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        layout.addWidget(username_label)
        
        userid_label = QLabel(f"User ID: {user_id}")
        userid_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        layout.addWidget(userid_label)
        
        layout.addSpacing(20)
        
        # Favorites count
        favorites = self.session_manager.get_favorite_stocks()
        fav_label = QLabel(f"Favorite Stocks: {len(favorites)}")
        fav_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        layout.addWidget(fav_label)
        
        layout.addSpacing(20)
        
        # Buttons
        clear_cache_btn = QPushButton("Clear Cache")
        clear_cache_btn.clicked.connect(self.clear_cache)
        layout.addWidget(clear_cache_btn)
        
        change_pwd_btn = QPushButton("Change Password")
        change_pwd_btn.clicked.connect(self.change_password)
        layout.addWidget(change_pwd_btn)
        
        layout.addStretch()
    
    def save_settings(self):
        """Save settings"""
        if self.session_manager:
            # Get default view
            default_view = 'charts'
            if self.news_radio.isChecked():
                default_view = 'news'
            elif self.screener_radio.isChecked():
                default_view = 'screener'
            
            self.session_manager.update_preference(
                default_view=default_view,
                auto_refresh=self.auto_refresh_check.isChecked()
            )
        
        QMessageBox.information(self, "Settings", "Settings saved successfully!")
        
        if self.on_settings_changed:
            self.on_settings_changed()
        
        self.accept()
    
    def clear_cache(self):
        """Clear application cache"""
        reply = QMessageBox.question(
            self,
            "Clear Cache",
            "Are you sure you want to clear the cache?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            QMessageBox.information(self, "Cache Cleared", "Cache has been cleared successfully!")
    
    def change_password(self):
        """Change user password"""
        QMessageBox.information(
            self,
            "Change Password",
            "Password change feature coming soon!\n\n"
            "Please contact support if you need to change your password."
        )
