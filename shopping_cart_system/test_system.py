"""
Automated Verification Suite for Shopping Cart System
=====================================================

Tests catalog array operations, linked list cart manipulations, stock bounds,
discount rules, undo stack, and file persistence.
"""

import os
import shutil
from product import Product
from catalog import ProductCatalog
from shopping_cart import ShoppingCart
from storage import StorageManager
from invoice import InvoiceGenerator
from auth import AuthManager


def test_product_catalog_array():
    print("--- 1. Testing Product Catalog Array ---")
    cat = ProductCatalog()

    # Add Products
    p1 = Product("P101", "Laptop", "Electronics", 50000.0, 10)
    p2 = Product("P102", "Mouse", "Accessories", 500.0, 20)
    p3 = Product("P103", "Keyboard", "Accessories", 1500.0, 15)

    assert cat.add_product(p1) is True
    assert cat.add_product(p2) is True
    assert cat.add_product(p3) is True
    assert cat.count() == 3

    # Duplicate check
    try:
        cat.add_product(p1)
        assert False, "Should raise ValueError for duplicate product ID"
    except ValueError:
        pass

    # Search by ID (Linear Search)
    found = cat.search_by_id("P102")
    assert found is not None and found.name == "Mouse"

    # Search by Name
    name_results = cat.search_by_name("key")
    assert len(name_results) == 1 and name_results[0].product_id == "P103"

    # Sorting by Price (Manual Bubble Sort)
    comps, swaps = cat.sort_by_price(ascending=True)
    all_prods = cat.get_all()
    assert all_prods[0].price == 500.0   # Mouse
    assert all_prods[1].price == 1500.0  # Keyboard
    assert all_prods[2].price == 50000.0 # Laptop
    print(" Catalog Array tests passed!")


def test_shopping_cart_linked_list():
    print("--- 2. Testing Singly Linked List Shopping Cart ---")
    cart = ShoppingCart()
    p1 = Product("P101", "Laptop", "Electronics", 50000.0, 5)
    p2 = Product("P102", "Mouse", "Accessories", 500.0, 10)

    # Append new items
    assert cart.append(p1, 2) is True
    assert cart.size == 1

    # Append existing item -> should update quantity in place without duplicate node
    assert cart.append(p1, 1) is True
    assert cart.size == 1
    curr_node, _ = cart.search_node("P101")
    assert curr_node.quantity == 3

    # Append second product
    assert cart.append(p2, 2) is True
    assert cart.size == 2

    # Verify traversal
    items = cart.traverse()
    assert len(items) == 2
    assert items[0][0].product_id == "P101"
    assert items[0][1] == 3

    # Stock Overflow Check
    try:
        cart.append(p1, 10)  # Total 13 > stock 5
        assert False, "Should raise ValueError for exceeding stock"
    except ValueError:
        pass

    # Billing Calculations
    # Subtotal = (50000 * 3) + (500 * 2) = 150000 + 1000 = 151000
    # Tiered Discount > 10000 => 15% discount = 22650
    # Taxable = 151000 - 22650 = 128350
    # GST (18%) = 23103
    # Grand Total = 151453
    bill = cart.calculate_bill()
    assert bill["subtotal"] == 151000.0
    assert bill["discount_pct"] == 15.0
    assert bill["tiered_discount_amount"] == 22650.0
    assert bill["taxable_amount"] == 128350.0
    assert bill["tax_amount"] == 23103.0
    assert bill["grand_total"] == 151453.0

    # Node Deletion
    assert cart.delete("P101") is True
    assert cart.size == 1
    assert cart.search_node("P101")[0] is None

    print(" Shopping Cart Singly Linked List tests passed!")


def test_undo_stack():
    print("--- 3. Testing Cart Undo Stack ---")
    cart = ShoppingCart()
    p1 = Product("P101", "Headphones", "Electronics", 3000.0, 10)

    cart.append(p1, 2)
    assert cart.size == 1

    # Undo addition
    ok, msg = cart.undo_last_action()
    assert ok is True
    assert cart.size == 0
    print(" Undo Stack tests passed!")


def test_storage_and_checkout():
    print("--- 4. Testing File Persistence & Checkout ---")
    test_dir = "test_data"
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)

    storage = StorageManager(data_dir=test_dir)
    cat = ProductCatalog()
    p1 = Product("P101", "Phone", "Electronics", 20000.0, 5)
    cat.add_product(p1)

    storage.save_catalog(cat.get_all())
    reloaded_prods = storage.load_catalog()
    assert len(reloaded_prods) == 1
    assert reloaded_prods[0].product_id == "P101"

    cart = ShoppingCart()
    cart.append(reloaded_prods[0], 2)

    # Checkout
    invoice = InvoiceGenerator.process_checkout(cart, cat, customer_name="Test User")
    assert invoice["summary"]["grand_total"] > 0
    assert cat.search_by_id("P101").stock == 3  # 5 - 2 = 3 stock left
    assert cart.is_empty() is True

    # Cleanup test dir
    shutil.rmtree(test_dir)
    print(" Storage & Checkout tests passed!")


if __name__ == "__main__":
    test_product_catalog_array()
    test_shopping_cart_linked_list()
    test_undo_stack()
    test_storage_and_checkout()
    print("\nALL VERIFICATION TESTS PASSED SUCCESSFULLY! 100% CORRECT.")
