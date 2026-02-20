"""
main.py

This is the entry point for the Mini-Amazon application.
Run this file to start the program:
    python main.py

The program has two main menus:
  1. Welcome menu  — shown before login (register / login / exit)
  2. Store menu    — shown after login  (browse, cart, checkout, etc.)
"""

import sys
import os

# Make sure Python can find the other files in this folder
sys.path.insert(0, os.path.dirname(__file__))

from users import register, login
from products import list_products, search_products, view_product_details, admin_menu
from cart import add_to_cart, remove_from_cart, view_cart
from orders import checkout, view_order_history


# ── Menu 1: Welcome screen ────────────────────────────────────────────────────

def welcome_menu():
    """
    Show the welcome screen before the user logs in.

    Returns the username string after a successful login,
    or None if the user chooses to exit.
    """
    while True:
        print("\n" + "=" * 50)
        print("         Welcome to MINI-AMAZON!")
        print("=" * 50)
        print("  1. Register")
        print("  2. Login")
        print("  3. Admin panel")
        print("  0. Exit")
        print("─" * 50)

        choice = input("Your choice: ").strip()

        if choice == "1":
            register()

        elif choice == "2":
            username = login()
            if username:
                return username  # Go to the store menu

        elif choice == "3":
            admin_menu()

        elif choice == "0":
            print("Goodbye!")
            return None  # Signal to exit the program

        else:
            print("Invalid choice. Please enter 0, 1, 2, or 3.")


# ── Menu 2: Store menu (after login) ──────────────────────────────────────────

def store_menu(username):
    """
    Show the main store menu for a logged-in user.

    The user stays in this menu until they choose to log out (option 0).
    """
    while True:
        print(f"\n{'=' * 50}")
        print(f"  STORE  |  Logged in as: {username}")
        print(f"{'=' * 50}")
        print("  1. Browse products")
        print("  2. Search products")
        print("  3. View product details")
        print("  4. Add item to cart")
        print("  5. Remove item from cart")
        print("  6. View cart")
        print("  7. Checkout")
        print("  8. Order history")
        print("  0. Logout")
        print("─" * 50)

        choice = input("Your choice: ").strip()

        if choice == "1":
            list_products()
        elif choice == "2":
            search_products()
        elif choice == "3":
            view_product_details()
        elif choice == "4":
            add_to_cart(username)
        elif choice == "5":
            remove_from_cart(username)
        elif choice == "6":
            view_cart(username)
        elif choice == "7":
            checkout(username)
        elif choice == "8":
            view_order_history(username)
        elif choice == "0":
            print(f"Logged out. See you next time, {username}!")
            break  # Return to the welcome menu
        else:
            print("Invalid choice. Please enter a number from 0 to 8.")


# ── Program entry point ───────────────────────────────────────────────────────

def main():
    """
    The main loop of the application.

    Keeps cycling through: welcome screen -> store menu -> welcome screen...
    until the user chooses to exit from the welcome screen.
    """
    print("\nStarting Mini-Amazon...")

    while True:
        username = welcome_menu()

        if username is None:
            # User chose to exit from the welcome screen
            break

        # User is now logged in — show the store
        store_menu(username)

    print("Program closed.")


# This block only runs when you execute main.py directly
# (not when it's imported by another file like tests.py)
if __name__ == "__main__":
    main()
