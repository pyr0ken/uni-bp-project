"""
User Model
"""
import hashlib
import uuid
from typing import List, Optional
from .base_model import BaseModel


class User(BaseModel):
    """User model (Inheritance: BaseModel, Polymorphism: to_dict/from_dict/summary)."""

    def __init__(self, first_name: str, last_name: str, username: str,
                 password_hash: str, user_id: str = None,
                 dietary_restrictions: List[str] = None):
        self.first_name = first_name
        self.last_name = last_name
        self.username = username
        self.password_hash = password_hash
        self.user_id = user_id if user_id is not None else str(uuid.uuid4())
        self.dietary_restrictions = dietary_restrictions if dietary_restrictions is not None else []

    def __repr__(self) -> str:
        return (f"User(first_name={self.first_name!r}, last_name={self.last_name!r}, "
                f"username={self.username!r}, user_id={self.user_id!r})")

    def __str__(self) -> str:
        return f"{self.first_name} {self.last_name} (@{self.username})"

    def __eq__(self, other) -> bool:
        if not isinstance(other, User):
            return False
        return self.user_id == other.user_id

    def summary(self) -> str:
        """Return user summary."""
        restrictions = ", ".join(self.dietary_restrictions) if self.dietary_restrictions else "ندارد"
        return f"{self.get_full_name()} | محدودیت غذایی: {restrictions}"

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password with SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    @classmethod
    def create(cls, first_name: str, last_name: str, username: str, password: str) -> 'User':
        """Factory method: Create new user with hashed password"""
        return cls(
            first_name=first_name,
            last_name=last_name,
            username=username,
            password_hash=cls.hash_password(password)
        )
    
    def verify_password(self, password: str) -> bool:
        """Verify password"""
        return self.password_hash == self.hash_password(password)
    
    def add_dietary_restriction(self, restriction: str) -> None:
        """Add dietary restriction"""
        if restriction not in self.dietary_restrictions:
            self.dietary_restrictions.append(restriction)
    
    def remove_dietary_restriction(self, restriction: str) -> None:
        """Remove dietary restriction"""
        if restriction in self.dietary_restrictions:
            self.dietary_restrictions.remove(restriction)
    
    def get_full_name(self) -> str:
        """Get user full name"""
        return f"{self.first_name} {self.last_name}"
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON storage"""
        return {
            'user_id': self.user_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'username': self.username,
            'password_hash': self.password_hash,
            'dietary_restrictions': self.dietary_restrictions
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'User':
        """Create user from dictionary"""
        return cls(
            user_id=data.get('user_id', str(uuid.uuid4())),
            first_name=data['first_name'],
            last_name=data['last_name'],
            username=data['username'],
            password_hash=data['password_hash'],
            dietary_restrictions=data.get('dietary_restrictions', [])
        )
