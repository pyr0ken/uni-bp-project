import uuid
from typing import List, Dict
from datetime import datetime
from .ingredient import Ingredient
from .base_model import BaseModel


class ShoppingItem(Ingredient):
    """Shopping list item (Inheritance: Ingredient)"""

    def __init__(self, name: str, amount: float, unit: str,
                 is_purchased: bool = False, item_id: str = None):
        super().__init__(name=name, amount=amount, unit=unit)
        self.is_purchased = is_purchased
        self.item_id = item_id if item_id is not None else str(uuid.uuid4())

    def __repr__(self) -> str:
        return (f"ShoppingItem(name={self.name!r}, amount={self.amount}, "
                f"unit={self.unit!r}, purchased={self.is_purchased})")

    def __str__(self) -> str:
        status = "✓" if self.is_purchased else "○"
        return f"{status} {self.amount} {self.unit} {self.name}"

    def summary(self) -> str:
        status = "خریداری شده" if self.is_purchased else "خریداری نشده"
        return f"{self.amount} {self.unit} {self.name} [{status}]"

    def mark_as_purchased(self) -> None:
        """Mark as purchased"""
        self.is_purchased = True
    
    def mark_as_not_purchased(self) -> None:
        """Unmark as purchased"""
        self.is_purchased = False
    
    def toggle_purchased(self) -> None:
        """Toggle purchase status"""
        self.is_purchased = not self.is_purchased

    def combine(self, other: 'ShoppingItem') -> 'ShoppingItem':
        """Override Ingredient.combine — combines amounts, marks purchased only if both were."""
        if not self.can_combine_with(other):
            raise ValueError("Cannot combine these two items")
        return ShoppingItem(
            name=self.name,
            amount=self.amount + other.amount,
            unit=self.unit,
            is_purchased=self.is_purchased and other.is_purchased
        )
    
    @classmethod
    def from_ingredient(cls, ingredient: Ingredient) -> 'ShoppingItem':
        """Create shopping item from an Ingredient."""
        return cls(
            name=ingredient.name,
            amount=ingredient.amount,
            unit=ingredient.unit
        )
    
    def to_dict(self) -> dict:
        return {
            'item_id': self.item_id,
            'name': self.name,
            'amount': self.amount,
            'unit': self.unit,
            'is_purchased': self.is_purchased
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ShoppingItem':
        return cls(
            item_id=data.get('item_id', str(uuid.uuid4())),
            name=data['name'],
            amount=data['amount'],
            unit=data['unit'],
            is_purchased=data.get('is_purchased', False)
        )


class ShoppingList(BaseModel):
    """Shopping list (Inheritance: BaseModel, Composition: ShoppingItem)"""

    def __init__(self, user_id: str, items: List[ShoppingItem] = None,
                 list_id: str = None, week_number: int = 0,
                 year: int = 0, created_at: str = None):
        self.user_id = user_id
        self.items = items if items is not None else []
        self.list_id = list_id if list_id is not None else str(uuid.uuid4())
        self.week_number = week_number
        self.year = year
        self.created_at = created_at if created_at is not None else datetime.now().isoformat()

    def __repr__(self) -> str:
        return (f"ShoppingList(user_id={self.user_id!r}, items={len(self.items)}, "
                f"week={self.week_number})")

    def __str__(self) -> str:
        purchased, total = self.get_progress()
        return f"لیست خرید هفته {self.week_number}: {purchased}/{total} خریداری شده"

    def __len__(self) -> int:
        return len(self.items)

    def summary(self) -> str:
        purchased, total = self.get_progress()
        percentage = (purchased / total * 100) if total > 0 else 0
        return f"هفته {self.week_number}/{self.year}: {purchased}/{total} ({percentage:.0f}%)"

    def add_item(self, item: ShoppingItem) -> None:
        """Add item (combines if same item exists)."""
        for i, existing_item in enumerate(self.items):
            if existing_item.can_combine_with(item):
                self.items[i] = existing_item.combine(item)
                return
        self.items.append(item)
    
    def add_ingredient(self, ingredient: Ingredient) -> None:
        """Add ingredient as shopping item."""
        item = ShoppingItem.from_ingredient(ingredient)
        self.add_item(item)
    
    def remove_item(self, item_id: str) -> bool:
        """Remove item from list"""
        for i, item in enumerate(self.items):
            if item.item_id == item_id:
                self.items.pop(i)
                return True
        return False
    
    def toggle_item_purchased(self, item_id: str) -> bool:
        """Toggle item purchase status"""
        for item in self.items:
            if item.item_id == item_id:
                item.toggle_purchased()
                return True
        return False
    
    def mark_item_purchased(self, item_id: str) -> bool:
        """Mark item as purchased"""
        for item in self.items:
            if item.item_id == item_id:
                item.mark_as_purchased()
                return True
        return False
    
    def get_purchased_items(self) -> List[ShoppingItem]:
        """Get purchased items"""
        return [item for item in self.items if item.is_purchased]
    
    def get_pending_items(self) -> List[ShoppingItem]:
        """Get pending items"""
        return [item for item in self.items if not item.is_purchased]
    
    def get_progress(self) -> tuple:
        """Get purchase progress (purchased, total)"""
        purchased = len(self.get_purchased_items())
        total = len(self.items)
        return purchased, total
    
    def clear_purchased(self) -> None:
        """Remove purchased items"""
        self.items = [item for item in self.items if not item.is_purchased]
    
    def clear_all(self) -> None:
        """Clear entire list"""
        self.items = []
    
    def is_empty(self) -> bool:
        """Check if list is empty"""
        return len(self.items) == 0
    
    def sort_by_name(self) -> None:
        """Sort by name"""
        self.items.sort(key=lambda x: x.name)
    
    def sort_by_status(self) -> None:
        """Sort by purchase status"""
        self.items.sort(key=lambda x: x.is_purchased)
    
    def to_dict(self) -> dict:
        return {
            'list_id': self.list_id,
            'user_id': self.user_id,
            'week_number': self.week_number,
            'year': self.year,
            'items': [item.to_dict() for item in self.items],
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ShoppingList':
        return cls(
            list_id=data.get('list_id', str(uuid.uuid4())),
            user_id=data['user_id'],
            week_number=data.get('week_number', 0),
            year=data.get('year', 0),
            items=[ShoppingItem.from_dict(item) for item in data.get('items', [])],
            created_at=data.get('created_at', datetime.now().isoformat())
        )
    
    @classmethod
    def generate_from_recipes(cls, user_id: str, recipes: list, 
                               week_number: int = 0, year: int = 0) -> 'ShoppingList':
        """Factory method: Generate shopping list from recipe list"""
        shopping_list = cls(
            user_id=user_id,
            week_number=week_number,
            year=year
        )
        
        for recipe in recipes:
            for ingredient in recipe.ingredients:
                shopping_list.add_ingredient(ingredient)
        
        shopping_list.sort_by_name()
        return shopping_list
