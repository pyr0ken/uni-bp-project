# 📖 مستندات پروژه - سامانه مدیریت دستورپخت و برنامه‌ریزی غذا

## فهرست مطالب

- [معرفی پروژه](#معرفی-پروژه)
- [ساختار فایل‌ها](#ساختار-فایلها)
- [معماری پروژه](#معماری-پروژه)
- [مدل‌های داده](#مدلهای-داده)
- [لایه داده (Data Layer)](#لایه-داده)
- [رابط کاربری گرافیکی (GUI)](#رابط-کاربری-گرافیکی)
- [نحوه اجرا](#نحوه-اجرا)

---

## معرفی پروژه

این پروژه یک **سامانه مدیریت دستورپخت و برنامه‌ریزی وعده‌های غذایی** است که با زبان **Python** و فریم‌ورک **PyQt6** پیاده‌سازی شده است. داده‌ها در فایل‌های **JSON** ذخیره می‌شوند.

## لینک گیتهاب
**https://github.com/pyr0ken/uni-bp-project**

### قابلیت‌های اصلی

| قابلیت | توضیح |
|---|---|
| 🔐 ثبت‌نام و ورود | احراز هویت با نام کاربری و رمز عبور هش‌شده (SHA-256) |
| 🍳 مدیریت دستورپخت | افزودن، ویرایش، حذف، جستجو و فیلتر دستورپخت‌ها |
| 📅 برنامه‌ریزی هفتگی | تنظیم وعده‌های غذایی برای هر روز هفته |
| 🛒 لیست خرید | تولید خودکار لیست خرید از برنامه غذایی |
| 📊 اطلاعات تغذیه‌ای | ثبت کالری، پروتئین، کربوهیدرات و چربی |
| 📈 آمار و گزارش | نمایش محبوب‌ترین غذاها و آمار استفاده |
| 🔗 اشتراک‌گذاری | به اشتراک‌گذاری دستورپخت با سایر کاربران |
| ⚠️ محدودیت غذایی | فیلتر بر اساس گیاه‌خواری، گلوتن و لاکتوز |

### فناوری‌های مورد استفاده

- **Python 3.12+**
- **PyQt6** — رابط کاربری گرافیکی
- **JSON** — ذخیره‌سازی داده‌ها
- **hashlib (SHA-256)** — هش رمز عبور
- **uuid** — تولید شناسه یکتا
- **فونت وزیر** — پشتیبانی فارسی و RTL

---

## ساختار فایل‌ها

```
food-resepi/
│
├── main.py                     # 🚀 نقطه ورود برنامه (Application class)
├── data_manager.py             # 💾 مدیریت خواندن/نوشتن داده‌ها (JSON)
├── requirements.txt            # 📦 وابستگی‌ها (PyQt6)
├── README.md                   # 📄 شرح پروژه
│
├── models/                     # 📐 مدل‌های داده (Business Logic)
│   ├── __init__.py             #    ایمپورت مدل‌ها
│   ├── user.py                 #    مدل کاربر
│   ├── ingredient.py           #    مدل مواد اولیه + واحدها (Enum)
│   ├── recipe.py               #    مدل دستورپخت + اطلاعات تغذیه‌ای
│   ├── meal_plan.py            #    مدل برنامه غذایی هفتگی
│   └── shopping_list.py        #    مدل لیست خرید
│
├── gui/                        # 🖼️ رابط کاربری گرافیکی (PyQt6)
│   ├── __init__.py             #    ایمپورت ویجت‌ها
│   ├── styles.py               #    استایل‌ها و رنگ‌بندی (CSS)
│   ├── login_window.py         #    پنجره ورود و ثبت‌نام
│   ├── main_window.py          #    پنجره اصلی + تنظیمات + آمار
│   ├── recipe_widget.py        #    ویجت مدیریت دستورپخت
│   ├── meal_plan_widget.py     #    ویجت برنامه‌ریزی هفتگی
│   └── shopping_list_widget.py #    ویجت لیست خرید
│
├── data/                       # 📁 فایل‌های داده (JSON)
│   ├── users.json              #    اطلاعات کاربران
│   ├── recipes.json            #    دستورپخت‌ها
│   ├── meal_plans.json         #    برنامه‌های غذایی
│   └── shopping_lists.json     #    لیست‌های خرید
│
├── fonts/                      # 🔤 فونت وزیر (فارسی)
│   ├── Vazir.ttf
│   ├── Vazir-Bold.ttf
│   ├── Vazir-Medium.ttf
│   ├── Vazir-Light.ttf
│   └── Vazir-Thin.ttf
│
├── assets/                     # 🎨 فایل‌های گرافیکی
│   └── check.svg
│
└── docs/                       # 📖 مستندات
    ├── README.md               #    این فایل
    ├── class-diagram.md        #    دیاگرام کلاس‌ها
    ├── workflow.md             #    گردش کار برنامه
    └── architecture.md         #    معماری و ساختار ماژول‌ها
```

---

## معماری پروژه

این پروژه از الگوی **سه‌لایه** (3-Layer Architecture) پیروی می‌کند:

```
┌──────────────────────────────────────────────┐
│              GUI Layer (PyQt6)               │
│  login_window │ main_window │ recipe_widget  │
│  meal_plan_widget │ shopping_list_widget     │
├──────────────────────────────────────────────┤
│            Data Manager Layer                │
│         data_manager.py (CRUD + JSON)        │
├──────────────────────────────────────────────┤
│              Models Layer                    │
│   User │ Ingredient │ Recipe │ MealPlan      │
│   WeeklyPlan │ ShoppingItem │ ShoppingList   │
├──────────────────────────────────────────────┤
│           Storage Layer (JSON Files)         │
│  users.json │ recipes.json │ meal_plans.json │
│              shopping_lists.json             │
└──────────────────────────────────────────────┘
```

| لایه | مسئولیت | فایل‌ها |
|---|---|---|
| **GUI** | نمایش اطلاعات و تعامل با کاربر | `gui/*.py` |
| **Data Manager** | واسط بین GUI و مدل‌ها، عملیات CRUD | `data_manager.py` |
| **Models** | تعریف ساختار داده و منطق کسب‌وکار | `models/*.py` |
| **Storage** | ذخیره‌سازی دائمی در فایل JSON | `data/*.json` |

---

## مدل‌های داده

### خلاصه مدل‌ها

#### `User` — مدل کاربر
| فیلد | نوع | توضیح |
|---|---|---|
| `user_id` | `str` | شناسه یکتا (UUID) |
| `first_name` | `str` | نام |
| `last_name` | `str` | نام خانوادگی |
| `username` | `str` | نام کاربری (یکتا) |
| `password_hash` | `str` | هش رمز عبور (SHA-256) |
| `dietary_restrictions` | `List[str]` | محدودیت‌های غذایی |

**متدهای کلیدی:** `create()`, `verify_password()`, `hash_password()`, `to_dict()`, `from_dict()`

#### `Ingredient` — مدل مواد اولیه
| فیلد | نوع | توضیح |
|---|---|---|
| `name` | `str` | نام ماده |
| `amount` | `float` | مقدار |
| `unit` | `str` | واحد اندازه‌گیری |
| `is_allergen` | `bool` | آلرژن‌ بودن |
| `allergen_type` | `Optional[str]` | نوع آلرژن |

**متدهای کلیدی:** `scale()`, `combine()`, `can_combine_with()`

#### `Recipe` — مدل دستورپخت
| فیلد | نوع | توضیح |
|---|---|---|
| `recipe_id` | `str` | شناسه یکتا |
| `name` | `str` | نام غذا |
| `category` | `str` | دسته‌بندی |
| `prep_time` | `int` | زمان آماده‌سازی (دقیقه) |
| `servings` | `int` | تعداد پرس |
| `instructions` | `str` | دستور تهیه |
| `ingredients` | `List[Ingredient]` | مواد اولیه |
| `nutritional_info` | `NutritionalInfo` | اطلاعات تغذیه‌ای |
| `usage_count` | `int` | تعداد دفعات استفاده |
| `shared_with` | `List[str]` | اشتراک‌گذاری |

**متدهای کلیدی:** `scale_recipe()`, `add_ingredient()`, `search_matches()`, `matches_dietary_restrictions()`

#### `WeeklyPlan` — برنامه غذایی هفتگی
| فیلد | نوع | توضیح |
|---|---|---|
| `user_id` | `str` | شناسه کاربر |
| `week_number` | `int` | شماره هفته |
| `year` | `int` | سال |
| `meals` | `Dict[str, Dict[str, str]]` | جدول وعده‌ها `{روز: {وعده: recipe_id}}` |

**متدهای کلیدی:** `set_meal()`, `get_meal()`, `copy_to_week()`, `get_all_recipe_ids()`

#### `ShoppingList` — لیست خرید
| فیلد | نوع | توضیح |
|---|---|---|
| `user_id` | `str` | شناسه کاربر |
| `items` | `List[ShoppingItem]` | آیتم‌های خرید |
| `week_number` | `int` | شماره هفته |

**متدهای کلیدی:** `add_item()`, `toggle_item_purchased()`, `generate_from_recipes()`, `get_progress()`

---

## لایه داده

کلاس `DataManager` واسط مرکزی برای تمام عملیات CRUD روی فایل‌های JSON است.

### عملیات اصلی

| گروه | متدها | فایل JSON |
|---|---|---|
| **کاربران** | `add_user`, `get_user_by_username`, `authenticate_user`, `update_user`, `delete_user` | `users.json` |
| **دستورپخت** | `add_recipe`, `get_recipes_by_user`, `search_recipes`, `update_recipe`, `delete_recipe`, `get_popular_recipes` | `recipes.json` |
| **برنامه غذایی** | `get_or_create_weekly_plan`, `update_meal_plan`, `copy_meal_plan`, `delete_meal_plan` | `meal_plans.json` |
| **لیست خرید** | `generate_shopping_list`, `update_shopping_list`, `delete_shopping_list` | `shopping_lists.json` |
| **آمار** | `get_recipe_statistics`, `increment_recipe_usage` | — |

### نحوه ذخیره‌سازی

```
DataManager
    │
    ├── _read_json(file_path)   ← خواندن از فایل JSON
    ├── _write_json(file_path)  ← نوشتن به فایل JSON
    │
    ├── Model.to_dict()         ← تبدیل آبجکت به دیکشنری
    └── Model.from_dict()       ← تبدیل دیکشنری به آبجکت
```


## نحوه اجرا

### 1. نصب Python

Python نسخه **3.12** یا بالاتر نیاز است. برای بررسی نسخه:

```bash
python --version
```

### 2. نصب وابستگی‌ها

```bash
pip install -r requirements.txt
```

### 3. اجرای برنامه

```bash
python main.py
```

### یوزر های ساخته شده برای تست
- username: ali, password: 1234
- username: sara, password: 1234
- username: reza, password: 1234

> در اولین اجرا، پوشه `data/` و فایل‌های JSON به صورت خودکار ساخته می‌شوند.
> صفحه ورود نمایش داده می‌شود — ابتدا از بخش **ثبت‌نام** یک حساب کاربری بسازید.

---

## مفاهیم شی‌گرایی استفاده شده

| مفهوم | مثال در پروژه |
|---|---|
| **Encapsulation** | فیلدها و متدهای مرتبط در یک کلاس (مثلاً `User.verify_password()`) |
| **`@staticmethod`** | `User.hash_password()` — متد مستقل بدون `self` و `cls` |
| **`@classmethod`** | `User.create()`, `User.from_dict()` — سازنده‌های جایگزین |
| **Enum** | `Unit`, `Category`, `MealType`, `DayOfWeek` — مقادیر ثابت |
| **Composition** | `Recipe` شامل `List[Ingredient]` و `NutritionalInfo` |
| **Operator Overloading** | `NutritionalInfo.__add__()` — جمع دو اطلاعات تغذیه‌ای |
| **Serialization** | `to_dict()` / `from_dict()` — تبدیل بین آبجکت و JSON |
| **Signals/Slots** | `login_successful`, `logout_requested` — ارتباط بین ویجت‌ها |
