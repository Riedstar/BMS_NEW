from db_connection import get_connection
from datetime import datetime

# ---------------- Deposit Money ----------------
def deposit_money(customer_id, amount):
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute("UPDATE customers SET balance = balance + %s WHERE id = %s", (amount, customer_id))
            cursor.execute(
                "INSERT INTO transactions (customer_id, type, amount, timestamp) VALUES (%s, %s, %s, %s)",
                (customer_id, "deposit", amount, datetime.now())
            )
            conn.commit()
        return True
    except Exception as e:
        print(f"[Deposit Error] Customer {customer_id}: {e}")
        return False
    finally:
        conn.close()

# ---------------- Withdraw Money ----------------
def withdraw_money(customer_id, amount):
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT balance FROM customers WHERE id = %s", (customer_id,))
            result = cursor.fetchone()
            if not result or result[0] < amount:
                return False

            cursor.execute("UPDATE customers SET balance = balance - %s WHERE id = %s", (amount, customer_id))
            cursor.execute(
                "INSERT INTO transactions (customer_id, type, amount, timestamp) VALUES (%s, %s, %s, %s)",
                (customer_id, "withdraw", amount, datetime.now())
            )
            conn.commit()
        return True
    except Exception as e:
        print(f"[Withdraw Error] Customer {customer_id}: {e}")
        return False
    finally:
        conn.close()

# ---------------- Transfer Money ----------------
def transfer_money(sender_id, receiver_id, amount):
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            # Check sender balance
            cursor.execute("SELECT balance FROM customers WHERE id = %s", (sender_id,))
            result = cursor.fetchone()
            if not result or result[0] < amount:
                return False

            # Perform transfer
            cursor.execute("UPDATE customers SET balance = balance - %s WHERE id = %s", (amount, sender_id))
            cursor.execute("UPDATE customers SET balance = balance + %s WHERE id = %s", (amount, receiver_id))
            cursor.execute(
                "INSERT INTO transactions (customer_id, type, amount, timestamp) VALUES (%s, %s, %s, %s)",
                (sender_id, f"transfer_to_{receiver_id}", amount, datetime.now())
            )
            conn.commit()
        return True
    except Exception as e:
        print(f"[Transfer Error] Sender {sender_id} -> Receiver {receiver_id}: {e}")
        return False
    finally:
        conn.close()

# ---------------- Get Transactions ----------------
def get_transactions(customer_id=None):
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            if customer_id:
                cursor.execute(
                    "SELECT customer_id, type, amount, timestamp FROM transactions WHERE customer_id = %s",
                    (customer_id,)
                )
            else:
                cursor.execute("SELECT customer_id, type, amount, timestamp FROM transactions")
            return cursor.fetchall()
    except Exception as e:
        print(f"[Get Transactions Error] Customer {customer_id}: {e}")
        return []
    finally:
        conn.close()

# ---------------- Get Balance ----------------
def get_balance(customer_id):
    try:
        conn = get_connection()
        with conn.cursor(dictionary=True) as cursor:
            cursor.execute("SELECT balance FROM customers WHERE id = %s", (customer_id,))
            result = cursor.fetchone()
            return result["balance"] if result else 0.0
    except Exception as e:
        print(f"[Get Balance Error] Customer {customer_id}: {e}")
        return 0.0
    finally:
        conn.close()
