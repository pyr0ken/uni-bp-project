from PyQt6.QtWidgets import QMessageBox


def persian_confirm(parent, title: str, message: str) -> bool:
    """Show a confirmation dialog with Persian بله/خیر buttons. Returns True if confirmed."""
    msg = QMessageBox(parent)
    msg.setWindowTitle(title)
    msg.setText(message)
    msg.setIcon(QMessageBox.Icon.Question)

    yes_btn = msg.addButton("بله", QMessageBox.ButtonRole.YesRole)
    msg.addButton("خیر", QMessageBox.ButtonRole.NoRole)

    msg.exec()
    return msg.clickedButton() == yes_btn


class StyleSheet:
    """Application stylesheet class"""
    
    # Primary colors
    PRIMARY_COLOR = "#2196F3"
    PRIMARY_DARK = "#1976D2"
    ACCENT_COLOR = "#FF5722"
    SUCCESS_COLOR = "#4CAF50"
    WARNING_COLOR = "#FF9800"
    ERROR_COLOR = "#F44336"
    BACKGROUND_COLOR = "#F5F5F5"
    CARD_COLOR = "#FFFFFF"
    TEXT_PRIMARY = "#212121"
    TEXT_SECONDARY = "#757575"
    
    @classmethod
    def get_main_stylesheet(cls) -> str:
        """Main application stylesheet"""
        return f"""
            QMainWindow {{
                background-color: {cls.BACKGROUND_COLOR};
            }}
            
            QWidget {{
                font-family: 'Vazir', 'Vazirmatn', 'Tahoma', 'Arial';
                font-size: 14px;
                color: {cls.TEXT_PRIMARY};
                background-color: #FFFFFF;
            }}
            
            QDialog {{
                background-color: #FFFFFF;
            }}
            
            QStackedWidget {{
                background-color: #FFFFFF;
            }}
            
            QScrollArea {{
                background-color: transparent;
                border: none;
            }}
            
            QScrollArea > QWidget > QWidget {{
                background-color: transparent;
            }}
            
            QFrame {{
                background-color: transparent;
            }}
            
            QGroupBox {{
                font-weight: bold;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                margin-top: 12px;
                padding: 15px;
                padding-top: 25px;
                background-color: #FAFAFA;
            }}
            
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: {cls.PRIMARY_DARK};
            }}
            
            QLabel {{
                color: {cls.TEXT_PRIMARY};
                background-color: transparent;
            }}
            
            QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
                padding: 10px;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                background-color: white;
                font-size: 14px;
            }}
            
            QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, 
            QDoubleSpinBox:focus, QComboBox:focus {{
                border-color: {cls.PRIMARY_COLOR};
            }}
            
            QComboBox QAbstractItemView {{
                background-color: white;
                color: {cls.TEXT_PRIMARY};
                selection-background-color: {cls.PRIMARY_COLOR};
                selection-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 4px;
                padding: 4px;
                outline: none;
            }}
            
            QComboBox QAbstractItemView::item {{
                padding: 8px;
                min-height: 28px;
                color: {cls.TEXT_PRIMARY};
                background-color: white;
            }}
            
            QComboBox QAbstractItemView::item:hover {{
                background-color: #F5F5F5;
            }}
            
            QComboBox QAbstractItemView::item:selected {{
                background-color: {cls.PRIMARY_COLOR};
                color: white;
            }}
            
            QComboBox::drop-down {{
                border: none;
                width: 30px;
            }}
            
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #757575;
                margin-right: 10px;
            }}
            
            QCheckBox {{
                spacing: 10px;
                padding: 8px;
                background-color: #F5F5F5;
                border-radius: 6px;
            }}
            
            QCheckBox:hover {{
                background-color: #EEEEEE;
            }}
            
            QCheckBox::indicator {{
                width: 20px;
                height: 20px;
                border: 2px solid #BDBDBD;
                border-radius: 4px;
                background-color: white;
            }}
            
            QCheckBox::indicator:hover {{
                border-color: {cls.PRIMARY_COLOR};
            }}
            
            QCheckBox::indicator:checked {{
                background-color: {cls.SUCCESS_COLOR};
                border-color: {cls.SUCCESS_COLOR};
            }}
            
            QPushButton {{
                padding: 12px 24px;
                border: none;
                border-radius: 8px;
                background-color: {cls.PRIMARY_COLOR};
                color: white;
                font-weight: bold;
                font-size: 14px;
            }}
            
            QPushButton:hover {{
                background-color: {cls.PRIMARY_DARK};
            }}
            
            QPushButton:pressed {{
                background-color: #0D47A1;
            }}
            
            QPushButton:disabled {{
                background-color: #BDBDBD;
            }}
            
            QPushButton#secondaryButton {{
                background-color: #E0E0E0;
                color: {cls.TEXT_PRIMARY};
            }}
            
            QPushButton#secondaryButton:hover {{
                background-color: #BDBDBD;
            }}
            
            QPushButton#dangerButton {{
                background-color: {cls.ERROR_COLOR};
            }}
            
            QPushButton#dangerButton:hover {{
                background-color: #D32F2F;
            }}
            
            QPushButton#successButton {{
                background-color: {cls.SUCCESS_COLOR};
            }}
            
            QPushButton#successButton:hover {{
                background-color: #388E3C;
            }}
            
            QTableWidget {{
                background-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                gridline-color: #E0E0E0;
            }}
            
            QTableWidget::item {{
                padding: 10px;
            }}
            
            QTableWidget::item:selected {{
                background-color: {cls.PRIMARY_COLOR};
                color: white;
            }}
            
            QHeaderView::section {{
                background-color: {cls.PRIMARY_COLOR};
                color: white;
                padding: 12px;
                border: none;
                font-weight: bold;
            }}
            
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
            
            QScrollBar:vertical {{
                background-color: #E0E0E0;
                width: 12px;
                border-radius: 6px;
            }}
            
            QScrollBar::handle:vertical {{
                background-color: #BDBDBD;
                border-radius: 6px;
                min-height: 30px;
            }}
            
            QScrollBar::handle:vertical:hover {{
                background-color: #9E9E9E;
            }}
            
            QTabWidget::pane {{
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                background-color: white;
            }}
            
            QTabBar::tab {{
                padding: 12px 24px;
                margin-right: 4px;
                background-color: #E0E0E0;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }}
            
            QTabBar::tab:selected {{
                background-color: {cls.PRIMARY_COLOR};
                color: white;
            }}
            
            QGroupBox {{
                font-weight: bold;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 12px;
            }}
            
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 8px;
            }}
            
            QListWidget {{
                background-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
            }}
            
            QListWidget::item {{
                padding: 12px;
                border-bottom: 1px solid #E0E0E0;
            }}
            
            QListWidget::item:selected {{
                background-color: {cls.PRIMARY_COLOR};
                color: white;
            }}
            
            QListWidget::item:hover {{
                background-color: #E3F2FD;
            }}
            
            QCheckBox {{
                spacing: 10px;
                padding: 6px;
                font-size: 14px;
            }}
            
            QCheckBox::indicator {{
                width: 22px;
                height: 22px;
                border: 2px solid #BDBDBD;
                border-radius: 6px;
                background-color: white;
            }}
            
            QCheckBox::indicator:hover {{
                border-color: {cls.PRIMARY_COLOR};
                background-color: #E3F2FD;
            }}
            
            QCheckBox::indicator:checked {{
                background-color: {cls.PRIMARY_COLOR};
                border-color: {cls.PRIMARY_COLOR};
            }}
            
            QCheckBox::indicator:checked:hover {{
                background-color: {cls.PRIMARY_DARK};
                border-color: {cls.PRIMARY_DARK};
            }}
            
            QMessageBox {{
                background-color: white;
            }}
        """
    
    @classmethod
    def get_card_style(cls) -> str:
        """Card style"""
        return f"""
            background-color: {cls.CARD_COLOR};
            border-radius: 12px;
            padding: 16px;
        """
    
    @classmethod
    def get_title_style(cls) -> str:
        """Title style"""
        return f"""
            font-size: 24px;
            font-weight: bold;
            color: {cls.TEXT_PRIMARY};
            padding: 8px 0;
        """
    
    @classmethod
    def get_subtitle_style(cls) -> str:
        """Subtitle style"""
        return f"""
            font-size: 18px;
            font-weight: bold;
            color: {cls.TEXT_PRIMARY};
            padding: 4px 0;
        """
    
    @classmethod
    def get_login_stylesheet(cls) -> str:
        """Login page stylesheet"""
        return f"""
            QWidget#loginWidget {{
                background-color: #FFFFFF;
            }}
            
            QFrame#loginFrame {{
                background-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 16px;
            }}
            
            QLabel#titleLabel {{
                font-size: 26px;
                font-weight: bold;
                color: {cls.PRIMARY_COLOR};
            }}
            
            QLabel#subtitleLabel {{
                font-size: 13px;
                color: {cls.TEXT_SECONDARY};
            }}
        """
