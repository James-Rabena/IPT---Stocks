"""
News view component - Enhanced with PyQt6
Displays market news articles with filters and bookmarks
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QScrollArea, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer, QUrl
from PyQt6.QtGui import QDesktopServices
from datetime import datetime
import threading
import config


class NewsView(QWidget):
    """Enhanced view for displaying market news"""
    
    def __init__(self, api_client, status_callback=None, session_manager=None):
        super().__init__()
        self.api_client = api_client
        self.status_callback = status_callback
        self.session_manager = session_manager
        self.current_category = 'general'
        self.bookmarked_articles = []
        self.all_news_data = []
        
        # Load bookmarks
        if self.session_manager:
            self.bookmarked_articles = self.session_manager.get_preference('bookmarked_news', [])
        
        self.setup_ui()
        self.load_news()
    
    def setup_ui(self):
        """Setup the news view UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        
        # Header
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title = QLabel("📰 Market News")
        font = title.font()
        font.setPointSize(18)
        font.setBold(True)
        title.setFont(font)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Bookmarks button
        if self.session_manager and config.FEATURES['bookmarks']:
            bookmarks_btn = QPushButton("🔖 Bookmarks")
            bookmarks_btn.clicked.connect(self.show_bookmarks)
            bookmarks_btn.setToolTip(f"{len(self.bookmarked_articles)} saved articles")
            header_layout.addWidget(bookmarks_btn)
        
        # Refresh button
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.refresh)
        refresh_btn.setToolTip("Refresh news feed")
        header_layout.addWidget(refresh_btn)
        
        layout.addWidget(header)
        
        # Filter frame
        filter_frame = QWidget()
        filter_layout = QHBoxLayout(filter_frame)
        filter_layout.setContentsMargins(0, 0, 0, 0)
        
        filter_label = QLabel("Category:")
        font = filter_label.font()
        font.setBold(True)
        filter_label.setFont(font)
        filter_layout.addWidget(filter_label)
        
        categories = ['general', 'forex', 'crypto', 'merger']
        self.category_buttons = {}
        
        for category in categories:
            btn = QPushButton(category.capitalize())
            btn.setProperty("class", "nav-active" if category == self.current_category else "nav")
            btn.clicked.connect(lambda checked, c=category: self.filter_by_category(c))
            filter_layout.addWidget(btn)
            self.category_buttons[category] = btn
        
        filter_layout.addSpacing(20)
        
        # Search filter
        search_label = QLabel("Filter:")
        font = search_label.font()
        font.setBold(True)
        search_label.setFont(font)
        filter_layout.addWidget(search_label)
        
        self.filter_entry = QLineEdit()
        self.filter_entry.setPlaceholderText("Search articles...")
        self.filter_entry.textChanged.connect(self._apply_filter)
        filter_layout.addWidget(self.filter_entry)
        
        clear_btn = QPushButton("Clear")
        clear_btn.clicked.connect(self._clear_filter)
        filter_layout.addWidget(clear_btn)
        
        filter_layout.addStretch()
        layout.addWidget(filter_frame)
        
        # News scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.scrollable_frame = QWidget()
        self.scrollable_layout = QVBoxLayout(self.scrollable_frame)
        self.scrollable_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        scroll_area.setWidget(self.scrollable_frame)
        layout.addWidget(scroll_area, 1)
    
    def load_news(self, category='general'):
        """Load news articles"""
        self.current_category = category
        
        # Update category buttons
        for cat, btn in self.category_buttons.items():
            if cat == category:
                btn.setProperty("class", "nav-active")
            else:
                btn.setProperty("class", "nav")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        
        if self.status_callback:
            self.status_callback('loading', f"Loading {category} news...")
        
        # Clear existing news
        while self.scrollable_layout.count():
            child = self.scrollable_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Show loading message
        loading_label = QLabel("⏳ Loading news...")
        font = loading_label.font()
        font.setPointSize(14)
        loading_label.setFont(font)
        loading_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        loading_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        self.scrollable_layout.addWidget(loading_label)
        
        # Fetch news in background
        def fetch_news():
            news_data = self.api_client.get_news(category)
            QTimer.singleShot(0, lambda: self._display_news(news_data))
        
        threading.Thread(target=fetch_news, daemon=True).start()
    
    def filter_by_category(self, category):
        """Filter news by category"""
        self.load_news(category)
    
    def _apply_filter(self):
        """Apply text filter"""
        filter_text = self.filter_entry.text().strip().lower()
        
        # Clear and reload
        while self.scrollable_layout.count():
            child = self.scrollable_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        if not filter_text:
            for article in self.all_news_data[:20]:
                self._create_article_card(article)
        else:
            filtered = [
                article for article in self.all_news_data
                if filter_text in article.get('headline', '').lower() or
                   filter_text in article.get('summary', '').lower() or
                   filter_text in article.get('source', '').lower()
            ]
            
            for article in filtered[:20]:
                self._create_article_card(article)
            
            if self.status_callback:
                self.status_callback('info', f"Found {len(filtered)} articles")
    
    def _clear_filter(self):
        """Clear text filter"""
        self.filter_entry.clear()
    
    def _display_news(self, news_data):
        """Display news articles"""
        # Clear loading message
        while self.scrollable_layout.count():
            child = self.scrollable_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        if not news_data or (isinstance(news_data, dict) and 'error' in news_data):
            error_label = QLabel("📭 No news available")
            font = error_label.font()
            font.setPointSize(16)
            error_label.setFont(font)
            error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            error_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
            self.scrollable_layout.addWidget(error_label)
            
            if self.status_callback:
                self.status_callback('error', "No news available")
            return
        
        self.all_news_data = news_data if isinstance(news_data, list) else []
        
        for article in self.all_news_data[:20]:
            self._create_article_card(article)
        
        if self.status_callback:
            self.status_callback('success', f"Loaded {len(self.all_news_data[:20])} news articles")
    
    def _create_article_card(self, article):
        """Create an article card widget"""
        article_id = article.get('id', article.get('url', ''))
        is_bookmarked = article_id in self.bookmarked_articles
        
        # Article container
        article_frame = QFrame()
        article_frame.setFrameShape(QFrame.Shape.StyledPanel)
        article_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {config.COLORS['bg_secondary']};
                border: 1px solid {config.COLORS['border']};
                border-radius: 8px;
                padding: 16px;
            }}
        """)
        
        article_layout = QVBoxLayout(article_frame)
        
        # Title
        title = article.get("headline", "No title")
        if is_bookmarked:
            title = f"🔖 {title}"
        
        title_label = QLabel(title)
        font = title_label.font()
        font.setPointSize(14)
        font.setBold(True)
        title_label.setFont(font)
        title_label.setStyleSheet(f"color: {config.COLORS['accent']};")
        title_label.setWordWrap(True)
        title_label.setCursor(Qt.CursorShape.PointingHandCursor)
        title_label.mousePressEvent = lambda e, url=article.get("url", ""): self._open_url(url)
        article_layout.addWidget(title_label)
        
        # Summary
        summary = article.get("summary", "")
        if summary:
            if len(summary) > 300:
                summary = summary[:300] + "..."
            
            summary_label = QLabel(summary)
            summary_label.setWordWrap(True)
            summary_label.setStyleSheet(f"color: {config.COLORS['text_primary']};")
            article_layout.addWidget(summary_label)
        
        # Metadata
        meta_frame = QWidget()
        meta_layout = QHBoxLayout(meta_frame)
        meta_layout.setContentsMargins(0, 0, 0, 0)
        
        source = article.get("source", "Unknown")
        timestamp = article.get("datetime", 0)
        
        try:
            date_str = datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M")
        except:
            date_str = "Unknown date"
        
        info_label = QLabel(f"📰 {source} • 🕒 {date_str}")
        info_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        meta_layout.addWidget(info_label)
        
        meta_layout.addStretch()
        
        # Read button
        read_btn = QPushButton("📖 Read")
        read_btn.clicked.connect(lambda: self._open_url(article.get("url", "")))
        read_btn.setToolTip("Open in browser")
        meta_layout.addWidget(read_btn)
        
        # Bookmark button
        if self.session_manager and config.FEATURES['bookmarks']:
            bookmark_btn = QPushButton("🔖" if is_bookmarked else "🔖")
            bookmark_btn.clicked.connect(lambda: self.toggle_bookmark(article, article_id))
            bookmark_btn.setToolTip("Remove bookmark" if is_bookmarked else "Save article")
            meta_layout.addWidget(bookmark_btn)
        
        article_layout.addWidget(meta_frame)
        
        self.scrollable_layout.addWidget(article_frame)
    
    def _open_url(self, url):
        """Open URL in browser"""
        try:
            QDesktopServices.openUrl(QUrl(url))
            if self.status_callback:
                self.status_callback('info', "Opening article in browser...")
        except Exception as e:
            if self.status_callback:
                self.status_callback('error', f"Could not open URL: {str(e)}")
    
    def toggle_bookmark(self, article, article_id):
        """Toggle bookmark"""
        if article_id in self.bookmarked_articles:
            self.bookmarked_articles.remove(article_id)
            if self.status_callback:
                self.status_callback('info', "Bookmark removed")
        else:
            self.bookmarked_articles.append(article_id)
            if self.status_callback:
                self.status_callback('success', "Article bookmarked")
        
        if self.session_manager:
            self.session_manager.update_preference(bookmarked_news=self.bookmarked_articles)
        
        self._apply_filter()
    
    def show_bookmarks(self):
        """Show bookmarked articles"""
        if not self.bookmarked_articles:
            QMessageBox.information(
                self,
                "Bookmarks",
                "You haven't bookmarked any articles yet.\n\n"
                "Click the 🔖 button on any article to save it."
            )
            return
        
        # Clear display
        while self.scrollable_layout.count():
            child = self.scrollable_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Show bookmarked articles
        bookmarked_count = 0
        for article in self.all_news_data:
            article_id = article.get('id', article.get('url', ''))
            if article_id in self.bookmarked_articles:
                self._create_article_card(article)
                bookmarked_count += 1
        
        if bookmarked_count == 0:
            label = QLabel("📭 No bookmarked articles found in current feed")
            font = label.font()
            font.setPointSize(12)
            label.setFont(font)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
            self.scrollable_layout.addWidget(label)
        
        if self.status_callback:
            self.status_callback('info', f"Showing {bookmarked_count} bookmarked articles")
    
    def refresh(self):
        """Refresh news"""
        self.load_news(self.current_category)
