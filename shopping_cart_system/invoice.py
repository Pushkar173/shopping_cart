"""
Invoice Module (Receipt Generation & Checkout Processing)
=========================================================

This module handles itemized receipt formatting, unique receipt number generation,
stock reduction upon checkout, and printing formatted ASCII invoices.

Time Complexity:
- Invoice Generation & Printing: O(n) where n is cart linked list size.
- Stock Update: O(n) traversal across catalog products.
"""

import uuid
from datetime import datetime
from typing import Dict, Any, List
from shopping_cart import ShoppingCart
from catalog import ProductCatalog


class InvoiceGenerator:
    """
    Generates professional itemized invoices and processes checkout state changes.
    """

    @staticmethod
    def generate_receipt_number() -> str:
        """
        Generate a unique timestamped receipt tracking number.
        Format: INV-YYYYMMDD-XXXX (e.g., INV-20260723-A4F1)

        Time Complexity: O(1)
        """
        timestamp = datetime.now().strftime("%Y%m%d")
        unique_suffix = str(uuid.uuid4()).split("-")[0][:4].upper()
        return f"INV-{timestamp}-{unique_suffix}"

    @classmethod
    def process_checkout(cls, cart: ShoppingCart, catalog: ProductCatalog,
                         customer_name: str = "Valued Customer",
                         coupon_code: str = None) -> Dict[str, Any]:
        """
        EXECUTE CHECKOUT PROCESS:
        1. Verifies cart is not empty.
        2. Computes final billing structure via Linked List traversal.
        3. Reduces stock quantities in Product Catalog array for purchased items.
        4. Generates unique Receipt Number and timestamp.
        5. Clears shopping cart linked list post purchase.

        Time Complexity:
        - Cart Traversal & Billing: O(m) where m is cart list size.
        - Catalog Stock Reduction: O(m * n) where n is catalog array size.
        Total Time Complexity: O(m * n)

        Space Complexity: O(m)
        """
        if cart.is_empty():
            raise ValueError("Cannot checkout an empty shopping cart.")

        # Step 1: Compute billing breakdown from linked list
        bill = cart.calculate_bill(coupon_code=coupon_code)

        # Step 2: Extract item snapshots from linked list traversal
        cart_items = cart.traverse()
        line_items: List[Dict[str, Any]] = []

        # Step 3: Reduce Stock in Catalog Array
        for prod, qty, line_total in cart_items:
            # Catalog update
            catalog_prod = catalog.search_by_id(prod.product_id)
            if catalog_prod:
                if catalog_prod.stock < qty:
                    raise ValueError(f"Insufficient stock for '{catalog_prod.name}'. "
                                     f"Available: {catalog_prod.stock}, Cart requested: {qty}.")
                # Deduct stock
                catalog_prod.stock -= qty

            line_items.append({
                "product_id": prod.product_id,
                "name": prod.name,
                "category": prod.category,
                "unit_price": prod.price,
                "quantity": qty,
                "line_total": round(line_total, 2)
            })

        # Step 4: Create Receipt Metadata Record
        receipt_no = cls.generate_receipt_number()
        timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        invoice_data = {
            "receipt_number": receipt_no,
            "timestamp": timestamp_str,
            "customer_name": customer_name,
            "line_items": line_items,
            "summary": bill
        }

        # Step 5: Clear Cart Linked List Post Purchase
        cart.clear()

        return invoice_data

    @staticmethod
    def render_invoice_text(invoice_data: Dict[str, Any], use_colors: bool = True) -> str:
        """
        Format invoice record into clean terminal ASCII text.

        Time Complexity: O(m)
        """
        from utils import Colors

        def c(text: str, color_code: str) -> str:
            return f"{color_code}{text}{Colors.RESET}" if use_colors else text

        header_border = "=" * 60
        sub_border = "-" * 60

        receipt_no = invoice_data["receipt_number"]
        timestamp = invoice_data["timestamp"]
        cust_name = invoice_data["customer_name"]
        summary = invoice_data["summary"]
        items = invoice_data["line_items"]

        lines = []
        lines.append(c(header_border, Colors.CYAN))
        lines.append(c(f"{'TAX INVOICE / RECEIPT':^60}", Colors.BOLD + Colors.HEADER))
        lines.append(c(header_border, Colors.CYAN))
        lines.append(f" Receipt No: {c(receipt_no, Colors.YELLOW + Colors.BOLD)}")
        lines.append(f" Date & Time: {timestamp}")
        lines.append(f" Customer  : {cust_name}")
        lines.append(c(sub_border, Colors.CYAN))
        lines.append(f" {'ID':<6} {'ITEM NAME':<24} {'QTY':<5} {'PRICE(₹)':<10} {'TOTAL(₹)':<10}")
        lines.append(c(sub_border, Colors.CYAN))

        for item in items:
            name_truncated = item['name'][:23]
            lines.append(f" {item['product_id']:<6} {name_truncated:<24} {item['quantity']:<5} "
                         f"{item['unit_price']:<10.2f} {item['line_total']:<10.2f}")

        lines.append(c(sub_border, Colors.CYAN))
        lines.append(f" {'Subtotal':<45} : ₹{summary['subtotal']:>9.2f}")

        if summary['tiered_discount_amount'] > 0:
            disc_pct = summary['discount_pct']
            disc_label = f"Tiered Discount ({disc_pct:.0f}%)"
            lines.append(f" {disc_label:<45} : -₹{summary['tiered_discount_amount']:>8.2f}")

        if summary['coupon_discount_amount'] > 0:
            coupon_label = f"Coupon ({summary['coupon_code']})"
            lines.append(f" {coupon_label:<45} : -₹{summary['coupon_discount_amount']:>8.2f}")

        if summary['total_discount'] > 0:
            lines.append(c(f" {'Total Discount':<45} : -₹{summary['total_discount']:>8.2f}", Colors.GREEN))

        lines.append(f" {'Taxable Amount':<45} : ₹{summary['taxable_amount']:>9.2f}")
        tax_pct = summary['tax_rate_pct']
        tax_label = f"GST / Tax ({tax_pct:.0f}%)"
        lines.append(f" {tax_label:<45} : +₹{summary['tax_amount']:>8.2f}")
        lines.append(c(sub_border, Colors.CYAN))
        lines.append(c(f" {'GRAND TOTAL':<45} : ₹{summary['grand_total']:>9.2f}", Colors.BOLD + Colors.WHITE + Colors.BG_BLUE))
        lines.append(c(header_border, Colors.CYAN))
        lines.append(c(f"{'Thank You for Shopping With Us!':^60}", Colors.GREEN + Colors.BOLD))
        lines.append(c(header_border, Colors.CYAN))

        return "\n".join(lines)
