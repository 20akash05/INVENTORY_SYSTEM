import sqlite3
from getpass import getpass
from datetime import datetime

DB_NAME = "inventory.db"
current_user = None
LOW_STOCK_THRESHOLD = 5

# ------------------ DB Setup ------------------ #
def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()

        # Users Table
        c.execute('''CREATE TABLE IF NOT EXISTS users (
                        username TEXT PRIMARY KEY,
                        password TEXT NOT NULL,
                        role TEXT NOT NULL CHECK(role IN ('seller', 'buyer'))
                    )''')

        # Inventory Table
        c.execute('''CREATE TABLE IF NOT EXISTS inventory (
                        item_id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        quantity INTEGER NOT NULL,
                        price REAL NOT NULL
                    )''')

        # History Log Table
        c.execute('''CREATE TABLE IF NOT EXISTS history (
                        time TEXT,
                        action TEXT
                    )''')

        # Create default admin if not exists
        c.execute("SELECT * FROM users WHERE username='admin'")
        if not c.fetchone():
            c.execute("INSERT INTO users VALUES (?, ?, ?)", ('admin', 'admin123', 'seller'))
        conn.commit()


# ------------------ Utility Functions ------------------ #
def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log_action(message):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("INSERT INTO history VALUES (?, ?)", (timestamp(), message))


def display_inventory():
    with sqlite3.connect(DB_NAME) as conn:
        items = conn.execute("SELECT * FROM inventory").fetchall()
        print("\n--- Inventory ---")
        if not items:
            print("📦 No items in inventory.")
        for item_id, name, qty, price in items:
            alert = "⚠️ LOW STOCK!" if qty <= LOW_STOCK_THRESHOLD else ""
            print(f"{item_id} | {name} | Qty: {qty} | ₹{price} {alert}")


def view_history(role=None):
    with sqlite3.connect(DB_NAME) as conn:
        logs = conn.execute("SELECT * FROM history").fetchall()
        print("\n--- Action History ---")
        if role:
            logs = [log for log in logs if f"{role.capitalize()} '{current_user}'" in log[1]]
        if not logs:
            print("🕘 No actions yet.")
        for time, action in logs:
            print(f"{time} | {action}")


def view_all_users():
    with sqlite3.connect(DB_NAME) as conn:
        sellers = conn.execute("SELECT username FROM users WHERE role='seller'").fetchall()
        buyers = conn.execute("SELECT username FROM users WHERE role='buyer'").fetchall()
        print("\n--- Registered Users ---")
        print("Sellers:", ', '.join([s[0] for s in sellers]))
        print("Buyers:", ', '.join([b[0] for b in buyers]))


# ------------------ User Management ------------------ #
def add_user():
    print("\n--- Add New User ---")
    role = input("Enter role (seller/buyer): ").strip().lower()
    if role not in ("seller", "buyer"):
        print("❌ Invalid role.")
        return
    username = input("Enter new username: ")
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        if c.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone():
            print("❌ User already exists.")
            return
        password = getpass("Enter password: ")
        c.execute("INSERT INTO users VALUES (?, ?, ?)", (username, password, role))
        conn.commit()
        log_action(f"Admin '{current_user}' added new {role} '{username}'")
        print("✅ User added successfully!")


def remove_user():
    print("\n--- Remove User ---")
    role = input("Enter role (seller/buyer): ").strip().lower()
    username = input("Enter username to remove: ")

    if username == "admin":
        print("❌ Cannot remove admin.")
        return

    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        if c.execute("SELECT * FROM users WHERE username=? AND role=?", (username, role)).fetchone():
            c.execute("DELETE FROM users WHERE username=?", (username,))
            conn.commit()
            log_action(f"Admin '{current_user}' removed {role} '{username}'")
            print("✅ User removed.")
        else:
            print("❌ User not found.")


# ------------------ Login System ------------------ #
def login(role):
    global current_user
    print(f"\n--- {role.capitalize()} Login ---")
    username = input("Username: ")
    password = getpass("Password: ")

    with sqlite3.connect(DB_NAME) as conn:
        user = conn.execute("SELECT * FROM users WHERE username=? AND password=? AND role=?", 
                            (username, password, role)).fetchone()
        if user:
            current_user = username
            print(f"\n✅ {role.capitalize()} Login Successful!\n")
            return True
        else:
            print("❌ Invalid credentials.\n")
            return False


# ------------------ Seller Functions ------------------ #
def add_item():
    item_id = input("Enter item ID: ")
    name = input("Enter item name: ")
    qty = int(input("Enter quantity: "))
    price = float(input("Enter price: ₹"))

    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("INSERT OR REPLACE INTO inventory VALUES (?, ?, ?, ?)", (item_id, name, qty, price))
        conn.commit()
        log_action(f"Seller '{current_user}' added item '{name}' (ID: {item_id}) Qty={qty}, Price=₹{price}")
        print("✅ Item added.")


def update_item():
    item_id = input("Enter item ID to update: ")
    with sqlite3.connect(DB_NAME) as conn:
        item = conn.execute("SELECT * FROM inventory WHERE item_id=?", (item_id,)).fetchone()
        if item:
            qty = int(input("Enter new quantity: "))
            price = float(input("Enter new price: ₹"))
            conn.execute("UPDATE inventory SET quantity=?, price=? WHERE item_id=?", (qty, price, item_id))
            conn.commit()
            log_action(f"Seller '{current_user}' updated item '{item[1]}' (ID: {item_id}) Qty={qty}, Price=₹{price}")
            print("✅ Item updated.")
        else:
            print("❌ Item not found.")


def delete_item():
    item_id = input("Enter item ID to delete: ")
    with sqlite3.connect(DB_NAME) as conn:
        item = conn.execute("SELECT name FROM inventory WHERE item_id=?", (item_id,)).fetchone()
        if item:
            conn.execute("DELETE FROM inventory WHERE item_id=?", (item_id,))
            conn.commit()
            log_action(f"Seller '{current_user}' deleted item '{item[0]}' (ID: {item_id})")
            print("✅ Item deleted.")
        else:
            print("❌ Item not found.")


def seller_menu():
    while True:
        print("\n--- Seller Menu ---")
        print("1. Add Item")
        print("2. Update Item")
        print("3. Delete Item")
        print("4. View Inventory")
        print("5. View History")
        if current_user == "admin":
            print("6. Add User")
            print("7. Remove User")
            print("8. View All Users")
            print("9. Logout")
        else:
            print("6. Logout")

        choice = input("Choose option: ")
        if choice == '1':
            add_item()
        elif choice == '2':
            update_item()
        elif choice == '3':
            delete_item()
        elif choice == '4':
            display_inventory()
        elif choice == '5':
            view_history()
        elif choice == '6' and current_user == "admin":
            add_user()
        elif choice == '7' and current_user == "admin":
            remove_user()
        elif choice == '8' and current_user == "admin":
            view_all_users()
        elif (choice == '6' and current_user != "admin") or (choice == '9' and current_user == "admin"):
            break
        else:
            print("❌ Invalid choice.")


# ------------------ Buyer Functions ------------------ #
def buy_item():
    item_id = input("Enter item ID to buy: ")
    qty = int(input("Enter quantity to buy: "))

    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        item = c.execute("SELECT * FROM inventory WHERE item_id=?", (item_id,)).fetchone()
        if item:
            if item[2] >= qty:
                total = qty * item[3]
                c.execute("UPDATE inventory SET quantity = quantity - ? WHERE item_id=?", (qty, item_id))
                conn.commit()
                log_action(f"Buyer '{current_user}' bought {qty} x '{item[1]}' (ID: {item_id}) for ₹{total}")
                print(f"✅ Purchase successful! Total = ₹{total}")
            else:
                print("❌ Not enough stock.")
        else:
            print("❌ Item not found.")


def buyer_menu():
    while True:
        print("\n--- Buyer Menu ---")
        print("1. View Items")
        print("2. Buy Item")
        print("3. View My Purchase History")
        print("4. Logout")

        choice = input("Choose option: ")

        if choice == '1':
            display_inventory()
        elif choice == '2':
            buy_item()
        elif choice == '3':
            view_history(role="buyer")
        elif choice == '4':
            break
        else:
            print("❌ Invalid choice.")


# ------------------ Main ------------------ #
def main():
    init_db()
    while True:
        print("\n====== Inventory System ======")
        print("1. Seller Login")
        print("2. Buyer Login")
        print("3. Exit")

        choice = input("Enter choice: ")

        if choice == '1':
            if login("seller"):
                seller_menu()
        elif choice == '2':
            if login("buyer"):
                buyer_menu()
        elif choice == '3':
            print("👋 Exiting. Thank you!")
            break
        else:
            print("❌ Invalid choice.")


# ------------------ Run ------------------ #
main()
