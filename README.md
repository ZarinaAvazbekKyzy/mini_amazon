# Mini-Amazon — Console E-Commerce System

## How to Run

type in terminal:

python main.py

---

## Features

### User Accounts

- Register with a unique username and password (min. 6 characters)
- Login with username and password
- **Passwords are hashed with SHA-256** — never stored as plain text ✓ _(bonus)_

### Product Catalog

- Browse all products in a formatted table
- Search by keyword (case-insensitive)
- View detailed info for a single product
- Stock validation — can't add more than available

### Shopping Cart

- Add products with quantity
- Remove a product completely or reduce its quantity
- View cart with subtotals and total price
- Cart is saved per user in `carts.json`

### Checkout

- Re-validates stock before placing order
- **Promo codes** ✓ _(bonus)_: `SAVE10` (10% off), `WELCOME` (5% off), `SUPER20` (20% off)
- **Shipping cost calculation** ✓ _(bonus)_:
  - Order ≥ $500 → Free shipping
  - Order ≥ $200 → $9.99 standard
  - Order < $200 → $19.99 express
- Order preview before confirming
- Deducts stock after confirmed purchase
- Saves order to `orders.json` with ID, timestamp, items, and total
- Clears cart after checkout
- **Receipt export to `.txt` file** ✓ _(bonus)_

### Admin Panel ✓ _(bonus)_

- Access from the welcome screen (password: `admin123`)
- Add new products
- Update price or stock of existing products

---

## How Data is Stored

All data is stored as JSON in the `data/` folder:

| File            | Contents                                   |
| --------------- | ------------------------------------------ |
| `users.json`    | List of users (username + hashed password) |
| `products.json` | Product catalog                            |
| `carts.json`    | All users' carts as a dictionary           |
| `orders.json`   | All placed orders                          |

## Bonus Features Implemented

- [x] Password hashing with `hashlib` (SHA-256)
- [x] Admin panel (add/update products)
- [x] Promo codes with discount
- [x] Shipping cost calculation
- [x] Receipt export to text file

---

## Known Limitations

- Admin password is hardcoded in `products.py` (`admin123`)
