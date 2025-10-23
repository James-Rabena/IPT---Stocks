"""
InvStock Dashboard - Main Entry Point (PyQt6 Version)
A modern stock market dashboard with real-time data and user authentication
Version 3.0 - Powered by PyQt6
"""

import sys
import subprocess
import importlib.util
import os

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    try:
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
    except:
        pass


def check_and_install_requirements():
    """Check and install required packages automatically"""
    print("=" * 70)
    print("Checking dependencies...")
    print("=" * 70)
    
    # List of required packages
    required_packages = {
        'PyQt6': 'PyQt6>=6.6.0',
        'bcrypt': 'bcrypt>=4.0.0',
        'matplotlib': 'matplotlib>=3.5.0',
        'numpy': 'numpy>=1.21.0',
        'PIL': 'Pillow>=9.0.0',
        'pandas': 'pandas>=1.3.0',
        'requests': 'requests>=2.28.0'
    }
    
    missing_packages = []
    
    # Check each package
    for package_name, pip_name in required_packages.items():
        if importlib.util.find_spec(package_name) is None:
            missing_packages.append(pip_name)
            print(f"[MISSING] {package_name}")
        else:
            print(f"[OK] {package_name}")
    
    # Install missing packages
    if missing_packages:
        print("\n" + "=" * 70)
        print(f"Installing {len(missing_packages)} missing package(s)...")
        print("=" * 70)
        print("This may take a few minutes. Please wait...\n")
        
        try:
            # Use pip to install from requirements.txt
            if os.path.exists('requirements.txt'):
                print("Installing from requirements.txt...\n")
                
                process = subprocess.Popen([
                    sys.executable, 
                    "-m", 
                    "pip", 
                    "install", 
                    "-r", 
                    "requirements.txt"
                ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
                
                for line in process.stdout:
                    print(line.rstrip())
                
                process.wait()
                
                if process.returncode != 0:
                    raise subprocess.CalledProcessError(process.returncode, process.args)
            else:
                for i, package in enumerate(missing_packages, 1):
                    print(f"\n[{i}/{len(missing_packages)}] Installing {package}...")
                    subprocess.check_call([
                        sys.executable,
                        "-m",
                        "pip",
                        "install",
                        package
                    ])
            
            print("\n" + "=" * 70)
            print("All dependencies installed successfully!")
            print("=" * 70)
            return True
            
        except subprocess.CalledProcessError as e:
            print("\n" + "=" * 70)
            print(f"Error installing packages: {e}")
            print("Please try manually: pip install -r requirements.txt")
            print("=" * 70)
            return False
    else:
        print("\nAll dependencies are already installed!")
        print("=" * 70)
        return True


def main():
    """Main application entry point"""
    # Check and install dependencies first
    if not check_and_install_requirements():
        print("\nPlease install missing dependencies and try again.")
        input("\nPress Enter to exit...")
        sys.exit(1)
    
    # Now import application modules
    try:
        print("\nLoading application modules...")
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtCore import Qt
        import threading
        import time
        from api_server import start_server
        from session_manager import get_session_manager
        from ui.auth_screen import AuthWindow
        from ui.main_window import create_dashboard
        import config
        print("Modules loaded successfully!")
    except ImportError as e:
        print(f"\nImport error: {e}")
        print("Please restart the application.")
        input("\nPress Enter to exit...")
        sys.exit(1)
    
    class Application:
        """Main application controller"""
        
        def __init__(self):
            self.app = QApplication(sys.argv)
            self.app.setApplicationName("InvStock Dashboard")
            self.app.setOrganizationName("InvStock")
            
            # Apply modern stylesheet
            self.app.setStyleSheet(config.QT_STYLESHEET)
            
            self.session_manager = get_session_manager()
            self.dashboard = None
            self.auth_window = None
        
        def start(self):
            """Start the application"""
            print("\n" + "=" * 70)
            print("InvStock Dashboard v3.0 (PyQt6)")
            print("Professional Stock Market Analysis & Trading Insights")
            print("=" * 70)
            
            # Start API server in background
            print("Starting API server...")
            server_thread = threading.Thread(target=start_server, daemon=True)
            server_thread.start()
            
            # Wait for server to initialize
            time.sleep(1)
            print("API server started on port 8000")
            
            # Start with login screen
            print("Authentication system ready")
            print("=" * 70)
            print("\nTIP: First time user? Click 'Sign Up' to create an account!")
            print("=" * 70 + "\n")
            
            self.show_login()
            
            # Start event loop
            sys.exit(self.app.exec())
        
        def show_login(self):
            """Show login/signup screen"""
            self.auth_window = AuthWindow()
            self.auth_window.authSuccess.connect(self.on_auth_success)
            self.auth_window.show()
        
        def on_auth_success(self, user_id, session_id):
            """Handle successful authentication"""
            # Set session
            self.session_manager.login(user_id, session_id)
            
            username = self.session_manager.get_username()
            print(f"User logged in: {username}")
            
            # Close auth window
            if self.auth_window:
                self.auth_window.close()
                self.auth_window = None
            
            # Show dashboard
            self.show_dashboard()
        
        def show_dashboard(self):
            """Show main dashboard"""
            self.dashboard = create_dashboard(session_manager=self.session_manager)
            self.dashboard.logoutRequested.connect(self.on_logout)
            self.dashboard.show()
        
        def on_logout(self):
            """Handle user logout"""
            username = self.session_manager.get_username()
            print(f"User logged out: {username}")
            
            # Close dashboard
            if self.dashboard:
                self.dashboard.close()
                self.dashboard = None
            
            # Show login again
            self.show_login()
    
    # Start the application
    try:
        app = Application()
        app.start()
    except KeyboardInterrupt:
        print("\n\nApplication interrupted by user")
    except Exception as e:
        print(f"\n\nFatal error: {e}")
        print("Please check your configuration and try again.")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()
