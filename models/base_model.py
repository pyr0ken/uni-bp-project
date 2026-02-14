from abc import ABC, abstractmethod


class BaseModel(ABC):
    """Abstract base class for all data models (Abstraction)."""

    @abstractmethod
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        pass

    @classmethod
    @abstractmethod
    def from_dict(cls, data: dict):
        """Create instance from dictionary."""
        pass

    @abstractmethod
    def summary(self) -> str:
        """Return a human-readable summary."""
        pass

    def __eq__(self, other) -> bool:
        if not isinstance(other, self.__class__):
            return False
        return self.to_dict() == other.to_dict()
