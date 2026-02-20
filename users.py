"""
users.py

This module handles everything related to user accounts:
  - Registering a new user
  - Logging in
  - Saving / loading users from users.json

Passwords are hashed using SHA-256 (a one-way encryption function)
so we never store plain-text passwords in the file.
"""

import hashlib
from storage import load_data, save_data

# The file where user accounts are stored
USERS_FILE = "users.json"


# ── Helper functions ──────────────────────────────────────────────────────────

def hash_password(plain_text_password):
    """
    Convert a plain-text password into a SHA-256 hash string.

    Hashing is one-way: you can't reverse it back to the original password.
    We compare hashes instead of comparing plain passwords.

    Example:
        hash_password("secret123")  ->  "abc123def456..."  (64-char hex string)
    """
    return hashlib.sha256(plain_text_password.encode()).hexdigest()


def get_all_users():
    """Load and return the list of all users from the file."""
    return load_data(USERS_FILE)


def save_all_users(users):
    """Save the updated list of users back to the file."""
    save_data(USERS_FILE, users)


def find_user(username):
    """
    Search for a user by username (case-insensitive).

    Returns the user dict if found, or None if not found.
    """
    for user in get_all_users():
        if user["username"].lower() == username.lower():
            return user
    return None


# ── Main features ─────────────────────────────────────────────────────────────

def register():
    """
    Interactive registration for a new user.

    Steps:
      1. Ask for a username — must be unique
      2. Ask for a password — at least 6 characters
      3. Ask to confirm the password
      4. Save the new user to users.json

    Returns True if registration was successful, False otherwise.
    """
    print("\n=== REGISTER ===")

    # Ask for username
    username = input("Choose a username: ").strip()
    if not username:
        print("Username cannot be empty.")
        return False

    # Check that username isn't already taken
    if find_user(username):
        print(f"Username '{username}' is already taken. Please choose another.")
        return False

    # Ask for password
    password = input("Choose a password (min. 6 characters): ").strip()
    if len(password) < 6:
        print("Password is too short. It must be at least 6 characters.")
        return False

    # Confirm password
    confirm = input("Confirm your password: ").strip()
    if password != confirm:
        print("Passwords do not match.")
        return False

    # Save the new user (password is stored as a hash, not plain text)
    users = get_all_users()
    users.append({
        "username": username,
        "password": hash_password(password)
    })
    save_all_users(users)

    print(f"Account created successfully! Welcome, {username}.")
    return True


def login():
    """
    Interactive login for an existing user.

    Asks for username and password, then checks if they match.

    Returns the username string if login is successful, or None if it fails.
    """
    print("\n=== LOGIN ===")

    username = input("Username: ").strip()
    password = input("Password: ").strip()

    user = find_user(username)

    # Check if user exists AND the password hash matches
    if user and user["password"] == hash_password(password):
        print(f"Welcome back, {user['username']}!")
        return user["username"]

    print("Incorrect username or password.")
    return None
