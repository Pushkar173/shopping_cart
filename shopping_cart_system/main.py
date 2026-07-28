"""
Main Application Entry Point
============================

Shopping Cart System (Array + Singly Linked List) Capstone Project

This application demonstrates:
- Product Catalog managed via dynamic Array (Python `list`) with manual Bubble Sort & Linear/Binary Search.
- Shopping Cart managed via custom Singly Linked List (`Node` and `ShoppingCart` classes) with stock safety.
- Modular Python file architecture (`product.py`, `node.py`, `catalog.py`, `shopping_cart.py`, `storage.py`, `auth.py`, `invoice.py`, `utils.py`).
- JSON File Persistence for state preservation.
- Full CLI User Interface with ANSI colors, tables, and animations.
"""

import sys
import os
from typing import Optional

from product import Product
from catalog import ProductCatalog
from shopping_cart import ShoppingCart
from storage import StorageManager
from auth import AuthManager, User
from invoice import InvoiceGenerator
from utils import (
    Colors, colorize, show_loading_animation, print_banner,
    render_table, get_valid_int, get_valid_float, get_valid_string
)


class ShoppingCartApp:
    """
    Controller class orchestrating CLI interaction, catalog operations, cart manipulations, and storage.
    """

    def __init__(self):
        """
        Initialize system components and automatically load stored data.

        Time Complexity: O(n)
        Space Complexity: O(n)
        """
        self.storage = StorageManager(data_dir="data")
        self.auth = AuthManager()

        # Step 1: Auto-load Product Catalog from JSON
        self.catalog = ProductCatalog()
        loaded_products = self.storage.load_catalog()
        for p in loaded_products:
            try:
                self.catalog.add_product(p)
            except ValueError:
                pass

        # Step 2: Auto-load Cart Linked List from JSON
        self.cart = self.storage.load_cart(self.catalog.get_all())

        # Start with default guest session
        _, _, self.current_user = self.auth.login("guest", "guest")

    def run(self):
        """
        Main application event loop.
        """
        print_banner("Shopping Cart System", "DSA Capstone Project: Arrays & Singly Linked Lists")
        show_loading_animation("Initializing System Modules", duration_sec=0.5)

        while True:
            self._print_main_menu()
            choice = get_valid_int("Select Option [0-17]: ", min_val=0, max_val=17)

            try:
                if choice == 1:
                    self.view_products()
                elif choice == 2:
                    self.search_product()
                elif choice == 3:
                    self.sort_products()
                elif choice == 4:
                    self.add_product_admin()
                elif choice == 5:
                    self.update_product_admin()
                elif choice == 6:
                    self.delete_product_admin()
                elif choice == 7:
                    self.add_to_cart()
                elif choice == 8:
                    self.remove_from_cart()
                elif choice == 9:
                    self.update_cart_quantity()
                elif choice == 10:
                    self.display_cart()
                elif choice == 11:
                    self.checkout()
                elif choice == 12:
                    self.save_data()
                elif choice == 13:
                    self.load_data()
                # --- BONUS FEATURE OPTIONS ---
                elif choice == 14:
                    self.undo_cart_action()
                elif choice == 15:
                    self.switch_user_login()
                elif choice == 16:
                    self.view_purchase_history()
                elif choice == 17:
                    self.dsa_educational_demo()
                elif choice == 0:
                    self.exit_app()
                    break
            except Exception as e:
                print(colorize(f"\n[!] Unexpected Error: {e}", Colors.RED))

            input(colorize("\nPress Enter to return to main menu...", Colors.CYAN))

    # =========================================================================
    # MENU DISPLAY
    # =========================================================================

    def _print_main_menu(self):
        """
        Render formatted menu interface.
        """
        user = self.current_user
        role_tag = colorize(f"[{user.role}]", Colors.BG_BLUE + Colors.WHITE if user.is_admin() else Colors.BG_GREEN + Colors.WHITE)
        cart_badge = colorize(f"({self.cart.size} distinct item(s))", Colors.YELLOW)

        print("\n" + colorize("=" * 65, Colors.CYAN))
        print(colorize(f" SHOPPING CART SYSTEM  |  User: {user.full_name} {role_tag}", Colors.BOLD + Colors.WHITE))
        print(colorize("=" * 65, Colors.CYAN))

        menu_items = [
            ("1", "View Products Catalog", "Array Traversal"),
            ("2", "Search Product", "Linear & Binary Search"),
            ("3", "Sort Products", "Manual Bubble Sort O(n^2)"),
            ("4", "Add Product (Admin)", "Array Append O(1)"),
            ("5", "Update Product (Admin)", "Array Lookup & Update"),
            ("6", "Delete Product (Admin)", "Array Pop & Shift O(n)"),
            ("7", "Add to Cart", "Linked List Append / Qty Update"),
            ("8", "Remove from Cart", "Linked List Node Pointer Realignment"),
            ("9", "Update Quantity", "Linked List Node Modification"),
            ("10", "Display Cart", f"Linked List Traversal {cart_badge}"),
            ("11", "Checkout", "Bill Computation & Receipt Generation"),
            ("12", "Save System State", "JSON File Persistence"),
            ("13", "Load System State", "JSON File Recovery"),
            ("14", "Undo Last Cart Action", "Bonus: Stack / History Reversal"),
            ("15", "Login / Switch User", "Admin & Customer Authentication"),
            ("16", "View Purchase History", "Bonus: Logged Receipts"),
            ("17", "DSA Concept Deep Dive", "Educational Comparisons & Benchmarks"),
            ("0", "Exit System", "Quit Application")
        ]

        for code, title, desc in menu_items:
            # Highlight admin commands
            if code in ["4", "5", "6"] and not user.is_admin():
                code_str = colorize(f"{code:>2}", Colors.RED)
                title_str = colorize(f"{title} (Admin Only)", Colors.RED)
            else:
                code_str = colorize(f"{code:>2}", Colors.YELLOW + Colors.BOLD)
                title_str = colorize(f"{title:<28}", Colors.BOLD)

            desc_str = colorize(f"({desc})", Colors.CYAN)
            print(f" {code_str}. {title_str} {desc_str}")

        print(colorize("=" * 65, Colors.CYAN))

    # =========================================================================
    # CORE FEATURES (1 - 13)
    # =========================================================================

    def view_products(self):
        """
        1. View Products in Catalog (Array Traversal).
        """
        print_banner("Product Catalog", "Stored as dynamic Array (Python List)")

        # Low stock notification
        low_stock = self.catalog.get_low_stock_products(threshold=3)
        if low_stock and self.current_user.is_admin():
            print(colorize(f" [!] LOW STOCK WARNING: {len(low_stock)} product(s) have stock <= 3!", Colors.WARNING + Colors.BOLD))

        products = self.catalog.get_all()
        if not products:
            print(colorize(" No products currently in catalog.", Colors.YELLOW))
            return

        headers = ["ID", "PRODUCT NAME", "CATEGORY", "PRICE (₹)", "STOCK"]
        rows = []
        for p in products:
            stock_str = colorize(str(p.stock), Colors.RED + Colors.BOLD) if p.stock <= 3 else str(p.stock)
            rows.append([p.product_id, p.name, p.category, f"{p.price:.2f}", stock_str])

        print(render_table(headers, rows, align_right=[3, 4]))
        print(colorize(f" Total Products in Catalog Array: {len(products)}", Colors.CYAN))

    def search_product(self):
        """
        2. Search Product (Linear Search by ID or Name).
        """
        print_banner("Search Product Catalog", "Demonstrating Searching Algorithms")
        print(" 1. Search by Product ID (Linear Search O(n))")
        print(" 2. Search by Product Name (Partial Match O(n))")
        print(" 3. Binary Search by Product ID (Requires Sorted Array O(log n))")

        choice = get_valid_int(" Select Search Mode [1-3]: ", min_val=1, max_val=3)

        if choice == 1:
            pid = get_valid_string(" Enter Product ID (e.g. P101): ")
            show_loading_animation("Executing Linear Search across Catalog Array")
            prod = self.catalog.search_by_id(pid)
            if prod:
                print(colorize("\n [+] Product Found (Linear Search Success):", Colors.GREEN + Colors.BOLD))
                headers = ["ID", "NAME", "CATEGORY", "PRICE (₹)", "STOCK"]
                rows = [[prod.product_id, prod.name, prod.category, f"{prod.price:.2f}", prod.stock]]
                print(render_table(headers, rows, align_right=[3, 4]))
            else:
                print(colorize(f"\n [-] Product with ID '{pid}' not found in catalog.", Colors.RED))

        elif choice == 2:
            query = get_valid_string(" Enter Product Name / Substring: ")
            show_loading_animation("Executing Partial Linear Search")
            results = self.catalog.search_by_name(query)
            if results:
                print(colorize(f"\n [+] Found {len(results)} matching product(s):", Colors.GREEN + Colors.BOLD))
                headers = ["ID", "NAME", "CATEGORY", "PRICE (₹)", "STOCK"]
                rows = [[p.product_id, p.name, p.category, f"{p.price:.2f}", p.stock] for p in results]
                print(render_table(headers, rows, align_right=[3, 4]))
            else:
                print(colorize(f"\n [-] No products matching '{query}' found.", Colors.RED))

        elif choice == 3:
            pid = get_valid_string(" Enter Product ID for Binary Search: ")
            show_loading_animation("Verifying Sorted Status & Executing Binary Search")
            prod, was_sorted = self.catalog.binary_search_by_id(pid)
            if not was_sorted:
                print(colorize("\n [!] BINARY SEARCH WARNING:", Colors.WARNING + Colors.BOLD))
                print(" Catalog Array is NOT currently sorted by Product ID.")
                print(" Binary Search requires a sorted sequence to halve search spaces.")
                print(" Please sort catalog by Name/ID first (Menu option 3) before using Binary Search.")
            else:
                if prod:
                    print(colorize("\n [+] Binary Search Found Target in O(log n) time!", Colors.GREEN + Colors.BOLD))
                    headers = ["ID", "NAME", "CATEGORY", "PRICE (₹)", "STOCK"]
                    rows = [[prod.product_id, prod.name, prod.category, f"{prod.price:.2f}", prod.stock]]
                    print(render_table(headers, rows, align_right=[3, 4]))
                else:
                    print(colorize(f"\n [-] Product ID '{pid}' not found via Binary Search.", Colors.RED))

    def sort_products(self):
        """
        3. Sort Products (Manual Bubble Sort Implementation).
        """
        print_banner("Sort Product Catalog", "Demonstrating Manual Bubble Sort O(n^2)")
        print(" Select Sorting Key:")
        print(" 1. Sort by Price")
        print(" 2. Sort by Name")
        print(" 3. Sort by Category")

        key_choice = get_valid_int(" Choose Key [1-3]: ", min_val=1, max_val=3)
        order_choice = get_valid_int(" Order (1 = Ascending, 2 = Descending): ", min_val=1, max_val=2)
        ascending = (order_choice == 1)

        algorithm_choice = get_valid_int(" Algorithm (1 = Manual Bubble Sort O(n^2), 2 = Python Timsort O(n log n)): ", min_val=1, max_val=2)

        show_loading_animation("Sorting Catalog Array In-Place")

        if key_choice == 1:
            key_name = "price"
            comps, swaps = self.catalog.sort_by_price(ascending=ascending, use_timsort=(algorithm_choice == 2))
        elif key_choice == 2:
            key_name = "name"
            comps, swaps = self.catalog.sort_by_name(ascending=ascending, use_timsort=(algorithm_choice == 2))
        else:
            key_name = "category"
            comps, swaps = self.catalog.sort_by_category(ascending=ascending, use_timsort=(algorithm_choice == 2))

        print(colorize(f"\n [+] Catalog successfully sorted by '{key_name}'!", Colors.GREEN + Colors.BOLD))
        if algorithm_choice == 1:
            print(colorize(f" Manual Bubble Sort Benchmark Statistics:", Colors.CYAN))
            print(f" - Total Element Comparisons : {comps}")
            print(f" - Total In-Place Array Swaps : {swaps}")
            print(f" - Time Complexity           : O(n^2) worst/avg, O(n) best case")
        else:
            print(colorize(f" Timsort Benchmark Statistics: O(n log n) optimized C implementation.", Colors.CYAN))

        self.view_products()

    def add_product_admin(self):
        """
        4. Add Product (Admin Permission Required).
        """
        if not self.current_user.is_admin():
            print(colorize("\n [!] Permission Denied: Admin login required to add products.", Colors.RED + Colors.BOLD))
            return

        print_banner("Add New Product", "Admin Inventory Control")
        pid = get_valid_string(" Product ID (e.g. P113): ")
        if self.catalog.search_by_id(pid):
            print(colorize(f" Error: Product ID '{pid}' already exists.", Colors.RED))
            return

        name = get_valid_string(" Product Name: ")
        category = get_valid_string(" Category: ")
        price = get_valid_float(" Price (₹): ", min_val=0.0)
        stock = get_valid_int(" Stock Quantity: ", min_val=0)

        new_prod = Product(product_id=pid, name=name, category=category, price=price, stock=stock)
        show_loading_animation("Appending Record to Catalog Array O(1)")
        self.catalog.add_product(new_prod)

        print(colorize(f"\n [+] Product '{name}' (ID: {new_prod.product_id}) added to catalog array!", Colors.GREEN + Colors.BOLD))

    def update_product_admin(self):
        """
        5. Update Product (Admin Permission Required).
        """
        if not self.current_user.is_admin():
            print(colorize("\n [!] Permission Denied: Admin login required to update products.", Colors.RED + Colors.BOLD))
            return

        print_banner("Update Existing Product", "Admin Inventory Control")
        pid = get_valid_string(" Enter Product ID to update: ")
        prod = self.catalog.search_by_id(pid)

        if not prod:
            print(colorize(f" Error: Product ID '{pid}' not found.", Colors.RED))
            return

        print(colorize(f" Current Record: {prod}", Colors.CYAN))
        print(" (Press Enter to keep existing value)")

        new_name = input(colorize(f" New Name [{prod.name}]: ", Colors.BOLD)).strip() or None
        new_cat = input(colorize(f" New Category [{prod.category}]: ", Colors.BOLD)).strip() or None

        price_str = input(colorize(f" New Price [{prod.price}]: ", Colors.BOLD)).strip()
        new_price = float(price_str) if price_str else None

        stock_str = input(colorize(f" New Stock [{prod.stock}]: ", Colors.BOLD)).strip()
        new_stock = int(stock_str) if stock_str else None

        show_loading_animation("Updating Product Attributes")
        self.catalog.update_product(pid, name=new_name, category=new_cat, price=new_price, stock=new_stock)
        print(colorize(f"\n [+] Product '{prod.product_id}' successfully updated!", Colors.GREEN + Colors.BOLD))

    def delete_product_admin(self):
        """
        6. Delete Product (Admin Permission Required).
        """
        if not self.current_user.is_admin():
            print(colorize("\n [!] Permission Denied: Admin login required to delete products.", Colors.RED + Colors.BOLD))
            return

        print_banner("Delete Product", "Admin Inventory Control")
        pid = get_valid_string(" Enter Product ID to delete: ")
        show_loading_animation("Executing Array Pop & Element Shift O(n)")
        deleted_prod = self.catalog.delete_product(pid)

        if deleted_prod:
            print(colorize(f"\n [+] Product '{deleted_prod.name}' (ID: {pid}) deleted from catalog array.", Colors.GREEN + Colors.BOLD))
        else:
            print(colorize(f" Error: Product ID '{pid}' not found in catalog.", Colors.RED))

    def add_to_cart(self):
        """
        7. Add Product to Cart (Custom Singly Linked List Append / Qty Update).
        """
        print_banner("Add Product to Cart", "Custom Singly Linked List Operations")
        pid = get_valid_string(" Enter Product ID to buy: ")
        product = self.catalog.search_by_id(pid)

        if not product:
            print(colorize(f" Error: Product ID '{pid}' not found in catalog.", Colors.RED))
            return

        if product.stock <= 0:
            print(colorize(f" Error: Product '{product.name}' is OUT OF STOCK!", Colors.RED + Colors.BOLD))
            return

        print(colorize(f" Selected: {product.name} | Available Stock: {product.stock} | Price: ₹{product.price:.2f}", Colors.CYAN))
        qty = get_valid_int(" Enter Quantity to Add: ", min_val=1, max_val=product.stock)

        show_loading_animation("Traversing Cart Linked List & Appending Node")
        try:
            self.cart.append(product, qty)
            print(colorize(f"\n [+] Successfully added {qty} x '{product.name}' to Cart Linked List!", Colors.GREEN + Colors.BOLD))
        except ValueError as ve:
            print(colorize(f"\n Error: {ve}", Colors.RED))

    def remove_from_cart(self):
        """
        8. Remove Product from Cart (Linked List Node Pointer Realignment).
        """
        print_banner("Remove Product from Cart", "Linked List Node Deletion")
        if self.cart.is_empty():
            print(colorize(" Cart is empty.", Colors.YELLOW))
            return

        pid = get_valid_string(" Enter Product ID to remove from cart: ")
        show_loading_animation("Locating Node & Re-linking Pointer Prev.next = Curr.next")
        removed = self.cart.delete(pid)

        if removed:
            print(colorize(f"\n [+] Product '{pid}' removed from Cart Linked List.", Colors.GREEN + Colors.BOLD))
        else:
            print(colorize(f" Error: Product ID '{pid}' not found in cart.", Colors.RED))

    def update_cart_quantity(self):
        """
        9. Update Quantity of Cart Item.
        """
        print_banner("Update Cart Item Quantity", "Linked List Node Update")
        if self.cart.is_empty():
            print(colorize(" Cart is empty.", Colors.YELLOW))
            return

        pid = get_valid_string(" Enter Product ID to adjust quantity: ")
        curr_node, _ = self.cart.search_node(pid)
        if not curr_node:
            print(colorize(f" Error: Product ID '{pid}' not found in cart.", Colors.RED))
            return

        print(colorize(f" Current Cart Quantity for '{curr_node.product.name}': {curr_node.quantity}", Colors.CYAN))
        new_qty = get_valid_int(" Enter New Quantity (Enter 0 to remove): ", min_val=0, max_val=curr_node.product.stock)

        show_loading_animation("Updating Node Quantity Pointer Data")
        try:
            self.cart.update_quantity(pid, new_qty)
            if new_qty == 0:
                print(colorize(f"\n [+] Item '{pid}' removed from cart.", Colors.GREEN))
            else:
                print(colorize(f"\n [+] Quantity for '{curr_node.product.name}' updated to {new_qty}.", Colors.GREEN + Colors.BOLD))
        except ValueError as ve:
            print(colorize(f" Error: {ve}", Colors.RED))

    def display_cart(self):
        """
        10. Display Cart (Linked List Sequential Traversal).
        """
        print_banner("Shopping Cart View", "Singly Linked List Node Traversal")

        if self.cart.is_empty():
            print(colorize(" Your Shopping Cart is empty.", Colors.YELLOW + Colors.BOLD))
            return

        show_loading_animation("Traversing Singly Linked List Nodes (Head -> Tail)")
        items = self.cart.traverse()

        headers = ["ID", "PRODUCT NAME", "CATEGORY", "PRICE (₹)", "QTY", "LINE TOTAL (₹)"]
        rows = []
        for prod, qty, line_total in items:
            rows.append([prod.product_id, prod.name, prod.category, f"{prod.price:.2f}", qty, f"{line_total:.2f}"])

        print(render_table(headers, rows, align_right=[3, 4, 5]))

        bill = self.cart.calculate_bill()
        print("\n" + colorize("--- BILLING SUMMARY & DISCOUNT TIERS ---", Colors.BOLD + Colors.CYAN))
        print(f" Subtotal           : ₹{bill['subtotal']:>10.2f}")
        print(f" Tiered Discount    : -₹{bill['tiered_discount_amount']:>9.2f} ({bill['discount_pct']:.0f}% applied above thresholds)")
        print(f" Taxable Amount     : ₹{bill['taxable_amount']:>10.2f}")
        print(f" GST / Tax (18%)    : +₹{bill['tax_amount']:>9.2f}")
        print(colorize(f" GRAND TOTAL        : ₹{bill['grand_total']:>10.2f}", Colors.BOLD + Colors.BG_BLUE + Colors.WHITE))

    def checkout(self):
        """
        11. Checkout & Invoice Generation.
        """
        print_banner("Checkout & Payment Processing", "Finalizing Transaction")

        if self.cart.is_empty():
            print(colorize(" Cannot checkout an empty shopping cart.", Colors.RED))
            return

        self.display_cart()

        # Prompt for coupon code
        apply_coupon = input(colorize("\n Do you have a coupon code? (y/n): ", Colors.BOLD)).strip().lower()
        coupon_code = None
        if apply_coupon == 'y':
            print(" Available Sample Coupons: 'WELCOME10' (10% Off), 'SAVE500' (₹500 Off on orders >= ₹2000)")
            coupon_code = input(colorize(" Enter Coupon Code: ", Colors.BOLD)).strip().upper()

        confirm = input(colorize("\n Confirm purchase and generate invoice? (y/n): ", Colors.BOLD + Colors.YELLOW)).strip().lower()
        if confirm != 'y':
            print(colorize(" Checkout cancelled.", Colors.YELLOW))
            return

        show_loading_animation("Processing Payment, Deducting Inventory Stock, & Generating Receipt")

        try:
            invoice_record = InvoiceGenerator.process_checkout(
                cart=self.cart,
                catalog=self.catalog,
                customer_name=self.current_user.full_name,
                coupon_code=coupon_code
            )

            # Save invoice to history file log
            self.storage.save_invoice(invoice_record)
            # Save updated catalog stock & empty cart
            self.storage.save_catalog(self.catalog.get_all())
            self.storage.save_cart(self.cart)

            print("\n" + InvoiceGenerator.render_invoice_text(invoice_record))
            print(colorize("\n [+] Transaction Completed Successfully! Stock updated.", Colors.GREEN + Colors.BOLD))
        except ValueError as ve:
            print(colorize(f"\n Error during checkout: {ve}", Colors.RED))

    def save_data(self):
        """
        12. Save Catalog and Cart data to JSON.
        """
        print_banner("Save System State", "JSON Persistence Layer")
        show_loading_animation("Serializing Array Catalog & Linked List Cart to JSON")

        cat_success = self.storage.save_catalog(self.catalog.get_all())
        cart_success = self.storage.save_cart(self.cart)

        if cat_success and cart_success:
            print(colorize(" [+] System State successfully saved to 'data/catalog.json' and 'data/cart.json'!", Colors.GREEN + Colors.BOLD))
        else:
            print(colorize(" [!] Partial or full failure during save operation.", Colors.RED))

    def load_data(self):
        """
        13. Load Catalog and Cart data from JSON.
        """
        print_banner("Load System State", "JSON File Recovery")
        show_loading_animation("Deserializing JSON Records into Array & Linked List")

        loaded_products = self.storage.load_catalog()
        self.catalog = ProductCatalog()
        for p in loaded_products:
            self.catalog.add_product(p)

        self.cart = self.storage.load_cart(self.catalog.get_all())
        print(colorize(f" [+] Successfully loaded {self.catalog.count()} products into Catalog Array!", Colors.GREEN + Colors.BOLD))
        print(colorize(f" [+] Reconstructed Shopping Cart Linked List ({self.cart.size} distinct items).", Colors.GREEN + Colors.BOLD))

    # =========================================================================
    # BONUS FEATURES (14 - 17)
    # =========================================================================

    def undo_cart_action(self):
        """
        14. Undo Last Cart Action (Stack Reversal).
        """
        print_banner("Undo Last Cart Operation", "Bonus Feature: Stack Reversal")
        show_loading_animation("Popping Operation from Undo Stack")
        success, msg = self.cart.undo_last_action()
        if success:
            print(colorize(f" [+] {msg}", Colors.GREEN + Colors.BOLD))
        else:
            print(colorize(f" [-] {msg}", Colors.YELLOW))

    def switch_user_login(self):
        """
        15. Login / Switch User (Admin vs Customer).
        """
        print_banner("User Authentication & Login", "Role-Based Access Control")
        print(" Default Accounts:")
        print("  - Admin    : Username: 'admin'    | Password: 'admin123'")
        print("  - Customer : Username: 'customer' | Password: 'cust123'")
        print("  - Guest    : Username: 'guest'    | Password: 'guest'")

        print("\n Options: 1. Login Existing User  |  2. Register New Customer Account")
        sub_choice = get_valid_int(" Choose [1-2]: ", min_val=1, max_val=2)

        if sub_choice == 1:
            uname = get_valid_string(" Username: ")
            pwd = get_valid_string(" Password: ")
            ok, msg, user = self.auth.login(uname, pwd)
            if ok:
                self.current_user = user
                print(colorize(f"\n [+] {msg}", Colors.GREEN + Colors.BOLD))
            else:
                print(colorize(f"\n [-] Login Failed: {msg}", Colors.RED))
        else:
            uname = get_valid_string(" Choose Username: ")
            pwd = get_valid_string(" Choose Password: ")
            fname = get_valid_string(" Enter Full Name: ")
            ok, msg = self.auth.register(uname, pwd, full_name=fname, role="CUSTOMER")
            if ok:
                print(colorize(f"\n [+] {msg}", Colors.GREEN + Colors.BOLD))
            else:
                print(colorize(f"\n [-] Registration Failed: {msg}", Colors.RED))

    def view_purchase_history(self):
        """
        16. View Purchase History Receipts.
        """
        print_banner("Purchase History Log", "Saved Receipts")
        history = self.storage.load_history()
        if not history:
            print(colorize(" No completed purchases found in history.", Colors.YELLOW))
            return

        print(colorize(f" Found {len(history)} past transaction receipt(s):\n", Colors.CYAN))
        for idx, rec in enumerate(reversed(history), 1):
            print(colorize(f"--- Receipt #{idx}: {rec['receipt_number']} | Date: {rec['timestamp']} | Total: ₹{rec['summary']['grand_total']:.2f} ---", Colors.BOLD + Colors.YELLOW))

        view_detail = input(colorize("\n Enter Receipt Number to view full breakdown (or press Enter to skip): ", Colors.BOLD)).strip().upper()
        if view_detail:
            for rec in history:
                if rec['receipt_number'] == view_detail:
                    print("\n" + InvoiceGenerator.render_invoice_text(rec))
                    return
            print(colorize(" Receipt number not found.", Colors.RED))

    def dsa_educational_demo(self):
        """
        17. Educational Comparison & DSA Concepts Deep Dive.
        """
        print_banner("DSA Concept Deep Dive", "Arrays vs Singly Linked Lists Trade-Offs")
        print(colorize(" ==========================================================================", Colors.CYAN))
        print(colorize(" ARRAY (Python List) - Used for Product Catalog:", Colors.BOLD + Colors.GREEN))
        print("  - Structure     : Contiguous block of physical memory addresses.")
        print("  - Cache Locality: High (CPU pre-fetches contiguous memory blocks efficiently).")
        print("  - Random Access : O(1) time complexity via index lookup `array[i]`.")
        print("  - Search Time   : O(n) Linear Search, O(log n) Binary Search (if sorted).")
        print("  - Sort Time     : O(n^2) Bubble Sort, O(n log n) Timsort (in-place).")
        print("  - Drawback      : Arbitrary deletion/insertion requires element shifting O(n).")
        print(colorize(" ==========================================================================", Colors.CYAN))
        print(colorize(" SINGLY LINKED LIST - Used for Shopping Cart:", Colors.BOLD + Colors.YELLOW))
        print("  - Structure     : Dynamic Nodes scattered in heap memory linked by `next` pointers.")
        print("  - Dynamic Size  : Grows and shrinks node-by-node without memory reallocation.")
        print("  - Deletion Time : O(1) pointer re-linking `prev.next = curr.next` after search.")
        print("  - Insertion Time: O(1) head/tail pointer assignment.")
        print("  - Random Access : O(n) time complexity (requires sequential traversal from head).")
        print("  - Overhead      : Extra memory required per node to store 8-byte pointer reference.")
        print(colorize(" ==========================================================================", Colors.CYAN))

    def exit_app(self):
        """
        Save state and terminate.
        """
        print_banner("Exiting System", "Thank You!")
        self.save_data()
        print(colorize("\n Goodbye! System state successfully saved.", Colors.GREEN + Colors.BOLD))


if __name__ == "__main__":
    app = ShoppingCartApp()
    app.run()
