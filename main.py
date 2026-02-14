import sys
import os
from PyQt6.QtWidgets import QApplication, QStackedWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFontDatabase, QFont

from data_manager import DataManager
from gui.login_window import LoginWindow
from gui.main_window import MainWindow
from gui.styles import StyleSheet


class Application:
    """Main application class"""
    
    def __init__(self):
        """Initialize the application"""
        # Create Qt application
        self.app = QApplication(sys.argv)
        
        # Set right-to-left layout direction
        self.app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        
        # Load and set Vazir font
        self.load_vazir_font()
        
        # Create data manager
        self.data_manager = DataManager()
        
        # Create main window
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setWindowTitle("سامانه مدیریت دستورپخت")
        self.stacked_widget.setAutoFillBackground(True)
        self.stacked_widget.setStyleSheet("QStackedWidget { background-color: #FFFFFF; }")
        
        # Create login page
        self.login_window = LoginWindow(self.data_manager)
        self.login_window.login_successful.connect(self.on_login_success)
        self.stacked_widget.addWidget(self.login_window)
        
        # Variable to hold main window
        self.main_window = None
        self.current_user = None
    
    def load_vazir_font(self):
        """Load Vazir font from fonts directory"""
        # Fonts directory path
        fonts_dir = os.path.join(os.path.dirname(__file__), "fonts")
        
        # Vazir font files list
        font_files = [
            "Vazir.ttf",
            "Vazir-Bold.ttf",
            "Vazir-Medium.ttf",
            "Vazir-Light.ttf",
            "Vazir-Thin.ttf"
        ]
        
        # Load fonts
        for font_file in font_files:
            font_path = os.path.join(fonts_dir, font_file)
            if os.path.exists(font_path):
                font_id = QFontDatabase.addApplicationFont(font_path)
                if font_id == -1:
                    print(f"Error loading font: {font_file}")
        
        # Set default application font
        font = QFont("Vazir", 11)
        self.app.setFont(font)
    
    def on_login_success(self, user):
        """Handle successful login"""
        self.current_user = user
        
        # Create main window
        self.main_window = MainWindow(self.data_manager, user)
        self.main_window.logout_requested.connect(self.on_logout)
        
        # Add to stacked widget
        self.stacked_widget.addWidget(self.main_window)
        self.stacked_widget.setCurrentWidget(self.main_window)
        
        # Set main window size
        self.stacked_widget.setMinimumSize(1100, 750)
        self.stacked_widget.resize(1200, 800)
    
    def on_logout(self):
        """Handle logout"""
        # Remove main window
        if self.main_window:
            self.stacked_widget.removeWidget(self.main_window)
            self.main_window.deleteLater()
            self.main_window = None
        
        self.current_user = None
        
        # Return to login page
        self.stacked_widget.setMinimumSize(0, 0)
        self.stacked_widget.setMaximumSize(16777215, 16777215)
        self.stacked_widget.setCurrentWidget(self.login_window)
        self.stacked_widget.adjustSize()
    
    def run(self):
        """Run the application"""
        # Apply styles
        self.app.setStyleSheet(StyleSheet.get_main_stylesheet())
        
        # Set window size to fit login page
        self.stacked_widget.adjustSize()
        
        # Show window
        self.stacked_widget.show()
        
        # Run event loop
        return self.app.exec()


def main():
    """Main entry point"""
    app = Application()
    sys.exit(app.run())


if __name__ == "__main__":
    main()
