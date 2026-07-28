# DATA STRUCTURES CAPSTONE PROJECT REPORT

**Project Title:** Professional Shopping Cart System (Array + Singly Linked List)  
**Author / Developer:** Data Structures & Algorithms Student  
**Language:** Python 3 (Pure Standard Library)  
**Date:** July 2026  

---

## 1. PROJECT OVERVIEW

The **Shopping Cart System** is a production-grade, terminal-based software application designed as a Data Structures and Algorithms (DSA) Capstone Project. The application simulates an enterprise e-commerce platform that enforces inventory stock control, tiered discount algorithms, tax computations, automated file persistence, role-based authentication, and invoice generation.

Unlike beginner-level applications that rely exclusively on high-level standard library collections (such as Python's built-in `list` for all stores), this project architecturally isolates two fundamental data structures to match their optimal workload profiles:
1. **Dynamic Array (Python List)** for the **Product Catalog**, enabling contiguous memory layout, CPU cache locality, $O(1)$ random indexing, and in-place sorting algorithms.
2. **Custom Singly Linked List** for the **Shopping Cart**, enabling dynamic node allocation, $O(1)$ node insertion/deletion via reference pointer realignment, and sequential traversal for billing.

---

## 2. OBJECTIVES

The primary technical and educational goals of this project are:
- **Demonstrate Data Structure Mastery:** Implement a fully custom Singly Linked List (`Node` and `ShoppingCart` classes) from scratch without built-in list shortcuts.
- **Comparative Workload Analysis:** Provide formal mathematical and empirical evidence justifying why Arrays are optimal for read-heavy inventory catalogs while Singly Linked Lists are optimal for dynamic shopping sessions.
- **Algorithm Design & Implementation:** Construct manual searching (Linear & Binary Search) and manual sorting algorithms (Bubble Sort with step/swap benchmarking).
- **Data Integrity & Stock Safety:** Enforce atomic inventory updates, preventing stock overflows and automatically restoring catalog stock upon item deletion or quantity reduction.
- **Modular Software Design:** Organize the codebase into decoupled, single-responsibility Python modules (`product.py`, `node.py`, `catalog.py`, `shopping_cart.py`, `storage.py`, `auth.py`, `invoice.py`, `utils.py`, `main.py`).

---

## 3. KEY FEATURES & SYSTEM ARCHITECTURE

```
+-----------------------------------------------------------------------+
|                          MAIN CLI APPLICATION                         |
|                               (main.py)                               |
+-------------------+-------------------------------+-------------------+
                    |                               |
                    v                               v
    +-------------------------------+   +-------------------------------+
    |        PRODUCT CATALOG        |   |         SHOPPING CART         |
    |          (catalog.py)         |   |      (shopping_cart.py)       |
    |-------------------------------|   |-------------------------------|
    | Structure: Dynamic Array      |   | Structure: Custom Linked List |
    | Storage: Contiguous Memory    |   | Storage: Heap Nodes & Pointers|
    | Sorting: Manual Bubble Sort   |   | Operations: Head/Tail Linkage |
    | Searching: Linear / Binary    |   | Stack: Undo Reversal History  |
    +---------------+---------------+   +---------------+---------------+
                    |                               |
                    +---------------+---------------+
                                    |
                                    v
                    +-------------------------------+
                    |  PERSISTENCE & INVOICE ENGINE |
                    |      (storage.py/invoice.py)  |
                    |-------------------------------|
                    | Storage: data/*.json Files    |
                    | Receipts: UUID Timestamp Inv  |
                    +-------------------------------+
```

### Core Features:
1. **Product Catalog Management (Array):**
   - Add, Update, and Delete products with duplicate ID prevention.
   - Search products by Product ID or partial Name matching.
   - Sort products by Price, Name, or Category in Ascending or Descending order using manual Bubble Sort or Timsort.
   - Low Stock Alert system identifying products with stock quantity $\le 3$.

2. **Shopping Cart Engine (Custom Singly Linked List):**
   - Node-based cart entry preventing duplicate nodes by updating quantities in-place.
   - Delete cart item via node reference pointer updates (`prev.next = curr.next`).
   - Increase / Decrease item quantity with automatic stock restoration.
   - Subtotal, Tiered Discount (5% > ₹1000, 10% > ₹5000, 15% > ₹10000), Coupon Code validation, 18% GST calculation, and Grand Total computation.

3. **Bonus Extensions:**
   - **Undo Cart Action:** Stack-based operation reversal to undo accidental item additions, deletions, or quantity changes.
   - **Role-Based Authentication:** Admin (Inventory Control) vs Customer (Shopping & Checkout) roles.
   - **Purchase History Log:** Persistent receipt store with full itemized invoice rendering.
   - **Interactive ANSI Terminal UI:** ASCII box rendering, color palettes, and spinner loading animations using standard libraries only.

---

## 4. DATA STRUCTURE ANALYSIS & COMPARISON

### 4.1 Why Dynamic Array is Used for Product Catalog

```
ARRAY MEMORY LAYOUT (Contiguous Memory Block)
+------------+------------+------------+------------+
|  Index 0   |  Index 1   |  Index 2   |  Index 3   |
| Product P1 | Product P2 | Product P3 | Product P4 |
+------------+------------+------------+------------+
  0x1000       0x1020       0x1040       0x1060
```

1. **CPU Cache Locality & Pre-fetching:**  
   Arrays store element references in sequential, contiguous memory addresses. When scanning the catalog during listing or sorting, the CPU hardware pre-fetcher loads entire cache lines into L1/L2 cache, resulting in extremely high cache hit rates and minimal memory latency.
2. **Constant-Time Random Access $O(1)$:**  
   Direct index lookup (`catalog[i]`) completes in $O(1)$ time complexity using address arithmetic:  
   $$\text{Address}(i) = \text{Base Address} + (i \times \text{Element Size})$$
3. **In-Place Sorting Efficiency:**  
   Sorting algorithms (such as Bubble Sort or Timsort) operate natively on array indices, swapping elements in-place with $O(1)$ auxiliary space overhead.

---

### 4.2 Why Custom Singly Linked List is Used for Shopping Cart

```
LINKED LIST MEMORY LAYOUT (Non-Contiguous Heap Nodes)
[Head Pointer] -> [ Node 1: P101 (Qty:2) | Next ] ---> [ Node 2: P104 (Qty:1) | Next ] ---> None
                   (Memory: 0x4B20)                     (Memory: 0x8C10)
```

1. **Dynamic Resizing Without Capacity Reallocation:**  
   A user's shopping session fluctuates in size. Arrays require contiguous memory reallocation and element copying ($O(n)$ amortized overhead) when capacity boundaries are crossed. A Singly Linked List allocates heap memory for individual `Node` instances on demand.
2. **Pointer-Based Node Deletion $O(1)$ After Retrieval:**  
   Deleting an item from an Array requires shifting all trailing elements left in memory to maintain contiguity ($O(n)$ time). In a Linked List, once the node is located, deletion completes in $O(1)$ time by bypassing the node pointer:  
   $$\text{prev.next} = \text{curr.next}$$
3. **Sequential Processing Alignment:**  
   Checkout, billing, and receipt generation iterate linearly from `head` to `tail` ($O(n)$ time), perfectly aligning with a Singly Linked List traversal.

---

### 4.3 Detailed Data Structure Comparison Matrix

| Feature / Metric | Array (Product Catalog) | Singly Linked List (Shopping Cart) |
| :--- | :--- | :--- |
| **Physical Memory** | Contiguous physical memory blocks | Non-contiguous heap nodes |
| **Element Access** | $O(1)$ Direct Index Access | $O(n)$ Sequential Pointer Traversal |
| **Insertion at Tail** | $O(1)$ Amortized | $O(n)$ (or $O(1)$ with tail pointer) |
| **Deletion of Element** | $O(n)$ due to memory element shifting | $O(1)$ pointer re-linking (after search) |
| **Search (Unsorted)** | $O(n)$ Linear Search | $O(n)$ Linear Pointer Traversal |
| **Search (Sorted)** | $O(\log n)$ Binary Search | $O(n)$ (Binary Search not possible) |
| **Memory Overhead** | Low (only reference pointers in list) | High (stores extra `next` pointer per node) |
| **Sorting** | Highly efficient in-place $O(1)$ space | Complex (requires pointer swapping or array conversion) |

---

## 5. ALGORITHM IMPLEMENTATIONS & FLOWCHARTS

### 5.1 Manual Bubble Sort Algorithm (Catalog Sorting)

#### Pseudo Code:
```text
FUNCTION BubbleSort(catalogArray, key, ascending):
    n = LENGTH(catalogArray)
    FOR i FROM 0 TO n - 1 DO:
        swapped = FALSE
        FOR j FROM 0 TO n - i - 2 DO:
            val1 = EXTRACT_KEY(catalogArray[j], key)
            val2 = EXTRACT_KEY(catalogArray[j + 1], key)
            
            IF (ascending AND val1 > val2) OR (NOT ascending AND val1 < val2) THEN:
                SWAP catalogArray[j] AND catalogArray[j + 1]
                swapped = TRUE
            END IF
        END FOR
        IF NOT swapped THEN:
            BREAK  // Array is already sorted
        END IF
    END FOR
END FUNCTION
```

#### ASCII Flowchart (Bubble Sort Pass):

```
       +------------------------------------+
       |       Start Bubble Sort Pass       |
       +------------------------------------+
                         |
                         v
       +------------------------------------+
       | Set outer index i = 0, swapped=False|
       +------------------------------------+
                         |
                         v
       +------------------------------------+ <---+
       | Inner Loop: Compare A[j] & A[j+1]  |     |
       +------------------------------------+     |
                         |                        |
            Is A[j] > A[j+1]?                     |
             /             \                      |
           YES              NO                    |
           /                 \                    |
          v                   v                   |
  +------------------+   +------------------+     |
  | Swap A[j], A[j+1]|   | Skip Swap        |     |
  | Set swapped=True |   +------------------+     |
  +------------------+            |               |
          |                       |               |
          +----------+------------+               |
                     |                            |
          j < n - i - 1 remaining?                |
             /             \                      |
           YES              NO                    |
           /                 \                    |
     (Next pair)              v                   |
          +---------> Is swapped == False?        |
                          /         \             |
                        YES          NO           |
                        /             \           |
                       v               v          |
               +---------------+  Increment i ----+
               | Early Terminate|
               | Array Sorted  |
               +---------------+
```

---

### 5.2 Singly Linked List Append / Quantity Update Algorithm

#### Pseudo Code:
```text
FUNCTION AppendToCart(cartList, targetProduct, quantity):
    // Step 1: Search for existing node
    curr = cartList.head
    WHILE curr IS NOT NULL DO:
        IF curr.product.product_id == targetProduct.product_id THEN:
            // Update quantity on existing node
            IF (curr.quantity + quantity) > targetProduct.stock THEN:
                RAISE StockOverflowError
            END IF
            curr.quantity = curr.quantity + quantity
            RETURN Success
        END IF
        curr = curr.next
    END WHILE

    // Step 2: Create new node if not found
    IF quantity > targetProduct.stock THEN:
        RAISE StockOverflowError
    END IF
    
    newNode = CREATE_NODE(targetProduct, quantity)
    IF cartList.head IS NULL THEN:
        cartList.head = newNode
    ELSE:
        tail = cartList.head
        WHILE tail.next IS NOT NULL DO:
            tail = tail.next
        END WHILE
        tail.next = newNode
    END IF
    cartList.size = cartList.size + 1
    RETURN Success
END FUNCTION
```

#### ASCII Flowchart (Linked List Node Deletion):

```
       +-----------------------------------+
       | Start Cart Node Deletion (ID)     |
       +-----------------------------------+
                         |
                         v
       +-----------------------------------+
       | Set curr = head, prev = None      |
       +-----------------------------------+
                         |
                         v
       +-----------------------------------+ <---+
       | Check curr.product.product_id == ID|     |
       +-----------------------------------+     |
                         |                        |
                      MATCH?                      |
                     /      \                     |
                   YES       NO                   |
                   /          \                   |
                  v            v                  |
       Is prev IS NULL?   Advance pointers:       |
          /        \      prev = curr             |
        YES         NO    curr = curr.next -------+
        /            \
       v              v
+---------------+ +--------------------------+
| Deleting Head | | Deleting Internal/Tail   |
| head =        | | prev.next = curr.next    |
|   curr.next   | +--------------------------+
+---------------+              |
        |                      |
        +----------+-----------+
                   |
                   v
        +----------------------+
        | Free Node Reference  |
        | Size = Size - 1      |
        +----------------------+
```

---

## 6. TIME & SPACE COMPLEXITY ANALYSIS

### 6.1 Complete Time Complexity Table

| Component | Operation / Algorithm | Best Case | Average Case | Worst Case | Space Complexity |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Catalog (Array)** | Add Product (`append`) | $O(1)$ | $O(1)$ amortized | $O(n)$ resize | $O(1)$ auxiliary |
| | Delete Product (`pop`) | $O(1)$ tail | $O(n)$ | $O(n)$ head | $O(1)$ auxiliary |
| | Update Product | $O(1)$ head | $O(n)$ | $O(n)$ tail | $O(1)$ auxiliary |
| | Search by ID (Linear Search) | $O(1)$ | $O(n)$ | $O(n)$ | $O(1)$ auxiliary |
| | Search by ID (Binary Search) | $O(1)$ | $O(\log n)$ | $O(\log n)$ | $O(1)$ auxiliary |
| | Search by Name (Partial) | $O(n)$ | $O(n)$ | $O(n)$ | $O(m)$ results |
| | Manual Bubble Sort | $O(n)$ (early exit)| $O(n^2)$ | $O(n^2)$ | $O(1)$ auxiliary |
| | Production Timsort | $O(n)$ | $O(n \log n)$ | $O(n \log n)$ | $O(n)$ auxiliary |
| **Cart (Linked List)**| Append New Item | $O(1)$ empty | $O(n)$ traversal | $O(n)$ tail | $O(1)$ auxiliary |
| | Update Existing Quantity | $O(1)$ head | $O(n)$ | $O(n)$ tail | $O(1)$ auxiliary |
| | Delete Node | $O(1)$ head | $O(n)$ | $O(n)$ tail | $O(1)$ auxiliary |
| | Traverse Cart | $O(n)$ | $O(n)$ | $O(n)$ | $O(n)$ list |
| | Clear Cart | $O(1)$ | $O(1)$ | $O(1)$ | $O(1)$ auxiliary |
| | Calculate Bill & Discounts | $O(n)$ | $O(n)$ | $O(n)$ | $O(1)$ auxiliary |
| **Undo System** | Push Action / Pop Undo | $O(1)$ | $O(1)$ | $O(n)$ relink | $O(k)$ history |

---

### 6.2 Overall Space Complexity

- **Catalog Space Complexity:** $\Theta(n)$ where $n$ is total products in catalog.
- **Shopping Cart Space Complexity:** $\Theta(m \times (\text{Product Pointer} + \text{Qty Integer} + \text{Next Pointer}))$ where $m$ is distinct cart items.
- **Total Application Footprint:** $O(n + m + h)$ where $h$ is historical purchase logs stored in memory.

---

## 7. FUTURE IMPROVEMENTS & EXTENSIONS

1. **Doubly Linked List Upgrade for Cart:**  
   Upgrading the cart to a Doubly Linked List (`prev` and `next` pointers + `tail` pointer) will enable $O(1)$ append at tail and $O(1)$ backward traversal without single-direction search loops.
2. **Hash Map Indexing for $O(1)$ Catalog Search:**  
   Introducing an auxiliary Hash Table (`dict`) mapping `product_id -> Product` alongside the catalog array will achieve $O(1)$ lookup while retaining array sorting capabilities.
3. **Database Integration:**  
   Replace JSON file persistence with SQLite / PostgreSQL database backends using ORM mapping.
4. **Web UI Interface:**  
   Port CLI controller logic to a REST API backend (FastAPI / Flask) paired with a React dynamic frontend.

---

## 8. CONCLUSION

This Capstone Project successfully demonstrates a thorough mastery of fundamental Data Structures and Algorithms in Python. By implementing a custom Singly Linked List from scratch and pairing it with a dynamic Array, the application cleanly illustrates memory layouts, CPU cache locality, time complexity trade-offs, and algorithmic efficiency in a real-world software engineering context.
