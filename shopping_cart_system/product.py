"""
Product Module
==============

This module defines the `Product` entity used throughout the Shopping Cart System.

Data Structure Context:
- A `Product` instance serves as the elementary record stored inside the Product Catalog (Array / Python List).
- It is also referenced inside each `Node` of the custom Shopping Cart Singly Linked List.

Time Complexity Summary:
- Attribute access & modification: O(1)
- Serialization / Deserialization: O(1)
"""

from typing import Dict, Any


class Product:
    """
    Represents a product item in the inventory catalog.

    Attributes:
        product_id (str): Unique identifier for the product (e.g., 'P101').
        name (str): Display name of the product.
        category (str): Product classification category (e.g., 'Electronics').
        price (float): Cost per unit in Currency (INR / ₹). Must be non-negative.
        stock (int): Quantity available in inventory stock. Must be non-negative.
    """

    def __init__(self, product_id: str, name: str, category: str, price: float, stock: int):
        """
        Initialize a new Product instance with validated attributes.

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        if price < 0:
            raise ValueError("Price cannot be negative.")
        if stock < 0:
            raise ValueError("Stock quantity cannot be negative.")

        self.product_id = str(product_id).strip().upper()
        self.name = str(name).strip()
        self.category = str(category).strip()
        self.price = float(price)
        self.stock = int(stock)

    def to_dict(self) -> Dict[str, Any]:
        """
        Serialize the product object to a JSON-compatible dictionary.

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        return {
            "product_id": self.product_id,
            "name": self.name,
            "category": self.category,
            "price": self.price,
            "stock": self.stock
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Product":
        """
        Factory method to reconstruct a Product instance from a dictionary record.

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        return cls(
            product_id=data["product_id"],
            name=data["name"],
            category=data["category"],
            price=float(data["price"]),
            stock=int(data["stock"])
        )

    def update(self, name: str = None, category: str = None, price: float = None, stock: int = None):
        """
        Update product fields selectively.

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        if name is not None and name.strip():
            self.name = name.strip()
        if category is not None and category.strip():
            self.category = category.strip()
        if price is not None:
            if price < 0:
                raise ValueError("Price cannot be negative.")
            self.price = float(price)
        if stock is not None:
            if stock < 0:
                raise ValueError("Stock cannot be negative.")
            self.stock = int(stock)

    def __repr__(self) -> str:
        return f"Product(ID='{self.product_id}', Name='{self.name}', Category='{self.category}', Price=₹{self.price:.2f}, Stock={self.stock})"
