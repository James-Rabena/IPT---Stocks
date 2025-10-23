"""
User Authentication Database
Manages user accounts and authentication
"""

import sqlite3
import hashlib
import secrets
import os
from datetime import datetime
from pathlib import Path


class UserDatabase:
    """Database manager for user authentication"""
    
    def __init__(self, db_path="users.db"):
        """Initialize database connection"""
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Create database tables if they don't exist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        # User preferences table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_preferences (
                user_id INTEGER PRIMARY KEY,
                favorite_stocks TEXT,
                default_view TEXT DEFAULT 'charts',
                auto_refresh BOOLEAN DEFAULT 0,
                theme TEXT DEFAULT 'dark',
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password, salt=None):
        """Hash password with salt using SHA-256"""
        if salt is None:
            salt = secrets.token_hex(32)
        
        # Combine password and salt, then hash
        pwd_salt = (password + salt).encode('utf-8')
        password_hash = hashlib.sha256(pwd_salt).hexdigest()
        
        return password_hash, salt
    
    def create_user(self, username, email, password):
        """Create a new user account"""
        try:
            # Validate inputs
            if not username or len(username) < 3:
                return False, "Username must be at least 3 characters"
            
            if not email or '@' not in email:
                return False, "Invalid email address"
            
            if not password or len(password) < 6:
                return False, "Password must be at least 6 characters"
            
            # Hash password
            password_hash, salt = self.hash_password(password)
            
            # Insert user
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO users (username, email, password_hash, salt)
                VALUES (?, ?, ?, ?)
            ''', (username, email, password_hash, salt))
            
            user_id = cursor.lastrowid
            
            # Create default preferences
            cursor.execute('''
                INSERT INTO user_preferences (user_id)
                VALUES (?)
            ''', (user_id,))
            
            conn.commit()
            conn.close()
            
            return True, "Account created successfully!"
        
        except sqlite3.IntegrityError as e:
            if 'username' in str(e):
                return False, "Username already exists"
            elif 'email' in str(e):
                return False, "Email already registered"
            else:
                return False, "Registration failed"
        
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def verify_user(self, username, password):
        """Verify user credentials"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, password_hash, salt, is_active
                FROM users
                WHERE username = ?
            ''', (username,))
            
            result = cursor.fetchone()
            
            if not result:
                conn.close()
                return False, None, "Invalid username or password"
            
            user_id, stored_hash, salt, is_active = result
            
            if not is_active:
                conn.close()
                return False, None, "Account is inactive"
            
            # Verify password
            password_hash, _ = self.hash_password(password, salt)
            
            if password_hash != stored_hash:
                conn.close()
                return False, None, "Invalid username or password"
            
            # Update last login
            cursor.execute('''
                UPDATE users
                SET last_login = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (user_id,))
            
            conn.commit()
            conn.close()
            
            return True, user_id, "Login successful"
        
        except Exception as e:
            return False, None, f"Error: {str(e)}"
    
    def get_user_info(self, user_id):
        """Get user information"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT username, email, created_at, last_login
                FROM users
                WHERE id = ?
            ''', (user_id,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'username': result[0],
                    'email': result[1],
                    'created_at': result[2],
                    'last_login': result[3]
                }
            
            return None
        
        except Exception as e:
            print(f"Error getting user info: {e}")
            return None
    
    def get_user_preferences(self, user_id):
        """Get user preferences"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT favorite_stocks, default_view, auto_refresh, theme
                FROM user_preferences
                WHERE user_id = ?
            ''', (user_id,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'favorite_stocks': result[0] or '',
                    'default_view': result[1],
                    'auto_refresh': bool(result[2]),
                    'theme': result[3]
                }
            
            return None
        
        except Exception as e:
            print(f"Error getting preferences: {e}")
            return None
    
    def update_user_preferences(self, user_id, **kwargs):
        """Update user preferences"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Build update query dynamically
            valid_fields = ['favorite_stocks', 'default_view', 'auto_refresh', 'theme']
            updates = []
            values = []
            
            for key, value in kwargs.items():
                if key in valid_fields:
                    updates.append(f"{key} = ?")
                    values.append(value)
            
            if not updates:
                conn.close()
                return False
            
            values.append(user_id)
            query = f"UPDATE user_preferences SET {', '.join(updates)} WHERE user_id = ?"
            
            cursor.execute(query, values)
            conn.commit()
            conn.close()
            
            return True
        
        except Exception as e:
            print(f"Error updating preferences: {e}")
            return False
    
    def create_session(self, user_id, expires_in_days=7):
        """Create a new session for user"""
        try:
            session_id = secrets.token_urlsafe(32)
            expires_at = datetime.now().timestamp() + (expires_in_days * 24 * 3600)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO sessions (session_id, user_id, expires_at)
                VALUES (?, ?, datetime(?, 'unixepoch'))
            ''', (session_id, user_id, expires_at))
            
            conn.commit()
            conn.close()
            
            return session_id
        
        except Exception as e:
            print(f"Error creating session: {e}")
            return None
    
    def verify_session(self, session_id):
        """Verify if session is valid"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT user_id, expires_at
                FROM sessions
                WHERE session_id = ? AND is_active = 1
            ''', (session_id,))
            
            result = cursor.fetchone()
            conn.close()
            
            if not result:
                return False, None
            
            user_id, expires_at = result
            
            # Check if session expired
            expires_datetime = datetime.fromisoformat(expires_at)
            if datetime.now() > expires_datetime:
                self.invalidate_session(session_id)
                return False, None
            
            return True, user_id
        
        except Exception as e:
            print(f"Error verifying session: {e}")
            return False, None
    
    def invalidate_session(self, session_id):
        """Invalidate a session (logout)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE sessions
                SET is_active = 0
                WHERE session_id = ?
            ''', (session_id,))
            
            conn.commit()
            conn.close()
            
            return True
        
        except Exception as e:
            print(f"Error invalidating session: {e}")
            return False

