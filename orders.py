"""
orders.py

This module handles the checkout process and order history.

Features:
  - Checkout: validates stock, applies promo code, calculates shipping,
              saves order, clears cart
  - Order history: view past orders for a user
  - Receipt export: save a text receipt to a file
"""

import os
from datetime import datetime
from storage import load_data, save_data
from products import find_product, update_stock
from cart import get_cart, clear_cart

ORDERS_FILE = "orders.json"

# Folder where text receipts will be saved
RECEIPTS_FOLDER = os.path.join(os.path.dirname(__file__), "receipts")


# ── Promo codes ───────────────────────────────────────────────────────────────

# Each promo code maps to a discount percentage (0.10 = 10% off)
PROMO_CODES = {
    "SAVE10":  0.10,
    "WELCOME": 0.05,
    "SUPER20": 0.20,
}


# ── Shipping rules ────────────────────────────────────────────────────────────

# A list of (minimum_order_total, shipping_cost, label)
# Rules are checked from top to bottom — first match wins.
SHIPPING_RULES = [
    (500.00,  0.00,  "Free shipping"),
    (200.00, 9.99,  "Standard shipping"),
    (0.00,   19.99, "Express shipping"),
]


# ── Helper functions ──────────────────────────────────────────────────────────

def load_all_orders():
    """Load and return all orders from the file."""
    return load_data(ORDERS_FILE)


def save_all_orders(orders):
    """Save the updated orders list to the file."""
    save_data(ORDERS_FILE, orders)


def generate_order_id(orders):
    """
    Generate the next order ID in sequence.
    Example: if the last order was O0005, the next one is O0006.
    """
    if not orders:
        return "O0001"

    numbers = []
    for order in orders:
        try:
            numbers.append(int(order["order_id"][1:]))  # Extract number after 'O'
        except ValueError:
            pass

    return f"O{max(numbers) + 1:04d}"


def apply_promo_code(subtotal):
    """
    Ask the user for a promo code and apply a discount if valid.

    Returns a tuple: (final_total_after_discount, discount_amount)
    If no valid code is entered, returns (subtotal, 0.0) — no change.
    """
    code = input("Enter promo code (or press Enter to skip): ").strip().upper()

    if not code:
        return subtotal, 0.0

    if code in PROMO_CODES:
        discount_percent = PROMO_CODES[code]
        discount_amount = round(subtotal * discount_percent, 2)
        new_total = round(subtotal - discount_amount, 2)
        print(f"Promo code applied! {int(discount_percent * 100)}% off = -${discount_amount:.2f}")
        return new_total, discount_amount

    print("Invalid promo code. No discount applied.")
    return subtotal, 0.0


def calculate_shipping(order_total):
    """
    Determine shipping cost based on the order total.

    Returns a tuple: (shipping_cost, shipping_label)
    """
    for minimum, cost, label in SHIPPING_RULES:
        if order_total >= minimum:
            return cost, label

    # Fallback (shouldn't normally reach here)
    return 19.99, "Shipping"


# ── Main features ─────────────────────────────────────────────────────────────

def checkout(username):
    """
    Handle the full checkout process for a user.

    Steps:
      1. Load the user's cart
      2. Validate that all items are still in stock
      3. Calculate subtotal
      4. Apply promo code (optional)
      5. Calculate shipping cost
      6. Show order preview and ask for confirmation
      7. Deduct stock for each purchased item
      8. Save the order to orders.json
      9. Clear the cart
     10. Offer to export the receipt
    """
    cart = get_cart(username)

    if not cart:
        print("Your cart is empty. Add some products first!")
        return

    print("\n=== CHECKOUT ===")

    # ── Step 1-2: Validate stock and build order items ──
    order_items = []
    subtotal = 0.0

    for cart_item in cart:
        product = find_product(cart_item["product_id"])

        if not product:
            print(f"Product {cart_item['product_id']} no longer exists. Checkout cancelled.")
            return

        if cart_item["qty"] > product["stock"]:
            print(
                f"Not enough stock for '{product['name']}'. "
                f"You want {cart_item['qty']}, but only {product['stock']} available. "
                "Please update your cart."
            )
            return

        line_total = round(product["price"] * cart_item["qty"], 2)
        subtotal += line_total

        # Save all the details we need for the receipt
        order_items.append({
            "product_id": product["product_id"],
            "name":       product["name"],
            "qty":        cart_item["qty"],
            "unit_price": product["price"],
            "line_total": line_total,
        })

    subtotal = round(subtotal, 2)

    # ── Step 3: Apply promo code ──
    total_after_discount, discount_amount = apply_promo_code(subtotal)

    # ── Step 4: Calculate shipping ──
    shipping_cost, shipping_label = calculate_shipping(total_after_discount)
    grand_total = round(total_after_discount + shipping_cost, 2)

    # ── Step 5: Show order preview ──
    print(f"\n{'─' * 52}")
    print("  ORDER PREVIEW")
    print(f"{'─' * 52}")
    for item in order_items:
        print(f"  {item['name']:<30}  x{item['qty']}  ${item['line_total']:>8.2f}")
    print(f"{'─' * 52}")
    print(f"  Subtotal:              ${subtotal:>10.2f}")
    if discount_amount > 0:
        print(f"  Discount:             -${discount_amount:>10.2f}")
    print(f"  {shipping_label:<25}  ${shipping_cost:>10.2f}")
    print(f"  TOTAL:                 ${grand_total:>10.2f}")
    print(f"{'─' * 52}")

    # ── Step 6: Confirm ──
    confirm = input("\nConfirm order? (yes/no): ").strip().lower()
    if confirm not in ("yes", "y"):
        print("Order cancelled.")
        return

    # ── Step 7: Deduct stock ──
    for cart_item in cart:
        update_stock(cart_item["product_id"], -cart_item["qty"])

    # ── Step 8: Save order ──
    orders = load_all_orders()
    order_id = generate_order_id(orders)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    new_order = {
        "order_id":      order_id,
        "username":      username,
        "items":         order_items,
        "subtotal":      subtotal,
        "discount":      discount_amount,
        "shipping_cost": shipping_cost,
        "shipping_label": shipping_label,
        "total":         grand_total,
        "timestamp":     timestamp,
    }

    orders.append(new_order)
    save_all_orders(orders)

    # ── Step 9: Clear cart ──
    clear_cart(username)

    print(f"\nOrder {order_id} placed successfully! Thank you for shopping with us.")

    # ── Step 10: Offer receipt export ──
    export = input("Save receipt to a text file? (yes/no): ").strip().lower()
    if export in ("yes", "y"):
        export_receipt(new_order)


def view_order_history(username):
    """Display all past orders placed by the given user."""
    # Filter orders to only show this user's orders
    user_orders = [o for o in load_all_orders() if o["username"] == username]

    if not user_orders:
        print("\nYou haven't placed any orders yet.")
        return

    print(f"\n=== ORDER HISTORY for {username} ===")

    for order in user_orders:
        print(f"\n  Order: {order['order_id']}  |  Date: {order['timestamp']}  |  Total: ${order['total']:.2f}")
        for item in order["items"]:
            print(f"    • {item['name']:<30}  x{item['qty']}  ${item['line_total']:.2f}")
        if order.get("discount", 0) > 0:
            print(f"    Discount applied: -${order['discount']:.2f}")
        print(f"    {order.get('shipping_label', 'Shipping')}: ${order.get('shipping_cost', 0):.2f}")
        print(f"    Total paid: ${order['total']:.2f}")


def export_receipt(order):
    """
    Write the order receipt to a plain text file.
    The file is saved in the 'receipts/' folder as e.g. 'O0001.txt'.
    """
    os.makedirs(RECEIPTS_FOLDER, exist_ok=True)
    filename = os.path.join(RECEIPTS_FOLDER, f"{order['order_id']}.txt")

    lines = [
        "=" * 50,
        "         MINI-AMAZON RECEIPT",
        "=" * 50,
        f"  Order ID:    {order['order_id']}",
        f"  Customer:    {order['username']}",
        f"  Date:        {order['timestamp']}",
        "-" * 50,
    ]

    for item in order["items"]:
        lines.append(f"  {item['name']:<28}  x{item['qty']}  ${item['line_total']:>8.2f}")

    lines += [
        "-" * 50,
        f"  Subtotal:                    ${order['subtotal']:>10.2f}",
    ]

    if order.get("discount", 0) > 0:
        lines.append(f"  Discount:                   -${order['discount']:>10.2f}")

    lines += [
        f"  {order.get('shipping_label', 'Shipping'):<25}  ${order.get('shipping_cost', 0):>10.2f}",
        f"  TOTAL:                       ${order['total']:>10.2f}",
        "=" * 50,
        "       Thank you for your purchase!",
        "=" * 50,
    ]

    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Receipt saved to: {filename}")
