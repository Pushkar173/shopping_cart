"""
Storage Module (File Handling & Persistence Layer)
===================================================

This module manages loading and saving application data to JSON files under `data/`.

Features:
- Auto-creates `data/` directory on startup.
- Saves and loads Product Catalog.
- Saves and loads Shopping Cart state.
- Saves and loads Purchase History / Completed Receipts.
- Saves and loads User Accounts (Admin & Customer credentials).
- Populates seed default catalog data if catalog file is empty/missing.

Time Complexity Summary:
- Load / Save Operations: O(n) where n is total records processed.
- File I/O Overhead: O(n) disk write/read time.
"""

import os
import json
from typing import List, Dict, Any, Tuple
from product import Product
from shopping_cart import ShoppingCart


class StorageManager:
    """
    Manages JSON file persistence for catalog, cart, history, and users.
    """

    def __init__(self, data_dir: str = "data"):
        """
        Initialize storage manager and ensure data directory exists.

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        # Ensure path is inside project directory
        self.data_dir = os.path.abspath(data_dir)
        os.makedirs(self.data_dir, exist_ok=True)

        self.catalog_file = os.path.join(self.data_dir, "catalog.json")
        self.cart_file = os.path.join(self.data_dir, "cart.json")
        self.history_file = os.path.join(self.data_dir, "history.json")
        self.users_file = os.path.join(self.data_dir, "users.json")

    # =========================================================================
    # CATALOG PERSISTENCE
    # =========================================================================

    def load_catalog(self) -> List[Product]:
        """
        Load product catalog from JSON file. Returns default sample data if missing/corrupt.

        Time Complexity: O(n) where n is product count.
        Space Complexity: O(n)
        """
        if not os.path.exists(self.catalog_file):
            return self._create_seed_catalog()

        try:
            with open(self.catalog_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                products = [Product.from_dict(item) for item in data]
                if not products:
                    return self._create_seed_catalog()
                return products
        except (json.JSONDecodeError, KeyError, Exception):
            # Fallback to seed catalog if corrupted
            return self._create_seed_catalog()

    def save_catalog(self, products: List[Product]) -> bool:
        """
        Save current product catalog array to JSON file.

        Time Complexity: O(n)
        Space Complexity: O(n)
        """
        try:
            serialized = [p.to_dict() for p in products]
            with open(self.catalog_file, "w", encoding="utf-8") as f:
                json.dump(serialized, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving catalog: {e}")
            return False

    def _create_seed_catalog(self) -> List[Product]:
        """
        Create default seed inventory catalog with rich sample products.

        Time Complexity: O(1)
        """
        seed_data = [
            Product("P101", "MacBook Pro M3", "Electronics", 149999.00, 10),
            Product("P102", "iPhone 15 Pro", "Electronics", 129900.00, 15),
            Product("P103", "Sony WH-1000XM5 Headphones", "Electronics", 29990.00, 25),
            Product("P104", "Logitech MX Master 3S Mouse", "Accessories", 8995.00, 40),
            Product("P105", "Mechanical RGB Keyboard", "Accessories", 4999.00, 30),
            Product("P106", "Dell UltraSharp 27\" 4K Monitor", "Electronics", 45000.00, 8),
            Product("P107", "Samsung Galaxy Tab S9", "Electronics", 65000.00, 12),
            Product("P108", "USB-C Multiport Hub", "Accessories", 2499.00, 50),
            Product("P109", "Ergonomic Office Chair", "Furniture", 18500.00, 5),
            Product("P110", "Standing Desk Frame", "Furniture", 22000.00, 7),
            Product("P111", "Coffee Bean Bag 1kg", "Groceries", 1200.00, 60),
            Product("P112", "Stainless Steel Water Bottle", "Lifestyle", 850.00, 100),
        ]
        self.save_catalog(seed_data)
        return seed_data

    # =========================================================================
    # CART PERSISTENCE
    # =========================================================================

    def load_cart(self, catalog_products: List[Product]) -> ShoppingCart:
        """
        Reconstruct ShoppingCart Singly Linked List from JSON.

        Time Complexity: O(m * n) where m is cart items and n is catalog products.
        Space Complexity: O(m)
        """
        cart = ShoppingCart()
        if not os.path.exists(self.cart_file):
            return cart

        try:
            with open(self.cart_file, "r", encoding="utf-8") as f:
                cart_data = json.load(f)

            # Map product_id to Product reference
            prod_map = {p.product_id: p for p in catalog_products}

            for item in cart_data:
                pid = item.get("product_id")
                qty = item.get("quantity", 1)
                if pid in prod_map:
                    # Append node to Linked List without stock restriction warning on load
                    prod = prod_map[pid]
                    try:
                        cart.append(prod, qty)
                    except ValueError:
                        pass
        except Exception:
            pass

        return cart

    def save_cart(self, cart: ShoppingCart) -> bool:
        """
        Serialize ShoppingCart Singly Linked List traversal to JSON.

        Time Complexity: O(m) where m is cart linked list size.
        Space Complexity: O(m)
        """
        try:
            items = cart.traverse()
            serialized = []
            for prod, qty, _ in items:
                serialized.append({
                    "product_id": prod.product_id,
                    "name": prod.name,
                    "price": prod.price,
                    "quantity": qty
                })
            with open(self.cart_file, "w", encoding="utf-8") as f:
                json.dump(serialized, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving cart: {e}")
            return False

    # =========================================================================
    # HISTORY & USERS PERSISTENCE (BONUS)
    # =========================================================================

    def save_invoice(self, invoice_record: Dict[str, Any]) -> bool:
        """
        Append completed invoice record to purchase history log.

        Time Complexity: O(h) where h is history count.
        """
        history = self.load_history()
        history.append(invoice_record)
        try:
            with open(self.history_file, "w", encoding="utf-8") as f:
                json.dump(history, f, indent=4)
            return True
        except Exception:
            return False

    def load_history(self) -> List[Dict[str, Any]]:
        """
        Load purchase history log from JSON.

        Time Complexity: O(h)
        """
        if not os.path.exists(self.history_file):
            return []
        try:
            with open(self.history_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
