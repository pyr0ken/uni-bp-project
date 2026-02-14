from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QStackedWidget, QFrame, QMessageBox,
    QTabWidget, QGroupBox, QFormLayout, QLineEdit, QCheckBox,
    QDialog, QDialogButtonBox, QScrollArea
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon
from .styles import persian_confirm

from models.user import User
from models.recipe import NutritionalInfo
from models.meal_plan import WeeklyPlan
from data_manager import DataManager
from .styles import StyleSheet
from .recipe_widget import RecipeWidget
from .meal_plan_widget import MealPlanWidget
from .shopping_list_widget import ShoppingListWidget


class UserSettingsDialog(QDialog):
    """User settings dialog"""
    
    def __init__(self, parent=None, user: User = None, data_manager: DataManager = None):
        super().__init__(parent)
        self.user = user
        self.data_manager = data_manager
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI"""
        self.setWindowTitle("تنظیمات کاربر")
        self.setMinimumWidth(400)
        self.setStyleSheet("""
            QDialog {
                background-color: #FFFFFF;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 10px;
                background-color: #FAFAFA;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QCheckBox {
                spacing: 10px;
                padding: 8px;
                background-color: #F5F5F5;
                border-radius: 6px;
                min-width: 150px;
            }
            QCheckBox:hover {
                background-color: #EEEEEE;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border: 2px solid #BDBDBD;
                border-radius: 4px;
                background-color: white;
            }
            QCheckBox::indicator:checked {
                background-color: #4CAF50;
                border-color: #4CAF50;
            }
        """)
        
        layout = QVBoxLayout(self)
        
        # User information
        info_group = QGroupBox("اطلاعات کاربر")
        info_layout = QFormLayout(info_group)
        
        self.first_name_input = QLineEdit(self.user.first_name)
        info_layout.addRow("نام:", self.first_name_input)
        
        self.last_name_input = QLineEdit(self.user.last_name)
        info_layout.addRow("نام خانوادگی:", self.last_name_input)
        
        username_label = QLabel(self.user.username)
        username_label.setStyleSheet(f"color: {StyleSheet.TEXT_SECONDARY};")
        info_layout.addRow("نام کاربری:", username_label)
        
        layout.addWidget(info_group)
        
        # Dietary restrictions
        dietary_group = QGroupBox("محدودیت‌های غذایی")
        dietary_layout = QVBoxLayout(dietary_group)
        
        self.vegetarian_check = QCheckBox("گیاه‌خواری")
        self.vegetarian_check.setChecked("گیاه‌خواری" in self.user.dietary_restrictions)
        dietary_layout.addWidget(self.vegetarian_check)
        
        self.gluten_check = QCheckBox("حساسیت به گلوتن")
        self.gluten_check.setChecked("حساسیت به گلوتن" in self.user.dietary_restrictions)
        dietary_layout.addWidget(self.gluten_check)
        
        self.lactose_check = QCheckBox("حساسیت به لاکتوز")
        self.lactose_check.setChecked("حساسیت به لاکتوز" in self.user.dietary_restrictions)
        dietary_layout.addWidget(self.lactose_check)
        
        layout.addWidget(dietary_group)
        
        # Change password
        password_group = QGroupBox("تغییر رمز عبور")
        password_layout = QFormLayout(password_group)
        
        self.current_password = QLineEdit()
        self.current_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.current_password.setPlaceholderText("رمز فعلی")
        password_layout.addRow("رمز فعلی:", self.current_password)
        
        self.new_password = QLineEdit()
        self.new_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_password.setPlaceholderText("رمز جدید")
        password_layout.addRow("رمز جدید:", self.new_password)
        
        self.confirm_password = QLineEdit()
        self.confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password.setPlaceholderText("تکرار رمز جدید")
        password_layout.addRow("تکرار رمز:", self.confirm_password)
        
        layout.addWidget(password_group)
        
        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Save).setText("ذخیره 💾")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("انصراف ✕")
        buttons.accepted.connect(self.save_settings)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def save_settings(self):
        """Save settings"""
        # Update information
        self.user.first_name = self.first_name_input.text().strip()
        self.user.last_name = self.last_name_input.text().strip()
        
        # Update dietary restrictions
        self.user.dietary_restrictions = []
        if self.vegetarian_check.isChecked():
            self.user.add_dietary_restriction("گیاه‌خواری")
        if self.gluten_check.isChecked():
            self.user.add_dietary_restriction("حساسیت به گلوتن")
        if self.lactose_check.isChecked():
            self.user.add_dietary_restriction("حساسیت به لاکتوز")
        
        # Change password
        if self.new_password.text():
            if not self.current_password.text():
                QMessageBox.warning(self, "خطا", "لطفاً رمز فعلی را وارد کنید.")
                return
            
            if not self.user.verify_password(self.current_password.text()):
                QMessageBox.warning(self, "خطا", "رمز فعلی اشتباه است.")
                return
            
            if self.new_password.text() != self.confirm_password.text():
                QMessageBox.warning(self, "خطا", "رمز جدید و تکرار آن مطابقت ندارند.")
                return
            
            if len(self.new_password.text()) < 4:
                QMessageBox.warning(self, "خطا", "رمز جدید باید حداقل ۴ کاراکتر باشد.")
                return
            
            self.user.password_hash = User.hash_password(self.new_password.text())
        
        # Save to file
        if self.data_manager.update_user(self.user):
            QMessageBox.information(self, "موفق", "تنظیمات با موفقیت ذخیره شد.")
            self.accept()
        else:
            QMessageBox.critical(self, "خطا", "خطا در ذخیره تنظیمات.")


class StatisticsDialog(QDialog):
    """Statistics and reports dialog"""
    
    def __init__(self, parent=None, data_manager: DataManager = None, user: User = None):
        super().__init__(parent)
        self.data_manager = data_manager
        self.user = user
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI"""
        self.setWindowTitle("📊 آمار و گزارش")
        self.setMinimumSize(550, 500)
        self.setStyleSheet("""
            QDialog {
                background-color: #FFFFFF;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                margin-top: 12px;
                padding: 15px;
                padding-top: 25px;
                background-color: #FAFAFA;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: #1976D2;
            }
            QLabel {
                color: #424242;
                padding: 4px;
                font-size: 14px;
            }
        """)
        
        main_layout = QVBoxLayout(self)
        
        # Scroll area for content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setSpacing(12)
        
        # Get statistics
        stats = self.data_manager.get_recipe_statistics(self.user.user_id)
        usage_counts = self.data_manager.get_recipe_usage_counts(self.user.user_id)
        
        # General statistics
        general_group = QGroupBox("آمار کلی")
        general_layout = QFormLayout(general_group)
        
        general_layout.addRow("تعداد دستورپخت‌ها:", QLabel(str(stats['total_recipes'])))
        general_layout.addRow("تعداد کل استفاده:", QLabel(str(stats['total_usage'])))
        
        layout.addWidget(general_group)
        
        # Category statistics
        if stats['categories']:
            category_group = QGroupBox("دسته‌بندی‌ها")
            category_layout = QFormLayout(category_group)
            
            for category, count in stats['categories'].items():
                category_layout.addRow(f"{category}:", QLabel(str(count)))
            
            layout.addWidget(category_group)
        
        # Most popular recipes (only those with usage > 0)
        used_recipes = [r for r in stats['popular_recipes']
                        if usage_counts.get(r.recipe_id, 0) > 0]
        
        if used_recipes:
            popular_group = QGroupBox("محبوب‌ترین غذاها")
            popular_layout = QVBoxLayout(popular_group)
            popular_layout.setSpacing(8)
            
            for i, recipe in enumerate(used_recipes, 1):
                count = usage_counts.get(recipe.recipe_id, 0)
                label = QLabel(f"  {i}.  {recipe.name}  —  {count} بار استفاده")
                label.setMinimumHeight(30)
                label.setWordWrap(True)
                popular_layout.addWidget(label)
            
            layout.addWidget(popular_group)
        
        # Calculate weekly calories
        week, year = WeeklyPlan.get_current_week_info()
        weekly_plan = self.data_manager.get_weekly_plan(self.user.user_id, week, year)
        
        if weekly_plan and not weekly_plan.is_empty():
            nutrition_group = QGroupBox("اطلاعات تغذیه‌ای این هفته")
            nutrition_layout = QFormLayout(nutrition_group)
            
            total_nutrition = NutritionalInfo()
            recipe_ids = weekly_plan.get_all_recipe_ids()
            
            for recipe_id in recipe_ids:
                recipe = self.data_manager.get_recipe_by_id(recipe_id)
                if recipe and recipe.nutritional_info:
                    total_nutrition = total_nutrition + recipe.nutritional_info
            
            nutrition_layout.addRow("کالری کل:", QLabel(f"{total_nutrition.calories:.0f} کالری"))
            nutrition_layout.addRow("پروتئین کل:", QLabel(f"{total_nutrition.protein:.1f} گرم"))
            nutrition_layout.addRow("کربوهیدرات کل:", QLabel(f"{total_nutrition.carbohydrates:.1f} گرم"))
            nutrition_layout.addRow("چربی کل:", QLabel(f"{total_nutrition.fat:.1f} گرم"))
            
            layout.addWidget(nutrition_group)
        
        layout.addStretch()
        scroll.setWidget(content)
        main_layout.addWidget(scroll)
        
        # Close button
        close_btn = QPushButton("بستن")
        close_btn.clicked.connect(self.close)
        main_layout.addWidget(close_btn)


class MainWindow(QMainWindow):
    """Main application window"""
    
    # Signal for logout
    logout_requested = pyqtSignal()
    
    def __init__(self, data_manager: DataManager, user: User):
        super().__init__()
        self.data_manager = data_manager
        self.user = user
        self.setup_ui()
        self.apply_styles()
    
    def setup_ui(self):
        """Setup UI"""
        self.setWindowTitle(f"سامانه دستورپخت - {self.user.get_full_name()}")
        self.setMinimumSize(1100, 750)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Main content
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(16, 16, 16, 16)
        
        # Tabs
        self.tab_widget = QTabWidget()
        
        # Recipes tab
        self.recipe_widget = RecipeWidget(self.data_manager, self.user)
        self.tab_widget.addTab(self.recipe_widget, "📖 دستورپخت‌ها")
        
        # Meal plan tab
        self.meal_plan_widget = MealPlanWidget(self.data_manager, self.user)
        self.tab_widget.addTab(self.meal_plan_widget, "📅 برنامه غذایی")
        
        # Shopping list tab
        self.shopping_list_widget = ShoppingListWidget(self.data_manager, self.user)
        self.tab_widget.addTab(self.shopping_list_widget, "🛒 لیست خرید")
        
        content_layout.addWidget(self.tab_widget)
        
        self.tab_widget.currentChanged.connect(self.on_tab_changed)
        
        main_layout.addWidget(content_widget, stretch=1)
    
    def on_tab_changed(self, index: int):
        """Refresh data when switching tabs"""
        if index == 0:
            self.recipe_widget.load_recipes()
        elif index == 1:
            self.meal_plan_widget.load_meal_plan()
        elif index == 2:
            self.shopping_list_widget.load_shopping_list()
    
    def create_sidebar(self) -> QFrame:
        """Create sidebar"""
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)
        sidebar.setStyleSheet(f"""
            QFrame#sidebar {{
                background-color: {StyleSheet.PRIMARY_COLOR};
            }}
            QPushButton {{
                text-align: right;
                padding: 14px 20px;
                border: none;
                border-radius: 0;
                background-color: transparent;
                color: white;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: {StyleSheet.PRIMARY_DARK};
            }}
            QLabel {{
                color: white;
            }}
        """)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = QFrame()
        header.setStyleSheet(f"background-color: {StyleSheet.PRIMARY_DARK}; padding: 20px;")
        header_layout = QVBoxLayout(header)
        
        user_icon = QLabel("👤")
        user_icon.setStyleSheet("""
            font-size: 36px;
            background-color: rgba(255, 255, 255, 0.2);
            border-radius: 30px;
            min-width: 60px;
            max-width: 60px;
            min-height: 60px;
            max-height: 60px;
            padding: 0px;
        """)
        user_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(user_icon, alignment=Qt.AlignmentFlag.AlignCenter)
        
        user_name = QLabel(self.user.get_full_name())
        user_name.setStyleSheet("font-size: 16px; font-weight: bold;")
        user_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(user_name)
        
        username_label = QLabel(f"@{self.user.username}")
        username_label.setStyleSheet("font-size: 12px; opacity: 0.8;")
        username_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(username_label)
        
        layout.addWidget(header)
        
        # Menu
        recipes_btn = QPushButton("📖  دستورپخت‌ها")
        recipes_btn.clicked.connect(lambda: self.tab_widget.setCurrentIndex(0))
        layout.addWidget(recipes_btn)
        
        meal_plan_btn = QPushButton("📅  برنامه غذایی")
        meal_plan_btn.clicked.connect(lambda: self.tab_widget.setCurrentIndex(1))
        layout.addWidget(meal_plan_btn)
        
        shopping_btn = QPushButton("🛒  لیست خرید")
        shopping_btn.clicked.connect(lambda: self.tab_widget.setCurrentIndex(2))
        layout.addWidget(shopping_btn)
        
        stats_btn = QPushButton("📊  آمار و گزارش")
        stats_btn.clicked.connect(self.show_statistics)
        layout.addWidget(stats_btn)
        
        layout.addStretch()
        
        # Settings and logout
        settings_btn = QPushButton("⚙️  تنظیمات")
        settings_btn.clicked.connect(self.show_settings)
        layout.addWidget(settings_btn)
        
        logout_btn = QPushButton("🚪  خروج")
        logout_btn.clicked.connect(self.handle_logout)
        layout.addWidget(logout_btn)
        
        return sidebar
    
    def apply_styles(self):
        """Apply styles"""
        self.setStyleSheet(StyleSheet.get_main_stylesheet())
    
    def show_settings(self):
        """Show settings"""
        dialog = UserSettingsDialog(self, self.user, self.data_manager)
        dialog.exec()
    
    def show_statistics(self):
        """Show statistics"""
        dialog = StatisticsDialog(self, self.data_manager, self.user)
        dialog.exec()
    
    def handle_logout(self):
        """Handle logout"""
        if persian_confirm(
            self, "خروج",
            "آیا می‌خواهید از حساب کاربری خارج شوید؟"
        ):
            self.logout_requested.emit()
    
    def refresh_all(self):
        """Refresh all widgets"""
        self.recipe_widget.load_recipes()
        self.meal_plan_widget.load_meal_plan()
        self.shopping_list_widget.load_shopping_list()
