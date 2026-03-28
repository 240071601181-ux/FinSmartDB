## 🗄️ How to View SQL Tables in FinSmart Advisor

### **Method 1: Using Python (Easiest)** ⭐

Run this Python script to see all tables and their data:

```python
# Save this as view_database.py in your project root
from src.database import get_db
import json

db = get_db()

# Get all users
print("\n" + "="*60)
print("📋 USERS TABLE")
print("="*60)
users = db.get_connection().execute("SELECT * FROM users").fetchall()
for user in users:
    print(f"ID: {user[0]}, Username: {user[1]}, Email: {user[2]}, Name: {user[4]}")

# Get all transactions
print("\n" + "="*60)
print("💰 TRANSACTIONS TABLE")
print("="*60)
transactions = db.get_connection().execute("SELECT * FROM transactions").fetchall()
for trans in transactions:
    print(f"ID: {trans[0]}, User: {trans[1]}, Date: {trans[2]}, Category: {trans[3]}, Amount: {trans[4]}, Type: {trans[5]}")

# Get all savings goals
print("\n" + "="*60)
print("🎯 SAVINGS GOALS TABLE")
print("="*60)
savings = db.get_connection().execute("SELECT * FROM savings").fetchall()
for goal in savings:
    print(f"ID: {goal[0]}, User: {goal[1]}, Goal: {goal[2]}, Target: {goal[3]}, Saved: {goal[4]}, Status: {goal[5]}")

# Get all budgets
print("\n" + "="*60)
print("📊 BUDGETS TABLE")
print("="*60)
budgets = db.get_connection().execute("SELECT * FROM budgets").fetchall()
if budgets:
    for budget in budgets:
        print(f"ID: {budget[0]}, User: {budget[1]}, Category: {budget[2]}, Limit: {budget[3]}, Spent: {budget[4]}")
else:
    print("No budgets yet")

print("\n" + "="*60)
```

**How to run:**
```bash
cd c:\Users\Santhosh\OneDrive\Desktop\finsmart\FinSmart_Advisor
python view_database.py
```

---

### **Method 2: SQLite Command Line Tool** (Windows)

If you have SQLite3 installed:

```bash
# Open database
sqlite3 finsmart.db

# Then type these commands:

# See all tables
.tables

# See schema of a table
.schema users
.schema transactions
.schema savings
.schema budgets

# View all users
SELECT * FROM users;

# View all transactions
SELECT * FROM transactions;

# View all savings goals
SELECT * FROM savings;

# View transactions for a specific user
SELECT * FROM transactions WHERE user_id = 1;

# View total income for user 1
SELECT SUM(amount) FROM transactions WHERE user_id = 1 AND type = 'income';

# View total expenses for user 1
SELECT SUM(amount) FROM transactions WHERE user_id = 1 AND type = 'expense';

# Exit
.exit
```

---

### **Method 3: Visual Database Browser** (Easiest GUI)

#### **Option A: DBeaver (Recommended)**
1. Download: https://dbeaver.io/download/
2. Install it
3. Open DBeaver
4. File → New Database Connection → SQLite
5. Browse to: `c:\Users\Santhosh\OneDrive\Desktop\finsmart\FinSmart_Advisor\finsmart.db`
6. Click Connect
7. See all tables visually with data

#### **Option B: DB Browser for SQLite**
1. Download: https://sqlitebrowser.org/
2. Install it
3. File → Open Database
4. Select: `finsmart.db`
5. Click tabs to view each table

---

### **Method 4: Python Interactive Mode** (Quick Check)

Open Python terminal and run:

```python
from src.database import get_db

db = get_db()

# Check user 1 data
user = db.get_user_info(1)
print(f"User: {user}")

# Get balance for user 1
balance = db.get_current_balance(1)
print(f"Balance: €{balance}")

# Get income for user 1
income = db.get_total_income(1)
print(f"Income: €{income}")

# Get expenses for user 1
expenses = db.get_total_expenses(1)
print(f"Expenses: €{expenses}")

# Get all transactions
transactions = db.get_all_transactions(1)
for t in transactions:
    print(f"{t['date']} - {t['category']}: €{t['amount']} ({t['type']})")

# Get all savings goals
goals = db.get_savings_goals(1)
for g in goals:
    print(f"{g['goal_name']}: €{g['saved_amount']}/€{g['target_amount']}")
```

---

### **Method 5: Using VS Code SQLite Extension**

1. Open VS Code
2. Go to Extensions (Ctrl+Shift+X)
3. Search for "SQLite"
4. Install "SQLite" by alexcvzz
5. Open your project folder
6. Right-click `finsmart.db` in file explorer
7. Select "Open with SQLite Explorer"
8. Browse tables visually

---

## 🎯 Quick Command Cheat Sheet

```sql
-- See all tables
.tables

-- View users
SELECT id, username, email, name FROM users;

-- View all transactions
SELECT * FROM transactions;

-- View transactions for user 1 only
SELECT * FROM transactions WHERE user_id = 1;

-- View transaction summary for user 1
SELECT 
    type, 
    COUNT(*) as count, 
    SUM(amount) as total 
FROM transactions 
WHERE user_id = 1 
GROUP BY type;

-- View expenses by category for user 1
SELECT 
    category, 
    SUM(amount) as total 
FROM transactions 
WHERE user_id = 1 AND type = 'expense' 
GROUP BY category;

-- View savings goals
SELECT id, goal_name, target_amount, saved_amount, 
       ROUND(saved_amount*100.0/target_amount, 2) as progress_pct
FROM savings;

-- Count total transactions
SELECT COUNT(*) FROM transactions;

-- Get balance calculation
SELECT 
    (SELECT SUM(amount) FROM transactions WHERE user_id = 1 AND type = 'income') as income,
    (SELECT SUM(amount) FROM transactions WHERE user_id = 1 AND type = 'expense') as expenses;
```

---

## 📊 What You Should See

### **Users Table**
```
ID | Username | Email             | Name
1  | demo     | demo@finsmart.com | Demo User
```

### **Transactions Table**
```
ID | User_ID | Date       | Category           | Amount | Type    | Description
1  | 1       | 2026-03-21 | Salary             | 2500   | income  | Monthly Salary
2  | 1       | 2026-03-21 | Food & Dining      | 120.5  | expense | Grocery Shopping
3  | 1       | 2026-03-21 | Transportation     | 45     | expense | Gas
4  | 1       | 2026-03-21 | Shopping           | 89.99  | expense | Clothes
5  | 1       | 2026-03-21 | Bills & Utilities  | 150    | expense | Electricity Bill
```

### **Savings Table**
```
ID | User_ID | Goal_Name        | Target | Saved | Status
1  | 1       | Emergency Fund   | 10000  | 3000  | active
2  | 1       | Vacation Fund    | 5000   | 2500  | active
```

---

## 🚀 Recommended Approach

**For Quick Checks:** Use Method 4 (Python interactive)
**For Browsing:** Use Method 3 (DBeaver or DB Browser - visual)
**For Scripts:** Use Method 1 (Python script)
**For Power User:** Use Method 2 (SQLite CLI)

---

## ⚠️ Important Notes

- **Database File:** `finsmart.db` is created in project root on first run
- **Location:** `c:\Users\Santhosh\OneDrive\Desktop\finsmart\FinSmart_Advisor\finsmart.db`
- **Auto-Created:** Demo user (id=1) and sample data are created automatically
- **No Passwords Shown:** Passwords are hashed, you'll see: `3c59dc048e8850243be8079a5c74d079...`

---

## 🔍 Troubleshooting

**Database file not found?**
→ Run `python src/main.py` once to create it

**Can't see any tables?**
→ Use Python method to verify: `from src.database import get_db; db = get_db()`

**Want to reset database?**
→ Delete `finsmart.db` and run app again (creates fresh database with demo user)

---

**Choose any method above to start viewing your SQL tables!** 🎉
