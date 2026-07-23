import sqlite3
import os
import shutil
from datetime import datetime


DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "warehouse.db")
BACKUP_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Backups")
EXPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "exports")

CURRENT_SYSTEM_ID = 1


def set_current_system(system_id):
    global CURRENT_SYSTEM_ID
    CURRENT_SYSTEM_ID = system_id


def get_current_system():
    return CURRENT_SYSTEM_ID


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    os.makedirs(EXPORTS_DIR, exist_ok=True)
    conn = get_connection()
    c = conn.cursor()

    c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'موظف'
        );

        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            name TEXT NOT NULL,
            phone TEXT,
            address TEXT,
            balance REAL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            name TEXT NOT NULL,
            phone TEXT,
            address TEXT,
            balance REAL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            name TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            code TEXT,
            name TEXT NOT NULL,
            category_id INTEGER,
            unit TEXT DEFAULT 'قطعة',
            quantity REAL DEFAULT 0,
            min_quantity REAL DEFAULT 0,
            cost_price REAL DEFAULT 0,
            sell_price REAL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        );

        CREATE TABLE IF NOT EXISTS sales_invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            invoice_number TEXT NOT NULL,
            customer_id INTEGER,
            customer_name TEXT,
            date TEXT NOT NULL,
            total REAL DEFAULT 0,
            discount REAL DEFAULT 0,
            final_total REAL DEFAULT 0,
            paid REAL DEFAULT 0,
            remaining REAL DEFAULT 0,
            notes TEXT,
            user_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES customers(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS sales_invoice_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER NOT NULL,
            product_id INTEGER,
            product_name TEXT,
            quantity REAL DEFAULT 0,
            unit TEXT,
            price REAL DEFAULT 0,
            total REAL DEFAULT 0,
            FOREIGN KEY (invoice_id) REFERENCES sales_invoices(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS purchase_invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            invoice_number TEXT NOT NULL,
            supplier_id INTEGER,
            supplier_name TEXT,
            date TEXT NOT NULL,
            total REAL DEFAULT 0,
            paid REAL DEFAULT 0,
            remaining REAL DEFAULT 0,
            notes TEXT,
            user_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS purchase_invoice_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER NOT NULL,
            product_id INTEGER,
            product_name TEXT,
            quantity REAL DEFAULT 0,
            unit TEXT,
            price REAL DEFAULT 0,
            total REAL DEFAULT 0,
            FOREIGN KEY (invoice_id) REFERENCES purchase_invoices(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS expense_categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            name TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            category_id INTEGER,
            category_name TEXT,
            description TEXT,
            amount REAL DEFAULT 0,
            date TEXT NOT NULL,
            user_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES expense_categories(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            name TEXT NOT NULL,
            position TEXT,
            salary REAL DEFAULT 0,
            phone TEXT,
            hire_date TEXT,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS salary_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            employee_id INTEGER NOT NULL,
            amount REAL DEFAULT 0,
            month INTEGER,
            year INTEGER,
            payment_date TEXT NOT NULL,
            notes TEXT,
            user_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (employee_id) REFERENCES employees(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS treasury (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            type TEXT NOT NULL,
            description TEXT,
            amount REAL DEFAULT 0,
            date TEXT NOT NULL,
            reference_id INTEGER,
            reference_type TEXT,
            user_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS checks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            invoice_id INTEGER,
            customer_name TEXT,
            amount REAL DEFAULT 0,
            bank_info TEXT,
            issue_date TEXT,
            due_date TEXT,
            is_cashed INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS price_offers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            offer_number TEXT NOT NULL,
            customer_name TEXT,
            date TEXT NOT NULL,
            total REAL DEFAULT 0,
            notes TEXT,
            user_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS price_offer_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            offer_id INTEGER NOT NULL,
            product_name TEXT,
            quantity REAL DEFAULT 0,
            unit TEXT,
            price REAL DEFAULT 0,
            total REAL DEFAULT 0,
            FOREIGN KEY (offer_id) REFERENCES price_offers(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS customer_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            customer_id INTEGER,
            customer_name TEXT,
            invoice_id INTEGER,
            amount REAL DEFAULT 0,
            date TEXT NOT NULL,
            notes TEXT,
            user_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS supplier_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            supplier_id INTEGER,
            supplier_name TEXT,
            invoice_id INTEGER,
            amount REAL DEFAULT 0,
            date TEXT NOT NULL,
            notes TEXT,
            user_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            employee_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            status TEXT DEFAULT 'حاضر',
            check_in TEXT,
            check_out TEXT,
            notes TEXT,
            user_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (employee_id) REFERENCES employees(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS employee_advances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            employee_id INTEGER NOT NULL,
            amount REAL DEFAULT 0,
            paid REAL DEFAULT 0,
            remaining REAL DEFAULT 0,
            reason TEXT,
            notes TEXT,
            date TEXT NOT NULL,
            user_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (employee_id) REFERENCES employees(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS advance_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            system_id INTEGER NOT NULL DEFAULT 1,
            advance_id INTEGER NOT NULL,
            amount REAL DEFAULT 0,
            date TEXT NOT NULL,
            notes TEXT,
            user_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (advance_id) REFERENCES employee_advances(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
    """)

    tables_to_migrate = [
        "customers", "suppliers", "categories", "products",
        "sales_invoices", "purchase_invoices", "expense_categories",
        "expenses", "employees", "salary_payments", "treasury",
        "checks", "price_offers", "customer_payments", "supplier_payments",
        "attendance", "employee_advances", "advance_payments"
    ]
    for table in tables_to_migrate:
        try:
            c.execute(f"ALTER TABLE {table} ADD COLUMN system_id INTEGER DEFAULT 1")
        except sqlite3.OperationalError:
            pass

    for table in tables_to_migrate:
        try:
            c.execute(f"CREATE INDEX IF NOT EXISTS idx_{table}_system ON {table}(system_id)")
        except sqlite3.OperationalError:
            pass

    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                  ("admin", "admin123", "مدير"))

    for sys_id in range(1, 5):
        c.execute("SELECT COUNT(*) FROM expense_categories WHERE system_id=?", (sys_id,))
        if c.fetchone()[0] == 0:
            cats = ["إيجار", "كهرباء", "مياه", "صيانة", "مواصلات", "رواتب", "أخرى"]
            for cat in cats:
                c.execute("INSERT INTO expense_categories (system_id, name) VALUES (?, ?)", (sys_id, cat))

    conn.commit()
    conn.close()


# ─── Users ────────────────────────────────────────────────────────────────────

def get_all_users():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM users ORDER BY id").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_user(username, password, role):
    conn = get_connection()
    try:
        conn.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                     (username, password, role))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def delete_user(user_id):
    conn = get_connection()
    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()


def authenticate_user(username, password):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE username = ? AND password = ?",
                       (username, password)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_admin_password():
    conn = get_connection()
    row = conn.execute("SELECT password FROM users WHERE role = 'مدير' LIMIT 1").fetchone()
    conn.close()
    return row["password"] if row else None


# ─── Customers ────────────────────────────────────────────────────────────────

def get_all_customers():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM customers WHERE system_id=? ORDER BY name",
                        (CURRENT_SYSTEM_ID,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_customer(name, phone="", address=""):
    conn = get_connection()
    conn.execute("INSERT INTO customers (system_id, name, phone, address) VALUES (?, ?, ?, ?)",
                 (CURRENT_SYSTEM_ID, name, phone, address))
    conn.commit()
    conn.close()


def update_customer(cid, name, phone, address):
    conn = get_connection()
    conn.execute("UPDATE customers SET name=?, phone=?, address=? WHERE id=? AND system_id=?",
                 (name, phone, address, cid, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


def delete_customer(cid):
    conn = get_connection()
    conn.execute("DELETE FROM customers WHERE id=? AND system_id=?", (cid, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


def update_customer_balance(cid, delta):
    conn = get_connection()
    conn.execute("UPDATE customers SET balance = balance + ? WHERE id = ? AND system_id=?",
                 (delta, cid, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


# ── Suppliers ────────────────────────────────────────────────────────────────

def get_all_suppliers():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM suppliers WHERE system_id=? ORDER BY name",
                        (CURRENT_SYSTEM_ID,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_supplier(name, phone="", address=""):
    conn = get_connection()
    conn.execute("INSERT INTO suppliers (system_id, name, phone, address) VALUES (?, ?, ?, ?)",
                 (CURRENT_SYSTEM_ID, name, phone, address))
    conn.commit()
    conn.close()


def update_supplier(sid, name, phone, address):
    conn = get_connection()
    conn.execute("UPDATE suppliers SET name=?, phone=?, address=? WHERE id=? AND system_id=?",
                 (name, phone, address, sid, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


def delete_supplier(sid):
    conn = get_connection()
    conn.execute("DELETE FROM suppliers WHERE id=? AND system_id=?", (sid, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


def update_supplier_balance(sid, delta):
    conn = get_connection()
    conn.execute("UPDATE suppliers SET balance = balance + ? WHERE id = ? AND system_id=?",
                 (delta, sid, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


# ── Products ─────────────────────────────────────────────────────────────────

def get_all_products():
    conn = get_connection()
    rows = conn.execute("""
        SELECT p.*, c.name as category_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.system_id=?
        ORDER BY p.name
    """, (CURRENT_SYSTEM_ID,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_low_stock_products():
    conn = get_connection()
    rows = conn.execute("""
        SELECT * FROM products
        WHERE system_id=? AND quantity <= min_quantity AND min_quantity > 0
        ORDER BY name
    """, (CURRENT_SYSTEM_ID,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_product(code, name, category_id, unit, quantity, min_quantity, cost_price, sell_price):
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO products (system_id, code, name, category_id, unit, quantity, min_quantity, cost_price, sell_price)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (CURRENT_SYSTEM_ID, code, name, category_id, unit, quantity, min_quantity, cost_price, sell_price))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def update_product(pid, code, name, category_id, unit, quantity, min_quantity, cost_price, sell_price):
    conn = get_connection()
    conn.execute("""
        UPDATE products SET code=?, name=?, category_id=?, unit=?, quantity=?,
        min_quantity=?, cost_price=?, sell_price=?
        WHERE id=? AND system_id=?
    """, (code, name, category_id, unit, quantity, min_quantity, cost_price, sell_price, pid, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


def delete_product(pid):
    conn = get_connection()
    conn.execute("DELETE FROM products WHERE id=? AND system_id=?", (pid, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


def update_product_quantity(pid, delta):
    conn = get_connection()
    conn.execute("UPDATE products SET quantity = quantity + ? WHERE id = ? AND system_id=?",
                 (delta, pid, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


def get_categories():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM categories WHERE system_id=? ORDER BY name",
                        (CURRENT_SYSTEM_ID,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_category(name):
    conn = get_connection()
    try:
        conn.execute("INSERT INTO categories (system_id, name) VALUES (?, ?)",
                     (CURRENT_SYSTEM_ID, name))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


# ─── Sales Invoices ───────────────────────────────────────────────────────────

def get_next_invoice_number(prefix="INV"):
    conn = get_connection()
    row = conn.execute("SELECT COUNT(*) as cnt FROM sales_invoices WHERE system_id=?",
                       (CURRENT_SYSTEM_ID,)).fetchone()
    conn.close()
    num = row["cnt"] + 1
    return f"{prefix}-{num:04d}"


def get_all_sales_invoices(date_from=None, date_to=None, customer_id=None):
    conn = get_connection()
    query = "SELECT * FROM sales_invoices WHERE system_id=?"
    params = [CURRENT_SYSTEM_ID]
    if date_from:
        query += " AND date >= ?"
        params.append(date_from)
    if date_to:
        query += " AND date <= ?"
        params.append(date_to)
    if customer_id:
        query += " AND customer_id = ?"
        params.append(customer_id)
    query += " ORDER BY created_at DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_invoice_items(invoice_id):
    conn = get_connection()
    rows = conn.execute("SELECT * FROM sales_invoice_items WHERE invoice_id = ?", (invoice_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_sales_invoice(invoice_number, customer_id, customer_name, date, items,
                       total, discount, final_total, paid, remaining, notes, user_id):
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO sales_invoices
            (system_id, invoice_number, customer_id, customer_name, date, total, discount, final_total, paid, remaining, notes, user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (CURRENT_SYSTEM_ID, invoice_number, customer_id, customer_name, date, total, discount,
              final_total, paid, remaining, notes, user_id))
        inv_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]

        for item in items:
            conn.execute("""
                INSERT INTO sales_invoice_items
                (invoice_id, product_id, product_name, quantity, unit, price, total)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (inv_id, item["product_id"], item["product_name"],
                  item["quantity"], item["unit"], item["price"], item["total"]))
            if item.get("product_id"):
                conn.execute("UPDATE products SET quantity = quantity - ? WHERE id = ? AND system_id=?",
                             (item["quantity"], item["product_id"], CURRENT_SYSTEM_ID))

        if customer_id and remaining > 0:
            conn.execute("UPDATE customers SET balance = balance + ? WHERE id = ? AND system_id=?",
                         (remaining, customer_id, CURRENT_SYSTEM_ID))

        if paid > 0:
            conn.execute("""
                INSERT INTO treasury (system_id, type, description, amount, date, reference_id, reference_type, user_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (CURRENT_SYSTEM_ID, "وارد", f"دفعة فاتورة مبيعات {invoice_number}", paid, date,
                  inv_id, "sales", user_id))

        conn.commit()
        return inv_id
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def delete_sales_invoice(invoice_id):
    conn = get_connection()
    items = conn.execute("SELECT * FROM sales_invoice_items WHERE invoice_id=?", (invoice_id,)).fetchall()
    for item in items:
        if item["product_id"]:
            conn.execute("UPDATE products SET quantity = quantity + ? WHERE id = ? AND system_id=?",
                         (item["quantity"], item["product_id"], CURRENT_SYSTEM_ID))
    inv = conn.execute("SELECT * FROM sales_invoices WHERE id=? AND system_id=?",
                       (invoice_id, CURRENT_SYSTEM_ID)).fetchone()
    if inv and inv["customer_id"] and inv["remaining"] > 0:
        conn.execute("UPDATE customers SET balance = balance - ? WHERE id = ? AND system_id=?",
                     (inv["remaining"], inv["customer_id"], CURRENT_SYSTEM_ID))
    conn.execute("DELETE FROM sales_invoices WHERE id=? AND system_id=?", (invoice_id, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


def collect_sales_payment(invoice_id, amount, date, user_id):
    conn = get_connection()
    inv = conn.execute("SELECT * FROM sales_invoices WHERE id=? AND system_id=?",
                       (invoice_id, CURRENT_SYSTEM_ID)).fetchone()
    if inv:
        new_paid = inv["paid"] + amount
        new_remaining = inv["final_total"] - new_paid
        conn.execute("UPDATE sales_invoices SET paid=?, remaining=? WHERE id=?",
                     (new_paid, new_remaining, invoice_id))
        if inv["customer_id"]:
            conn.execute("UPDATE customers SET balance = balance - ? WHERE id=? AND system_id=?",
                         (amount, inv["customer_id"], CURRENT_SYSTEM_ID))
        conn.execute("""
            INSERT INTO treasury (system_id, type, description, amount, date, reference_id, reference_type, user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (CURRENT_SYSTEM_ID, "وارد", f"تحصيل فاتورة {inv['invoice_number']}", amount, date,
              invoice_id, "sales", user_id))
    conn.commit()
    conn.close()


# ─── Purchase Invoices ───────────────────────────────────────────────────────

def get_next_purchase_number():
    conn = get_connection()
    row = conn.execute("SELECT COUNT(*) as cnt FROM purchase_invoices WHERE system_id=?",
                       (CURRENT_SYSTEM_ID,)).fetchone()
    conn.close()
    num = row["cnt"] + 1
    return f"PUR-{num:04d}"


def get_all_purchase_invoices(date_from=None, date_to=None, supplier_id=None):
    conn = get_connection()
    query = "SELECT * FROM purchase_invoices WHERE system_id=?"
    params = [CURRENT_SYSTEM_ID]
    if date_from:
        query += " AND date >= ?"
        params.append(date_from)
    if date_to:
        query += " AND date <= ?"
        params.append(date_to)
    if supplier_id:
        query += " AND supplier_id = ?"
        params.append(supplier_id)
    query += " ORDER BY created_at DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_purchase_items(invoice_id):
    conn = get_connection()
    rows = conn.execute("SELECT * FROM purchase_invoice_items WHERE invoice_id=?", (invoice_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_purchase_invoice(invoice_number, supplier_id, supplier_name, date, items,
                          total, paid, remaining, notes, user_id):
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO purchase_invoices
            (system_id, invoice_number, supplier_id, supplier_name, date, total, paid, remaining, notes, user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (CURRENT_SYSTEM_ID, invoice_number, supplier_id, supplier_name, date, total, paid, remaining, notes, user_id))
        inv_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]

        for item in items:
            conn.execute("""
                INSERT INTO purchase_invoice_items
                (invoice_id, product_id, product_name, quantity, unit, price, total)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (inv_id, item["product_id"], item["product_name"],
                  item["quantity"], item["unit"], item["price"], item["total"]))
            if item.get("product_id"):
                conn.execute("UPDATE products SET quantity = quantity + ? WHERE id = ? AND system_id=?",
                             (item["quantity"], item["product_id"], CURRENT_SYSTEM_ID))

        if supplier_id and remaining > 0:
            conn.execute("UPDATE suppliers SET balance = balance + ? WHERE id=? AND system_id=?",
                         (remaining, supplier_id, CURRENT_SYSTEM_ID))

        if paid > 0:
            conn.execute("""
                INSERT INTO treasury (system_id, type, description, amount, date, reference_id, reference_type, user_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (CURRENT_SYSTEM_ID, "صادر", f"دفع فاتورة مشتريات {invoice_number}", paid, date,
                  inv_id, "purchase", user_id))

        conn.commit()
        return inv_id
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def delete_purchase_invoice(invoice_id):
    conn = get_connection()
    items = conn.execute("SELECT * FROM purchase_invoice_items WHERE invoice_id=?", (invoice_id,)).fetchall()
    for item in items:
        if item["product_id"]:
            conn.execute("UPDATE products SET quantity = quantity - ? WHERE id=? AND system_id=?",
                         (item["quantity"], item["product_id"], CURRENT_SYSTEM_ID))
    inv = conn.execute("SELECT * FROM purchase_invoices WHERE id=? AND system_id=?",
                       (invoice_id, CURRENT_SYSTEM_ID)).fetchone()
    if inv and inv["supplier_id"] and inv["remaining"] > 0:
        conn.execute("UPDATE suppliers SET balance = balance - ? WHERE id=? AND system_id=?",
                     (inv["remaining"], inv["supplier_id"], CURRENT_SYSTEM_ID))
    conn.execute("DELETE FROM purchase_invoices WHERE id=? AND system_id=?", (invoice_id, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


def pay_supplier(invoice_id, amount, date, user_id):
    conn = get_connection()
    inv = conn.execute("SELECT * FROM purchase_invoices WHERE id=? AND system_id=?",
                       (invoice_id, CURRENT_SYSTEM_ID)).fetchone()
    if inv:
        new_paid = inv["paid"] + amount
        new_remaining = inv["total"] - new_paid
        conn.execute("UPDATE purchase_invoices SET paid=?, remaining=? WHERE id=?",
                     (new_paid, new_remaining, invoice_id))
        if inv["supplier_id"]:
            conn.execute("UPDATE suppliers SET balance = balance - ? WHERE id=? AND system_id=?",
                         (amount, inv["supplier_id"], CURRENT_SYSTEM_ID))
        conn.execute("""
            INSERT INTO treasury (system_id, type, description, amount, date, reference_id, reference_type, user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (CURRENT_SYSTEM_ID, "صادر", f"دفع للمورد - فاتورة {inv['invoice_number']}", amount, date,
              invoice_id, "purchase", user_id))
    conn.commit()
    conn.close()


# ─── Expenses ─────────────────────────────────────────────────────────────────

def get_all_expenses(date_from=None, date_to=None):
    conn = get_connection()
    query = "SELECT * FROM expenses WHERE system_id=?"
    params = [CURRENT_SYSTEM_ID]
    if date_from:
        query += " AND date >= ?"
        params.append(date_from)
    if date_to:
        query += " AND date <= ?"
        params.append(date_to)
    query += " ORDER BY date DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_expense(category_id, category_name, description, amount, date, user_id):
    conn = get_connection()
    conn.execute("""
        INSERT INTO expenses (system_id, category_id, category_name, description, amount, date, user_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (CURRENT_SYSTEM_ID, category_id, category_name, description, amount, date, user_id))
    conn.execute("""
        INSERT INTO treasury (system_id, type, description, amount, date, reference_type, user_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (CURRENT_SYSTEM_ID, "صادر", f"مصروف: {category_name} - {description}", amount, date, "expense", user_id))
    conn.commit()
    conn.close()


def delete_expense(eid):
    conn = get_connection()
    conn.execute("DELETE FROM expenses WHERE id=? AND system_id=?", (eid, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


def get_expense_categories():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM expense_categories WHERE system_id=? ORDER BY name",
                        (CURRENT_SYSTEM_ID,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── Employees ────────────────────────────────────────────────────────────────

def get_all_employees():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM employees WHERE system_id=? ORDER BY name",
                        (CURRENT_SYSTEM_ID,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_employee(name, position, salary, phone, hire_date, notes=""):
    conn = get_connection()
    conn.execute("""
        INSERT INTO employees (system_id, name, position, salary, phone, hire_date, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (CURRENT_SYSTEM_ID, name, position, salary, phone, hire_date, notes))
    conn.commit()
    conn.close()


def update_employee(eid, name, position, salary, phone, hire_date, notes):
    conn = get_connection()
    conn.execute("""
        UPDATE employees SET name=?, position=?, salary=?, phone=?, hire_date=?, notes=?
        WHERE id=? AND system_id=?
    """, (name, position, salary, phone, hire_date, notes, eid, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


def delete_employee(eid):
    conn = get_connection()
    conn.execute("DELETE FROM employees WHERE id=? AND system_id=?", (eid, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


def add_salary_payment(employee_id, amount, month, year, payment_date, notes, user_id):
    conn = get_connection()
    conn.execute("""
        INSERT INTO salary_payments (system_id, employee_id, amount, month, year, payment_date, notes, user_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (CURRENT_SYSTEM_ID, employee_id, amount, month, year, payment_date, notes, user_id))
    emp = conn.execute("SELECT name FROM employees WHERE id=? AND system_id=?",
                       (employee_id, CURRENT_SYSTEM_ID)).fetchone()
    emp_name = emp["name"] if emp else "موظف"
    conn.execute("""
        INSERT INTO treasury (system_id, type, description, amount, date, reference_type, user_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (CURRENT_SYSTEM_ID, "صادر", f"راتب {emp_name} - {month}/{year}", amount, payment_date, "salary", user_id))
    conn.commit()
    conn.close()


def get_salary_payments(employee_id=None):
    conn = get_connection()
    if employee_id:
        rows = conn.execute("""
            SELECT sp.*, e.name as employee_name
            FROM salary_payments sp
            LEFT JOIN employees e ON sp.employee_id = e.id
            WHERE sp.system_id=? AND sp.employee_id = ?
            ORDER BY sp.created_at DESC
        """, (CURRENT_SYSTEM_ID, employee_id)).fetchall()
    else:
        rows = conn.execute("""
            SELECT sp.*, e.name as employee_name
            FROM salary_payments sp
            LEFT JOIN employees e ON sp.employee_id = e.id
            WHERE sp.system_id=?
            ORDER BY sp.created_at DESC
        """, (CURRENT_SYSTEM_ID,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── Attendance ───────────────────────────────────────────────────────────────

def get_attendance_by_date(date_str):
    conn = get_connection()
    rows = conn.execute("""
        SELECT a.*, e.name as employee_name
        FROM attendance a
        LEFT JOIN employees e ON a.employee_id = e.id
        WHERE a.system_id=? AND a.date=?
        ORDER BY e.name
    """, (CURRENT_SYSTEM_ID, date_str)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_attendance():
    conn = get_connection()
    rows = conn.execute("""
        SELECT a.*, e.name as employee_name
        FROM attendance a
        LEFT JOIN employees e ON a.employee_id = e.id
        WHERE a.system_id=?
        ORDER BY a.date DESC
    """, (CURRENT_SYSTEM_ID,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def save_attendance(employee_id, date, status, check_in, check_out, notes, user_id):
    conn = get_connection()
    existing = conn.execute(
        "SELECT id FROM attendance WHERE system_id=? AND employee_id=? AND date=?",
        (CURRENT_SYSTEM_ID, employee_id, date)
    ).fetchone()
    if existing:
        conn.execute("""
            UPDATE attendance SET status=?, check_in=?, check_out=?, notes=?, user_id=?
            WHERE id=?
        """, (status, check_in, check_out, notes, user_id, existing["id"]))
    else:
        conn.execute("""
            INSERT INTO attendance (system_id, employee_id, date, status, check_in, check_out, notes, user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (CURRENT_SYSTEM_ID, employee_id, date, status, check_in, check_out, notes, user_id))
    conn.commit()
    conn.close()


# ─── Employee Advances ────────────────────────────────────────────────────────

def get_all_advances(include_settled=False):
    conn = get_connection()
    query = """
        SELECT a.*, e.name as employee_name
        FROM employee_advances a
        LEFT JOIN employees e ON a.employee_id = e.id
        WHERE a.system_id=?
    """
    if not include_settled:
        query += " AND a.remaining > 0"
    query += " ORDER BY a.date DESC"
    rows = conn.execute(query, (CURRENT_SYSTEM_ID,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_advance(employee_id, amount, reason, notes, date, user_id):
    conn = get_connection()
    conn.execute("""
        INSERT INTO employee_advances (system_id, employee_id, amount, remaining, reason, notes, date, user_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (CURRENT_SYSTEM_ID, employee_id, amount, amount, reason, notes, date, user_id))
    conn.commit()
    conn.close()


def pay_advance(advance_id, amount, date, notes, user_id):
    conn = get_connection()
    advance = conn.execute("SELECT * FROM employee_advances WHERE id=? AND system_id=?",
                           (advance_id, CURRENT_SYSTEM_ID)).fetchone()
    if advance:
        new_paid = advance["paid"] + amount
        new_remaining = advance["amount"] - new_paid
        conn.execute("UPDATE employee_advances SET paid=?, remaining=? WHERE id=?",
                     (new_paid, new_remaining, advance_id))
        conn.execute("""
            INSERT INTO advance_payments (system_id, advance_id, amount, date, notes, user_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (CURRENT_SYSTEM_ID, advance_id, amount, date, notes, user_id))
    conn.commit()
    conn.close()


def delete_advance(advance_id):
    conn = get_connection()
    conn.execute("DELETE FROM employee_advances WHERE id=? AND system_id=?",
                 (advance_id, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


# ─── Treasury ─────────────────────────────────────────────────────────────────

def get_treasury_balance():
    conn = get_connection()
    row = conn.execute("""
        SELECT
            COALESCE(SUM(CASE WHEN type='وارد' THEN amount ELSE 0 END), 0) as total_in,
            COALESCE(SUM(CASE WHEN type='صادر' THEN amount ELSE 0 END), 0) as total_out
        FROM treasury WHERE system_id=?
    """, (CURRENT_SYSTEM_ID,)).fetchone()
    conn.close()
    return {"total_in": row["total_in"], "total_out": row["total_out"],
            "balance": row["total_in"] - row["total_out"]}


def get_treasury_transactions(date_from=None, date_to=None):
    conn = get_connection()
    query = "SELECT * FROM treasury WHERE system_id=?"
    params = [CURRENT_SYSTEM_ID]
    if date_from:
        query += " AND date >= ?"
        params.append(date_from)
    if date_to:
        query += " AND date <= ?"
        params.append(date_to)
    query += " ORDER BY created_at DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_treasury_transaction(type_, description, amount, date, user_id):
    conn = get_connection()
    conn.execute("""
        INSERT INTO treasury (system_id, type, description, amount, date, user_id)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (CURRENT_SYSTEM_ID, type_, description, amount, date, user_id))
    conn.commit()
    conn.close()


# ─── Checks ───────────────────────────────────────────────────────────────────

def get_all_checks():
    conn = get_connection()
    rows = conn.execute("""
        SELECT c.*, si.invoice_number
        FROM checks c
        LEFT JOIN sales_invoices si ON c.invoice_id = si.id
        WHERE c.system_id=?
        ORDER BY c.due_date
    """, (CURRENT_SYSTEM_ID,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_check(invoice_id, customer_name, amount, bank_info, issue_date, due_date):
    conn = get_connection()
    conn.execute("""
        INSERT INTO checks (system_id, invoice_id, customer_name, amount, bank_info, issue_date, due_date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (CURRENT_SYSTEM_ID, invoice_id, customer_name, amount, bank_info, issue_date, due_date))
    conn.commit()
    conn.close()


def mark_check_cashed(check_id, date, user_id):
    conn = get_connection()
    chk = conn.execute("SELECT * FROM checks WHERE id=? AND system_id=?",
                       (check_id, CURRENT_SYSTEM_ID)).fetchone()
    if chk:
        conn.execute("UPDATE checks SET is_cashed=1 WHERE id=?", (check_id,))
        conn.execute("""
            INSERT INTO treasury (system_id, type, description, amount, date, reference_id, reference_type, user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (CURRENT_SYSTEM_ID, "وارد", f"صرف شيك - {chk['customer_name']}", chk["amount"],
              date, check_id, "check", user_id))
    conn.commit()
    conn.close()


def delete_check(check_id):
    conn = get_connection()
    conn.execute("DELETE FROM checks WHERE id=? AND system_id=?", (check_id, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


# ─── Price Offers ─────────────────────────────────────────────────────────────

def get_next_offer_number():
    conn = get_connection()
    row = conn.execute("SELECT COUNT(*) as cnt FROM price_offers WHERE system_id=?",
                       (CURRENT_SYSTEM_ID,)).fetchone()
    conn.close()
    num = row["cnt"] + 1
    return f"OFF-{num:04d}"


def get_all_price_offers():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM price_offers WHERE system_id=? ORDER BY created_at DESC",
                        (CURRENT_SYSTEM_ID,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_offer_items(offer_id):
    conn = get_connection()
    rows = conn.execute("SELECT * FROM price_offer_items WHERE offer_id=?", (offer_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_price_offer(offer_number, customer_name, date, items, total, notes, user_id):
    conn = get_connection()
    conn.execute("""
        INSERT INTO price_offers (system_id, offer_number, customer_name, date, total, notes, user_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (CURRENT_SYSTEM_ID, offer_number, customer_name, date, total, notes, user_id))
    offer_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    for item in items:
        conn.execute("""
            INSERT INTO price_offer_items (offer_id, product_name, quantity, unit, price, total)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (offer_id, item["product_name"], item["quantity"],
              item["unit"], item["price"], item["total"]))
    conn.commit()
    conn.close()
    return offer_id


def delete_price_offer(offer_id):
    conn = get_connection()
    conn.execute("DELETE FROM price_offers WHERE id=? AND system_id=?", (offer_id, CURRENT_SYSTEM_ID))
    conn.commit()
    conn.close()


# ─── Customer / Supplier Payments ─────────────────────────────────────────────

def get_customer_payments(customer_id=None):
    conn = get_connection()
    if customer_id:
        rows = conn.execute("""
            SELECT * FROM customer_payments
            WHERE system_id=? AND customer_id = ?
            ORDER BY created_at DESC
        """, (CURRENT_SYSTEM_ID, customer_id)).fetchall()
    else:
        rows = conn.execute("""
            SELECT * FROM customer_payments
            WHERE system_id=?
            ORDER BY created_at DESC
        """, (CURRENT_SYSTEM_ID,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_customer_payment(customer_id, customer_name, invoice_id, amount, date, notes, user_id):
    conn = get_connection()
    conn.execute("""
        INSERT INTO customer_payments (system_id, customer_id, customer_name, invoice_id, amount, date, notes, user_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (CURRENT_SYSTEM_ID, customer_id, customer_name, invoice_id, amount, date, notes, user_id))
    if customer_id:
        conn.execute("UPDATE customers SET balance = balance - ? WHERE id=? AND system_id=?",
                     (amount, customer_id, CURRENT_SYSTEM_ID))
    conn.execute("""
        INSERT INTO treasury (system_id, type, description, amount, date, reference_id, reference_type, user_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (CURRENT_SYSTEM_ID, "وارد", f"دفعة من {customer_name}", amount, date,
          invoice_id, "customer_payment", user_id))
    conn.commit()
    conn.close()


def get_supplier_payments(supplier_id=None):
    conn = get_connection()
    if supplier_id:
        rows = conn.execute("""
            SELECT * FROM supplier_payments
            WHERE system_id=? AND supplier_id = ?
            ORDER BY created_at DESC
        """, (CURRENT_SYSTEM_ID, supplier_id)).fetchall()
    else:
        rows = conn.execute("""
            SELECT * FROM supplier_payments
            WHERE system_id=?
            ORDER BY created_at DESC
        """, (CURRENT_SYSTEM_ID,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_supplier_payment(supplier_id, supplier_name, invoice_id, amount, date, notes, user_id):
    conn = get_connection()
    conn.execute("""
        INSERT INTO supplier_payments (system_id, supplier_id, supplier_name, invoice_id, amount, date, notes, user_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (CURRENT_SYSTEM_ID, supplier_id, supplier_name, invoice_id, amount, date, notes, user_id))
    if supplier_id:
        conn.execute("UPDATE suppliers SET balance = balance - ? WHERE id=? AND system_id=?",
                     (amount, supplier_id, CURRENT_SYSTEM_ID))
    conn.execute("""
        INSERT INTO treasury (system_id, type, description, amount, date, reference_id, reference_type, user_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (CURRENT_SYSTEM_ID, "صادر", f"دفعة للمورد {supplier_name}", amount, date,
          invoice_id, "supplier_payment", user_id))
    conn.commit()
    conn.close()


# ─── Reports / Stats ──────────────────────────────────────────────────────────

def get_dashboard_stats():
    conn = get_connection()
    today = datetime.now().strftime("%Y-%m-%d")
    month_start = datetime.now().strftime("%Y-%m-01")

    sales_today = conn.execute(
        "SELECT COALESCE(SUM(final_total),0) as s FROM sales_invoices WHERE system_id=? AND date=?",
        (CURRENT_SYSTEM_ID, today)
    ).fetchone()["s"]

    sales_month = conn.execute(
        "SELECT COALESCE(SUM(final_total),0) as s FROM sales_invoices WHERE system_id=? AND date>=?",
        (CURRENT_SYSTEM_ID, month_start)
    ).fetchone()["s"]

    purchases_month = conn.execute(
        "SELECT COALESCE(SUM(total),0) as s FROM purchase_invoices WHERE system_id=? AND date>=?",
        (CURRENT_SYSTEM_ID, month_start)
    ).fetchone()["s"]

    expenses_month = conn.execute(
        "SELECT COALESCE(SUM(amount),0) as s FROM expenses WHERE system_id=? AND date>=?",
        (CURRENT_SYSTEM_ID, month_start)
    ).fetchone()["s"]

    customers_count = conn.execute("SELECT COUNT(*) as c FROM customers WHERE system_id=?",
                                   (CURRENT_SYSTEM_ID,)).fetchone()["c"]
    suppliers_count = conn.execute("SELECT COUNT(*) as c FROM suppliers WHERE system_id=?",
                                   (CURRENT_SYSTEM_ID,)).fetchone()["c"]
    products_count = conn.execute("SELECT COUNT(*) as c FROM products WHERE system_id=?",
                                  (CURRENT_SYSTEM_ID,)).fetchone()["c"]
    low_stock_count = conn.execute(
        "SELECT COUNT(*) as c FROM products WHERE system_id=? AND quantity <= min_quantity AND min_quantity > 0",
        (CURRENT_SYSTEM_ID,)
    ).fetchone()["c"]

    treasury = get_treasury_balance()
    total_receivable = conn.execute(
        "SELECT COALESCE(SUM(balance),0) as s FROM customers WHERE system_id=? AND balance > 0",
        (CURRENT_SYSTEM_ID,)
    ).fetchone()["s"]
    total_payable = conn.execute(
        "SELECT COALESCE(SUM(balance),0) as s FROM suppliers WHERE system_id=? AND balance > 0",
        (CURRENT_SYSTEM_ID,)
    ).fetchone()["s"]

    conn.close()
    return {
        "sales_today": sales_today,
        "sales_month": sales_month,
        "purchases_month": purchases_month,
        "expenses_month": expenses_month,
        "customers_count": customers_count,
        "suppliers_count": suppliers_count,
        "products_count": products_count,
        "low_stock_count": low_stock_count,
        "treasury_balance": treasury["balance"],
        "total_receivable": total_receivable,
        "total_payable": total_payable,
    }


# ─── Backup & Restore ─────────────────────────────────────────────────────────

def create_backup():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(BACKUP_DIR, f"warehouse_backup_{ts}.db")
    shutil.copy2(DB_PATH, backup_path)
    return backup_path


def restore_backup(backup_path):
    shutil.copy2(backup_path, DB_PATH)


def factory_reset():
    conn = get_connection()
    c = conn.cursor()
    sid = CURRENT_SYSTEM_ID
    c.execute("DELETE FROM advance_payments WHERE system_id=?", (sid,))
    c.execute("DELETE FROM employee_advances WHERE system_id=?", (sid,))
    c.execute("DELETE FROM attendance WHERE system_id=?", (sid,))
    c.execute("DELETE FROM salary_payments WHERE system_id=?", (sid,))
    c.execute("DELETE FROM treasury WHERE system_id=?", (sid,))
    c.execute("DELETE FROM checks WHERE system_id=?", (sid,))
    c.execute("DELETE FROM price_offer_items WHERE offer_id IN (SELECT id FROM price_offers WHERE system_id=?)", (sid,))
    c.execute("DELETE FROM price_offers WHERE system_id=?", (sid,))
    c.execute("DELETE FROM sales_invoice_items WHERE invoice_id IN (SELECT id FROM sales_invoices WHERE system_id=?)", (sid,))
    c.execute("DELETE FROM sales_invoices WHERE system_id=?", (sid,))
    c.execute("DELETE FROM purchase_invoice_items WHERE invoice_id IN (SELECT id FROM purchase_invoices WHERE system_id=?)", (sid,))
    c.execute("DELETE FROM purchase_invoices WHERE system_id=?", (sid,))
    c.execute("DELETE FROM expenses WHERE system_id=?", (sid,))
    c.execute("DELETE FROM products WHERE system_id=?", (sid,))
    c.execute("DELETE FROM categories WHERE system_id=?", (sid,))
    c.execute("DELETE FROM customers WHERE system_id=?", (sid,))
    c.execute("DELETE FROM suppliers WHERE system_id=?", (sid,))
    c.execute("DELETE FROM employees WHERE system_id=?", (sid,))
    conn.commit()
    conn.close()


# ─── Treasury Period Calculations ───────────────────────────────────────────

def get_sales_in_period(date_from, date_to):
    """إجمالي المبيعات في فترة معينة."""
    conn = get_connection()
    row = conn.execute("""
        SELECT COALESCE(SUM(final_total), 0) as total
        FROM sales_invoices
        WHERE system_id=? AND date BETWEEN ? AND ?
    """, (CURRENT_SYSTEM_ID, date_from, date_to)).fetchone()
    conn.close()
    return row["total"] if row else 0


def get_cogs_in_period(date_from, date_to):
    """تكلفة البضاعة المباعة في فترة معينة."""
    conn = get_connection()
    row = conn.execute("""
        SELECT COALESCE(SUM(sii.quantity * sii.price), 0) as total
        FROM sales_invoice_items sii
        INNER JOIN sales_invoices si ON sii.invoice_id = si.id
        WHERE si.system_id=? AND si.date BETWEEN ? AND ?
    """, (CURRENT_SYSTEM_ID, date_from, date_to)).fetchone()
    conn.close()
    return row["total"] if row else 0


def get_expenses_in_period(date_from, date_to):
    """إجمالي المصروفات في فترة معينة (مصروفات + رواتب)."""
    conn = get_connection()
    
    exp_row = conn.execute("""
        SELECT COALESCE(SUM(amount), 0) as total
        FROM expenses
        WHERE system_id=? AND date BETWEEN ? AND ?
    """, (CURRENT_SYSTEM_ID, date_from, date_to)).fetchone()
    
    sal_row = conn.execute("""
        SELECT COALESCE(SUM(amount), 0) as total
        FROM salary_payments
        WHERE system_id=? AND payment_date BETWEEN ? AND ?
    """, (CURRENT_SYSTEM_ID, date_from, date_to)).fetchone()
    
    conn.close()
    
    expenses = exp_row["total"] if exp_row else 0
    salaries = sal_row["total"] if sal_row else 0
    return expenses + salaries


def get_treasury_transactions_by_period(date_from, date_to):
    """جلب حركات الخزنة في فترة معينة."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT * FROM treasury
        WHERE system_id=? AND date BETWEEN ? AND ?
        ORDER BY date DESC, created_at DESC
    """, (CURRENT_SYSTEM_ID, date_from, date_to)).fetchall()
    conn.close()
    return [dict(r) for r in rows]