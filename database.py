"""
===============================================================================
BOOKVERSE DATABASE MODULE (SQLite Persistence & RBAC Engine)
===============================================================================
This module manages database connections, table schemas, cryptographic password
hashing, user registration, authentication, order persistence, and shipping telemetry
using SQLite (`orders.db`).
===============================================================================
"""

import sqlite3
import json
import os
import re
import hashlib
import secrets
from datetime import datetime

DB_PATH = "orders.db"

def get_connection() -> sqlite3.Connection:
    """
    Returns a SQLite database connection with row factory configured to Row.
    
    Returns:
        sqlite3.Connection: Configured SQLite connection object.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password: str, salt: str = None) -> tuple[str, str]:
    """
    Hashes a plaintext password with a cryptographic salt using SHA-256.
    
    Args:
        password (str): Plaintext password to hash.
        salt (str, optional): 16-byte hex salt. If None, a new random salt is generated.
        
    Returns:
        tuple[str, str]: (SHA-256 hexadecimal hash, salt string).
    """
    if not salt:
        salt = secrets.token_hex(16)
    key = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return key, salt

def verify_password(password: str, stored_hash: str, salt: str) -> bool:
    """
    Verifies a plaintext password against a stored SHA-256 hash and salt.
    
    Args:
        password (str): Plaintext password provided by user.
        stored_hash (str): Expected SHA-256 hash from database.
        salt (str): Cryptographic salt from database.
        
    Returns:
        bool: True if password matches stored hash, False otherwise.
    """
    key, _ = hash_password(password, salt)
    return key == stored_hash

def init_db() -> None:
    """
    Initializes the database schema and performs required column migrations.
    Creates `users` and `orders` tables if they do not already exist, and automatically
    seeds default administrator and sample customer accounts.
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # 1. Users Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                created_at TEXT NOT NULL
            )
        ''')
        
        # 2. Orders Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                customer_name TEXT NOT NULL,
                address TEXT NOT NULL,
                mobile TEXT NOT NULL,
                items_json TEXT NOT NULL,
                total_inr REAL NOT NULL,
                total_usd REAL NOT NULL,
                payment_status TEXT NOT NULL,
                payment_method TEXT DEFAULT 'Mock Payment',
                created_at TEXT NOT NULL,
                username TEXT DEFAULT 'guest',
                shipping_status TEXT DEFAULT 'Processing',
                tracking_number TEXT DEFAULT '',
                carrier TEXT DEFAULT 'BookVerse Express'
            )
        ''')
        
        # Check and migrate columns in orders table if upgrading existing database
        cursor.execute("PRAGMA table_info(orders)")
        columns = [row["name"] for row in cursor.fetchall()]
        
        if "username" not in columns:
            cursor.execute("ALTER TABLE orders ADD COLUMN username TEXT DEFAULT 'guest'")
        if "shipping_status" not in columns:
            cursor.execute("ALTER TABLE orders ADD COLUMN shipping_status TEXT DEFAULT 'Processing'")
        if "tracking_number" not in columns:
            cursor.execute("ALTER TABLE orders ADD COLUMN tracking_number TEXT DEFAULT ''")
        if "carrier" not in columns:
            cursor.execute("ALTER TABLE orders ADD COLUMN carrier TEXT DEFAULT 'BookVerse Express'")
            
        conn.commit()

    # Automatically seed default admin and sample users
    seed_default_users()

def seed_default_users() -> None:
    """
    Seeds default administrator and sample customer users if not present.
    - Admin: `admin` / `admin123`
    - Customer 1: `alice` / `password123`
    - Customer 2: `bob` / `password123`
    """
    default_users = [
        {
            "username": "admin",
            "password": "admin123",
            "full_name": "Developer / Maintainer",
            "email": "developer@bookverse.io",
            "role": "admin"
        },
        {
            "username": "alice",
            "password": "password123",
            "full_name": "Alice Johnson",
            "email": "alice@example.com",
            "role": "user"
        },
        {
            "username": "bob",
            "password": "password123",
            "full_name": "Bob Smith",
            "email": "bob@example.com",
            "role": "user"
        }
    ]
    
    with get_connection() as conn:
        cursor = conn.cursor()
        for u in default_users:
            cursor.execute("SELECT username FROM users WHERE username = ?", (u["username"],))
            if not cursor.fetchone():
                pw_hash, salt = hash_password(u["password"])
                created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                cursor.execute('''
                    INSERT INTO users (username, password_hash, salt, full_name, email, role, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (u["username"], pw_hash, salt, u["full_name"], u["email"], u["role"], created_at))
        conn.commit()

def create_user(username: str, password: str, full_name: str, email: str, role: str = "user") -> tuple[bool, str, dict | None]:
    """
    Registers a new user in the SQLite database after input validation.
    
    Args:
        username (str): Desired unique username (3-25 alphanumeric chars).
        password (str): Plaintext password (min 6 characters).
        full_name (str): Full name of the user.
        email (str): Valid email address.
        role (str, optional): System role ('admin' or 'user'). Defaults to 'user'.
        
    Returns:
        tuple[bool, str, dict | None]: (Success status, User message, User dictionary or None).
    """
    username = (username or "").strip()
    full_name = (full_name or "").strip()
    email = (email or "").strip()
    password = password or ""
    role = role.strip().lower() if role else "user"

    # Validation
    if not username:
        return False, "❌ Username is required.", None
    if len(username) < 3 or len(username) > 25:
        return False, "❌ Username must be between 3 and 25 characters.", None
    if not re.match(r"^[a-zA-Z0-9_-]+$", username):
        return False, "❌ Username may only contain letters, numbers, hyphens, and underscores.", None

    if not full_name or len(full_name) < 2:
        return False, "❌ Please enter a valid full name (min 2 characters).", None

    if not email or "@" not in email or "." not in email:
        return False, "❌ Please enter a valid email address.", None

    if len(password) < 6:
        return False, "❌ Password must be at least 6 characters long.", None

    if role not in ("admin", "user"):
        role = "user"

    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT username FROM users WHERE username = ?", (username,))
        if cursor.fetchone():
            return False, f"❌ Username '{username}' is already taken. Please choose another.", None

        pw_hash, salt = hash_password(password)
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        cursor.execute('''
            INSERT INTO users (username, password_hash, salt, full_name, email, role, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (username, pw_hash, salt, full_name, email, role, created_at))
        conn.commit()

    return True, f"✅ Account for '{username}' created successfully! You are now logged in.", {
        "username": username,
        "full_name": full_name,
        "email": email,
        "role": role,
        "created_at": created_at
    }

def authenticate_user(username: str, password: str) -> tuple[bool, str, dict | None]:
    """
    Authenticates a user with username and password.
    
    Args:
        username (str): Username to authenticate.
        password (str): Plaintext password to verify.
        
    Returns:
        tuple[bool, str, dict | None]: (Success status, Message, User dict or None).
    """
    username = (username or "").strip()
    password = password or ""

    if not username or not password:
        return False, "❌ Please enter both username and password.", None

    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        
        if not row:
            return False, "❌ Invalid username or password.", None

        stored_hash = row["password_hash"]
        salt = row["salt"]

        if verify_password(password, stored_hash, salt):
            return True, f"✅ Logged in successfully as {row['full_name']}", {
                "username": row["username"],
                "full_name": row["full_name"],
                "email": row["email"],
                "role": row["role"],
                "created_at": row["created_at"]
            }
        else:
            return False, "❌ Invalid username or password.", None

def get_user(username: str) -> dict | None:
    """
    Retrieves user profile info by username (excluding password hash and salt).
    
    Args:
        username (str): Username to query.
        
    Returns:
        dict | None: User profile dictionary or None if not found.
    """
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT username, full_name, email, role, created_at FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        if row:
            return dict(row)
    return None

def list_users() -> list[dict]:
    """
    Returns a list of all registered users without sensitive password hash/salt.
    
    Returns:
        list[dict]: List of user profile dictionaries.
    """
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT username, full_name, email, role, created_at FROM users ORDER BY created_at ASC")
        return [dict(r) for r in cursor.fetchall()]

def save_order(order_id: str, customer_name: str, address: str, mobile: str, items: list, 
               total_inr: float, total_usd: float, payment_status: str = "PAID", 
               username: str = "guest", shipping_status: str = "Processing", 
               tracking_number: str = None, carrier: str = "BookVerse Express") -> dict:
    """
    Persists an order record into the SQLite database with user and shipping metadata.
    
    Args:
        order_id (str): Unique order identifier.
        customer_name (str): Full name of customer.
        address (str): Complete shipping destination.
        mobile (str): Validated contact number.
        items (list): Ordered items list.
        total_inr (float): Settled amount in INR.
        total_usd (float): Settled amount in USD.
        payment_status (str, optional): 'PAID' or 'DECLINED'. Defaults to 'PAID'.
        username (str, optional): Associated username. Defaults to 'guest'.
        shipping_status (str, optional): 'Processing', 'Shipped', 'In Transit', 'Delivered'.
        tracking_number (str, optional): Carrier tracking identifier.
        carrier (str, optional): Dispatch carrier name.
        
    Returns:
        dict: Persisted order dictionary.
    """
    init_db()
    items_json = json.dumps(items, ensure_ascii=False)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    if not tracking_number:
        clean_id = order_id.replace("BV-ORD-", "").replace("-", "")
        tracking_number = f"BV-TRK-{clean_id}"

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO orders (order_id, customer_name, address, mobile, items_json, total_inr, total_usd, 
                               payment_status, created_at, username, shipping_status, tracking_number, carrier)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (order_id, customer_name, address, mobile, items_json, total_inr, total_usd, 
              payment_status, created_at, username or "guest", shipping_status, tracking_number, carrier))
        conn.commit()
    
    return {
        "order_id": order_id,
        "customer_name": customer_name,
        "address": address,
        "mobile": mobile,
        "items": items,
        "total_inr": total_inr,
        "total_usd": total_usd,
        "payment_status": payment_status,
        "created_at": created_at,
        "username": username or "guest",
        "shipping_status": shipping_status,
        "tracking_number": tracking_number,
        "carrier": carrier
    }

def update_order_shipping(order_id: str, shipping_status: str, tracking_number: str = None, carrier: str = None) -> bool:
    """
    Updates shipping status, tracking code, and carrier for an existing order (Admin function).
    
    Args:
        order_id (str): Order ID to update.
        shipping_status (str): New status ('Processing', 'Shipped', 'In Transit', 'Delivered').
        tracking_number (str, optional): Updated tracking code.
        carrier (str, optional): Updated carrier name.
        
    Returns:
        bool: True if order record was updated, False otherwise.
    """
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        if tracking_number and carrier:
            cursor.execute('''
                UPDATE orders 
                SET shipping_status = ?, tracking_number = ?, carrier = ?
                WHERE order_id = ?
            ''', (shipping_status, tracking_number, carrier, order_id))
        else:
            cursor.execute('''
                UPDATE orders 
                SET shipping_status = ?
                WHERE order_id = ?
            ''', (shipping_status, order_id))
        conn.commit()
        return cursor.rowcount > 0

def get_order(order_id: str) -> dict | None:
    """
    Retrieves an order by its unique order_id.
    
    Args:
        order_id (str): Unique order ID to fetch.
        
    Returns:
        dict | None: Order dictionary with parsed items list or None if not found.
    """
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,))
        row = cursor.fetchone()
        if row:
            order_dict = dict(row)
            order_dict["items"] = json.loads(order_dict["items_json"])
            return order_dict
    return None

def list_orders(username: str = None) -> list[dict]:
    """
    Lists stored orders ordered by timestamp descending.
    
    Args:
        username (str, optional): If provided and not 'admin', filters orders for that user.
        
    Returns:
        list[dict]: List of order records.
    """
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        if username and username != "admin":
            cursor.execute("SELECT * FROM orders WHERE username = ? ORDER BY created_at DESC", (username,))
        else:
            cursor.execute("SELECT * FROM orders ORDER BY created_at DESC")
        rows = cursor.fetchall()
        orders = []
        for r in rows:
            d = dict(r)
            d["items"] = json.loads(d["items_json"])
            orders.append(d)
        return orders

# Initialize DB on module import
init_db()
