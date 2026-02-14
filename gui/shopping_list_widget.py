from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QFrame, QMessageBox, QListWidget, QListWidgetItem,
    QProgressBar, QCheckBox, QGroupBox
)
from PyQt6.QtCore import Qt
from datetime import date
from .styles import persian_confirm

from models.user import User
from models.meal_plan import WeeklyPlan
from models.shopping_list import ShoppingList
from data_manager import DataManager
from .styles import StyleSheet


class ShoppingListWidget(QWidget):
    """Shopping list widget"""
    
    def __init__(self, data_manager: DataManager, user: User):
        super().__init__()
        self.data_manager = data_manager
        self.user = user
        self.current_week, self.current_year = WeeklyPlan.get_current_week_info()
        self.setup_ui()
        self.load_shopping_list()
    
    def setup_ui(self):
        """Setup UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        
        # Title
        header_layout = QHBoxLayout()
        
        title = QLabel("🛒 لیست خرید")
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
        
        layout.addLayout(week_layout)
        
        # Action buttons
        buttons_layout = QHBoxLayout()
        
        generate_btn = QPushButton("🔄 تولید لیست خرید")
        generate_btn.clicked.connect(self.generate_list)
        buttons_layout.addWidget(generate_btn)
        
        clear_purchased_btn = QPushButton("✓ حذف خریداری شده‌ها")
        clear_purchased_btn.setObjectName("secondaryButton")
        clear_purchased_btn.clicked.connect(self.clear_purchased)
        buttons_layout.addWidget(clear_purchased_btn)
        
        clear_all_btn = QPushButton("🗑️ پاک کردن همه")
        clear_all_btn.setObjectName("dangerButton")
        clear_all_btn.clicked.connect(self.clear_all)
        buttons_layout.addWidget(clear_all_btn)
        
        buttons_layout.addStretch()
        
        layout.addLayout(buttons_layout)
        
        # Progress bar
        progress_layout = QHBoxLayout()
        
        self.progress_label = QLabel("پیشرفت خرید:")
        progress_layout.addWidget(self.progress_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        progress_layout.addWidget(self.progress_bar)
        
        self.progress_count = QLabel("0/0")
        progress_layout.addWidget(self.progress_count)
        
        layout.addLayout(progress_layout)
        
        # Shopping list
        list_group = QGroupBox("اقلام خرید")
        list_layout = QVBoxLayout(list_group)
        
        self.shopping_list_widget = QListWidget()
        self.shopping_list_widget.setMinimumHeight(400)
        self.shopping_list_widget.itemClicked.connect(self.toggle_item)
        list_layout.addWidget(self.shopping_list_widget)
        
        layout.addWidget(list_group)
        
        # Help text
        help_label = QLabel("💡 برای علامت‌گذاری به عنوان خریداری شده، روی آیتم کلیک کنید.")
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
    
    def load_shopping_list(self):
        """Load shopping list"""
        self.update_week_label()
        
        self.shopping_list = self.data_manager.get_shopping_list(
            self.user.user_id, self.current_week, self.current_year
        )
        
        if not self.shopping_list:
            self.shopping_list = ShoppingList(
                user_id=self.user.user_id,
                week_number=self.current_week,
                year=self.current_year
            )
        
        self.display_list()
    
    def display_list(self):
        """Display shopping list"""
        self.shopping_list_widget.clear()
        
        for item in self.shopping_list.items:
            list_item = QListWidgetItem()
            
            if item.is_purchased:
                list_item.setText(f"✅ {item.amount} {item.unit} {item.name}")
                list_item.setForeground(Qt.GlobalColor.gray)
            else:
                list_item.setText(f"⬜ {item.amount} {item.unit} {item.name}")
            
            list_item.setData(Qt.ItemDataRole.UserRole, item.item_id)
            self.shopping_list_widget.addItem(list_item)
        
        self.update_progress()
    
    def update_progress(self):
        """Update progress bar"""
        purchased, total = self.shopping_list.get_progress()
        
        if total > 0:
            percentage = int((purchased / total) * 100)
        else:
            percentage = 0
        
        self.progress_bar.setValue(percentage)
        self.progress_count.setText(f"{purchased}/{total}")
    
    def toggle_item(self, list_item: QListWidgetItem):
        """Toggle item status"""
        item_id = list_item.data(Qt.ItemDataRole.UserRole)
        
        if self.shopping_list.toggle_item_purchased(item_id):
            self.data_manager.update_shopping_list(self.shopping_list)
            self.display_list()
    
    def generate_list(self):
        """Generate shopping list from meal plan"""
        # Check for existing meal plan
        weekly_plan = self.data_manager.get_weekly_plan(
            self.user.user_id, self.current_week, self.current_year
        )
        
        if not weekly_plan or weekly_plan.is_empty():
            QMessageBox.warning(
                self, "خطا", 
                "برنامه غذایی این هفته خالی است.\nابتدا برنامه غذایی را تنظیم کنید."
            )
            return
        
        if not persian_confirm(
            self, "تولید لیست خرید",
            "آیا می‌خواهید لیست خرید از برنامه غذایی تولید شود؟\n(لیست فعلی جایگزین می‌شود)"
        ):
            return

        self.shopping_list = self.data_manager.generate_shopping_list(
            self.user.user_id, self.current_week, self.current_year
        )
        self.display_list()
        QMessageBox.information(
            self, "موفق", 
            f"لیست خرید با {len(self.shopping_list.items)} قلم کالا تولید شد."
        )
    
    def clear_purchased(self):
        """Remove purchased items"""
        purchased_count = len(self.shopping_list.get_purchased_items())
        
        if purchased_count == 0:
            QMessageBox.information(self, "اطلاع", "آیتم خریداری شده‌ای وجود ندارد.")
            return
        
        if not persian_confirm(
            self, "تایید",
            f"آیا از حذف {purchased_count} آیتم خریداری شده اطمینان دارید؟"
        ):
            return

        self.shopping_list.clear_purchased()
        self.data_manager.update_shopping_list(self.shopping_list)
        self.display_list()
    
    def clear_all(self):
        """Clear all items"""
        if self.shopping_list.is_empty():
            QMessageBox.information(self, "اطلاع", "لیست خرید خالی است.")
            return
        
        if not persian_confirm(
            self, "تایید",
            "آیا از پاک کردن تمام لیست خرید اطمینان دارید؟"
        ):
            return

        self.shopping_list.clear_all()
        self.data_manager.update_shopping_list(self.shopping_list)
        self.display_list()
    
    def prev_week(self):
        """Previous week"""
        self.current_week -= 1
        if self.current_week < 1:
            self.current_week = 52
            self.current_year -= 1
        self.load_shopping_list()
    
    def next_week(self):
        """Next week"""
        self.current_week += 1
        if self.current_week > 52:
            self.current_week = 1
            self.current_year += 1
        self.load_shopping_list()
