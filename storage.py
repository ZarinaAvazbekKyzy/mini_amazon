"""
storage.py

This module handles reading and writing data to JSON files.
We use JSON files to save data permanently (so it survives restarts).

All data files are stored in the 'data/' folder.
"""

import json
import os

# Path to the folder where all data files will be saved
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


def _ensure_data_folder_exists():
    """Create the 'data/' folder if it doesn't exist yet."""
    os.makedirs(DATA_DIR, exist_ok=True)


def load_data(filename):
    """
    Load data from a JSON file.

    Returns a list (or dict) with the stored data.
    If the file doesn't exist yet, returns an empty list [].

    Example:
        users = load_data("users.json")
    """
    _ensure_data_folder_exists()
    filepath = os.path.join(DATA_DIR, filename)

    # If the file doesn't exist, there's no data yet — return empty list
    if not os.path.exists(filepath):
        return []

    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(filename, data):
    """
    Save data to a JSON file.

    The file is created if it doesn't exist, or overwritten if it does.
    indent=2 makes the file human-readable (nicely formatted).

    Example:
        save_data("users.json", users_list)
    """
    _ensure_data_folder_exists()
    filepath = os.path.join(DATA_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
