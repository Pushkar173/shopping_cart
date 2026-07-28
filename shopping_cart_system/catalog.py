"""
Catalog Module (Array / Python List Implementation)
===================================================

This module manages the system inventory using a dynamic Array (Python `list`).

===================================================================================
WHY ARRAY IS THE OPTIMAL CHOICE FOR PRODUCT CATALOG:
===================================================================================
1. CACHE LOCALITY & HARDWARE EFFICIENCY:
   - Arrays store elements in contiguous physical memory blocks.
   - When browsing products or scanning catalog lists, contiguous memory addresses
     allow CPU cache prefetching, maximizing cache hits and minimizing latency.
   - Linked lists, by contrast, scatter nodes across heap memory causing CPU cache misses.

2. CONSTANT TIME INDEX ACCESS - O(1):
   - Direct array index lookup `catalog[i]` completes in O(1) time complexity.
   - If products are mapped to numeric indices or table slots, retrieval is instantaneous.

3. IN-PLACE SORTING CAPABILITY - O(1) AUXILIARY SPACE:
   - Sorting algorithms (Bubble Sort, Selection Sort, QuickSort, Timsort) can reorder
     array elements in-place by swapping values at indices without creating duplicate objects.
   - Sorting a linked list requires node pointer manipulation or copying elements to an array.

4. MEMORY OVERHEAD EFFICIENCY:
   - Arrays store contiguous object references without needing explicit forward/backward pointers.
   - Saves 8-16 bytes of pointer overhead per record compared to linked list nodes.

DISADVANTAGES OF ARRAY FOR CATALOG:
- Deletion / Arbitrary Insertion: Requires shifting elements to maintain contiguous memory (O(n) time).
- Dynamic Resizing: Python lists automatically resize with amortized O(1) append, but occasional
  reallocation requires copying all elements to a larger memory block.
===================================================================================
"""

from typing import List, Optional, Tuple
from product import Product


class ProductCatalog:
    """
    Manages the inventory of products using an Array (Python List).
    """

    def __init__(self):
        """
        Initialize an empty product catalog array.

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        # Internal Array storage
        self.products: List[Product] = []

    # =========================================================================
    # CRUD OPERATIONS
    # =========================================================================

    def add_product(self, product: Product) -> bool:
        """
        Add a new product to the catalog array.
        Enforces unique Product ID constraints.

        Time Complexity:
        - Duplicate ID Check: O(n) using Linear Search
        - Append Operation: O(1) Amortized Time Complexity
        Total Time Complexity: O(n)

        Space Complexity: O(1)
        """
        if self.search_by_id(product.product_id) is not None:
            raise ValueError(f"Product with ID '{product.product_id}' already exists.")

        self.products.append(product)
        return True

    def delete_product(self, product_id: str) -> Optional[Product]:
        """
        Delete a product from the catalog array by Product ID.

        Time Complexity:
        - Search for element index: O(n)
        - Array pop/shift operation: O(n) (shifting trailing elements left)
        Total Time Complexity: O(n)

        Space Complexity: O(1)
        """
        product_id = product_id.strip().upper()
        for idx, prod in enumerate(self.products):
            if prod.product_id == product_id:
                # Remove product from contiguous array memory (shifts elements left)
                removed_product = self.products.pop(idx)
                return removed_product
        return None

    def update_product(self, product_id: str, name: str = None, category: str = None,
                       price: float = None, stock: int = None) -> bool:
        """
        Update attributes of an existing product in the catalog.

        Time Complexity: O(n) (Linear search to find product) + O(1) field update = O(n)
        Space Complexity: O(1)
        """
        product = self.search_by_id(product_id)
        if not product:
            return False

        product.update(name=name, category=category, price=price, stock=stock)
        return True

    def get_all(self) -> List[Product]:
        """
        Return all products currently in the catalog array.

        Time Complexity: O(1) (Returns reference to internal list)
        Space Complexity: O(1)
        """
        return self.products

    # =========================================================================
    # SEARCHING ALGORITHMS
    # =========================================================================

    def search_by_id(self, product_id: str) -> Optional[Product]:
        """
        LINEAR SEARCH ALGORITHM by Product ID.

        Algorithm Explanation:
        Iterates sequentially from array index 0 to n-1, comparing target product_id
        with each element's product_id.

        Why Binary Search is NOT appropriate for arbitrary catalog states:
        - Binary Search requires the array to be strictly sorted by the search key (Product ID).
        - If the catalog is unsorted or sorted by Price/Category, Binary Search will fail
          or yield incorrect results.
        - Maintaining a permanently sorted array requires O(n) insertion cost on every addition.

        Time Complexity:
        - Best Case: O(1) (Target is at index 0)
        - Worst Case: O(n) (Target is at last index or absent)
        - Average Case: O(n)

        Space Complexity: O(1)
        """
        target_id = str(product_id).strip().upper()
        for prod in self.products:
            if prod.product_id == target_id:
                return prod
        return None

    def search_by_name(self, query: str) -> List[Product]:
        """
        LINEAR SEARCH ALGORITHM by Product Name (Partial & Case-Insensitive Match).

        Time Complexity: O(n * k) where n is catalog size and k is string comparison cost.
        Space Complexity: O(m) where m is number of matching products returned.
        """
        query = str(query).strip().lower()
        results = []
        for prod in self.products:
            if query in prod.name.lower():
                results.append(prod)
        return results

    def binary_search_by_id(self, product_id: str) -> Tuple[Optional[Product], bool]:
        """
        BINARY SEARCH ALGORITHM by Product ID (Demonstration & Verification).

        Prerequisite check:
        First verifies whether the catalog is sorted by Product ID.
        If sorted: Executes Binary Search in O(log n) time.
        If unsorted: Explains why Binary Search cannot proceed safely.

        Time Complexity:
        - Check sorted status: O(n)
        - Binary Search: O(log n)
        Total Time Complexity: O(n) if verification included, O(log n) if array pre-verified.

        Space Complexity: O(1)
        """
        target_id = str(product_id).strip().upper()
        n = len(self.products)

        # Check if catalog is sorted by Product ID
        is_sorted = all(self.products[i].product_id <= self.products[i + 1].product_id for i in range(n - 1))

        if not is_sorted:
            # Cannot safely execute Binary Search on unsorted array
            return None, False

        # Binary Search Algorithm Execution
        low = 0
        high = n - 1

        while low <= high:
            mid = (low + high) // 2
            mid_id = self.products[mid].product_id

            if mid_id == target_id:
                return self.products[mid], True
            elif mid_id < target_id:
                low = mid + 1
            else:
                high = mid - 1

        return None, True

    # =========================================================================
    # SORTING ALGORITHMS
    # =========================================================================

    def bubble_sort(self, key: str = "price", ascending: bool = True) -> Tuple[int, int]:
        """
        MANUAL BUBBLE SORT ALGORITHM IMPLEMENTATION.

        Algorithm Explanation:
        - Iterates over the array multiple times.
        - In each pass, adjacent elements are compared.
        - If adjacent elements are in wrong order, they are swapped (in-place).
        - Larger/smaller values "bubble" to their correct position at the end of the array.
        - Optimized with an `early exit flag` (`swapped`) that stops execution if a pass
          makes zero swaps (indicating array is already fully sorted).

        Why Manual Bubble Sort vs Python's built-in sort():
        - Manual Bubble Sort is implemented here to explicitly demonstrate algorithmic logic,
          nested loops, swap operations, pass counters, and step complexity analysis for DSA mastery.
        - REAL-WORLD APPLICATION NOTE:
          In production Python applications, Python's built-in `sort()` or `sorted()` function
          should ALWAYS be used instead of Bubble Sort. Python uses TIMSORT (a hybrid of
          Merge Sort and Insertion Sort) which runs in O(n log n) worst-case time, O(n) best-case
          time, and is written in optimized C code. Bubble Sort runs in O(n^2) time, making it
          inefficient for large datasets.

        Args:
            key (str): Sorting key - 'price', 'name', or 'category'.
            ascending (bool): True for ascending order, False for descending order.

        Returns:
            Tuple[int, int]: (Total comparisons performed, Total swaps executed)

        Time Complexity:
            - Best Case (Already Sorted): O(n) time (1 pass with early exit flag)
            - Worst Case (Reversely Sorted): O(n^2) time
            - Average Case: O(n^2) time

        Space Complexity:
            - Auxiliary Space: O(1) (In-place array element swapping)
        """
        n = len(self.products)
        comparisons = 0
        swaps = 0

        # Helper extraction function for sorting key
        def get_attr(prod: Product):
            if key == "price":
                return prod.price
            elif key == "name":
                return prod.name.lower()
            elif key == "category":
                return prod.category.lower()
            elif key == "id":
                return prod.product_id
            return prod.price

        # Outer loop for passes
        for i in range(n):
            swapped = False

            # Inner loop for adjacent element comparisons
            # After i passes, the last i elements are already in sorted position
            for j in range(0, n - i - 1):
                comparisons += 1
                val1 = get_attr(self.products[j])
                val2 = get_attr(self.products[j + 1])

                # Determine if adjacent pair violates target ordering
                should_swap = (val1 > val2) if ascending else (val1 < val2)

                if should_swap:
                    # In-place Array Element Swap
                    self.products[j], self.products[j + 1] = self.products[j + 1], self.products[j]
                    swaps += 1
                    swapped = True

            # Optimization: If no elements were swapped in this inner pass, array is sorted!
            if not swapped:
                break

        return comparisons, swaps

    def sort_by_price(self, ascending: bool = True, use_timsort: bool = False) -> Tuple[int, int]:
        """
        Sort catalog array by Price.

        Time Complexity:
        - Manual Bubble Sort: O(n^2)
        - Timsort (use_timsort=True): O(n log n)
        """
        if use_timsort:
            # Production Timsort O(n log n)
            self.products.sort(key=lambda p: p.price, reverse=not ascending)
            return 0, 0
        else:
            # Educational Manual Bubble Sort O(n^2)
            return self.bubble_sort(key="price", ascending=ascending)

    def sort_by_name(self, ascending: bool = True, use_timsort: bool = False) -> Tuple[int, int]:
        """
        Sort catalog array by Product Name.
        """
        if use_timsort:
            self.products.sort(key=lambda p: p.name.lower(), reverse=not ascending)
            return 0, 0
        else:
            return self.bubble_sort(key="name", ascending=ascending)

    def sort_by_category(self, ascending: bool = True, use_timsort: bool = False) -> Tuple[int, int]:
        """
        Sort catalog array by Category.
        """
        if use_timsort:
            self.products.sort(key=lambda p: p.category.lower(), reverse=not ascending)
            return 0, 0
        else:
            return self.bubble_sort(key="category", ascending=ascending)

    # =========================================================================
    # AUXILIARY & STOCK HELPERS
    # =========================================================================

    def get_low_stock_products(self, threshold: int = 5) -> List[Product]:
        """
        Identify products with stock quantity below threshold.

        Time Complexity: O(n)
        Space Complexity: O(k) where k is number of low stock items.
        """
    def get_categories(self) -> List[str]:
        """
        Retrieve distinct categories present in catalog.

        Time Complexity: O(n)
        Space Complexity: O(c) where c is number of unique categories.
        """
        categories = set(p.category for p in self.products)
        return sorted(list(categories))

    def count(self) -> int:
        """
        Return total count of products in catalog array.

        Time Complexity: O(1)
        """
        return len(self.products)
