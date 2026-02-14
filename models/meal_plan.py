import uuid
from typing import Dict, Optional, List
from datetime import datetime, timedelta
from enum import Enum
from .base_model import BaseModel


class MealType(Enum):
    """Meal type"""
    BREAKFAST = "صبحانه"
    LUNCH = "ناهار"
    DINNER = "شام"
    SNACK = "میان‌وعده"

    @classmethod
    def get_all_meals(cls) -> list:
        """Get all meals"""
        return [meal.value for meal in cls]


class DayOfWeek(Enum):
    """Days of the week"""
    SATURDAY = "شنبه"
    SUNDAY = "یکشنبه"
    MONDAY = "دوشنبه"
    TUESDAY = "سه‌شنبه"
    WEDNESDAY = "چهارشنبه"
    THURSDAY = "پنجشنبه"
    FRIDAY = "جمعه"

    @classmethod
    def get_all_days(cls) -> list:
        """Get all days"""
        return [day.value for day in cls]


class MealPlan(BaseModel):
    """Single meal plan (Inheritance: BaseModel)."""

    def __init__(self, day: str, meal_type: str, recipe_id: Optional[str] = None,
                plan_id: str = None):
        self.day = day
        self.meal_type = meal_type
        self.recipe_id = recipe_id
        self.plan_id = plan_id if plan_id is not None else str(uuid.uuid4())

    def __repr__(self) -> str:
        return (f"MealPlan(day={self.day!r}, meal_type={self.meal_type!r}, "
                f"recipe_id={self.recipe_id!r})")

    def __str__(self) -> str:
        status = "✓" if self.recipe_id else "○"
        return f"{status} {self.day} - {self.meal_type}"

    def summary(self) -> str:
        return str(self)

    def to_dict(self) -> dict:
        return {
            'plan_id': self.plan_id,
            'day': self.day,
            'meal_type': self.meal_type,
            'recipe_id': self.recipe_id
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'MealPlan':
        return cls(
            plan_id=data.get('plan_id', str(uuid.uuid4())),
            day=data['day'],
            meal_type=data['meal_type'],
            recipe_id=data.get('recipe_id')
        )


class WeeklyPlan(BaseModel):
    """Weekly meal plan (Inheritance: BaseModel, Composition: meals dict)."""

    def __init__(self, user_id: str, week_number: int, year: int,
                 meals: Dict[str, Dict[str, Optional[str]]] = None,
                 plan_id: str = None, created_at: str = None):
        self.user_id = user_id
        self.week_number = week_number
        self.year = year
        self.meals = meals if meals is not None else {}
        self.plan_id = plan_id if plan_id is not None else str(uuid.uuid4())
        self.created_at = created_at if created_at is not None else datetime.now().isoformat()

        # Initialize weekly plan if empty
        if not self.meals:
            for day in DayOfWeek.get_all_days():
                self.meals[day] = {}
                for meal in MealType.get_all_meals():
                    self.meals[day][meal] = None

    def __repr__(self) -> str:
        return (f"WeeklyPlan(user_id={self.user_id!r}, week={self.week_number}, "
                f"year={self.year})")

    def __str__(self) -> str:
        return f"برنامه هفته {self.week_number} سال {self.year} ({self.get_meal_count()} وعده)"

    def __len__(self) -> int:
        return self.get_meal_count()

    def summary(self) -> str:
        return f"هفته {self.week_number}/{self.year}: {self.get_meal_count()} وعده برنامه‌ریزی شده"

    def set_meal(self, day: str, meal_type: str, recipe_id: Optional[str]) -> None:
        """Set recipe for a meal"""
        if day not in self.meals:
            self.meals[day] = {}
        self.meals[day][meal_type] = recipe_id
    
    def get_meal(self, day: str, meal_type: str) -> Optional[str]:
        """Get recipe ID for a meal"""
        return self.meals.get(day, {}).get(meal_type)
    
    def remove_meal(self, day: str, meal_type: str) -> None:
        """Remove recipe from a meal"""
        if day in self.meals and meal_type in self.meals[day]:
            self.meals[day][meal_type] = None
    
    def get_all_recipe_ids(self) -> List[str]:
        """Get all recipe IDs"""
        recipe_ids = []
        for day_meals in self.meals.values():
            for recipe_id in day_meals.values():
                if recipe_id:
                    recipe_ids.append(recipe_id)
        return recipe_ids
    
    def copy_to_week(self, new_week_number: int, new_year: int) -> 'WeeklyPlan':
        """Copy plan to another week"""
        import copy
        new_plan = WeeklyPlan(
            user_id=self.user_id,
            week_number=new_week_number,
            year=new_year,
            meals=copy.deepcopy(self.meals)
        )
        return new_plan
    
    def is_empty(self) -> bool:
        """Check if plan is empty"""
        for day_meals in self.meals.values():
            for recipe_id in day_meals.values():
                if recipe_id:
                    return False
        return True
    
    def get_meal_count(self) -> int:
        """Count of planned meals"""
        count = 0
        for day_meals in self.meals.values():
            for recipe_id in day_meals.values():
                if recipe_id:
                    count += 1
        return count
    
    def to_dict(self) -> dict:
        return {
            'plan_id': self.plan_id,
            'user_id': self.user_id,
            'week_number': self.week_number,
            'year': self.year,
            'meals': self.meals,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'WeeklyPlan':
        plan = cls(
            plan_id=data.get('plan_id', str(uuid.uuid4())),
            user_id=data['user_id'],
            week_number=data['week_number'],
            year=data['year'],
            created_at=data.get('created_at', datetime.now().isoformat())
        )
        plan.meals = data.get('meals', {})
        return plan
    
    @staticmethod
    def get_current_week_info() -> tuple:
        """Get current week info"""
        today = datetime.now()
        week_number = today.isocalendar()[1]
        year = today.year
        return week_number, year
