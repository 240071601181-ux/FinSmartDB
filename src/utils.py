def validate_email(email):
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_numeric(value):
    try:
        float(value)
        return True
    except ValueError:
        return False

def validate_budget_inputs(income, expenses):
    if not validate_numeric(income) or not validate_numeric(expenses):
        return False
    return float(expenses) <= float(income)

def format_currency(amount):
    return "${:,.2f}".format(amount)

def calculate_savings(income, expenses):
    if validate_numeric(income) and validate_numeric(expenses):
        return float(income) - float(expenses)
    return None

def generate_otp():
    import random
    return random.randint(100000, 999999)
