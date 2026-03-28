# FinSmart User Registration System - Complete Guide

## 📋 Overview

The FinSmart registration system is a complete user management platform that:

✅ **Collects Real User Data** - Multi-step form with validation
✅ **Stores Persistently** - SQLite database (users.db)
✅ **Feeds Dashboard** - Dashboard receives real user data
✅ **Manages Sessions** - Persistent login sessions
✅ **Replaces Hardcoding** - All values are user-specific

---

## 🚀 Quick Start

### Run the Application

```bash
cd c:\Users\Santhosh\OneDrive\Desktop\finsmart\FinSmart_Advisor\src
python app_launcher.py
```

### First Time Users

1. **Click "New User? Register Here"**
2. **Complete 5-Step Form:**
   - Step 1: Personal info (name, email, password)
   - Step 2: Financial profile (income, source, etc.)
   - Step 3: Expense categories & savings goals
   - Step 4: Account balances
   - Step 5: Review and complete

3. **Dashboard Launches Automatically**
   - Displays your real financial data
   - All balances from registration
   - New transactions saved to your account

### Returning Users

1. **Click "Sign In"**
2. **Enter email & password**
3. **Dashboard loads with your data**

---

## 📊 Data Collection - What Gets Stored

### Personal Information
- Full Name
- Email (unique, used as login)
- Password (SHA-256 hashed)
- Currency preference

### Financial Profile
- **Monthly Income** (numeric)
- **Income Source** (Salary/Business/Freelance/Investment/Other)
- **Average Monthly Expenses** (numeric)
- **Current Savings** (calculated from income)

### Account Details
- **Initial Balance** (starting balance)
- **Savings Account Balance**
- **Wallet Balance**
- **Monthly Budget Limit** (optional)

### Expense Categories
- Food
- Transport
- Bills
- Entertainment
- Others
(User selects which to track)

### Savings Goals (Multiple)
- Goal Name (e.g., "Vacation Fund")
- Target Amount
- Saved Amount (accumulated)

### Optional Settings
- Enable/Disable Notifications

---

## 🗄️ Database Structure

### SQLite Database: `data/users.db`

**Users Table**
```
id (PK)
full_name
email (UNIQUE)
password_hash
currency
monthly_budget
notifications_enabled
created_at
```

**Financial Profiles Table**
```
id (PK)
user_id (FK)
monthly_income
income_source
average_expenses
current_savings
initial_balance
savings_account_balance
wallet_balance
created_at
updated_at
```

**Transactions Table**
```
id (PK)
user_id (FK)
trans_type (income/expense)
category
amount
date
description
created_at
```

**Savings Goals Table**
```
id (PK)
user_id (FK)
goal_name
target_amount
saved_amount
created_at
```

**Expense Categories Table**
```
id (PK)
user_id (FK)
category_name
```

---

## 💻 Code Integration

### Using Registration System

#### 1. Launch App Launcher (Main Entry Point)
```python
from app_launcher import AppLauncher

app = AppLauncher()
app.run()
```

#### 2. Access Current User Session
```python
from user_session import get_user_session

session = get_user_session()
user = session.get_current_user()
user_id = session.get_current_user_id()
```

#### 3. Get Data from Database
```python
from user_database import get_user_db
from data_manager import get_data_manager

# Direct database access
db = get_user_db()
profile = db.get_financial_profile(user_id)
transactions = db.get_transactions(user_id)
goals = db.get_savings_goals(user_id)

# Or use data manager (works with both DB and JSON)
data_mgr = get_data_manager(user_id=user_id)
balance = data_mgr.get_balance()
income = data_mgr.get_income()
expenses = data_mgr.get_expenses()
```

#### 4. Dashboard with User Data
```python
from dashboard_fixed import FinTechDashboard

# Dashboard automatically loads user's data
dashboard = FinTechDashboard(root, user_id=user_id)
```

---

## 🔒 Security Features

### Password Hashing
- Uses SHA-256 hashing
- Passwords never stored in plain text
- 6+ character minimum requirement

### Email Validation
- Regex validation for valid email format
- Unique constraint prevents duplicates
- Used as login identifier

### Database Access Control
- Foreign key constraints prevent orphaned data
- Cascade delete removes user data when account deleted
- Session-based access (only logged-in user's data accessible)

---

## 📝 File Structure

```
FinSmart_Advisor/src/
├── app_launcher.py          ← START HERE
├── registration.py          (Registration UI - 5 steps)
├── login.py                 (Login UI)
├── user_database.py         (SQLite database)
├── user_session.py          (Session management)
├── data_manager.py          (Updated - DB + JSON support)
├── dashboard_fixed.py       (Updated - User data support)
└── data/
    ├── users.db             (SQLite database created here)
    └── session.json         (Current user session)
```

---

## 🎯 Workflow After Registration

```
1. User registers with app_launcher.py
   ↓
2. User data saved to SQLite database
   ↓
3. Session created & stored
   ↓
4. Dashboard launched with user_id
   ↓
5. Dashboard loads real user data:
   - Balance = initial_balance + savings_account_balance
   - Income = sum of income transactions
   - Expenses = sum of expense transactions
   - Savings Goals = from goals table
   ↓
6. User adds transactions
   ↓
7. Transactions stored in database for this user
   ↓
8. Dashboard refreshes with updated data
```

---

## 🔄 Data Flow

### During Registration
```
User Input Form
    ↓
Validation (all fields checked)
    ↓
user_database.register_user()
    ↓
user_database.save_financial_profile()
    ↓
user_database.save_expense_categories()
    ↓
user_database.add_savings_goal() (for each goal)
    ↓
user_session.create_session()
    ↓
Dashboard launches
```

### During Dashboard Use
```
User Action (Add Transaction)
    ↓
data_manager.add_transaction(user_id, ...)
    ↓
user_database.add_transaction()
    ↓
SQLite INSERT
    ↓
Dashboard refreshes
    ↓
data_manager.get_transactions(user_id)
    ↓
user_database.get_transactions()
    ↓
SQLite SELECT for this user
    ↓
Display updated data
```

---

## 🛠️ Customization

### Add New User Fields

**File: user_database.py**

1. Add column to CREATE TABLE statement
```python
cursor.execute('''
    ALTER TABLE users ADD COLUMN new_field TEXT
''')
```

2. Add to register_user() method
3. Add to RegistrationWindow in registration.py

### Change Validation Rules

**File: registration.py**

```python
def validate_step2(self):
    """Validate step 2 data"""
    # Add your validation logic here
    monthly_income = float(self.get_field_value('monthly_income'))
    
    if monthly_income < YOUR_MINIMUM:  # Change this
        messagebox.showerror("Error", "Income must be at least X")
        return False
    
    return True
```

### Modify Data Calculations

**File: user_database.py**

```python
def get_balance(self, user_id):
    """Custom balance calculation"""
    profile = self.get_financial_profile(user_id)
    
    # Your custom logic here
    custom_balance = (profile['initial_balance'] * 1.05) + profile['savings_account_balance']
    
    return custom_balance
```

---

## ✅ Validation Rules Implemented

### Email Validation
- Must contain '@' and '.'
- Valid format: user@domain.com

### Password Validation
- Minimum 6 characters
- Must match confirmation password
- Hashed before storage

### Numeric Fields
- Income: Positive number
- Expenses: Positive number
- Account balances: Positive or zero
- Goal amounts: Positive if set

### Required Fields (Step 1)
- Full Name: Cannot be empty
- Email: Must be valid
- Password: At least 6 chars
- Passwords must match

### Savings Goals
- Can be left empty (optional)
- If filled, must have name and positive amount

---

## 🐛 Troubleshooting

### Users Not Saving
**Check:** Is SQLite database writable? Is users.db created in `data/` folder?
```python
from user_database import get_user_db
db = get_user_db()
print(f"Database file: {db.DB_FILE}")
```

### Session Not Persisting
**Check:** Is `session.json` being created in `data/` folder?
```python
from user_session import get_user_session
session = get_user_session()
print(f"Session: {session.current_user}")
```

### Dashboard Shows No Data
**Check:** Is user_id being passed to dashboard?
```python
# Correct:
dashboard = FinTechDashboard(root, user_id=123)

# Wrong:
dashboard = FinTechDashboard(root)  # No user_id
```

### Transactions Not Showing
**Check:** Did transaction belong to this user?
```python
db = get_user_db()
trans = db.get_transactions(user_id)
print(f"User {user_id} has {len(trans)} transactions")
```

---

## 📦 Testing Registration System

### Test Case 1: New User Registration
```
1. Run app_launcher.py
2. Click "New User? Register Here"
3. Fill all fields:
   - Name: "John Doe"
   - Email: "john@example.com"
   - Password: "secure123"
   - Income: 5000
   - Source: Salary
   - Expenses: 2000
   - Initial Balance: 1000
   - Savings: 2000
   - Wallet: 500
4. Click "Complete Registration"
5. Verify dashboard shows:
   - Balance: €3500 (1000+2000)
   - Income: €0 (no transactions yet)
   - Expenses: €0
   - Savings: €2500 (2000+500)
```

### Test Case 2: Login
```
1. Run app_launcher.py (new window)
2. Click "Sign In"
3. Enter: john@example.com / secure123
4. Dashboard should show same data from Test Case 1
```

### Test Case 3: Add Transaction
```
1. On dashboard, click "Add Transaction"
2. Fill: Income, Salary, 100
3. Click "Add"
4. Verify in Recent Transactions: +€100
5. Verify Balance updated: €3600
6. Verify Income shows: €100
```

### Test Case 4: Persistence
```
1. Close dashboard (File → Exit)
2. Session file should be cleared
3. Run app_launcher.py again
4. Check - no auto-login
5. Login with email/password
6. Verify data from previous session still there
```

---

## 🎓 Next Steps

1. **Test the registration system** with the test cases above
2. **Add sample transactions** to test dashboard updates
3. **Create backup user accounts** for testing different scenarios
4. **Review database** using SQLite browser to verify data
5. **Customize validation rules** as needed for your app

---

## 📞 Support

For issues or features:
1. Check database file exists: `data/users.db`
2. Verify user_id passed to dashboard
3. Check console for error messages
4. Review session file: `data/session.json`

---

**FinSmart Registration System v1.0**
*Complete user management with persistent data storage*
