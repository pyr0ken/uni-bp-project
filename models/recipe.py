"""
Recipe Model
"""
import uuid
from typing import List, Optional
from enum import Enum
from datetime import datetime
from .base_model import BaseModel
from .ingredient import Ingredient


class Category(Enum):
    """Food categories"""
    APPETIZER = "پیش‌غذا"
    MAIN_COURSE = "غذای اصلی"
    DESSERT = "دسر"
    BEVERAGE = "نوشیدنی"
    BREAKFAST = "صبحانه"
    SNACK = "میان‌وعده"

    @classmethod
    def get_all_categories(cls) -> list:
        """Get all categories"""
        return [cat.value for cat in cls]


class NutritionalInfo(BaseModel):
    """Nutritional information (Inheritance: BaseModel, Polymorphism: __add__)."""

    def __init__(self, calories: float = 0.0, protein: float = 0.0,
                carbohydrates: float = 0.0, fat: float = 0.0):
        self.calories = calories
        self.protein = protein
        self.carbohydrates = carbohydrates
        self.fat = fat

    def __repr__(self) -> str:
        return (f"NutritionalInfo(calories={self.calories}, protein={self.protein}, "
                f"carbohydrates={self.carbohydrates}, fat={self.fat})")

    def __str__(self) -> str:
        return (f"کالری: {self.calories:.0f} | پروتئین: {self.protein:.1f}g | "
                f"کربوهیدرات: {self.carbohydrates:.1f}g | چربی: {self.fat:.1f}g")

    def __add__(self, other: 'NutritionalInfo') -> 'NutritionalInfo':
        """Add two nutritional info objects (operator overloading)."""
        if not isinstance(other, NutritionalInfo):
            return NotImplemented
        return NutritionalInfo(
            calories=self.calories + other.calories,
            protein=self.protein + other.protein,
            carbohydrates=self.carbohydrates + other.carbohydrates,
            fat=self.fat + other.fat
        )

    def summary(self) -> str:
        return str(self)

    def to_dict(self) -> dict:
        return {
            'calories': self.calories,
            'protein': self.protein,
            'carbohydrates': self.carbohydrates,
            'fat': self.fat
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'NutritionalInfo':
        return cls(
            calories=data.get('calories', 0.0),
            protein=data.get('protein', 0.0),
            carbohydrates=data.get('carbohydrates', 0.0),
            fat=data.get('fat', 0.0)
        )


class Recipe(BaseModel):
    """Recipe model (Inheritance: BaseModel, Composition: Ingredient + NutritionalInfo)."""

    def __init__(self, name: str, category: str, prep_time: int, servings: int,
                 instructions: str, ingredients: List[Ingredient] = None,
                 recipe_id: str = None, user_id: str = "",
                 nutritional_info: Optional[NutritionalInfo] = None,
                 image_path: Optional[str] = None, created_at: str = None,
                 updated_at: str = None, usage_count: int = 0,
                 is_vegetarian: bool = False, is_gluten_free: bool = False,
                 is_lactose_free: bool = False, shared_with: List[str] = None):
        self.name = name
        self.prep_time = prep_time
        self.servings = servings
        self.category = category
        self.instructions = instructions
        self.ingredients = ingredients if ingredients is not None else []
        self.recipe_id = recipe_id if recipe_id is not None else str(uuid.uuid4())
        self.user_id = user_id
        self.nutritional_info = nutritional_info
        self.image_path = image_path
        self.created_at = created_at if created_at is not None else datetime.now().isoformat()
        self.updated_at = updated_at if updated_at is not None else datetime.now().isoformat()
        self.usage_count = usage_count
        self.is_vegetarian = is_vegetarian
        self.is_gluten_free = is_gluten_free
        self.is_lactose_free = is_lactose_free
        self.shared_with = shared_with if shared_with is not None else []

    def __repr__(self) -> str:
        return (f"Recipe(name={self.name!r}, category={self.category!r}, "
                f"servings={self.servings}, recipe_id={self.recipe_id!r})")

    def __str__(self) -> str:
        return f"{self.name} ({self.category}) - {self.prep_time} دقیقه, {self.servings} پرس"

    def __len__(self) -> int:
        return len(self.ingredients)

    def __eq__(self, other) -> bool:
        if not isinstance(other, Recipe):
            return False
        return self.recipe_id == other.recipe_id

    def summary(self) -> str:
        dietary = []
        if self.is_vegetarian:
            dietary.append("🥬 گیاه‌خواری")
        if self.is_gluten_free:
            dietary.append("🌾 بدون گلوتن")
        if self.is_lactose_free:
            dietary.append("🥛 بدون لاکتوز")
        dietary_str = " | ".join(dietary) if dietary else "بدون محدودیت"
        return (f"{self.name} | {self.category} | {self.prep_time} دقیقه | "
                f"{len(self.ingredients)} ماده اولیه | {dietary_str}")

    def add_ingredient(self, ingredient: Ingredient) -> None:
        """Add ingredient to recipe"""
        self.ingredients.append(ingredient)
        self.updated_at = datetime.now().isoformat()
    
    def remove_ingredient(self, ingredient_name: str) -> bool:
        """Remove ingredient from recipe"""
        for i, ing in enumerate(self.ingredients):
            if ing.name.lower() == ingredient_name.lower():
                self.ingredients.pop(i)
                self.updated_at = datetime.now().isoformat()
                return True
        return False
    
    def update_ingredient(self, ingredient_name: str, new_ingredient: Ingredient) -> bool:
        """Update ingredient"""
        for i, ing in enumerate(self.ingredients):
            if ing.name.lower() == ingredient_name.lower():
                self.ingredients[i] = new_ingredient
                self.updated_at = datetime.now().isoformat()
                return True
        return False
    
    def scale_recipe(self, new_servings: int) -> 'Recipe':
        """Scale recipe for new serving count"""
        factor = new_servings / self.servings
        scaled_ingredients = [ing.scale(factor) for ing in self.ingredients]
        
        scaled_nutritional = None
        if self.nutritional_info:
            scaled_nutritional = NutritionalInfo(
                calories=self.nutritional_info.calories * factor,
                protein=self.nutritional_info.protein * factor,
                carbohydrates=self.nutritional_info.carbohydrates * factor,
                fat=self.nutritional_info.fat * factor
            )
        
        return Recipe(
            name=self.name,
            category=self.category,
            prep_time=self.prep_time,
            servings=new_servings,
            instructions=self.instructions,
            ingredients=scaled_ingredients,
            recipe_id=self.recipe_id,
            user_id=self.user_id,
            nutritional_info=scaled_nutritional,
            image_path=self.image_path,
            is_vegetarian=self.is_vegetarian,
            is_gluten_free=self.is_gluten_free,
            is_lactose_free=self.is_lactose_free
        )
    
    def increment_usage(self) -> None:
        """Increment usage count"""
        self.usage_count += 1
    
    def share_with_user(self, username: str) -> None:
        """Share with another user"""
        if username not in self.shared_with:
            self.shared_with.append(username)
    
    def matches_dietary_restrictions(self, restrictions: List[str]) -> bool:
        """Check dietary restrictions match"""
        for restriction in restrictions:
            if "گیاه‌خواری" in restriction and not self.is_vegetarian:
                return False
            if "گلوتن" in restriction and not self.is_gluten_free:
                return False
            if "لاکتوز" in restriction and not self.is_lactose_free:
                return False
        return True
    
    def search_matches(self, query: str) -> bool:
        """Check search query match"""
        query = query.lower()
        if query in self.name.lower():
            return True
        if query in self.category.lower():
            return True
        for ing in self.ingredients:
            if query in ing.name.lower():
                return True
        return False
    
    def to_dict(self) -> dict:
        return {
            'recipe_id': self.recipe_id,
            'name': self.name,
            'category': self.category,
            'prep_time': self.prep_time,
            'servings': self.servings,
            'instructions': self.instructions,
            'ingredients': [ing.to_dict() for ing in self.ingredients],
            'user_id': self.user_id,
            'nutritional_info': self.nutritional_info.to_dict() if self.nutritional_info else None,
            'image_path': self.image_path,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'usage_count': self.usage_count,
            'is_vegetarian': self.is_vegetarian,
            'is_gluten_free': self.is_gluten_free,
            'is_lactose_free': self.is_lactose_free,
            'shared_with': self.shared_with
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Recipe':
        """Create recipe from dictionary"""
        nutritional_info = None
        if data.get('nutritional_info'):
            nutritional_info = NutritionalInfo.from_dict(data['nutritional_info'])
        
        return cls(
            recipe_id=data.get('recipe_id', str(uuid.uuid4())),
            name=data['name'],
            category=data['category'],
            prep_time=data['prep_time'],
            servings=data['servings'],
            instructions=data['instructions'],
            ingredients=[Ingredient.from_dict(ing) for ing in data.get('ingredients', [])],
            user_id=data.get('user_id', ''),
            nutritional_info=nutritional_info,
            image_path=data.get('image_path'),
            created_at=data.get('created_at', datetime.now().isoformat()),
            updated_at=data.get('updated_at', datetime.now().isoformat()),
            usage_count=data.get('usage_count', 0),
            is_vegetarian=data.get('is_vegetarian', False),
            is_gluten_free=data.get('is_gluten_free', False),
            is_lactose_free=data.get('is_lactose_free', False),
            shared_with=data.get('shared_with', [])
        )
