# FinSmart Registration System - Quick Reference

## 🎯 Main Entry Point
```bash
python app_launcher.py
```

## 📁 System Files

| File | Purpose |
|------|---------|
| `app_launcher.py` | Main launcher (registration/login/dashboard) |
| `registration.py` | 5-step registration form UI |
| `login.py` | Login interface |
| `user_database.py` | SQLite database management |
| `user_session.py` | Session management |
| `data_manager.py` | Data access layer (DB + JSON) |
| `dashboard_fixed.py` | Dashboard UI (updated for users) |

## 💾 Data Storage

- **Database:** `data/users.db` (SQLite)
- **Session:** `data/session.json` (Current user)

## 📊 Registration Steps

| Step | Collects |
|------|----------|
| 1️⃣ | Name, Email, Password |
| 2️⃣ | Income, Source, Currency |
| 3️⃣ | Expense Categories & Goals |
| 4️⃣ | Account Balances |
| 5️⃣ | Review & Complete |

## 🔐 Validation

✅ Email format check (regex)
✅ Password length (6+ chars)
✅ Password confirmation match
✅ Numeric field validation
✅ No empty required fields
✅ Positive amounts for balances

## 🚀 User Flow

```
app_launcher.py
    ↓
Check Session → (Logged in?) → Launch Dashboard
    ↓ No
Show Auth Menu
    ↓
Register OR Login
    ↓
Create/Load Session
    ↓
Launch Dashboard with user_id
    ↓
Dashboard loads real data
```

## 🏠 Dashboard Data Sources

| Data | From | Calculation |
|------|------|------------|
| Balance | Database | initial_balance + savings_account_balance |
| Income | Transactions | SUM WHERE trans_type='income' |
| Expenses | Transactions | SUM WHERE trans_type='expense' |
| Savings | Profile | current_savings + wallet_balance |
| Goals | Goals Table | For each goal by user_id |

## 💻 API Usage

### Get Current User
```python
from user_session import get_user_session
session = get_user_session()
user = session.get_current_user()  # {'id', 'full_name', 'email', 'currency'}
```

### Access Database
```python
from user_database import get_user_db
db = get_user_db()

# Users
db.register_user(name, email, password)
db.authenticate_user(email, password)

# Financial Data
db.save_financial_profile(user_id, income, source, ...)
db.get_financial_profile(user_id)

# Transactions
db.add_transaction(user_id, type, category, amount)
db.get_transactions(user_id, limit=5)

# Goals
db.add_savings_goal(user_id, name, target_amount)
db.get_savings_goals(user_id)

# Calculations
db.get_balance(user_id)
db.get_income(user_id)
db.get_expenses(user_id)
db.get_total_savings(user_id)
```

### Get Data Manager
```python
from data_manager import get_data_manager

# For user
data = get_data_manager(user_id=123)
balance = data.get_balance()

# For JSON (legacy)
data = get_data_manager()
balance = data.get_balance()
```

### Initialize Dashboard
```python
from dashboard_fixed import FinTechDashboard

# With user data
dashboard = FinTechDashboard(root, user_id=user_id)

# Without user (JSON mode)
dashboard = FinTechDashboard(root)
```

## 🧪 Quick Test

```python
# Test Database
from user_database import get_user_db
db = get_user_db()

# Register
success, msg, uid = db.register_user("Test User", "test@example.com", "password123")
print(f"Registration: {msg}")

# Save profile
db.save_financial_profile(uid, 5000, "Salary", 2000, 1000, 1000, 2000, 500)

# Authenticate
success, uid, data = db.authenticate_user("test@example.com", "password123")
print(f"Login: {success}")

# Session
from user_session import get_user_session
session = get_user_session()
session.create_session(uid, "Test User", "test@example.com")
print(f"Session: {session.is_logged_in()}")
```

## ⚠️ Common Issues

| Issue | Solution |
|-------|----------|
| Database not writable | Check `data/` folder permissions |
| Session not persisting | Verify `data/session.json` created |
| Dashboard shows no data | Pass `user_id` to FinTechDashboard |
| Login fails | Check email/password in database |
| Transactions not showing | Verify user_id matches |

## 🎯 Features

✅ Complete user registration
✅ Persistent data storage (SQLite)
✅ Session management
✅ Multi-step form with validation
✅ Real financial data in dashboard
✅ Transaction tracking per user
✅ Savings goals per user
✅ Password hashing
✅ Email validation
✅ Backward compatible (JSON mode)

## 📈 Next (Future Enhancements)

- [ ] Forgot password functionality
- [ ] Edit user profile
- [ ] Change password
- [ ] Export data
- [ ] Data import
- [ ] Multi-currency support active
- [ ] Recurring transactions
- [ ] Budget alerts
- [ ] Data encryption

---

**v1.0** - Complete registration system ready for production
