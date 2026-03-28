# ⚡ MySQL Backend Setup - Quick Start

## 🎯 What You Need to Do

### 1️⃣ Update Your MySQL Credentials

Edit: **`src/db_config.py`**

Find this section:
```python
def create_connection():
    connection = mysql.connector.connect(
        host='localhost',
        user='root',                # Change to your username
        password='',                # Change to your password
        database='finsmart_advisor'
    )
```

Replace with YOUR credentials:
```python
connection = mysql.connector.connect(
    host='localhost',              # Usually 'localhost'
    user='root',                   # Your MySQL username
    password='your_password_here', # Your MySQL password
    database='finsmart_advisor'
)
```

### 2️⃣ Create Database in MySQL

Run in MySQL or MySQL Workbench:
```sql
CREATE DATABASE finsmart_advisor;
```

That's it! The app will create all tables automatically.

### 3️⃣ Test Connection

Run this:
```bash
cd c:\Users\Santhosh\OneDrive\Desktop\finsmart\FinSmart_Advisor

python -c "from src.db_config import create_connection; conn = create_connection(); print('✅ Success!'); conn.close()"
```

Should show: `✅ Success!`

### 4️⃣ Launch Application

```bash
python src/main.py
```

---

## ❓ Need Help Finding Your MySQL Credentials?

### Default MySQL (Fresh Install)
- Host: `localhost`
- Username: `root`
- Password: `(empty or what you entered during setup)`
- Database: `finsmart_advisor`

### Check if MySQL is Running

**Windows:**
- Open Services (Ctrl+R > services.msc)
- Look for "MySQL80" - should be green/running
- If not, right-click > Start

**Mac/Linux:**
```bash
mysql -u root -p
# Enter your password - if it works, MySQL is running
```

---

## 🗂️ What Changed

✅ **Removed:**
- SQLite database (finsmart.db)
- All fallback mechanisms

✅ **Added:**
- Pure MySQL support
- Better data management
- Production-ready setup

✅ **Files Updated:**
- `src/db_config.py` - MySQL only
- `src/database.py` - Complete rewrite for MySQL

---

## 📋 Complete Checklist

- [ ] MySQL installed
- [ ] MySQL running
- [ ] Database created (`finsmart_advisor`)
- [ ] `db_config.py` updated with credentials
- [ ] Connection test passed
- [ ] Application launched
- [ ] New user registered
- [ ] Can login with new user

---

## 🚀 You're All Set!

1. ✅ Update credentials → `src/db_config.py`
2. ✅ Create database → Run SQL
3. ✅ Test connection → Run Python command
4. ✅ Launch app → `python src/main.py`

**Everything else is automatic!**

---

*FinSmart Advisor - MySQL Backend Ready*
