from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QFrame, QMessageBox, QTableWidget, QTableWidgetItem,
    QFormLayout, QTextEdit, QSpinBox, QComboBox, QDialog,
    QDialogButtonBox, QHeaderView, QScrollArea, QGroupBox, QCheckBox,
    QDoubleSpinBox, QFileDialog, QListWidget, QListWidgetItem
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap

from models.user import User
from models.recipe import Recipe, Category, NutritionalInfo
from models.ingredient import Ingredient, Unit
from data_manager import DataManager
from .styles import StyleSheet, persian_confirm


class IngredientDialog(QDialog):
    """Add/edit ingredient dialog"""
    
    def __init__(self, parent=None, ingredient: Ingredient = None):
        super().__init__(parent)
        self.ingredient = ingredient
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI"""
        self.setWindowTitle("ماده اولیه")
        self.setMinimumWidth(350)
        
        layout = QVBoxLayout(self)
        form_layout = QFormLayout()
        
        # Ingredient name
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("مثال: برنج")
        form_layout.addRow("نام ماده:", self.name_input)
        
        # Amount
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(0.01, 10000)
        self.amount_input.setDecimals(2)
        self.amount_input.setValue(1)
        form_layout.addRow("مقدار:", self.amount_input)
        
        # Unit
        self.unit_combo = QComboBox()
        self.unit_combo.addItems(Unit.get_all_units())
        form_layout.addRow("واحد:", self.unit_combo)
        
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
        
        # Fill values if editing
        if self.ingredient:
            self.name_input.setText(self.ingredient.name)
            self.amount_input.setValue(self.ingredient.amount)
            index = self.unit_combo.findText(self.ingredient.unit)
            if index >= 0:
                self.unit_combo.setCurrentIndex(index)
    
    def get_ingredient(self) -> Ingredient:
        """Get ingredient"""
        return Ingredient(
            name=self.name_input.text().strip(),
            amount=self.amount_input.value(),
            unit=self.unit_combo.currentText()
        )


class RecipeDialog(QDialog):
    """Add/edit recipe dialog"""
    
    def __init__(self, parent=None, recipe: Recipe = None, user_id: str = ""):
        super().__init__(parent)
        self.recipe = recipe
        self.user_id = user_id
        self.ingredients = []
        if recipe:
            self.ingredients = list(recipe.ingredients)
        self.setup_ui()
    
    def get_checkbox_style(self, color: str) -> str:
        """Checkbox style with custom color"""
        return f"""
            QCheckBox {{
                spacing: 12px;
                padding: 10px 16px;
                font-size: 14px;
                background-color: #F5F5F5;
                border-radius: 8px;
                min-width: 120px;
            }}
            QCheckBox:hover {{
                background-color: #E0E0E0;
            }}
            QCheckBox::indicator {{
                width: 22px;
                height: 22px;
                border: 2px solid #BDBDBD;
                border-radius: 6px;
                background-color: white;
            }}
            QCheckBox::indicator:hover {{
                border-color: {color};
                background-color: #F0F0F0;
            }}
            QCheckBox::indicator:checked {{
                background-color: {color};
                border-color: {color};
            }}
        """
    
    def setup_ui(self):
        """Setup UI"""
        self.setWindowTitle("دستورپخت جدید" if not self.recipe else "ویرایش دستورپخت")
        self.setMinimumSize(600, 700)
        
        # Scroll Area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setSpacing(16)
        
        # Basic information
        info_group = QGroupBox("اطلاعات اصلی")
        info_layout = QFormLayout(info_group)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("نام غذا")
        info_layout.addRow("نام غذا:", self.name_input)
        
        self.category_combo = QComboBox()
        self.category_combo.addItems(Category.get_all_categories())
        info_layout.addRow("دسته‌بندی:", self.category_combo)
        
        self.prep_time_input = QSpinBox()
        self.prep_time_input.setRange(1, 600)
        self.prep_time_input.setSuffix(" دقیقه")
        self.prep_time_input.setValue(30)
        info_layout.addRow("زمان آماده‌سازی:", self.prep_time_input)
        
        self.servings_input = QSpinBox()
        self.servings_input.setRange(1, 50)
        self.servings_input.setValue(4)
        info_layout.addRow("تعداد پرس:", self.servings_input)
        
        layout.addWidget(info_group)
        
        # Cooking instructions
        instructions_group = QGroupBox("دستور تهیه")
        instructions_layout = QVBoxLayout(instructions_group)
        
        self.instructions_input = QTextEdit()
        self.instructions_input.setPlaceholderText("دستور تهیه غذا را وارد کنید...")
        self.instructions_input.setMinimumHeight(150)
        instructions_layout.addWidget(self.instructions_input)
        
        layout.addWidget(instructions_group)
        
        # Ingredients
        ingredients_group = QGroupBox("مواد اولیه")
        ingredients_layout = QVBoxLayout(ingredients_group)
        
        # Ingredients list
        self.ingredients_list = QListWidget()
        self.ingredients_list.setMinimumHeight(150)
        ingredients_layout.addWidget(self.ingredients_list)
        
        # Ingredient buttons
        ing_buttons_layout = QHBoxLayout()
        
        add_ing_btn = QPushButton("افزودن ماده")
        add_ing_btn.clicked.connect(self.add_ingredient)
        ing_buttons_layout.addWidget(add_ing_btn)
        
        edit_ing_btn = QPushButton("ویرایش")
        edit_ing_btn.setObjectName("secondaryButton")
        edit_ing_btn.clicked.connect(self.edit_ingredient)
        ing_buttons_layout.addWidget(edit_ing_btn)
        
        remove_ing_btn = QPushButton("حذف")
        remove_ing_btn.setObjectName("dangerButton")
        remove_ing_btn.clicked.connect(self.remove_ingredient)
        ing_buttons_layout.addWidget(remove_ing_btn)
        
        ingredients_layout.addLayout(ing_buttons_layout)
        layout.addWidget(ingredients_group)
        
        # Dietary restrictions
        dietary_group = QGroupBox("ویژگی‌های غذایی")
        dietary_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                padding-top: 15px;
            }
        """)
        dietary_layout = QHBoxLayout(dietary_group)
        dietary_layout.setSpacing(15)
        
        self.vegetarian_check = QCheckBox("🥬 گیاه‌خواری")
        self.vegetarian_check.setMinimumWidth(140)
        self.vegetarian_check.setStyleSheet(self.get_checkbox_style("#4CAF50"))
        
        self.gluten_free_check = QCheckBox("🌾 بدون گلوتن")
        self.gluten_free_check.setMinimumWidth(140)
        self.gluten_free_check.setStyleSheet(self.get_checkbox_style("#FF9800"))
        
        self.lactose_free_check = QCheckBox("🥛 بدون لاکتوز")
        self.lactose_free_check.setMinimumWidth(140)
        self.lactose_free_check.setStyleSheet(self.get_checkbox_style("#2196F3"))
        
        dietary_layout.addWidget(self.vegetarian_check)
        dietary_layout.addWidget(self.gluten_free_check)
        dietary_layout.addWidget(self.lactose_free_check)
        dietary_layout.addStretch()
        
        layout.addWidget(dietary_group)
        
        # Nutritional information (optional)
        nutrition_group = QGroupBox("اطلاعات تغذیه‌ای (اختیاری)")
        nutrition_layout = QFormLayout(nutrition_group)
        
        self.calories_input = QDoubleSpinBox()
        self.calories_input.setRange(0, 10000)
        self.calories_input.setSuffix(" کالری")
        nutrition_layout.addRow("کالری:", self.calories_input)
        
        self.protein_input = QDoubleSpinBox()
        self.protein_input.setRange(0, 1000)
        self.protein_input.setSuffix(" گرم")
        nutrition_layout.addRow("پروتئین:", self.protein_input)
        
        self.carbs_input = QDoubleSpinBox()
        self.carbs_input.setRange(0, 1000)
        self.carbs_input.setSuffix(" گرم")
        nutrition_layout.addRow("کربوهیدرات:", self.carbs_input)
        
        self.fat_input = QDoubleSpinBox()
        self.fat_input.setRange(0, 1000)
        self.fat_input.setSuffix(" گرم")
        nutrition_layout.addRow("چربی:", self.fat_input)
        
        layout.addWidget(nutrition_group)
        
        layout.addStretch()
        
        scroll.setWidget(content)
        
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(scroll)
        
        # Confirm buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Save).setText("ذخیره 💾")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("انصراف ✕")
        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)
        main_layout.addWidget(buttons)
        
        # Fill values if editing
        if self.recipe:
            self.fill_recipe_data()
    
    def fill_recipe_data(self):
        """Fill recipe data"""
        self.name_input.setText(self.recipe.name)
        
        index = self.category_combo.findText(self.recipe.category)
        if index >= 0:
            self.category_combo.setCurrentIndex(index)
        
        self.prep_time_input.setValue(self.recipe.prep_time)
        self.servings_input.setValue(self.recipe.servings)
        self.instructions_input.setPlainText(self.recipe.instructions)
        
        self.vegetarian_check.setChecked(self.recipe.is_vegetarian)
        self.gluten_free_check.setChecked(self.recipe.is_gluten_free)
        self.lactose_free_check.setChecked(self.recipe.is_lactose_free)
        
        if self.recipe.nutritional_info:
            self.calories_input.setValue(self.recipe.nutritional_info.calories)
            self.protein_input.setValue(self.recipe.nutritional_info.protein)
            self.carbs_input.setValue(self.recipe.nutritional_info.carbohydrates)
            self.fat_input.setValue(self.recipe.nutritional_info.fat)
        
        self.refresh_ingredients_list()
    
    def refresh_ingredients_list(self):
        """Refresh ingredients list"""
        self.ingredients_list.clear()
        for ing in self.ingredients:
            self.ingredients_list.addItem(f"{ing.amount} {ing.unit} {ing.name}")
    
    def add_ingredient(self):
        """Add ingredient"""
        dialog = IngredientDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            ingredient = dialog.get_ingredient()
            if ingredient.name:
                self.ingredients.append(ingredient)
                self.refresh_ingredients_list()
    
    def edit_ingredient(self):
        """Edit ingredient"""
        current_row = self.ingredients_list.currentRow()
        if current_row >= 0:
            ingredient = self.ingredients[current_row]
            dialog = IngredientDialog(self, ingredient)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self.ingredients[current_row] = dialog.get_ingredient()
                self.refresh_ingredients_list()
    
    def remove_ingredient(self):
        """Remove ingredient"""
        current_row = self.ingredients_list.currentRow()
        if current_row >= 0:
            self.ingredients.pop(current_row)
            self.refresh_ingredients_list()
    
    def validate_and_accept(self):
        """Validate and accept"""
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "خطا", "لطفاً نام غذا را وارد کنید.")
            return
        
        if not self.instructions_input.toPlainText().strip():
            QMessageBox.warning(self, "خطا", "لطفاً دستور تهیه را وارد کنید.")
            return
        
        if not self.ingredients:
            QMessageBox.warning(self, "خطا", "لطفاً حداقل یک ماده اولیه اضافه کنید.")
            return
        
        self.accept()
    
    def get_recipe(self) -> Recipe:
        """Get recipe"""
        nutritional_info = None
        if any([self.calories_input.value(), self.protein_input.value(),
                self.carbs_input.value(), self.fat_input.value()]):
            nutritional_info = NutritionalInfo(
                calories=self.calories_input.value(),
                protein=self.protein_input.value(),
                carbohydrates=self.carbs_input.value(),
                fat=self.fat_input.value()
            )
        
        if self.recipe:
            # Edit
            self.recipe.name = self.name_input.text().strip()
            self.recipe.category = self.category_combo.currentText()
            self.recipe.prep_time = self.prep_time_input.value()
            self.recipe.servings = self.servings_input.value()
            self.recipe.instructions = self.instructions_input.toPlainText().strip()
            self.recipe.ingredients = self.ingredients
            self.recipe.is_vegetarian = self.vegetarian_check.isChecked()
            self.recipe.is_gluten_free = self.gluten_free_check.isChecked()
            self.recipe.is_lactose_free = self.lactose_free_check.isChecked()
            self.recipe.nutritional_info = nutritional_info
            return self.recipe
        else:
            # Create new
            return Recipe(
                name=self.name_input.text().strip(),
                category=self.category_combo.currentText(),
                prep_time=self.prep_time_input.value(),
                servings=self.servings_input.value(),
                instructions=self.instructions_input.toPlainText().strip(),
                ingredients=self.ingredients,
                user_id=self.user_id,
                is_vegetarian=self.vegetarian_check.isChecked(),
                is_gluten_free=self.gluten_free_check.isChecked(),
                is_lactose_free=self.lactose_free_check.isChecked(),
                nutritional_info=nutritional_info
            )


class RecipeDetailDialog(QDialog):
    """Recipe detail dialog"""
    
    def __init__(self, parent=None, recipe: Recipe = None):
        super().__init__(parent)
        self.recipe = recipe
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI"""
        self.setWindowTitle(f"دستورپخت: {self.recipe.name}")
        self.setMinimumSize(500, 600)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setSpacing(16)
        
        # Title
        title = QLabel(self.recipe.name)
        title.setStyleSheet(StyleSheet.get_title_style())
        layout.addWidget(title)
        
        # Information
        info_layout = QHBoxLayout()
        info_layout.addWidget(QLabel(f"🏷️ {self.recipe.category}"))
        info_layout.addWidget(QLabel(f"⏱️ {self.recipe.prep_time} دقیقه"))
        info_layout.addWidget(QLabel(f"🍽️ {self.recipe.servings} پرس"))
        info_layout.addStretch()
        layout.addLayout(info_layout)
        
        # Ingredients
        ing_group = QGroupBox("مواد اولیه")
        ing_layout = QVBoxLayout(ing_group)
        for ing in self.recipe.ingredients:
            ing_layout.addWidget(QLabel(f"• {ing.amount} {ing.unit} {ing.name}"))
        layout.addWidget(ing_group)
        
        # Cooking instructions
        inst_group = QGroupBox("دستور تهیه")
        inst_layout = QVBoxLayout(inst_group)
        instructions = QLabel(self.recipe.instructions)
        instructions.setWordWrap(True)
        inst_layout.addWidget(instructions)
        layout.addWidget(inst_group)
        
        # Nutritional information
        if self.recipe.nutritional_info:
            nutr_group = QGroupBox("اطلاعات تغذیه‌ای")
            nutr_layout = QFormLayout(nutr_group)
            nutr_layout.addRow("کالری:", QLabel(f"{self.recipe.nutritional_info.calories} کالری"))
            nutr_layout.addRow("پروتئین:", QLabel(f"{self.recipe.nutritional_info.protein} گرم"))
            nutr_layout.addRow("کربوهیدرات:", QLabel(f"{self.recipe.nutritional_info.carbohydrates} گرم"))
            nutr_layout.addRow("چربی:", QLabel(f"{self.recipe.nutritional_info.fat} گرم"))
            layout.addWidget(nutr_group)
        
        layout.addStretch()
        
        scroll.setWidget(content)
        
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(scroll)
        
        # Close button
        close_btn = QPushButton("بستن")
        close_btn.clicked.connect(self.close)
        main_layout.addWidget(close_btn)


class RecipeWidget(QWidget):
    """Recipe management widget"""
    
    def __init__(self, data_manager: DataManager, user: User):
        super().__init__()
        self.data_manager = data_manager
        self.user = user
        self.setup_ui()
        self.load_recipes()
    
    def setup_ui(self):
        """Setup UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        
        # Title and search
        header_layout = QHBoxLayout()
        
        title = QLabel("📖 دستورپخت‌ها")
        title.setStyleSheet(StyleSheet.get_title_style())
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Search
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 جستجو...")
        self.search_input.setMaximumWidth(250)
        self.search_input.textChanged.connect(self.filter_recipes)
        header_layout.addWidget(self.search_input)
        
        # Category filter
        self.category_filter = QComboBox()
        self.category_filter.addItem("همه دسته‌ها")
        self.category_filter.addItems(Category.get_all_categories())
        self.category_filter.setMinimumWidth(150)
        self.category_filter.setStyleSheet("""
            QComboBox {
                padding: 8px 12px;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                background-color: white;
                font-size: 14px;
                min-width: 140px;
            }
            QComboBox:hover {
                border-color: #2196F3;
            }
            QComboBox:focus {
                border-color: #2196F3;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #757575;
                margin-right: 10px;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 4px;
                padding: 4px;
                selection-background-color: #E3F2FD;
                selection-color: #1976D2;
            }
            QComboBox QAbstractItemView::item {
                padding: 8px;
                min-height: 30px;
            }
            QComboBox QAbstractItemView::item:hover {
                background-color: #F5F5F5;
            }
        """)
        self.category_filter.currentTextChanged.connect(self.filter_recipes)
        header_layout.addWidget(self.category_filter)
        
        layout.addLayout(header_layout)
        
        # Action buttons
        buttons_layout = QHBoxLayout()
        
        add_btn = QPushButton("➕ دستورپخت جدید")
        add_btn.clicked.connect(self.add_recipe)
        buttons_layout.addWidget(add_btn)
        
        edit_btn = QPushButton("✏️ ویرایش")
        edit_btn.setObjectName("secondaryButton")
        edit_btn.clicked.connect(self.edit_recipe)
        buttons_layout.addWidget(edit_btn)
        
        delete_btn = QPushButton("🗑️ حذف")
        delete_btn.setObjectName("dangerButton")
        delete_btn.clicked.connect(self.delete_recipe)
        buttons_layout.addWidget(delete_btn)
        
        view_btn = QPushButton("👁️ مشاهده")
        view_btn.clicked.connect(self.view_recipe)
        buttons_layout.addWidget(view_btn)
        
        buttons_layout.addStretch()
        
        layout.addLayout(buttons_layout)
        
        # Recipes table
        self.recipes_table = QTableWidget()
        self.recipes_table.setColumnCount(6)
        self.recipes_table.setHorizontalHeaderLabels([
            "نام غذا", "دسته‌بندی", "زمان", "پرس", "تعداد استفاده", "ویژگی‌ها"
        ])
        self.recipes_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.recipes_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.recipes_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.recipes_table.doubleClicked.connect(self.view_recipe)
        
        layout.addWidget(self.recipes_table)
    
    def load_recipes(self):
        """Load recipes"""
        self.recipes = self.data_manager.get_recipes_by_user(self.user.user_id)
        self.display_recipes(self.recipes)
    
    def display_recipes(self, recipes: list):
        """Display recipes in table"""
        usage_counts = self.data_manager.get_recipe_usage_counts(self.user.user_id)
        self.recipes_table.setRowCount(len(recipes))
        
        for row, recipe in enumerate(recipes):
            self.recipes_table.setItem(row, 0, QTableWidgetItem(recipe.name))
            self.recipes_table.setItem(row, 1, QTableWidgetItem(recipe.category))

            time_item = QTableWidgetItem(f"{recipe.prep_time} دقیقه")
            time_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.recipes_table.setItem(row, 2, time_item)

            servings_item = QTableWidgetItem(str(recipe.servings))
            servings_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.recipes_table.setItem(row, 3, servings_item)

            count = usage_counts.get(recipe.recipe_id, 0)
            usage_item = QTableWidgetItem(str(count))
            usage_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.recipes_table.setItem(row, 4, usage_item)
            
            # Features
            features = []
            if recipe.is_vegetarian:
                features.append("🥬")
            if recipe.is_gluten_free:
                features.append("🌾")
            if recipe.is_lactose_free:
                features.append("🥛")
            feat_item = QTableWidgetItem(" ".join(features))
            feat_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.recipes_table.setItem(row, 5, feat_item)
    
    def filter_recipes(self):
        """Filter recipes"""
        query = self.search_input.text().strip()
        category = self.category_filter.currentText()
        
        if category == "همه دسته‌ها":
            category = None
        
        self.filtered_recipes = self.data_manager.search_recipes(
            query=query,
            user_id=self.user.user_id,
            category=category
        )
        
        self.display_recipes(self.filtered_recipes)
    
    def get_selected_recipe(self) -> Recipe:
        """Get selected recipe"""
        current_row = self.recipes_table.currentRow()
        if current_row < 0:
            return None
        
        recipe_name = self.recipes_table.item(current_row, 0).text()
        search_list = self.filtered_recipes if hasattr(self, 'filtered_recipes') else self.recipes
        for recipe in search_list:
            if recipe.name == recipe_name:
                return recipe
        return None
    
    def add_recipe(self):
        """Add new recipe"""
        dialog = RecipeDialog(self, user_id=self.user.user_id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            recipe = dialog.get_recipe()
            if self.data_manager.add_recipe(recipe):
                QMessageBox.information(self, "موفق", "دستورپخت با موفقیت اضافه شد.")
                self.load_recipes()
            else:
                QMessageBox.critical(self, "خطا", "خطا در افزودن دستورپخت.")
    
    def edit_recipe(self):
        """Edit recipe"""
        recipe = self.get_selected_recipe()
        if not recipe:
            QMessageBox.warning(self, "خطا", "لطفاً یک دستورپخت انتخاب کنید.")
            return
        
        dialog = RecipeDialog(self, recipe, self.user.user_id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_recipe = dialog.get_recipe()
            if self.data_manager.update_recipe(updated_recipe):
                QMessageBox.information(self, "موفق", "دستورپخت با موفقیت ویرایش شد.")
                self.load_recipes()
            else:
                QMessageBox.critical(self, "خطا", "خطا در ویرایش دستورپخت.")
    
    def delete_recipe(self):
        """Delete recipe"""
        recipe = self.get_selected_recipe()
        if not recipe:
            QMessageBox.warning(self, "خطا", "لطفاً یک دستورپخت انتخاب کنید.")
            return
        
        if not persian_confirm(
            self, "تایید حذف",
            f"آیا از حذف دستورپخت «{recipe.name}» اطمینان دارید؟"
        ):
            return

        if self.data_manager.delete_recipe(recipe.recipe_id):
            QMessageBox.information(self, "موفق", "دستورپخت با موفقیت حذف شد.")
            self.load_recipes()
        else:
            QMessageBox.critical(self, "خطا", "خطا در حذف دستورپخت.")
    
    def view_recipe(self):
        """View recipe details"""
        recipe = self.get_selected_recipe()
        if not recipe:
            QMessageBox.warning(self, "خطا", "لطفاً یک دستورپخت انتخاب کنید.")
            return
        
        dialog = RecipeDetailDialog(self, recipe)
        dialog.exec()
