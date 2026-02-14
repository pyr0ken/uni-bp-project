from typing import Optional
from enum import Enum
from .base_model import BaseModel


class Unit(Enum):
    """Measurement units"""
    GRAM = "گرم"
    KILOGRAM = "کیلوگرم"
    LITER = "لیتر"
    MILLILITER = "میلی‌لیتر"
    COUNT = "عدد"
    CUP = "پیمانه"
    TABLESPOON = "قاشق غذاخوری"
    TEASPOON = "قاشق چایخوری"

    @classmethod
    def get_all_units(cls) -> list:
        """Get all units"""
        return [unit.value for unit in cls]


class Ingredient(BaseModel):
    """Ingredient model (Inheritance: BaseModel, Polymorphism: to_dict/from_dict/summary)."""

    def __init__(self, name: str, amount: float, unit: str,
                is_allergen: bool = False, allergen_type: Optional[str] = None):
        self.name = name
        self.amount = amount
        self.unit = unit
        self.is_allergen = is_allergen
        self.allergen_type = allergen_type

    def __repr__(self) -> str:
        return (f"Ingredient(name={self.name!r}, amount={self.amount!r}, "
                f"unit={self.unit!r})")

    def __str__(self) -> str:
        return f"{self.amount} {self.unit} {self.name}"

    def __eq__(self, other) -> bool:
        if not isinstance(other, Ingredient):
            return False
        return self.name.lower() == other.name.lower() and self._unit == other._unit

    def summary(self) -> str:
        allergen_info = f" [آلرژی‌زا: {self.allergen_type}]" if self.is_allergen else ""
        return f"{self.amount} {self.unit} {self.name}{allergen_info}"

    def scale(self, factor: float) -> 'Ingredient':
        """Scale ingredient amount"""
        return Ingredient(
            name=self.name,
            amount=self.amount * factor,
            unit=self.unit,
            is_allergen=self.is_allergen,
            allergen_type=self.allergen_type
        )
    
    def can_combine_with(self, other: 'Ingredient') -> bool:
        """Check if combinable with another ingredient"""
        return self.name.lower() == other.name.lower() and self.unit == other.unit
    
    def combine(self, other: 'Ingredient') -> 'Ingredient':
        """Combine with another ingredient (overridden in ShoppingItem)."""
        if not self.can_combine_with(other):
            raise ValueError("Cannot combine these two ingredients")
        return Ingredient(
            name=self.name,
            amount=self.amount + other.amount,
            unit=self.unit,
            is_allergen=self.is_allergen or other.is_allergen,
            allergen_type=self.allergen_type or other.allergen_type
        )
    
    def to_dict(self) -> dict:
        return {
            'name': self.name,
            'amount': self.amount,
            'unit': self.unit,
            'is_allergen': self.is_allergen,
            'allergen_type': self.allergen_type
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Ingredient':
        return cls(
            name=data['name'],
            amount=data['amount'],
            unit=data['unit'],
            is_allergen=data.get('is_allergen', False),
            allergen_type=data.get('allergen_type')
        )
