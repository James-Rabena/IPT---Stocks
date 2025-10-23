"""
Session Manager
Handles user sessions and authentication state
"""

from auth_db import UserDatabase


class SessionManager:
    """Manages user session state"""
    
    def __init__(self):
        self.db = UserDatabase()
        self.current_user_id = None
        self.current_session_id = None
        self.user_info = None
        self.user_preferences = None
    
    def login(self, user_id, session_id):
        """Set current user session"""
        self.current_user_id = user_id
        self.current_session_id = session_id
        
        # Load user info and preferences
        self.user_info = self.db.get_user_info(user_id)
        self.user_preferences = self.db.get_user_preferences(user_id)
        
        return True
    
    def logout(self):
        """End current session"""
        if self.current_session_id:
            self.db.invalidate_session(self.current_session_id)
        
        self.current_user_id = None
        self.current_session_id = None
        self.user_info = None
        self.user_preferences = None
    
    def is_authenticated(self):
        """Check if user is authenticated"""
        if not self.current_session_id:
            return False
        
        valid, user_id = self.db.verify_session(self.current_session_id)
        return valid and user_id == self.current_user_id
    
    def get_username(self):
        """Get current username"""
        if self.user_info:
            return self.user_info.get('username', 'User')
        return 'User'
    
    def get_user_email(self):
        """Get current user email"""
        if self.user_info:
            return self.user_info.get('email', '')
        return ''
    
    def get_preference(self, key, default=None):
        """Get user preference"""
        if self.user_preferences and key in self.user_preferences:
            return self.user_preferences[key]
        return default
    
    def update_preference(self, **kwargs):
        """Update user preferences"""
        if self.current_user_id:
            success = self.db.update_user_preferences(self.current_user_id, **kwargs)
            if success:
                # Refresh preferences
                self.user_preferences = self.db.get_user_preferences(self.current_user_id)
            return success
        return False
    
    def get_favorite_stocks(self):
        """Get user's favorite stocks"""
        favorites = self.get_preference('favorite_stocks', '')
        if favorites:
            return [s.strip() for s in favorites.split(',') if s.strip()]
        return []
    
    def add_favorite_stock(self, symbol):
        """Add a stock to favorites"""
        favorites = self.get_favorite_stocks()
        symbol = symbol.upper()
        
        if symbol not in favorites:
            favorites.append(symbol)
            favorites_str = ','.join(favorites)
            return self.update_preference(favorite_stocks=favorites_str)
        
        return True
    
    def remove_favorite_stock(self, symbol):
        """Remove a stock from favorites"""
        favorites = self.get_favorite_stocks()
        symbol = symbol.upper()
        
        if symbol in favorites:
            favorites.remove(symbol)
            favorites_str = ','.join(favorites)
            return self.update_preference(favorite_stocks=favorites_str)
        
        return True


# Global session manager instance
_session_manager = None


def get_session_manager():
    """Get global session manager instance"""
    global _session_manager
    if _session_manager is None:
        _session_manager = SessionManager()
    return _session_manager

