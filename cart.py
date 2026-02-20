"""
cart.py

This module handles each user's shopping cart.

The cart data is stored in carts.json as a dictionary:
  {
    "alice": [{"product_id": "P1001", "qty": 2}, ...],
    "bob":   [{"product_id": "P1003", "qty": 1}, ...]
  }

Each user has their own cart identified by their username.
"""

from storage import load_data, save_data
from products import get_all_products, find_product

CARTS_FILE = "carts.json"


# ── Helper functions ──────────────────────────────────────────────────────────

def load_all_carts():
    """
    Load the carts dictionary from the file.
    Returns a dict like {"username": [cart items...]}.
    """
    data = load_data(CARTS_FILE)
    # load_data returns [] if file is missing, but we need a dict here
    if isinstance(data, list):
        return {}
    return data


def save_all_carts(carts):
    """Save the updated carts dictionary back to the file."""
    save_data(CARTS_FILE, carts)


def get_cart(username):
    """
    Return the cart (list of items) for a specific user.
    Returns an empty list [] if the user has no cart yet.
    """
    all_carts = load_all_carts()
    return all_carts.get(username, [])


def set_cart(username, cart):
    """Replace a user's cart with a new list of items and save it."""
    all_carts = load_all_carts()
    all_carts[username] = cart
    save_all_carts(all_carts)


def clear_cart(username):
    """Empty the user's cart (used after a successful checkout)."""
    set_cart(username, [])


# ── Cart display ──────────────────────────────────────────────────────────────

def _print_cart_items(cart):
    """
    Print all items in the cart as a formatted table,
    including subtotal per item and the total at the bottom.
    """
    print(f"\n  {'ID':<7}  {'Name':<30}  {'Qty':>4}  {'Unit Price':>10}  {'Subtotal':>10}")
    print("  " + "─" * 68)

    total = 0.0

    for item in cart:
        product = find_product(item["product_id"])
        if product:
            subtotal = product["price"] * item["qty"]
            total += subtotal
            print(
                f"  {product['product_id']:<7}  "
                f"{product['name']:<30}  "
                f"{item['qty']:>4}  "
                f"${product['price']:>9.2f}  "
                f"${subtotal:>9.2f}"
            )

    print("  " + "─" * 68)
    print(f"  {'TOTAL':>55}  ${total:>9.2f}")


# ── Main features ─────────────────────────────────────────────────────────────

def view_cart(username):
    """Display all items in the user's cart with prices and total."""
    cart = get_cart(username)

    if not cart:
        print("\nYour cart is empty.")
        return

    print("\n=== YOUR CART ===")
    _print_cart_items(cart)


def add_to_cart(username):
    """
    Interactively add a product to the user's cart.

    Steps:
      1. Show the product list
      2. Ask for a product ID
      3. Ask for a quantity
      4. Validate that enough stock is available
      5. Add to cart (or increase quantity if already in cart)
    """
    products = get_all_products()

    if not products:
        print("The catalog is empty.")
        return

    # Show available products
    print("\n=== ADD TO CART ===")
    for i, p in enumerate(products, start=1):
        availability = f"({p['stock']} left)" if p["stock"] > 0 else "(out of stock)"
        print(f"  {i:>2}. [{p['product_id']}]  {p['name']:<30}  ${p['price']:.2f}  {availability}")

    product_id = input("\nEnter product ID (or press Enter to cancel): ").strip().upper()
    if not product_id:
        return

    product = find_product(product_id)
    if not product:
        print("Product not found.")
        return

    if product["stock"] <= 0:
        print("Sorry, this product is out of stock.")
        return

    # Figure out how many the user can still add
    # (they might have already put some in the cart)
    cart = get_cart(username)
    already_in_cart = 0
    for item in cart:
        if item["product_id"] == product_id:
            already_in_cart = item["qty"]
            break

    max_can_add = product["stock"] - already_in_cart

    if max_can_add <= 0:
        print("You already have the maximum available quantity in your cart.")
        return

    # Ask for quantity
    try:
        qty = int(input(f"How many? (max {max_can_add}): ").strip())
    except ValueError:
        print("Please enter a valid number.")
        return

    if qty <= 0:
        print("Quantity must be greater than zero.")
        return

    if qty > max_can_add:
        print(f"Not enough stock. You can add at most {max_can_add}.")
        return

    # Update the cart — increase quantity if already there, otherwise add new entry
    found_in_cart = False
    for item in cart:
        if item["product_id"] == product_id:
            item["qty"] += qty
            found_in_cart = True
            print(f"Updated '{product['name']}' quantity to {item['qty']} in your cart.")
            break

    if not found_in_cart:
        cart.append({"product_id": product_id, "qty": qty})
        print(f"Added {qty}x '{product['name']}' to your cart.")

    set_cart(username, cart)


def remove_from_cart(username):
    """
    Interactively remove a product from the cart or reduce its quantity.

    Options:
      1. Remove the item completely
      2. Reduce the quantity by a specified amount
    """
    cart = get_cart(username)

    if not cart:
        print("Your cart is already empty.")
        return

    print("\n=== REMOVE FROM CART ===")
    _print_cart_items(cart)

    product_id = input("\nEnter product ID to remove (or press Enter to cancel): ").strip().upper()
    if not product_id:
        return

    # Find the item in the cart
    target_item = None
    for item in cart:
        if item["product_id"] == product_id:
            target_item = item
            break

    if not target_item:
        print("That product is not in your cart.")
        return

    print(f"1. Remove all ({target_item['qty']} units)")
    print("2. Reduce quantity")
    action = input("Your choice: ").strip()

    if action == "1":
        # Remove the item completely
        cart = [item for item in cart if item["product_id"] != product_id]
        print("Item removed from cart.")

    elif action == "2":
        try:
            reduce_by = int(input(f"Reduce by how many? (current: {target_item['qty']}): ").strip())
        except ValueError:
            print("Invalid number.")
            return

        if reduce_by <= 0:
            print("Must be greater than zero.")
            return

        if reduce_by >= target_item["qty"]:
            # Removing all — same as option 1
            cart = [item for item in cart if item["product_id"] != product_id]
            print("Item removed from cart.")
        else:
            target_item["qty"] -= reduce_by
            print(f"Quantity reduced to {target_item['qty']}.")

    else:
        print("Action cancelled.")
        return

    set_cart(username, cart)
