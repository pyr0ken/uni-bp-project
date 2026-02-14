import json
import os
from typing import List, Optional, Dict, Any
from pathlib import Path

from models.user import User
from models.recipe import Recipe
from models.meal_plan import WeeklyPlan
from models.shopping_list import ShoppingList


class DataManager:
    """Data management class - Read and write JSON files"""
    
    def __init__(self, data_dir: str = None):
        """Initialize data manager"""
        if data_dir is None:
            # Use data directory next to executable
            self.data_dir = Path(__file__).parent / "data"
        else:
            self.data_dir = Path(data_dir)
        
        # Create data directory if not exists
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # File paths
        self.users_file = self.data_dir / "users.json"
        self.recipes_file = self.data_dir / "recipes.json"
        self.meal_plans_file = self.data_dir / "meal_plans.json"
        self.shopping_lists_file = self.data_dir / "shopping_lists.json"
        
        # Create empty files if not exists
        self._initialize_files()
    
    def _initialize_files(self) -> None:
        """Create initial empty files"""
        for file_path in [self.users_file, self.recipes_file, 
                          self.meal_plans_file, self.shopping_lists_file]:
            if not file_path.exists():
                self._write_json(file_path, [])
    
    def _read_json(self, file_path: Path) -> List[Dict[str, Any]]:
        """Read data from JSON file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []
    
    def _write_json(self, file_path: Path, data: List[Dict[str, Any]]) -> None:
        """Write data to JSON file"""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    # ==================== User Management ====================
    
    def get_all_users(self) -> List[User]:
        """Get all users"""
        data = self._read_json(self.users_file)
        return [User.from_dict(user_data) for user_data in data]
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        users = self.get_all_users()
        for user in users:
            if user.username == username:
                return user
        return None
    
    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        users = self.get_all_users()
        for user in users:
            if user.user_id == user_id:
                return user
        return None
    
    def add_user(self, user: User) -> bool:
        """Add new user"""
        # Check for duplicate username
        if self.get_user_by_username(user.username):
            return False
        
        data = self._read_json(self.users_file)
        data.append(user.to_dict())
        self._write_json(self.users_file, data)
        return True
    
    def update_user(self, user: User) -> bool:
        """Update user"""
        data = self._read_json(self.users_file)
        for i, user_data in enumerate(data):
            if user_data['user_id'] == user.user_id:
                data[i] = user.to_dict()
                self._write_json(self.users_file, data)
                return True
        return False
    
    def delete_user(self, user_id: str) -> bool:
        """Delete user"""
        data = self._read_json(self.users_file)
        for i, user_data in enumerate(data):
            if user_data['user_id'] == user_id:
                data.pop(i)
                self._write_json(self.users_file, data)
                return True
        return False
    
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """Authenticate user"""
        user = self.get_user_by_username(username)
        if user and user.verify_password(password):
            return user
        return None
    
    # ==================== Recipe Management ====================
    
    def get_all_recipes(self) -> List[Recipe]:
        """Get all recipes"""
        data = self._read_json(self.recipes_file)
        return [Recipe.from_dict(recipe_data) for recipe_data in data]
    
    def get_recipes_by_user(self, user_id: str) -> List[Recipe]:
        """Get recipes by user"""
        recipes = self.get_all_recipes()
        user_recipes = []
        for recipe in recipes:
            if recipe.user_id == user_id or user_id in recipe.shared_with:
                user_recipes.append(recipe)
        return user_recipes
    
    def get_recipe_by_id(self, recipe_id: str) -> Optional[Recipe]:
        """Get recipe by ID"""
        recipes = self.get_all_recipes()
        for recipe in recipes:
            if recipe.recipe_id == recipe_id:
                return recipe
        return None
    
    def add_recipe(self, recipe: Recipe) -> bool:
        """Add new recipe"""
        data = self._read_json(self.recipes_file)
        data.append(recipe.to_dict())
        self._write_json(self.recipes_file, data)
        return True
    
    def update_recipe(self, recipe: Recipe) -> bool:
        """Update recipe"""
        data = self._read_json(self.recipes_file)
        for i, recipe_data in enumerate(data):
            if recipe_data['recipe_id'] == recipe.recipe_id:
                data[i] = recipe.to_dict()
                self._write_json(self.recipes_file, data)
                return True
        return False
    
    def delete_recipe(self, recipe_id: str) -> bool:
        """Delete recipe"""
        data = self._read_json(self.recipes_file)
        for i, recipe_data in enumerate(data):
            if recipe_data['recipe_id'] == recipe_id:
                data.pop(i)
                self._write_json(self.recipes_file, data)
                return True
        return False
    
    def search_recipes(self, query: str, user_id: str = None, 
                    category: str = None, dietary_restrictions: List[str] = None) -> List[Recipe]:
        """Search recipes"""
        if user_id:
            recipes = self.get_recipes_by_user(user_id)
        else:
            recipes = self.get_all_recipes()
        
        results = []
        for recipe in recipes:
            # Filter by category
            if category and recipe.category != category:
                continue
            
            # Filter by dietary restrictions
            if dietary_restrictions and not recipe.matches_dietary_restrictions(dietary_restrictions):
                continue
            
            # Text search
            if query and not recipe.search_matches(query):
                continue
            
            results.append(recipe)
        
        return results
    
    def get_recipe_usage_counts(self, user_id: str) -> Dict[str, int]:
        """Count how many times each recipe is used across all meal plans"""
        plans = self.get_meal_plans_by_user(user_id)
        counts: Dict[str, int] = {}
        for plan in plans:
            for recipe_id in plan.get_all_recipe_ids():
                counts[recipe_id] = counts.get(recipe_id, 0) + 1
        return counts

    def get_popular_recipes(self, user_id: str, limit: int = 10) -> List[Recipe]:
        """Get popular recipes"""
        recipes = self.get_recipes_by_user(user_id)
        usage_counts = self.get_recipe_usage_counts(user_id)
        recipes.sort(key=lambda x: usage_counts.get(x.recipe_id, 0), reverse=True)
        return recipes[:limit]
    
    # ==================== Meal Plan Management ====================
    
    def get_all_meal_plans(self) -> List[WeeklyPlan]:
        """Get all meal plans"""
        data = self._read_json(self.meal_plans_file)
        return [WeeklyPlan.from_dict(plan_data) for plan_data in data]
    
    def get_meal_plans_by_user(self, user_id: str) -> List[WeeklyPlan]:
        """Get meal plans by user"""
        plans = self.get_all_meal_plans()
        return [plan for plan in plans if plan.user_id == user_id]
    
    def get_weekly_plan(self, user_id: str, week_number: int, year: int) -> Optional[WeeklyPlan]:
        """Get weekly meal plan (returns the non-empty one if duplicates exist)"""
        plans = self.get_meal_plans_by_user(user_id)
        matches = [p for p in plans if p.week_number == week_number and p.year == year]
        if not matches:
            return None
        # Prefer non-empty plan, otherwise return last added
        for plan in reversed(matches):
            if not plan.is_empty():
                return plan
        return matches[-1]
    
    def get_or_create_weekly_plan(self, user_id: str, week_number: int, year: int) -> WeeklyPlan:
        """Get or create weekly meal plan, cleaning up duplicates"""
        plans = self.get_meal_plans_by_user(user_id)
        matches = [p for p in plans if p.week_number == week_number and p.year == year]

        if matches:
            # Find the best plan (non-empty preferred)
            best = matches[-1]
            for plan in reversed(matches):
                if not plan.is_empty():
                    best = plan
                    break
            # Remove duplicates
            for plan in matches:
                if plan.plan_id != best.plan_id:
                    self.delete_meal_plan(plan.plan_id)
            return best
        
        # Create new plan
        new_plan = WeeklyPlan(user_id=user_id, week_number=week_number, year=year)
        self.add_meal_plan(new_plan)
        return new_plan
    
    def add_meal_plan(self, plan: WeeklyPlan) -> bool:
        """Add new meal plan"""
        data = self._read_json(self.meal_plans_file)
        data.append(plan.to_dict())
        self._write_json(self.meal_plans_file, data)
        return True
    
    def update_meal_plan(self, plan: WeeklyPlan) -> bool:
        """Update meal plan"""
        data = self._read_json(self.meal_plans_file)
        for i, plan_data in enumerate(data):
            if plan_data['plan_id'] == plan.plan_id:
                data[i] = plan.to_dict()
                self._write_json(self.meal_plans_file, data)
                return True
        return False
    
    def delete_meal_plan(self, plan_id: str) -> bool:
        """Delete meal plan"""
        data = self._read_json(self.meal_plans_file)
        for i, plan_data in enumerate(data):
            if plan_data['plan_id'] == plan_id:
                data.pop(i)
                self._write_json(self.meal_plans_file, data)
                return True
        return False
    
    def copy_meal_plan(self, plan: WeeklyPlan, new_week: int, new_year: int) -> WeeklyPlan:
        """Copy meal plan to another week"""
        # Check for existing plan
        existing_plan = self.get_weekly_plan(plan.user_id, new_week, new_year)
        if existing_plan:
            self.delete_meal_plan(existing_plan.plan_id)
        
        new_plan = plan.copy_to_week(new_week, new_year)
        self.add_meal_plan(new_plan)
        return new_plan
    
    # ==================== Shopping List Management ====================
    
    def get_all_shopping_lists(self) -> List[ShoppingList]:
        """Get all shopping lists"""
        data = self._read_json(self.shopping_lists_file)
        return [ShoppingList.from_dict(list_data) for list_data in data]
    
    def get_shopping_lists_by_user(self, user_id: str) -> List[ShoppingList]:
        """Get shopping lists by user"""
        lists = self.get_all_shopping_lists()
        return [lst for lst in lists if lst.user_id == user_id]
    
    def get_shopping_list(self, user_id: str, week_number: int, year: int) -> Optional[ShoppingList]:
        """Get shopping list for a specific week"""
        lists = self.get_shopping_lists_by_user(user_id)
        for lst in lists:
            if lst.week_number == week_number and lst.year == year:
                return lst
        return None
    
    def get_shopping_list_by_id(self, list_id: str) -> Optional[ShoppingList]:
        """Get shopping list by ID"""
        lists = self.get_all_shopping_lists()
        for lst in lists:
            if lst.list_id == list_id:
                return lst
        return None
    
    def add_shopping_list(self, shopping_list: ShoppingList) -> bool:
        """Add new shopping list"""
        data = self._read_json(self.shopping_lists_file)
        data.append(shopping_list.to_dict())
        self._write_json(self.shopping_lists_file, data)
        return True
    
    def update_shopping_list(self, shopping_list: ShoppingList) -> bool:
        """Update shopping list"""
        data = self._read_json(self.shopping_lists_file)
        for i, list_data in enumerate(data):
            if list_data['list_id'] == shopping_list.list_id:
                data[i] = shopping_list.to_dict()
                self._write_json(self.shopping_lists_file, data)
                return True
        return False
    
    def delete_shopping_list(self, list_id: str) -> bool:
        """Delete shopping list"""
        data = self._read_json(self.shopping_lists_file)
        for i, list_data in enumerate(data):
            if list_data['list_id'] == list_id:
                data.pop(i)
                self._write_json(self.shopping_lists_file, data)
                return True
        return False
    
    def generate_shopping_list(self, user_id: str, week_number: int, year: int) -> ShoppingList:
        """Generate shopping list from meal plan"""
        # Get meal plan
        plan = self.get_weekly_plan(user_id, week_number, year)
        if not plan:
            return ShoppingList(user_id=user_id, week_number=week_number, year=year)
        
        # Get recipes
        recipe_ids = plan.get_all_recipe_ids()
        recipes = []
        for recipe_id in recipe_ids:
            recipe = self.get_recipe_by_id(recipe_id)
            if recipe:
                recipes.append(recipe)
        
        # Create shopping list
        shopping_list = ShoppingList.generate_from_recipes(
            user_id=user_id,
            recipes=recipes,
            week_number=week_number,
            year=year
        )
        
        # Delete existing list if exists
        existing_list = self.get_shopping_list(user_id, week_number, year)
        if existing_list:
            self.delete_shopping_list(existing_list.list_id)
        
        self.add_shopping_list(shopping_list)
        return shopping_list
    
    # ==================== Statistics & Reports ====================
    
    def get_recipe_statistics(self, user_id: str) -> Dict[str, Any]:
        """Get recipe statistics"""
        recipes = self.get_recipes_by_user(user_id)
        
        total_recipes = len(recipes)
        categories = {}
        usage_counts = self.get_recipe_usage_counts(user_id)
        total_usage = sum(usage_counts.values())
        
        for recipe in recipes:
            if recipe.category in categories:
                categories[recipe.category] += 1
            else:
                categories[recipe.category] = 1
        
        return {
            'total_recipes': total_recipes,
            'categories': categories,
            'total_usage': total_usage,
            'popular_recipes': self.get_popular_recipes(user_id, 5)
        }
