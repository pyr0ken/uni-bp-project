from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QFrame, QMessageBox, QStackedWidget, QCheckBox,
    QFormLayout, QSpacerItem, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from models.user import User
from data_manager import DataManager
from .styles import StyleSheet


class LoginWindow(QWidget):
    """Login and registration window"""
    
    # Signal for successful login
    login_successful = pyqtSignal(User)
    
    def __init__(self, data_manager: DataManager):
        super().__init__()
        self.data_manager = data_manager
        self.setup_ui()
        self.apply_styles()
    
    def setup_ui(self):
        """Setup UI"""
        self.setWindowTitle("سامانه مدیریت دستورپخت")
        self.setObjectName("loginWidget")
        
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Center frame
        center_frame = QFrame()
        center_frame.setObjectName("loginFrame")
        center_frame.setFixedWidth(420)
        center_layout = QVBoxLayout(center_frame)
        center_layout.setContentsMargins(30, 24, 30, 24)
        center_layout.setSpacing(10)
        
        # Title
        title_label = QLabel("🍳 سامانه دستورپخت")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(title_label)
        
        subtitle_label = QLabel("مدیریت دستورپخت و برنامه‌ریزی غذا")
        subtitle_label.setObjectName("subtitleLabel")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(subtitle_label)
        
        center_layout.addSpacing(10)
        
        # Stacked Widget for switching between login and register
        self.stacked_widget = QStackedWidget()
        
        # Login page
        login_page = self.create_login_page()
        self.stacked_widget.addWidget(login_page)
        
        # Register page
        register_page = self.create_register_page()
        self.stacked_widget.addWidget(register_page)
        
        center_layout.addWidget(self.stacked_widget)
        
        main_layout.addWidget(center_frame)
    
    def create_login_page(self) -> QWidget:
        """Create login page"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(10)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Login form
        form_layout = QFormLayout()
        form_layout.setSpacing(8)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("نام کاربری")
        form_layout.addRow("نام کاربری:", self.username_input)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("رمز عبور")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("رمز عبور:", self.password_input)
        
        layout.addLayout(form_layout)
        
        # Login button
        login_btn = QPushButton("ورود")
        login_btn.clicked.connect(self.handle_login)
        layout.addWidget(login_btn)
        
        # Register link
        register_layout = QHBoxLayout()
        register_label = QLabel("حساب کاربری ندارید؟")
        register_label.setStyleSheet(f"color: {StyleSheet.TEXT_SECONDARY};")
        
        register_link = QPushButton("ثبت‌نام کنید")
        register_link.setObjectName("secondaryButton")
        register_link.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        
        register_layout.addWidget(register_label)
        register_layout.addWidget(register_link)
        register_layout.addStretch()
        
        layout.addLayout(register_layout)
        
        return page
    
    def create_register_page(self) -> QWidget:
        """Create register page"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        
        # Register form
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        
        self.reg_first_name = QLineEdit()
        self.reg_first_name.setPlaceholderText("نام")
        form_layout.addRow("نام:", self.reg_first_name)
        
        self.reg_last_name = QLineEdit()
        self.reg_last_name.setPlaceholderText("نام خانوادگی")
        form_layout.addRow("نام خانوادگی:", self.reg_last_name)
        
        self.reg_username = QLineEdit()
        self.reg_username.setPlaceholderText("نام کاربری")
        form_layout.addRow("نام کاربری:", self.reg_username)
        
        self.reg_password = QLineEdit()
        self.reg_password.setPlaceholderText("رمز عبور")
        self.reg_password.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("رمز عبور:", self.reg_password)
        
        self.reg_confirm_password = QLineEdit()
        self.reg_confirm_password.setPlaceholderText("تکرار رمز عبور")
        self.reg_confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("تکرار رمز:", self.reg_confirm_password)
        
        layout.addLayout(form_layout)
        
        # Dietary restrictions
        restrictions_label = QLabel("محدودیت‌های غذایی:")
        restrictions_label.setStyleSheet(f"color: {StyleSheet.TEXT_SECONDARY}; font-size: 12px;")
        layout.addWidget(restrictions_label)
        
        restrictions_layout = QHBoxLayout()
        restrictions_layout.setSpacing(15)
        
        checkbox_style = """
            QCheckBox {
                spacing: 8px;
                padding: 6px 10px;
                background-color: #F5F5F5;
                border-radius: 6px;
                min-width: 100px;
            }
            QCheckBox:hover {
                background-color: #E0E0E0;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #BDBDBD;
                border-radius: 4px;
                background-color: white;
            }
            QCheckBox::indicator:hover {
                border-color: #4CAF50;
            }
            QCheckBox::indicator:checked {
                background-color: #4CAF50;
                border-color: #4CAF50;
            }
        """
        
        self.vegetarian_check = QCheckBox("گیاه‌خواری")
        self.vegetarian_check.setStyleSheet(checkbox_style)
        
        self.gluten_check = QCheckBox("بدون گلوتن")
        self.gluten_check.setStyleSheet(checkbox_style)
        
        self.lactose_check = QCheckBox("بدون لاکتوز")
        self.lactose_check.setStyleSheet(checkbox_style)
        
        restrictions_layout.addWidget(self.vegetarian_check)
        restrictions_layout.addWidget(self.gluten_check)
        restrictions_layout.addWidget(self.lactose_check)
        restrictions_layout.addStretch()
        layout.addLayout(restrictions_layout)
        
        # Register button
        register_btn = QPushButton("ثبت‌نام")
        register_btn.setObjectName("successButton")
        register_btn.clicked.connect(self.handle_register)
        layout.addWidget(register_btn)
        
        # Login link
        login_layout = QHBoxLayout()
        login_label = QLabel("قبلاً ثبت‌نام کرده‌اید؟")
        login_label.setStyleSheet(f"color: {StyleSheet.TEXT_SECONDARY};")
        
        login_link = QPushButton("ورود")
        login_link.setObjectName("secondaryButton")
        login_link.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))
        
        login_layout.addWidget(login_label)
        login_layout.addWidget(login_link)
        login_layout.addStretch()
        
        layout.addLayout(login_layout)
        
        return page
    
    def apply_styles(self):
        """Apply styles"""
        self.setStyleSheet(StyleSheet.get_main_stylesheet() + StyleSheet.get_login_stylesheet())
    
    def handle_login(self):
        """Handle login"""
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        # Validate inputs
        if not username or not password:
            QMessageBox.warning(self, "خطا", "لطفاً نام کاربری و رمز عبور را وارد کنید.")
            return
        
        # Authentication
        user = self.data_manager.authenticate_user(username, password)
        if user:
            self.login_successful.emit(user)
        else:
            QMessageBox.warning(self, "خطا", "نام کاربری یا رمز عبور اشتباه است.")
    
    def handle_register(self):
        """Handle registration"""
        first_name = self.reg_first_name.text().strip()
        last_name = self.reg_last_name.text().strip()
        username = self.reg_username.text().strip()
        password = self.reg_password.text()
        confirm_password = self.reg_confirm_password.text()
        
        # Validate inputs
        if not all([first_name, last_name, username, password]):
            QMessageBox.warning(self, "خطا", "لطفاً تمام فیلدها را پر کنید.")
            return
        
        if password != confirm_password:
            QMessageBox.warning(self, "خطا", "رمز عبور و تکرار آن مطابقت ندارند.")
            return
        
        # Check for duplicate username
        if self.data_manager.get_user_by_username(username):
            QMessageBox.warning(self, "خطا", "این نام کاربری قبلاً ثبت شده است.")
            return
        
        # Create new user
        user = User.create(first_name, last_name, username, password)
        
        # Add dietary restrictions
        if self.vegetarian_check.isChecked():
            user.add_dietary_restriction("گیاه‌خواری")
        if self.gluten_check.isChecked():
            user.add_dietary_restriction("حساسیت به گلوتن")
        if self.lactose_check.isChecked():
            user.add_dietary_restriction("حساسیت به لاکتوز")
        
        # Save user
        if self.data_manager.add_user(user):
            QMessageBox.information(self, "موفق", "ثبت‌نام با موفقیت انجام شد. اکنون وارد شوید.")
            self.stacked_widget.setCurrentIndex(0)
            self.clear_register_form()
        else:
            QMessageBox.critical(self, "خطا", "خطا در ثبت‌نام. لطفاً دوباره تلاش کنید.")
    
    def clear_register_form(self):
        """Clear register form"""
        self.reg_first_name.clear()
        self.reg_last_name.clear()
        self.reg_username.clear()
        self.reg_password.clear()
        self.reg_confirm_password.clear()
        self.vegetarian_check.setChecked(False)
        self.gluten_check.setChecked(False)
        self.lactose_check.setChecked(False)
