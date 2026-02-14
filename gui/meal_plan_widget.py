from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QFrame, QMessageBox, QTableWidget, QTableWidgetItem,
    QComboBox, QDialog, QDialogButtonBox, QHeaderView,
    QSpinBox, QGridLayout, QGroupBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from datetime import datetime, date

from models.user import User
from models.recipe import Recipe
from models.meal_plan import WeeklyPlan, MealType, DayOfWeek
from data_manager import DataManager
from .styles import StyleSheet, persian_confirm


class SelectRecipeDialog(QDialog):
    """Select recipe dialog"""
    
    def __init__(self, parent=None, recipes: list = None):
        super().__init__(parent)
        self.recipes = recipes or []
        self.selected_recipe = None
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI"""
        self.setWindowTitle("انتخاب دستورپخت")
        self.setMinimumSize(400, 500)
        self.setStyleSheet("""
            QDialog {
                background-color: #FFFFFF;
            }
            QComboBox {
                padding: 10px;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                background-color: white;
                min-width: 200px;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                gridline-color: #E0E0E0;
            }
            QTableWidget::item {
                padding: 8px;
                background-color: white;
                color: #212121;
            }
            QTableWidget::item:selected {
                background-color: #E3F2FD;
                color: #1976D2;
            }
            QHeaderView::section {
                background-color: #2196F3;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
        """)
        
        layout = QVBoxLayout(self)
        
        # Search
        self.search_input = QComboBox()
        self.search_input.setEditable(True)
        self.search_input.setPlaceholderText("جستجو یا انتخاب دستورپخت...")
        self.search_input.addItem("-- بدون دستورپخت --")
        for recipe in self.recipes:
            self.search_input.addItem(f"{recipe.name} ({recipe.category})", recipe.recipe_id)
        layout.addWidget(self.search_input)
        
        # Recipes table
        self.recipes_table = QTableWidget()
        self.recipes_table.setColumnCount(3)
        self.recipes_table.setHorizontalHeaderLabels(["نام", "دسته‌بندی", "زمان"])
        self.recipes_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.recipes_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.recipes_table.doubleClicked.connect(self.select_from_table)
        
        self.populate_table()
        layout.addWidget(self.recipes_table)
        
        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("تأیید ✓")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("انصراف ✕")
        buttons.accepted.connect(self.accept_selection)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def populate_table(self):
        """Populate table"""
        self.recipes_table.setRowCount(len(self.recipes))
        for row, recipe in enumerate(self.recipes):
            self.recipes_table.setItem(row, 0, QTableWidgetItem(recipe.name))
            self.recipes_table.setItem(row, 1, QTableWidgetItem(recipe.category))
            self.recipes_table.setItem(row, 2, QTableWidgetItem(f"{recipe.prep_time} دقیقه"))
    
    def select_from_table(self):
        """Select from table"""
        current_row = self.recipes_table.currentRow()
        if current_row >= 0:
            self.selected_recipe = self.recipes[current_row]
            self.accept()
    
    def accept_selection(self):
        """Accept selection"""
        index = self.search_input.currentIndex()
        if index > 0:  # 0 = no recipe
            self.selected_recipe = self.recipes[index - 1]
        else:
            self.selected_recipe = None
        self.accept()
    
    def get_selected_recipe(self) -> Recipe:
        """Get selected recipe"""
        return self.selected_recipe


class CopyWeekDialog(QDialog):
    """Copy plan to another week dialog"""
    
    def __init__(self, parent=None, current_week: int = 1, current_year: int = 2024):
        super().__init__(parent)
        self.setup_ui(current_week, current_year)
    
    def setup_ui(self, current_week: int, current_year: int):
        """Setup UI"""
        self.setWindowTitle("کپی برنامه به هفته دیگر")
        self.setMinimumWidth(300)
        
        layout = QVBoxLayout(self)
        
        info_label = QLabel(f"کپی از هفته {current_week} سال {current_year} به:")
        layout.addWidget(info_label)
        
        form_layout = QHBoxLayout()
        
        self.week_spin = QSpinBox()
        self.week_spin.setRange(1, 53)
        self.week_spin.setValue(current_week + 1 if current_week < 53 else 1)
        form_layout.addWidget(QLabel("هفته:"))
        form_layout.addWidget(self.week_spin)
        
        self.year_spin = QSpinBox()
        self.year_spin.setRange(2020, 2030)
        self.year_spin.setValue(current_year if current_week < 53 else current_year + 1)
        form_layout.addWidget(QLabel("سال:"))
        form_layout.addWidget(self.year_spin)
        
        layout.addLayout(form_layout)
        
        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("تأیید ✓")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("انصراف ✕")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def get_target_week(self) -> tuple:
        """Get target week and year"""
        return self.week_spin.value(), self.year_spin.value()


class MealPlanWidget(QWidget):
    """Meal planning widget"""
    
    def __init__(self, data_manager: DataManager, user: User):
        super().__init__()
        self.data_manager = data_manager
        self.user = user
        self.current_week, self.current_year = WeeklyPlan.get_current_week_info()
        self.setup_ui()
        self.load_meal_plan()
    
    def setup_ui(self):
        """Setup UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        
        # Title
        header_layout = QHBoxLayout()
        
        title = QLabel("📅 برنامه غذایی هفتگی")
        title.setStyleSheet(StyleSheet.get_title_style())
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # Week selection
        week_layout = QHBoxLayout()
        
        prev_btn = QPushButton("◀ هفته قبل")
        prev_btn.clicked.connect(self.prev_week)
        week_layout.addWidget(prev_btn)
        
        self.week_label = QLabel()
        self.week_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.week_label.setStyleSheet(StyleSheet.get_subtitle_style())
        week_layout.addWidget(self.week_label)
        
        next_btn = QPushButton("هفته بعد ▶")
        next_btn.clicked.connect(self.next_week)
        week_layout.addWidget(next_btn)
        
        today_btn = QPushButton("این هفته")
        today_btn.setObjectName("secondaryButton")
        today_btn.clicked.connect(self.go_to_current_week)
        week_layout.addWidget(today_btn)
        
        layout.addLayout(week_layout)
        
        # Action buttons
        buttons_layout = QHBoxLayout()
        
        copy_btn = QPushButton("📋 کپی به هفته دیگر")
        copy_btn.clicked.connect(self.copy_to_week)
        buttons_layout.addWidget(copy_btn)
        
        suggest_btn = QPushButton("🎲 پیشنهاد خودکار")
        suggest_btn.clicked.connect(self.auto_suggest)
        buttons_layout.addWidget(suggest_btn)
        
        clear_btn = QPushButton("🗑️ پاک کردن برنامه")
        clear_btn.setObjectName("dangerButton")
        clear_btn.clicked.connect(self.clear_plan)
        buttons_layout.addWidget(clear_btn)
        
        buttons_layout.addStretch()
        
        layout.addLayout(buttons_layout)
        
        # Meal plan table
        self.plan_table = QTableWidget()
        meals = MealType.get_all_meals()
        days = DayOfWeek.get_all_days()
        
        self.plan_table.setColumnCount(len(meals))
        self.plan_table.setRowCount(len(days))
        self.plan_table.setHorizontalHeaderLabels(meals)
        self.plan_table.setVerticalHeaderLabels(days)
        
        self.plan_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.plan_table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.plan_table.setMinimumHeight(400)
        
        self.plan_table.cellDoubleClicked.connect(self.edit_meal)
        
        layout.addWidget(self.plan_table)
        
        # Help text
        help_label = QLabel("💡 برای انتخاب دستورپخت، روی خانه مورد نظر دوبار کلیک کنید.")
        help_label.setStyleSheet(f"color: {StyleSheet.TEXT_SECONDARY}; font-size: 12px;")
        layout.addWidget(help_label)
    
    def update_week_label(self):
        """Update week label with date range"""
        monday = date.fromisocalendar(self.current_year, self.current_week, 1)
        sunday = date.fromisocalendar(self.current_year, self.current_week, 7)

        week_of_month = (monday.day - 1) // 7 + 1

        MONTH_NAMES = [
            "ژانویه", "فوریه", "مارس", "آوریل", "مه", "ژوئن",
            "ژوئیه", "اوت", "سپتامبر", "اکتبر", "نوامبر", "دسامبر"
        ]
        month_name = MONTH_NAMES[monday.month - 1]

        if monday.month == sunday.month:
            date_range = f"{monday.day} تا {sunday.day} {month_name}"
        else:
            end_month = MONTH_NAMES[sunday.month - 1]
            date_range = f"{monday.day} {month_name} تا {sunday.day} {end_month}"

        self.week_label.setText(
            f"هفته {week_of_month}م {month_name} {monday.year}  •  {date_range}"
        )
    
    def load_meal_plan(self):
        """Load meal plan"""
        self.update_week_label()
        
        self.weekly_plan = self.data_manager.get_or_create_weekly_plan(
            self.user.user_id, self.current_week, self.current_year
        )
        
        self.recipes = self.data_manager.get_recipes_by_user(self.user.user_id)
        self.recipes_dict = {recipe.recipe_id: recipe for recipe in self.recipes}
        
        self.display_plan()
    
    def display_plan(self):
        """Display meal plan"""
        days = DayOfWeek.get_all_days()
        meals = MealType.get_all_meals()
        
        for row, day in enumerate(days):
            for col, meal in enumerate(meals):
                recipe_id = self.weekly_plan.get_meal(day, meal)
                if recipe_id and recipe_id in self.recipes_dict:
                    recipe = self.recipes_dict[recipe_id]
                    item = QTableWidgetItem(recipe.name)
                    item.setToolTip(f"{recipe.name}\n{recipe.category}\n{recipe.prep_time} دقیقه")
                else:
                    item = QTableWidgetItem("")
                
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.plan_table.setItem(row, col, item)
    
    def edit_meal(self, row: int, col: int):
        """Edit meal"""
        days = DayOfWeek.get_all_days()
        meals = MealType.get_all_meals()
        
        day = days[row]
        meal = meals[col]
        
        dialog = SelectRecipeDialog(self, self.recipes)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            recipe = dialog.get_selected_recipe()
            recipe_id = recipe.recipe_id if recipe else None
            
            self.weekly_plan.set_meal(day, meal, recipe_id)
            self.data_manager.update_meal_plan(self.weekly_plan)
            self.display_plan()
    
    def prev_week(self):
        """Previous week"""
        self.current_week -= 1
        if self.current_week < 1:
            self.current_week = 52
            self.current_year -= 1
        self.load_meal_plan()
    
    def next_week(self):
        """Next week"""
        self.current_week += 1
        if self.current_week > 52:
            self.current_week = 1
            self.current_year += 1
        self.load_meal_plan()
    
    def go_to_current_week(self):
        """Go to current week"""
        self.current_week, self.current_year = WeeklyPlan.get_current_week_info()
        self.load_meal_plan()
    
    def copy_to_week(self):
        """Copy plan to another week"""
        if self.weekly_plan.is_empty():
            QMessageBox.warning(self, "خطا", "برنامه غذایی خالی است.")
            return
        
        dialog = CopyWeekDialog(self, self.current_week, self.current_year)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_week, new_year = dialog.get_target_week()
            
            if new_week == self.current_week and new_year == self.current_year:
                QMessageBox.warning(self, "خطا", "نمی‌توانید به همین هفته کپی کنید.")
                return
            
            self.data_manager.copy_meal_plan(self.weekly_plan, new_week, new_year)
            QMessageBox.information(self, "موفق", f"برنامه به هفته {new_week} سال {new_year} کپی شد.")
    
    def auto_suggest(self):
        """Auto-suggest meal plan"""
        if not self.recipes:
            QMessageBox.warning(self, "خطا", "ابتدا دستورپخت‌هایی اضافه کنید.")
            return
        
        if not persian_confirm(
            self, "پیشنهاد خودکار",
            "آیا می‌خواهید برنامه غذایی به صورت خودکار پر شود؟\n(برنامه فعلی جایگزین می‌شود)"
        ):
            return

        import random
        
        # Filter recipes by dietary restrictions
        filtered_recipes = [r for r in self.recipes 
                           if r.matches_dietary_restrictions(self.user.dietary_restrictions)]
        
        if not filtered_recipes:
            filtered_recipes = self.recipes
        
        days = DayOfWeek.get_all_days()
        meals = MealType.get_all_meals()
        
        for day in days:
            for meal in meals:
                recipe = random.choice(filtered_recipes)
                self.weekly_plan.set_meal(day, meal, recipe.recipe_id)
        
        self.data_manager.update_meal_plan(self.weekly_plan)
        self.display_plan()
        QMessageBox.information(self, "موفق", "برنامه غذایی پیشنهادی ایجاد شد.")
    
    def clear_plan(self):
        """Clear meal plan"""
        if not persian_confirm(
            self, "تایید",
            "آیا از پاک کردن برنامه غذایی این هفته اطمینان دارید؟"
        ):
            return

        days = DayOfWeek.get_all_days()
        meals = MealType.get_all_meals()
        
        for day in days:
            for meal in meals:
                self.weekly_plan.set_meal(day, meal, None)
        
        self.data_manager.update_meal_plan(self.weekly_plan)
        self.display_plan()
