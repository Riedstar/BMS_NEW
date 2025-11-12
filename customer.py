# customer.py
import mysql.connector
from mysql.connector import Error
from db_connection import get_connection


# ---------------- ADD NEW CUSTOMER ----------------
def add_customer(name, email, password, phone):
    """
    Adds a new customer to the database with a default balance of 0.
    Returns True if successful, False otherwise.
    """
    try:
        conn = get_connection()
        if conn is None:
            print("❌ Database connection failed.")
            return False

        cursor = conn.cursor()

        # Check if email already exists
        cursor.execute("SELECT id FROM customers WHERE email = %s", (email,))
        existing_user = cursor.fetchone()
        if existing_user:
            print("❌ Email already exists.")
            return False

        # Insert new customer
        cursor.execute(
            "INSERT INTO customers (name, email, password, phone, balance) VALUES (%s, %s, %s, %s, %s)",
            (name, email, password, phone, 0.00)
        )
        conn.commit()
        print("✅ Customer added successfully!")
        return True

    except Error as e:
        print("❌ Error adding customer:", e)
        return False

    finally:
        if conn:
            cursor.close()
            conn.close()


# ---------------- LOGIN ----------------
def login(email, password):
    """
    Validates user credentials.
    Returns a tuple (id, name, email, balance) if valid, otherwise None.
    """
    try:
        conn = get_connection()
        if conn is None:
            print("❌ Could not connect to database.")
            return None

        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, name, email, balance FROM customers WHERE email = %s AND password = %s",
            (email, password)
        )
        user = cursor.fetchone()
        if user:
            print(f"✅ Login successful for {user[1]}")
        else:
            print("❌ Invalid email or password.")
        return user

    except Error as e:
        print("❌ Error during login:", e)
        return None

    finally:
        if conn:
            cursor.close()
            conn.close()


# ---------------- VIEW ALL CUSTOMERS ----------------
def view_all_customers():
    """
    Returns all customers with id, name, email, phone, and balance.
    """
    try:
        conn = get_connection()
        if conn is None:
            return []

        cursor = conn.cursor()
        cursor.execute("SELECT id, name, email, phone, balance FROM customers ORDER BY id ASC")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return rows

    except Error as e:
        print("❌ Error retrieving customers:", e)
        return []


# ---------------- GET CUSTOMER BY ID ----------------
def get_customer_by_id(customer_id):
    """
    Returns a single customer's details based on ID.
    """
    try:
        conn = get_connection()
        if conn is None:
            return None

        cursor = conn.cursor()
        cursor.execute("SELECT id, name, email, phone, balance FROM customers WHERE id = %s", (customer_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result

    except Error as e:
        print("❌ Error fetching customer:", e)
        return None
# ---------------- ADMIN LOGIN ----------------
def admin_login(username, password):
    """
    Simple admin authentication.
    You can replace with database credentials later if needed.
    """
    ADMIN_USERNAME = "admin"
    ADMIN_PASSWORD = "admin123"

    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        print("✅ Admin login successful.")
        return True
    else:
        print("❌ Invalid admin credentials.")
        return False

