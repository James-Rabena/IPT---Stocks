"""
Reusable UI widgets and components with modern PyQt6 design
"""

from PyQt6.QtWidgets import (
    QWidget, QFrame, QPushButton, QLabel, QLineEdit, QVBoxLayout,
    QHBoxLayout, QProgressBar, QScrollArea, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QSize, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen, QFont
import config


class ModernFrame(QFrame):
    """Modern frame with enhanced styling"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {config.COLORS['bg_secondary']};
                border: 1px solid {config.COLORS['border']};
                border-radius: 8px;
            }}
        """)


class GradientButton(QPushButton):
    """Modern button with gradient and hover effects"""
    
    def __init__(self, text="Button", parent=None):
        super().__init__(text, parent)
        self.setMinimumHeight(40)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setProperty("class", "accent")


class LoadingIndicator(QWidget):
    """Animated loading indicator with modern spinner"""
    
    def __init__(self, text="Loading...", parent=None):
        super().__init__(parent)
        self.text = text
        self.rotation = 0
        self.is_animating = False
        
        # Setup UI
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Spinner label
        self.spinner_label = QLabel(self)
        self.spinner_label.setFixedSize(60, 60)
        self.spinner_label.setStyleSheet(f"background: transparent;")
        layout.addWidget(self.spinner_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # Text label
        self.text_label = QLabel(text)
        self.text_label.setStyleSheet(f"""
            color: {config.COLORS['text_secondary']};
            font-size: 12pt;
        """)
        layout.addWidget(self.text_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # Animation timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._animate)
        
    def start(self):
        """Start the loading animation"""
        self.is_animating = True
        self.timer.start(50)
        
    def stop(self):
        """Stop the loading animation"""
        self.is_animating = False
        self.timer.stop()
        
    def _animate(self):
        """Animate the spinner"""
        self.rotation = (self.rotation + 15) % 360
        self.spinner_label.update()
        
    def set_text(self, text):
        """Update loading text"""
        self.text = text
        self.text_label.setText(text)
        
    def paintEvent(self, event):
        """Custom paint for spinner"""
        super().paintEvent(event)
        if not self.is_animating:
            return
            
        painter = QPainter(self.spinner_label)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Draw spinning arc
        pen = QPen(QColor(config.COLORS['accent']))
        pen.setWidth(4)
        painter.setPen(pen)
        
        rect = self.spinner_label.rect().adjusted(5, 5, -5, -5)
        painter.drawArc(rect, self.rotation * 16, 90 * 16)


class SearchBar(QWidget):
    """Enhanced search bar with modern styling"""
    
    searchRequested = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.search_history = []
        self.setup_ui()
        
    def setup_ui(self):
        """Setup search bar UI"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Container
        container = QFrame(self)
        container.setStyleSheet(f"""
            QFrame {{
                background-color: {config.COLORS['bg_secondary']};
                border: 1px solid {config.COLORS['border']};
                border-radius: 6px;
            }}
        """)
        
        container_layout = QHBoxLayout(container)
        container_layout.setContentsMargins(8, 4, 8, 4)
        
        # Search icon
        icon_label = QLabel("🔍")
        icon_label.setStyleSheet("background: transparent; font-size: 14pt;")
        container_layout.addWidget(icon_label)
        
        # Search entry
        self.entry = QLineEdit()
        self.entry.setPlaceholderText("Search stocks (Ctrl+F)...")
        self.entry.setStyleSheet(f"""
            QLineEdit {{
                background: transparent;
                border: none;
                color: {config.COLORS['text_primary']};
                font-size: 12pt;
                padding: 4px;
            }}
        """)
        self.entry.returnPressed.connect(self._on_search)
        self.entry.textChanged.connect(self._on_text_changed)
        container_layout.addWidget(self.entry, 1)
        
        # Clear button
        self.clear_btn = QPushButton("✕")
        self.clear_btn.setFixedSize(24, 24)
        self.clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_btn.clicked.connect(self.clear)
        self.clear_btn.hide()
        container_layout.addWidget(self.clear_btn)
        
        # Search button
        self.search_btn = QPushButton("Search")
        self.search_btn.setProperty("class", "accent")
        self.search_btn.clicked.connect(self._on_search)
        container_layout.addWidget(self.search_btn)
        
        layout.addWidget(container)
        
    def _on_text_changed(self, text):
        """Handle text change"""
        self.clear_btn.setVisible(bool(text))
        
    def _on_search(self):
        """Handle search"""
        query = self.entry.text().strip()
        if query:
            if query.upper() not in [s.upper() for s in self.search_history]:
                self.search_history.insert(0, query.upper())
                self.search_history = self.search_history[:10]
            self.searchRequested.emit(query)
        
    def clear(self):
        """Clear search entry"""
        self.entry.clear()
        self.entry.setFocus()
        
    def get_query(self):
        """Get current search query"""
        return self.entry.text().strip()


class StatusBar(QWidget):
    """Enhanced status bar with modern styling"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.auto_clear_timer = QTimer(self)
        self.auto_clear_timer.timeout.connect(self.set_ready)
        self.set_ready()
        
    def setup_ui(self):
        """Setup status bar UI"""
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {config.COLORS['bg_secondary']};
                border-top: 1px solid {config.COLORS['border']};
            }}
        """)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 8, 16, 8)
        
        self.label = QLabel("✅ Ready")
        self.label.setStyleSheet(f"color: {config.COLORS['text_primary']};")
        layout.addWidget(self.label)
        
    def set_ready(self):
        """Set ready status"""
        self.auto_clear_timer.stop()
        self.label.setText("✅ Ready")
        self.label.setStyleSheet(f"color: {config.COLORS['text_primary']};")
        
    def set_loading(self, message="Loading..."):
        """Set loading status"""
        self.auto_clear_timer.stop()
        self.label.setText(f"⏳ {message}")
        self.label.setStyleSheet(f"color: {config.COLORS['info']};")
        
    def set_success(self, message):
        """Set success status"""
        self.auto_clear_timer.stop()
        self.label.setText(f"✅ {message}")
        self.label.setStyleSheet(f"color: {config.COLORS['positive']};")
        self.auto_clear_timer.start(3000)
        
    def set_error(self, message):
        """Set error status"""
        self.auto_clear_timer.stop()
        self.label.setText(f"⚠️ {message}")
        self.label.setStyleSheet(f"color: {config.COLORS['negative']};")
        self.auto_clear_timer.start(5000)
        
    def set_info(self, message):
        """Set info status"""
        self.auto_clear_timer.stop()
        self.label.setText(f"ℹ️ {message}")
        self.label.setStyleSheet(f"color: {config.COLORS['info']};")
        self.auto_clear_timer.start(3000)


class MetricCard(QFrame):
    """Enhanced metric card with modern glassmorphism effect"""
    
    def __init__(self, label, value="--", icon="", trend=None, parent=None):
        super().__init__(parent)
        self.setup_ui(label, value, icon, trend)
        
    def setup_ui(self, label, value, icon, trend):
        """Setup metric card UI"""
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {config.COLORS['bg_secondary']};
                border: 1px solid {config.COLORS['border']};
                border-radius: 8px;
                padding: 12px;
            }}
            QFrame:hover {{
                border: 2px solid {config.COLORS['accent']};
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(4)
        
        # Label
        label_text = f"{icon} {label}" if icon else label
        self.label_widget = QLabel(label_text)
        self.label_widget.setStyleSheet(f"""
            color: {config.COLORS['text_secondary']};
            font-size: 9pt;
            background: transparent;
        """)
        layout.addWidget(self.label_widget)
        
        # Value with trend
        value_layout = QHBoxLayout()
        value_layout.setSpacing(4)
        
        self.value_label = QLabel(value)
        self.value_label.setStyleSheet(f"""
            color: {config.COLORS['text_primary']};
            font-size: 14pt;
            font-weight: bold;
            background: transparent;
        """)
        value_layout.addWidget(self.value_label)
        
        self.trend_label = QLabel()
        self.trend_label.setStyleSheet(f"""
            color: {config.COLORS['text_secondary']};
            background: transparent;
        """)
        value_layout.addWidget(self.trend_label)
        value_layout.addStretch()
        
        layout.addLayout(value_layout)
        
        if trend:
            self.set_trend(trend)
            
    def set_value(self, value, color=None):
        """Update the metric value"""
        self.value_label.setText(value)
        if color:
            self.value_label.setStyleSheet(f"""
                color: {color};
                font-size: 14pt;
                font-weight: bold;
                background: transparent;
            """)
            
    def set_trend(self, trend):
        """Set trend indicator"""
        if trend == 'up':
            self.trend_label.setText('↗️')
            self.trend_label.setStyleSheet(f"color: {config.COLORS['positive']}; background: transparent;")
        elif trend == 'down':
            self.trend_label.setText('↘️')
            self.trend_label.setStyleSheet(f"color: {config.COLORS['negative']}; background: transparent;")
        else:
            self.trend_label.setText('→')
            self.trend_label.setStyleSheet(f"color: {config.COLORS['text_secondary']}; background: transparent;")


class CollapsibleFrame(QWidget):
    """Collapsible frame with smooth animation"""
    
    def __init__(self, title="", parent=None):
        super().__init__(parent)
        self.is_expanded = True
        self.title = title
        self.setup_ui()
        
    def setup_ui(self):
        """Setup collapsible frame UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header button
        self.toggle_btn = QPushButton(f"▼ {self.title}")
        self.toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_btn.clicked.connect(self.toggle)
        layout.addWidget(self.toggle_btn)
        
        # Content frame
        self.content_frame = QWidget()
        self.content_layout = QVBoxLayout(self.content_frame)
        layout.addWidget(self.content_frame)
        
    def toggle(self):
        """Toggle expanded/collapsed state"""
        if self.is_expanded:
            self.content_frame.hide()
            self.toggle_btn.setText(f"▶ {self.title}")
            self.is_expanded = False
        else:
            self.content_frame.show()
            self.toggle_btn.setText(f"▼ {self.title}")
            self.is_expanded = True
            
    def get_content_frame(self):
        """Get the content frame"""
        return self.content_frame
    
    def get_content_layout(self):
        """Get the content layout"""
        return self.content_layout


class ScrollArea(QScrollArea):
    """Custom scroll area with modern styling"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setFrameShape(QFrame.Shape.NoFrame)


def setup_styles():
    """
    Configure PyQt6 styles - This function is kept for compatibility
    but the actual styling is done via QSS in config.py
    """
    # Styles are now applied via QT_STYLESHEET in config.py
    # This function is kept for API compatibility
    pass
