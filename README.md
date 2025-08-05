# 📦 Inventory Management System (Python + SQLite)

A command-line Inventory Management System written in Python using **SQLite** to persist data. It supports **role-based access** (admin, seller, buyer) and includes features such as **user management**, **stock alerts**, **purchase logging**, and more.

---

## 🚀 Features

### 👥 User Roles
- **Admin Seller** (`admin`):
  - Can manage sellers and buyers.
  - Can perform all seller tasks.
- **Seller**:
  - Add, update, and delete items.
  - View full inventory.
  - See full action history.
- **Buyer**:
  - View items.
  - Buy products.
  - View personal purchase history.

### 🧠 Functional Highlights
- **SQLite** database integration.
- **Login system** with role-based access.
- **Password-protected access** using `getpass`.
- **Stock alert system** for items with quantity ≤ 5.
- **Action history logs** with timestamp and user role.
- Automatically creates database and admin user on first run.

---

## ⚠️ Stock Alert System

Items with quantity **≤ 5** will be flagged with a **“⚠️ LOW STOCK!”** alert in the inventory display.

 

