"""
products.py

This module manages the product catalog:
  - Loading and saving products (products.json)
  - Listing all products
  - Searching by keyword
  - Viewing product details
  - Updating stock after a purchase
  - Admin panel: add products, change price/stock
"""

from storage import load_data, save_data

PRODUCTS_FILE = "products.json"

# These products are loaded the first time the program runs (if the file is empty)
DEFAULT_PRODUCTS = [
    {"product_id": "P1001", "name": "USB-C Cable",          "price": 9.99,  "stock": 30},
    {"product_id": "P1002", "name": "Wireless Mouse",        "price": 19.99, "stock": 15},
    {"product_id": "P1003", "name": "Mechanical Keyboard",   "price": 79.99, "stock": 10},
    {"product_id": "P1004", "name": "HD Webcam",             "price": 49.99, "stock": 20},
    {"product_id": "P1005", "name": "Bluetooth Headphones",  "price": 34.99, "stock": 25},
    {"product_id": "P1006", "name": "USB Hub (4-port)",      "price": 14.99, "stock": 40},
    {"product_id": "P1007", "name": "XL Mouse Pad",          "price": 12.99, "stock": 50},
    {"product_id": "P1008", "name": "Laptop Stand",          "price": 24.99, "stock": 18},
]


# ── Helper functions ──────────────────────────────────────────────────────────

def get_all_products():
    """
    Load and return all products from the file.
    If the file is empty or missing, the default product list is used.
    """
    data = load_data(PRODUCTS_FILE)
    if not data:
        # First run: save default products and return them
        save_data(PRODUCTS_FILE, DEFAULT_PRODUCTS)
        return list(DEFAULT_PRODUCTS)
    return data


def save_all_products(products):
    """Save the updated product list back to the file."""
    save_data(PRODUCTS_FILE, products)


def find_product(product_id):
    """
    Find and return a single product by its ID.
    Returns the product dict, or None if not found.
    """
    for product in get_all_products():
        if product["product_id"] == product_id.upper():
            return product
    return None


def update_stock(product_id, change):
    """
    Change the stock of a product by 'change' units.

    Use a negative number to reduce stock after a purchase.
    Example: update_stock("P1001", -2)  ->  reduces stock by 2
    """
    products = get_all_products()
    for product in products:
        if product["product_id"] == product_id:
            product["stock"] += change
            break
    save_all_products(products)


def _generate_next_product_id(products):
    """
    Generate the next product ID in sequence.
    Looks at existing IDs like P1001, P1002, and returns the next one.
    """
    if not products:
        return "P1001"

    numbers = []
    for p in products:
        try:
            numbers.append(int(p["product_id"][1:]))  # Extract the number part
        except ValueError:
            pass

    return f"P{max(numbers) + 1:04d}"  # e.g. P1009


# ── Display helpers ───────────────────────────────────────────────────────────

def _print_product_row(product, index=None):
    """Print a single product as a formatted table row."""
    prefix = f"{index:>3}. " if index is not None else "     "
    availability = f"(in stock: {product['stock']})" if product["stock"] > 0 else "(OUT OF STOCK)"
    print(f"{prefix}[{product['product_id']}]  {product['name']:<30}  ${product['price']:>7.2f}  {availability}")


# ── Main features ─────────────────────────────────────────────────────────────

def list_products():
    """Display all products in a formatted table."""
    products = get_all_products()

    if not products:
        print("The catalog is empty.")
        return

    print("\n" + "=" * 65)
    print(f"  {'#':<4} {'ID':<7} {'Name':<30}  {'Price':>8}  {'Availability'}")
    print("=" * 65)

    for index, product in enumerate(products, start=1):
        _print_product_row(product, index)

    print("=" * 65)


def search_products():
    """Search products by a keyword (case-insensitive)."""
    keyword = input("Enter search keyword: ").strip().lower()

    if not keyword:
        print("Search keyword cannot be empty.")
        return

    # Keep only products whose name contains the keyword
    results = [p for p in get_all_products() if keyword in p["name"].lower()]

    if not results:
        print(f"No products found matching '{keyword}'.")
        return

    print(f"\nFound {len(results)} result(s) for '{keyword}':")
    for index, product in enumerate(results, start=1):
        _print_product_row(product, index)


def view_product_details():
    """Show detailed info about a single product by its ID."""
    product_id = input("Enter product ID (e.g. P1001): ").strip().upper()
    product = find_product(product_id)

    if not product:
        print("Product not found.")
        return

    print(f"\n  {'─' * 40}")
    print(f"  ID:           {product['product_id']}")
    print(f"  Name:         {product['name']}")
    print(f"  Price:        ${product['price']:.2f}")
    print(f"  In Stock:     {product['stock']} units")
    print(f"  {'─' * 40}")


# ── Admin panel ───────────────────────────────────────────────────────────────

ADMIN_PASSWORD = "admin123"


def admin_menu():
    """
    Password-protected admin panel.
    Allows adding new products and updating price or stock of existing ones.
    """
    password = input("Enter admin password: ").strip()
    if password != ADMIN_PASSWORD:
        print("Wrong password.")
        return

    while True:
        print("\n=== ADMIN PANEL ===")
        print("1. Add new product")
        print("2. Update product price")
        print("3. Update product stock")
        print("4. View all products")
        print("0. Exit admin panel")

        choice = input("Your choice: ").strip()

        if choice == "1":
            _admin_add_product()
        elif choice == "2":
            _admin_update_price()
        elif choice == "3":
            _admin_update_stock()
        elif choice == "4":
            list_products()
        elif choice == "0":
            break
        else:
            print("Invalid choice, please try again.")


def _admin_add_product():
    """Add a brand new product to the catalog."""
    products = get_all_products()

    name = input("Product name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return

    try:
        price = float(input("Price: $").strip())
        stock = int(input("Initial stock quantity: ").strip())
    except ValueError:
        print("Invalid number entered.")
        return

    new_id = _generate_next_product_id(products)
    products.append({"product_id": new_id, "name": name, "price": price, "stock": stock})
    save_all_products(products)

    print(f"Product '{name}' added with ID {new_id}.")


def _admin_update_price():
    """Change the price of an existing product."""
    products = get_all_products()
    product_id = input("Enter product ID: ").strip().upper()

    for product in products:
        if product["product_id"] == product_id:
            try:
                new_price = float(input(f"New price (current: ${product['price']}): $").strip())
            except ValueError:
                print("Invalid number.")
                return
            product["price"] = new_price
            save_all_products(products)
            print("Price updated.")
            return

    print("Product not found.")


def _admin_update_stock():
    """Change the stock quantity of an existing product."""
    products = get_all_products()
    product_id = input("Enter product ID: ").strip().upper()

    for product in products:
        if product["product_id"] == product_id:
            try:
                new_stock = int(input(f"New stock quantity (current: {product['stock']}): ").strip())
            except ValueError:
                print("Invalid number.")
                return
            product["stock"] = new_stock
            save_all_products(products)
            print("Stock updated.")
            return

    print("Product not found.")
