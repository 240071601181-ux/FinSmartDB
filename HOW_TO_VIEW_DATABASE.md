## 🎯 Your Database Overview

### ✅ What You Just Saw

**From `view_database.py` output:**

**📊 Summary Stats:**
- 1 User (demo account)
- 5 Transactions (€2,500 income, €405.49 expenses)
- Net Balance: €2,094.51 ✅
- 5 Savings Goals (various targets)

**👤 Users Table:**
- ID: 1
- Username: demo
- Email: demo@finsmart.com
- Name: Demo User

**💰 Transactions (What You Can Add):**
1. Salary: €2,500 (income)
2. Grocery Shopping: €120.50 (expense)
3. Gas: €45 (expense)
4. Clothes: €89.99 (expense)
5. Electricity Bill: €150 (expense)

**🎯 Savings Goals:**
- Emergency Fund: €2,500/€5,000 (50%)
- Vacation Fund: €3,000/€3,000 (100% ✅ Complete!)
- Home Fund: €0/€50,000 (0%)
- And 2 more...

---

## 🔧 More Ways to View the Database

### **Option 1: Quick SQL Queries (Easiest)**

Create `query_database.py`:

```python
from src.database import get_db

db = get_db()
conn = db.get_connection()

# Example 1: All transactions
print("All Transactions:")
cursor = conn.execute("SELECT * FROM transactions ORDER BY date DESC")
for row in cursor:
    print(row)

# Example 2: User's balance
print("\nUser 1 Balance:")
income = conn.execute("SELECT SUM(amount) FROM transactions WHERE user_id=1 AND type='income'").fetchone()[0]
expenses = conn.execute("SELECT SUM(amount) FROM transactions WHERE user_id=1 AND type='expense'").fetchone()[0]
print(f"Income: €{income}")
print(f"Expenses: €{expenses}")
print(f"Balance: €{income - expenses}")

# Example 3: Expenses by category
print("\nExpenses by Category:")
cursor = conn.execute("""
    SELECT category, SUM(amount) as total 
    FROM transactions 
    WHERE type='expense' 
    GROUP BY category 
    ORDER BY total DESC
""")
for cat, total in cursor:
    print(f"  {cat}: €{total}")
```

Run with:
```bash
python query_database.py
```

---

### **Option 2: Using SQLite Directly**

If you have SQLite installed (comes with Python):

```bash
# Open database
python -m sqlite3 finsmart.db

# Then run commands:
SELECT * FROM users;
SELECT * FROM transactions;
SELECT * FROM savings;
.exit
```

---

### **Option 3: Interactive Python**

Open Python and explore:

```python
from src.database import get_db

db = get_db()

# Get all data for user 1
user = db.get_user_info(1)
print(f"User: {user}")

# Get transactions
transactions = db.get_recent_transactions(1, limit=10)
for t in transactions:
    print(f"{t['date']} - {t['category']}: €{t['amount']}")

# Get balance
balance = db.get_current_balance(1)
print(f"Balance: €{balance}")

# Get expenses by category
expenses = db.get_expenses_by_category(1)
for cat, amount in expenses.items():
    print(f"{cat}: €{amount}")

# Get savings goals
goals = db.get_savings_goals(1)
for g in goals:
    progress = (g['saved_amount'] / g['target_amount'] * 100) if g['target_amount'] > 0 else 0
    print(f"{g['goal_name']}: €{g['saved_amount']}/€{g['target_amount']} ({progress:.1f}%)")
```

---

### **Option 4: Visual Tools (GUI)**

**DBeaver** (Recommended - Free):
1. Download: https://dbeaver.io/download/
2. Install
3. File → New Database Connection → SQLite
4. Select `finsmart.db`
5. Browse all tables visually

**DB Browser for SQLite** (Simple):
1. Download: https://sqlitebrowser.org/
2. Install
3. File → Open → `finsmart.db`
4. Click table names to view

---

## 📊 Database Schema Reference

### **users table:**
```
id (primary key)
username (unique)
email (unique)
password (SHA-256 hashed)
name
created_at (timestamp)
updated_at (timestamp)
```

### **transactions table:**
```
id (primary key)
user_id (foreign key → users.id)
date (YYYY-MM-DD)
category (string)
amount (decimal)
type ('income' or 'expense')
description (optional)
created_at (timestamp)
```

### **savings table:**
```
id (primary key)
user_id (foreign key → users.id)
goal_name (string)
target_amount (decimal)
saved_amount (decimal)
status ('active' or 'completed')
created_at (timestamp)
```

### **budgets table:**
```
id (primary key)
user_id (foreign key → users.id)
category (string)
limit_amount (decimal)
spent_amount (decimal)
month (YYYY-MM)
created_at (timestamp)
```

### **predictions table:**
```
id (primary key)
user_id (foreign key → users.id)
type (string)
result (string)
created_at (timestamp)
```

---

## 🚀 Useful Database Operations

### **Add a new transaction:**
```python
db.add_transaction(
    user_id=1,
    category="Food & Dining",
    amount=50.00,
    trans_type="expense",
    description="Lunch"
)
```

### **Get user's current balance:**
```python
balance = db.get_current_balance(1)
print(f"€{balance}")  # €2094.51
```

### **View transactions for a user:**
```python
transactions = db.get_all_transactions(1)
for t in transactions:
    print(f"{t['date']} - {t['category']}: €{t['amount']} ({t['type']})")
```

### **Get spending breakdown:**
```python
spending = db.get_expenses_by_category(1)
for category, amount in spending.items():
    print(f"{category}: €{amount}")
```

### **Add a savings goal:**
```python
db.add_savings_goal(user_id=1, goal_name="Car Fund", target_amount=15000)
```

### **Update savings progress:**
```python
db.update_savings(user_id=1, goal_id=1, saved_amount=5000)
```

---

## 💡 Next Steps

**Want to:**
- **Add more data?** Use the dashboard app and click "Add Transaction" ✅
- **View it differently?** Use `view_database.py` script ✅
- **Browse visually?** Download DBeaver (free) ✅
- **Query specific data?** Write SQL in Python ✅
- **Reset database?** Delete `finsmart.db` and run app again ✅

---

## ✅ Summary

Your database is fully functional and contains:
- ✅ 1 demo user (username: demo)
- ✅ 5 sample transactions showing how it works
- ✅ 5 savings goals with progress tracking
- ✅ Complete schema ready for production use

**To view anytime, just run:**
```bash
python view_database.py
```

That's it! 🎉
