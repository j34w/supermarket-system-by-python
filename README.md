# 🛒 Dictionary Store CLI (Python)

A clean, interactive command-line e-commerce store agent built in Python using dictionary-driven state management, command dispatching, and inventory tracking (configured with `IQD` currency).

## ✨ Features
- **Dictionary-Driven Architecture:** Uses Python dictionaries (`dict`) for O(1) product lookups, shopping cart management, and command routing (`Callable` dispatch table).
- **Inventory & Cart Validation:** Prevents over-ordering beyond available stock and automatically deducts stock upon checkout.
- **Order & Sales Tracking:** Records timestamped invoices and tracks cumulative revenue and order count.
- **Zero External Dependencies:** Built purely with the Python 3.10+ standard library (`sys`, `datetime`, `typing`).

## 📁 Project Structure
```text
Dictionary-Store-CLI/
├── store_agent.py
├── .gitignore
└── README.md
```

## 🚀 How to Run

Make sure you have **Python 3.10 or higher** installed.

```bash
# Clone the repository
git clone https://github.com/j34w/Dictionary-Store-CLI.git
cd Dictionary-Store-CLI

# Run the application
python store_agent.py
```

## 💻 Available Commands

| Command | Description | Example |
| :--- | :--- | :--- |
| `items` | List all catalog products, prices, and available stock | `items` |
| `add <id> [qty]` | Add a product to the shopping cart | `add 1 2` |
| `remove <id>` | Remove a product from the shopping cart | `remove 1` |
| `cart` | View current cart items and total cost | `cart` |
| `checkout` | Complete purchase, generate invoice, and update stock | `checkout` |
| `sales` | View completed orders count and total sales | `sales` |
| `help` | Display the help menu | `help` |
| `exit` | Exit the store CLI | `exit` |
