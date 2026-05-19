import re
from typing import Union


def validate_price(value: Union[int, float]) -> float:
    """Validate that price is non-negative."""
    if value < 0:
        raise ValueError("Price must be non-negative")
    return float(value)


def validate_percentage(value: Union[int, float]) -> float:
    """Validate that percentage is between 0 and 100 inclusive."""
    if not (0 <= value <= 100):
        raise ValueError("Percentage must be between 0 and 100")
    return float(value)


def validate_demand(value: Union[int, float]) -> float:
    """Validate that demand is non-negative."""
    if value < 0:
        raise ValueError("Demand must be non-negative")
    return float(value)


def validate_sku_format(sku: str) -> str:
    """Validate SKU format: ^[A-Z]{2,3}-\d{4,6}$"""
    pattern = r'^[A-Z]{2,3}-\d{4,6}$'
    if not re.match(pattern, sku):
        raise ValueError(f"SKU must match pattern {pattern} (e.g., 'ELC-9434')")
    return sku