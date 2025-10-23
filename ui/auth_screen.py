"""
Authentication screens - Login and Signup with enhanced validation (PyQt6)
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QCheckBox, QFrame, QScrollArea,
    QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont
import re
import config
from auth_db import UserDatabase


class LoginScreen(QWidget):
    """Enhanced login screen UI"""
    
    loginSuccess = pyqtSignal(int, str)  # user_id, session_id
    switchToSignup = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.db = UserDatabase()
        self.setup_ui()
    
    def setup_ui(self):
        """Create login UI"""
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Center container
        center_frame = QWidget()
        center_layout = QVBoxLayout(center_frame)
        center_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.setSpacing(16)
        
        # Logo/Title
        title = QLabel("📈 InvStock Dashboard")
        title.setProperty("class", "title")
        font = title.font()
        font.setPointSize(24)
        font.setBold(True)
        title.setFont(font)
        title.setStyleSheet(f"color: {config.COLORS['accent']};")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(title)
        
        subtitle = QLabel("Login to your account")
        font = subtitle.font()
        font.setPointSize(14)
        font.setBold(True)
        subtitle.setFont(font)
        subtitle.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(subtitle)
        
        center_layout.addSpacing(32)
        
        # Login form
        form_frame = QWidget()
        form_layout = QVBoxLayout(form_frame)
        form_layout.setSpacing(12)
        
        # Username
        username_label = QLabel("Username:")
        font = username_label.font()
        font.setBold(True)
        username_label.setFont(font)
        form_layout.addWidget(username_label)
        
        self.username_entry = QLineEdit()
        self.username_entry.setMinimumWidth(300)
        self.username_entry.returnPressed.connect(lambda: self.password_entry.setFocus())
        form_layout.addWidget(self.username_entry)
        
        # Password
        password_label = QLabel("Password:")
        font = password_label.font()
        font.setBold(True)
        password_label.setFont(font)
        form_layout.addWidget(password_label)
        
        self.password_entry = QLineEdit()
        self.password_entry.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_entry.returnPressed.connect(self.handle_login)
        form_layout.addWidget(self.password_entry)
        
        # Show password
        self.show_password_check = QCheckBox("Show password")
        self.show_password_check.stateChanged.connect(self.toggle_password_visibility)
        form_layout.addWidget(self.show_password_check)
        
        form_layout.addSpacing(16)
        
        # Login button
        login_btn = QPushButton("Login")
        login_btn.setProperty("class", "accent")
        login_btn.setMinimumHeight(40)
        login_btn.clicked.connect(self.handle_login)
        form_layout.addWidget(login_btn)
        
        center_layout.addWidget(form_frame)
        
        center_layout.addSpacing(16)
        
        # Signup link
        link_frame = QWidget()
        link_layout = QHBoxLayout(link_frame)
        link_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        link_label = QLabel("Don't have an account?")
        link_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        link_layout.addWidget(link_label)
        
        signup_link = QLabel("Sign Up")
        signup_link.setStyleSheet(f"color: {config.COLORS['accent']}; text-decoration: underline;")
        signup_link.setCursor(Qt.CursorShape.PointingHandCursor)
        signup_link.mousePressEvent = lambda e: self.switchToSignup.emit()
        link_layout.addWidget(signup_link)
        
        center_layout.addWidget(link_frame)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(self.status_label)
        
        layout.addWidget(center_frame)
        
        # Focus username
        self.username_entry.setFocus()
    
    def toggle_password_visibility(self, state):
        """Toggle password visibility"""
        if state:
            self.password_entry.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            self.password_entry.setEchoMode(QLineEdit.EchoMode.Password)
    
    def handle_login(self):
        """Handle login attempt"""
        username = self.username_entry.text().strip()
        password = self.password_entry.text()
        
        if not username:
            self.show_error("Please enter your username")
            self.username_entry.setFocus()
            return
        
        if not password:
            self.show_error("Please enter your password")
            self.password_entry.setFocus()
            return
        
        # Show loading
        self.status_label.setText("🔄 Logging in...")
        self.status_label.setStyleSheet(f"color: {config.COLORS['info']};")
        
        # Verify credentials
        success, user_id, message = self.db.verify_user(username, password)
        
        if success:
            session_id = self.db.create_session(user_id)
            if session_id:
                self.loginSuccess.emit(user_id, session_id)
            else:
                self.show_error("Failed to create session")
        else:
            self.show_error(message)
    
    def show_error(self, message):
        """Show error message"""
        self.status_label.setText(f"⚠️ {message}")
        self.status_label.setStyleSheet(f"color: {config.COLORS['negative']};")


class SignupScreen(QWidget):
    """Enhanced signup screen with real-time validation"""
    
    signupSuccess = pyqtSignal()
    switchToLogin = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.db = UserDatabase()
        
        # Validation state
        self.username_valid = False
        self.email_valid = False
        self.password_valid = False
        self.password_match = False
        
        self.setup_ui()
    
    def setup_ui(self):
        """Create signup UI"""
        layout = QVBoxLayout(self)
        
        # Scrollable content
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        center_frame = QWidget()
        center_layout = QVBoxLayout(center_frame)
        center_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        center_layout.setSpacing(16)
        
        center_layout.addSpacing(32)
        
        # Logo/Title
        title = QLabel("📈 InvStock Dashboard")
        title.setProperty("class", "title")
        font = title.font()
        font.setPointSize(24)
        font.setBold(True)
        title.setFont(font)
        title.setStyleSheet(f"color: {config.COLORS['accent']};")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(title)
        
        subtitle = QLabel("Create your account")
        font = subtitle.font()
        font.setPointSize(14)
        font.setBold(True)
        subtitle.setFont(font)
        subtitle.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(subtitle)
        
        center_layout.addSpacing(32)
        
        # Signup form
        form_frame = QWidget()
        form_layout = QVBoxLayout(form_frame)
        form_layout.setSpacing(12)
        form_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Username
        username_label = QLabel("Username:")
        font = username_label.font()
        font.setBold(True)
        username_label.setFont(font)
        form_layout.addWidget(username_label)
        
        self.username_entry = QLineEdit()
        self.username_entry.setMinimumWidth(300)
        self.username_entry.textChanged.connect(self._validate_username)
        form_layout.addWidget(self.username_entry)
        
        self.username_feedback = QLabel("")
        self.username_feedback.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        form_layout.addWidget(self.username_feedback)
        
        # Email
        email_label = QLabel("Email:")
        font = email_label.font()
        font.setBold(True)
        email_label.setFont(font)
        form_layout.addWidget(email_label)
        
        self.email_entry = QLineEdit()
        self.email_entry.textChanged.connect(self._validate_email)
        form_layout.addWidget(self.email_entry)
        
        self.email_feedback = QLabel("")
        self.email_feedback.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        form_layout.addWidget(self.email_feedback)
        
        # Password
        password_label = QLabel("Password:")
        font = password_label.font()
        font.setBold(True)
        password_label.setFont(font)
        form_layout.addWidget(password_label)
        
        self.password_entry = QLineEdit()
        self.password_entry.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_entry.textChanged.connect(self._validate_password)
        form_layout.addWidget(self.password_entry)
        
        self.password_feedback = QLabel("")
        self.password_feedback.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        form_layout.addWidget(self.password_feedback)
        
        # Confirm password
        confirm_label = QLabel("Confirm Password:")
        font = confirm_label.font()
        font.setBold(True)
        confirm_label.setFont(font)
        form_layout.addWidget(confirm_label)
        
        self.confirm_password_entry = QLineEdit()
        self.confirm_password_entry.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password_entry.textChanged.connect(self._validate_password_match)
        self.confirm_password_entry.returnPressed.connect(self.handle_signup)
        form_layout.addWidget(self.confirm_password_entry)
        
        self.confirm_feedback = QLabel("")
        self.confirm_feedback.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        form_layout.addWidget(self.confirm_feedback)
        
        # Show passwords
        self.show_password_check = QCheckBox("Show passwords")
        self.show_password_check.stateChanged.connect(self.toggle_password_visibility)
        form_layout.addWidget(self.show_password_check)
        
        form_layout.addSpacing(16)
        
        # Signup button
        self.signup_btn = QPushButton("Create Account")
        self.signup_btn.setProperty("class", "accent")
        self.signup_btn.setMinimumHeight(40)
        self.signup_btn.setEnabled(False)
        self.signup_btn.clicked.connect(self.handle_signup)
        form_layout.addWidget(self.signup_btn)
        
        center_layout.addWidget(form_frame)
        
        center_layout.addSpacing(16)
        
        # Login link
        link_frame = QWidget()
        link_layout = QHBoxLayout(link_frame)
        link_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        link_label = QLabel("Already have an account?")
        link_label.setStyleSheet(f"color: {config.COLORS['text_secondary']};")
        link_layout.addWidget(link_label)
        
        login_link = QLabel("Login")
        login_link.setStyleSheet(f"color: {config.COLORS['accent']}; text-decoration: underline;")
        login_link.setCursor(Qt.CursorShape.PointingHandCursor)
        login_link.mousePressEvent = lambda e: self.switchToLogin.emit()
        link_layout.addWidget(login_link)
        
        center_layout.addWidget(link_frame)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(self.status_label)
        
        center_layout.addStretch()
        
        scroll_area.setWidget(center_frame)
        layout.addWidget(scroll_area)
        
        # Focus username
        self.username_entry.setFocus()
    
    def _validate_username(self, text):
        """Validate username"""
        text = text.strip()
        
        if not text:
            self.username_feedback.setText("")
            self.username_valid = False
        elif len(text) < 3:
            self.username_feedback.setText("❌ Username must be at least 3 characters")
            self.username_feedback.setStyleSheet(f"color: {config.COLORS['negative']};")
            self.username_valid = False
        elif not re.match(r'^[a-zA-Z0-9_]+$', text):
            self.username_feedback.setText("❌ Only letters, numbers, and underscores allowed")
            self.username_feedback.setStyleSheet(f"color: {config.COLORS['negative']};")
            self.username_valid = False
        else:
            self.username_feedback.setText("✅ Username available")
            self.username_feedback.setStyleSheet(f"color: {config.COLORS['positive']};")
            self.username_valid = True
        
        self._update_signup_button()
    
    def _validate_email(self, text):
        """Validate email"""
        text = text.strip()
        
        if not text:
            self.email_feedback.setText("")
            self.email_valid = False
        elif not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', text):
            self.email_feedback.setText("❌ Please enter a valid email address")
            self.email_feedback.setStyleSheet(f"color: {config.COLORS['negative']};")
            self.email_valid = False
        else:
            self.email_feedback.setText("✅ Valid email")
            self.email_feedback.setStyleSheet(f"color: {config.COLORS['positive']};")
            self.email_valid = True
        
        self._update_signup_button()
    
    def _validate_password(self, text):
        """Validate password"""
        if not text:
            self.password_feedback.setText("")
            self.password_valid = False
        elif len(text) < 6:
            self.password_feedback.setText("❌ Password must be at least 6 characters")
            self.password_feedback.setStyleSheet(f"color: {config.COLORS['negative']};")
            self.password_valid = False
        else:
            self.password_feedback.setText("✅ Good password")
            self.password_feedback.setStyleSheet(f"color: {config.COLORS['positive']};")
            self.password_valid = True
        
        if self.confirm_password_entry.text():
            self._validate_password_match(self.confirm_password_entry.text())
        
        self._update_signup_button()
    
    def _validate_password_match(self, text):
        """Validate password confirmation"""
        password = self.password_entry.text()
        
        if not text:
            self.confirm_feedback.setText("")
            self.password_match = False
        elif password != text:
            self.confirm_feedback.setText("❌ Passwords do not match")
            self.confirm_feedback.setStyleSheet(f"color: {config.COLORS['negative']};")
            self.password_match = False
        else:
            self.confirm_feedback.setText("✅ Passwords match")
            self.confirm_feedback.setStyleSheet(f"color: {config.COLORS['positive']};")
            self.password_match = True
        
        self._update_signup_button()
    
    def _update_signup_button(self):
        """Enable/disable signup button"""
        enabled = (self.username_valid and self.email_valid and 
                  self.password_valid and self.password_match)
        self.signup_btn.setEnabled(enabled)
    
    def toggle_password_visibility(self, state):
        """Toggle password visibility"""
        if state:
            self.password_entry.setEchoMode(QLineEdit.EchoMode.Normal)
            self.confirm_password_entry.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            self.password_entry.setEchoMode(QLineEdit.EchoMode.Password)
            self.confirm_password_entry.setEchoMode(QLineEdit.EchoMode.Password)
    
    def handle_signup(self):
        """Handle signup attempt"""
        if not (self.username_valid and self.email_valid and 
                self.password_valid and self.password_match):
            self.show_error("Please fix all validation errors")
            return
        
        username = self.username_entry.text().strip()
        email = self.email_entry.text().strip()
        password = self.password_entry.text()
        
        # Show loading
        self.status_label.setText("🔄 Creating account...")
        self.status_label.setStyleSheet(f"color: {config.COLORS['info']};")
        
        # Create user
        success, message = self.db.create_user(username, email, password)
        
        if success:
            QMessageBox.information(
                self,
                "Success",
                "Account created successfully!\nYou can now login."
            )
            self.signupSuccess.emit()
        else:
            self.show_error(message)
    
    def show_error(self, message):
        """Show error message"""
        self.status_label.setText(f"⚠️ {message}")
        self.status_label.setStyleSheet(f"color: {config.COLORS['negative']};")


class AuthWindow(QMainWindow):
    """Authentication window manager"""
    
    authSuccess = pyqtSignal(int, str)  # user_id, session_id
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("InvStock Dashboard - Login")
        self.resize(600, 750)
        self.setMinimumSize(500, 600)
        
        # Current screen
        self.current_screen = None
        
        # Show login
        self.show_login()
    
    def show_login(self):
        """Show login screen"""
        self.setWindowTitle("InvStock Dashboard - Login")
        
        login_screen = LoginScreen()
        login_screen.loginSuccess.connect(self.handle_auth_success)
        login_screen.switchToSignup.connect(self.show_signup)
        
        self.setCentralWidget(login_screen)
        self.current_screen = login_screen
    
    def show_signup(self):
        """Show signup screen"""
        self.setWindowTitle("InvStock Dashboard - Sign Up")
        self.resize(600, 800)
        
        signup_screen = SignupScreen()
        signup_screen.signupSuccess.connect(self.show_login)
        signup_screen.switchToLogin.connect(self.show_login)
        
        self.setCentralWidget(signup_screen)
        self.current_screen = signup_screen
    
    def handle_auth_success(self, user_id, session_id):
        """Handle successful authentication"""
        self.authSuccess.emit(user_id, session_id)
