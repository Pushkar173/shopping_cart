"""
Node Module (Singly Linked List Building Block)
==============================================

This module defines the `Node` class which forms the fundamental building block of the
custom Singly Linked List used for the Shopping Cart System.

DATA STRUCTURE ANALYSIS & MEMORY MODEL:
--------------------------------------
1. Node Composition:
   Each Node object allocates memory for:
   - `product`: Reference pointer to a `Product` instance.
   - `quantity`: Integer representing selected units to purchase.
   - `next`: Reference pointer to the successor `Node` in memory (or `None` if tail).

2. Memory Allocation in Singly Linked List:
   Unlike Arrays (which occupy contiguous blocks of memory), Nodes in a Linked List
   are dynamically allocated in non-contiguous memory locations (on the heap).
   The `next` pointer explicitly maintains the logical sequence of items.

3. Pointer Overhead:
   - Advantage: Dynamic size expansion without initial allocation size bounds or element shifting.
   - Disadvantage: Extra memory required per element to store the `next` pointer reference.

TIME COMPLEXITY OF NODE OPERATIONS:
- Initialization: O(1) Time | O(1) Space
- Pointer updates: O(1) Time
"""

from typing import Optional
from product import Product


class Node:
    """
    A single node in a Singly Linked List representing a shopping cart item entry.

    Attributes:
        product (Product): The catalog product object associated with this cart item.
        quantity (int): Quantity of this product added to cart. Must be positive (> 0).
        next (Optional[Node]): Pointer reference to the next Node in the list.
    """

    def __init__(self, product: Product, quantity: int):
        """
        Initialize a list node storing product pointer and purchase quantity.

        Args:
            product (Product): Product object reference.
            quantity (int): Units selected.

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        if quantity <= 0:
            raise ValueError("Cart item quantity must be greater than zero.")

        self.product: Product = product
        self.quantity: int = int(quantity)
        self.next: Optional["Node"] = None

    def get_total_price(self) -> float:
        """
        Calculate line total for this node item: price * quantity.

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        return self.product.price * self.quantity

    def __repr__(self) -> str:
        next_id = self.next.product.product_id if self.next else "None"
        return (f"Node[Product={self.product.product_id} ({self.product.name}), "
                f"Qty={self.quantity}, Total=₹{self.get_total_price():.2f}, Next -> {next_id}]")
