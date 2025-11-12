import re

def validate_amount(amount):
    """Check if input is a valid positive number."""
    try:
        amount = float(amount)
        if amount <= 0:
            print("❌ Amount must be positive.")
            return None
        return amount
    except ValueError:
        print("❌ Invalid number entered.")
        return None

def validate_email(email):
    """Validates the email format."""
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    if re.match(pattern, email):
        return True
    print("❌ Invalid email format.")
    return False

def validate_customer_id(customer_id):
    """Checks if customer ID is a positive integer."""
    try:
        customer_id = int(customer_id)
        if customer_id <= 0:
            print("❌ Customer ID must be positive.")
            return None
        return customer_id
    except ValueError:
        print("❌ Invalid customer ID.")
        return None

def validate_transaction_type(transaction_type):
    """Checks if transaction type is allowed."""
    allowed = ["deposit", "withdraw", "transfer"]
    if transaction_type.lower() in allowed:
        return transaction_type.lower()
    print(f"❌ Invalid transaction type. Allowed: {', '.join(allowed)}")
    return None
