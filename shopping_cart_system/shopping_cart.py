"""
Shopping Cart Module (Custom Singly Linked List Implementation)
================================================================

This module implements a custom Singly Linked List data structure (`ShoppingCart`)
to manage cart operations without relying on Python's built-in `list`.

===================================================================================
WHY SINGLY LINKED LIST IS THE OPTIMAL CHOICE FOR SHOPPING CART:
===================================================================================
1. DYNAMIC SIZING WITHOUT MEMORY REALLOCATION:
   - A user's shopping cart is inherently dynamic, experiencing frequent insertions,
     quantity adjustments, and item deletions during a browsing session.
   - Singly Linked Lists allocate memory on demand for each new `Node` without needing
     pre-allocated memory blocks or triggers for array capacity resizing.

2. EFFICIENT DELETIONS & INSERTIONS (POINTER MANIPULATION - O(1) AFTER SEARCH):
   - Deleting an item from an Array requires shifting all subsequent elements left in memory (O(n)).
   - In a Singly Linked List, once the target node is located, deletion is performed in O(1)
     time by adjusting reference pointers: `prev_node.next = current_node.next`.
   - Node memory is immediately reclaimed by Python's garbage collector.

3. TRAVERSAL EFFICIENCY FOR CHECKOUT & BILLING:
   - Calculating totals and printing invoices requires a single sequential traversal from `head`
     to `tail` (O(n) time complexity), matching the exact workload profile of a checkout process.

4. SEAMLESS EXTENSION TO UNDO STACK:
   - Linked List nodes fit naturally into Stack/History abstractions for implementing
     "Undo Last Operation" features.

DISADVANTAGES OF LINKED LIST FOR CART:
- Random Access is O(n): Accessing the i-th item requires sequential pointer traversal from `head`.
- Pointer Memory Overhead: Every item requires extra memory to store the `next` node reference.
===================================================================================
"""

from typing import List, Tuple, Optional, Dict, Any
from product import Product
from node import Node


class ShoppingCart:
    """
    Custom Singly Linked List representing a user's shopping cart.

    Attributes:
        head (Optional[Node]): Reference pointer to the first Node in the list.
        size (int): Current total count of distinct product entries in cart.
        undo_stack (List[Dict]): Stack history tracking operations for Undo functionality.
    """

    def __init__(self):
        """
        Initialize an empty Singly Linked List Shopping Cart.

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        self.head: Optional[Node] = None
        self.size: int = 0
        # Stack to record operations for Undo functionality (Bonus Feature)
        self.undo_stack: List[Dict[str, Any]] = []

    # =========================================================================
    # LINKED LIST CORE OPERATIONS
    # =========================================================================

    def search_node(self, product_id: str) -> Tuple[Optional[Node], Optional[Node]]:
        """
        TRAVERSE LINKED LIST TO SEARCH FOR A PRODUCT NODE.

        Algorithm Explanation:
        Traverses the list starting from `head`, advancing pointer `curr = curr.next`.
        Maintains a `prev` pointer to facilitate O(1) node deletion upon retrieval.

        Time Complexity:
        - Best Case: O(1) (Item is at head)
        - Worst Case: O(n) (Item is at tail or absent)
        - Average Case: O(n)

        Space Complexity: O(1)

        Returns:
            Tuple[Optional[Node], Optional[Node]]: (curr_node, prev_node)
        """
        target_id = str(product_id).strip().upper()
        curr = self.head
        prev = None

        while curr is not None:
            if curr.product.product_id == target_id:
                return curr, prev
            prev = curr
            curr = curr.next

        return None, None

    def append(self, product: Product, quantity: int) -> bool:
        """
        ADD ITEM TO CART / UPDATE QUANTITY IF ALREADY EXISTS.

        Requirement Handling:
        - If product already exists in Linked List: Updates existing `Node.quantity`
          instead of creating duplicate nodes!
        - If product does not exist in Linked List: Creates new `Node(product, quantity)`
          and appends it to the tail of the list.
        - Enforces inventory stock boundaries: Cannot add more than available product stock.

        Time Complexity:
        - Search existing node: O(n) traversal
        - Append new node at tail: O(n) traversal (O(1) if maintaining tail pointer, O(n) here)
        Total Time Complexity: O(n)

        Space Complexity: O(1) auxiliary space (O(1) new node allocation)
        """
        if quantity <= 0:
            raise ValueError("Quantity to add must be positive (> 0).")

        # Step 1: Check if product already exists in Linked List
        existing_node, _ = self.search_node(product.product_id)

        if existing_node:
            # Verify stock availability for total combined quantity
            new_total_qty = existing_node.quantity + quantity
            if new_total_qty > product.stock:
                raise ValueError(f"Cannot add {quantity} unit(s). Product stock is {product.stock}, "
                                 f"and cart already has {existing_node.quantity} unit(s).")

            # Update quantity in-place on existing node (No duplicate node created!)
            old_qty = existing_node.quantity
            existing_node.quantity = new_total_qty

            # Record action in Undo Stack
            self._record_undo("UPDATE", product, old_qty=old_qty, new_qty=new_total_qty)
            return True

        # Step 2: Verify stock availability for new entry
        if quantity > product.stock:
            raise ValueError(f"Requested quantity ({quantity}) exceeds available stock ({product.stock}).")

        # Step 3: Create new Node and link into Singly Linked List
        new_node = Node(product, quantity)

        if self.head is None:
            # Case A: List is empty -> new node becomes head
            self.head = new_node
        else:
            # Case B: List is non-empty -> traverse to tail node and link pointer
            curr = self.head
            while curr.next is not None:
                curr = curr.next
            curr.next = new_node

        self.size += 1

        # Record action in Undo Stack
        self._record_undo("ADD", product, added_qty=quantity)
        return True

    def delete(self, product_id: str) -> bool:
        """
        DELETE A NODE FROM SINGLY LINKED LIST BY PRODUCT ID.

        Algorithm Explanation & Pointer Realignment:
        1. Traverses list to locate `target_node` and its predecessor `prev_node`.
        2. Case 1: List is empty -> return False.
        3. Case 2: Target is `head` -> advance `head = head.next`.
        4. Case 3: Target is internal or tail -> bypass target by linking `prev_node.next = target_node.next`.
        5. Decrements list size. Target node reference is freed.

        Time Complexity:
        - Search traversal: O(n)
        - Pointer realignment: O(1)
        Total Time Complexity: O(n)

        Space Complexity: O(1)
        """
        curr_node, prev_node = self.search_node(product_id)

        if not curr_node:
            return False  # Item not in cart

        removed_qty = curr_node.quantity
        product = curr_node.product

        if prev_node is None:
            # Deleting Head Node: Point head to next node
            self.head = curr_node.next
        else:
            # Deleting Internal/Tail Node: Re-link previous node pointer to skip current
            prev_node.next = curr_node.next

        # Clean up node reference
        curr_node.next = None
        self.size -= 1

        # Record action in Undo Stack
        self._record_undo("DELETE", product, removed_qty=removed_qty)
        return True

    def update_quantity(self, product_id: str, new_quantity: int) -> bool:
        """
        UPDATE QUANTITY OF AN EXISTING ITEM IN THE CART LINKED LIST.

        Time Complexity: O(n) traversal + O(1) update = O(n)
        Space Complexity: O(1)
        """
        if new_quantity <= 0:
            # If quantity set to 0 or negative, remove node from list
            return self.delete(product_id)

        curr_node, _ = self.search_node(product_id)
        if not curr_node:
            return False

        if new_quantity > curr_node.product.stock:
            raise ValueError(f"Requested quantity ({new_quantity}) exceeds available stock ({curr_node.product.stock}).")

        old_qty = curr_node.quantity
        curr_node.quantity = new_quantity

        self._record_undo("UPDATE", curr_node.product, old_qty=old_qty, new_qty=new_quantity)
        return True

    def increase_quantity(self, product_id: str, amount: int = 1) -> bool:
        """
        Increase quantity of a product in cart by specified amount.

        Time Complexity: O(n)
        """
        curr_node, _ = self.search_node(product_id)
        if not curr_node:
            return False
        return self.update_quantity(product_id, curr_node.quantity + amount)

    def decrease_quantity(self, product_id: str, amount: int = 1) -> bool:
        """
        Decrease quantity of a product in cart by specified amount.

        Time Complexity: O(n)
        """
        curr_node, _ = self.search_node(product_id)
        if not curr_node:
            return False
        return self.update_quantity(product_id, curr_node.quantity - amount)

    def traverse(self) -> List[Tuple[Product, int, float]]:
        """
        TRAVERSE LINKED LIST NODE-BY-NODE TO EXTRACT CART ITEMS.

        Sequential traversal algorithm:
        Starts at `head`, appends `(product, quantity, total_price)` tuples to a output list,
        advancing via `curr = curr.next` until reaching `None`.

        Time Complexity: O(n)
        Space Complexity: O(n) (Output items list)
        """
        items = []
        curr = self.head
        while curr is not None:
            items.append((curr.product, curr.quantity, curr.get_total_price()))
            curr = curr.next
        return items

    def clear(self) -> int:
        """
        CLEAR SHOPPING CART (EMPTY LINKED LIST).

        Sets `head = None` and resets size to 0.
        All nodes become unreferenced and are garbage collected.

        Time Complexity: O(1) in Python (Garbage Collection handles unlinked nodes)
        Space Complexity: O(1)
        """
        cleared_count = self.size
        self.head = None
        self.size = 0
        self.undo_stack.clear()
        return cleared_count

    def is_empty(self) -> bool:
        """
        Check if cart linked list is empty.

        Time Complexity: O(1)
        """
        return self.head is None

    # =========================================================================
    # BILLING & CALCULATIONS
    # =========================================================================

    def calculate_bill(self, coupon_code: Optional[str] = None) -> Dict[str, Any]:
        """
        CALCULATE COMPLETE BILL BREAKDOWN: SUBTOTAL, DISCOUNT, TAX, GRAND TOTAL.

        ========================================================================
        DISCOUNT RULES SPECIFICATION:
        - 5% Discount for Subtotal > ₹1,000
        - 10% Discount for Subtotal > ₹5,000
        - 15% Discount for Subtotal > ₹10,000

        COUPON CODES (Bonus Feature):
        - 'WELCOME10': Additional 10% off final subtotal
        - 'SAVE500': Flat ₹500 discount (applied if subtotal > ₹2000)

        TAX SPECIFICATION:
        - GST / Tax Rate = 18% applied on (Subtotal - Discount Amount)
        ========================================================================

        Time Complexity: O(n) (Sequential linked list traversal to compute subtotal)
        Space Complexity: O(1)
        """
        # Step 1: Sequential Traversal to calculate Subtotal
        subtotal = 0.0
        item_count = 0
        curr = self.head

        while curr is not None:
            subtotal += curr.get_total_price()
            item_count += curr.quantity
            curr = curr.next

        # Step 2: Determine Tiered Tiered Discount Rate based on Subtotal
        discount_pct = 0.0
        if subtotal > 10000:
            discount_pct = 15.0
        elif subtotal > 5000:
            discount_pct = 10.0
        elif subtotal > 1000:
            discount_pct = 5.0

        tiered_discount_amount = (subtotal * discount_pct) / 100.0

        # Step 3: Evaluate Optional Coupon Code
        coupon_discount_amount = 0.0
        coupon_applied = None

        if coupon_code:
            code = coupon_code.strip().upper()
            if code == "WELCOME10":
                coupon_discount_amount = (subtotal - tiered_discount_amount) * 0.10
                coupon_applied = "WELCOME10 (10% Extra Off)"
            elif code == "SAVE500":
                if subtotal >= 2000:
                    coupon_discount_amount = 500.0
                    coupon_applied = "SAVE500 (₹500 Flat Off)"
                else:
                    coupon_applied = "SAVE500 Invalid (Min Order ₹2000)"

        total_discount_amount = tiered_discount_amount + coupon_discount_amount
        # Cap discount to subtotal
        if total_discount_amount > subtotal:
            total_discount_amount = subtotal

        # Step 4: Calculate Taxable Amount and GST (18%)
        taxable_amount = subtotal - total_discount_amount
        tax_rate_pct = 18.0
        tax_amount = (taxable_amount * tax_rate_pct) / 100.0

        # Step 5: Final Grand Total
        grand_total = taxable_amount + tax_amount

        return {
            "item_count": item_count,
            "distinct_items": self.size,
            "subtotal": round(subtotal, 2),
            "discount_pct": discount_pct,
            "tiered_discount_amount": round(tiered_discount_amount, 2),
            "coupon_code": coupon_code,
            "coupon_applied": coupon_applied,
            "coupon_discount_amount": round(coupon_discount_amount, 2),
            "total_discount": round(total_discount_amount, 2),
            "taxable_amount": round(taxable_amount, 2),
            "tax_rate_pct": tax_rate_pct,
            "tax_amount": round(tax_amount, 2),
            "grand_total": round(grand_total, 2)
        }

    # =========================================================================
    # UNDO STACK FEATURE (BONUS)
    # =========================================================================

    def _record_undo(self, action_type: str, product: Product, **kwargs):
        """
        Push cart mutation event onto Undo Stack.

        Time Complexity: O(1)
        """
        self.undo_stack.append({
            "action": action_type,
            "product_id": product.product_id,
            "product": product,
            "details": kwargs
        })

    def undo_last_action(self) -> Tuple[bool, str]:
        """
        UNDO THE LAST CART MUTATION ACTION USING THE STACK.

        Reverts the last ADD, DELETE, or UPDATE operation.

        Time Complexity: O(n) (Linked list adjustment)
        Space Complexity: O(1)
        """
        if not self.undo_stack:
            return False, "No recent actions to undo."

        last_op = self.undo_stack.pop()
        action = last_op["action"]
        product = last_op["product"]
        details = last_op["details"]

        if action == "ADD":
            # Revert addition by deleting added node without pushing to undo stack
            curr_node, prev_node = self.search_node(product.product_id)
            if curr_node:
                if prev_node is None:
                    self.head = curr_node.next
                else:
                    prev_node.next = curr_node.next
                self.size -= 1
            return True, f"Undid addition of '{product.name}'."

        elif action == "DELETE":
            # Revert deletion by re-appending node with previous quantity
            removed_qty = details.get("removed_qty", 1)
            new_node = Node(product, removed_qty)
            if self.head is None:
                self.head = new_node
            else:
                curr = self.head
                while curr.next:
                    curr = curr.next
                curr.next = new_node
            self.size += 1
            return True, f"Undid removal of '{product.name}' (Restored Qty: {removed_qty})."

        elif action == "UPDATE":
            # Revert quantity update
            old_qty = details.get("old_qty")
            curr_node, _ = self.search_node(product.product_id)
            if curr_node:
                curr_node.quantity = old_qty
                return True, f"Undid quantity update for '{product.name}' (Reverted to Qty: {old_qty})."

        return False, "Could not undo last action."
