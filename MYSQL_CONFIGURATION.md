# 🗄️ MySQL Configuration Guide for FinSmart Advisor

## ✅ Changes Made

Your application has been **fully converted to MySQL**:

- ✅ Removed SQLite dependency
- ✅ Updated `db_config.py` for MySQL only
- ✅ Rewritten `database.py` for MySQL compatibility
- ✅ Removed all fallback mechanisms

---

## 🚀 Quick Setup

### Step 1: Update MySQL Credentials

Edit **`src/db_config.py`** and set your credentials:

```python
def create_connection():
    connection = mysql.connector.connect(
        host='localhost',           # Your MySQL host
        user='root',                # Your MySQL username
        password='your_password',   # Your MySQL password
        database='finsmart_advisor'
    )
```

### Step 2: Verify MySQL is Running

**Windows:**
```bash
# Check Services
Services > MySQL80 > Right-click > Start

# Or test connection
mysql -u root -p
# Enter your password
```

**Mac/Linux:**
```bash
mysql -u root -p
# Enter your password
```

### Step 3: Create Database & Tables

Run this SQL in MySQL or MySQL Workbench:

```sql
-- Create database
CREATE DATABASE IF NOT EXISTS finsmart_advisor;
USE finsmart_advisor;

-- Tables will be auto-created by app
-- Just ensure the database exists!
```

### Step 4: Test Connection

```bash
cd c:\Users\Santhosh\OneDrive\Desktop\finsmart\FinSmart_Advisor

python -c "
from src.db_config import create_connection
conn = create_connection()
print('✅ MySQL Connected Successfully!')
conn.close()
"
```

Expected output:
```
✅ Connected to MySQL database successfully!
✅ MySQL Connected Successfully!
```

### Step 5: Launch Application

```bash
python src/main.py
```

---

## 📋 MySQL Configuration Details

### File: `src/db_config.py`

```python
import mysql.connector
from mysql.connector import Error

def create_connection():
    """Create a database connection to MySQL database."""
    connection = None
    try:
        connection = mysql.connector.connect(
            host='localhost',              # MySQL Server Host
            user='root',                   # MySQL Username
            password='',                   # MySQL Password (empty if no password)
            database='finsmart_advisor'    # Database Name
        )
        print("✅ Connected to MySQL database successfully!")
        return connection
    except Error as e:
        print(f"❌ MySQL connection failed: {e}")
        raise Exception(f"MySQL connection failed: {e}")

def close_connection(connection):
    """Close the database connection."""
    if connection:
        connection.close()
        print("Connection to MySQL DB closed")
```

### File: `src/database.py`

Completely rewritten for MySQL:
- Uses `mysql.connector` for connection
- Converts SQL syntax for MySQL (`%s` placeholders)
- Uses `dictionary=True` for named column access
- All CRUD operations compatible with MySQL

---

## 🔧 MySQL Credentials Setup

### Default MySQL (Fresh Installation)
```
Host: localhost
Username: root
Password: (none or what you set during installation)
Database: finsmart_advisor
Port: 3306
```

### Custom MySQL Setup
```
Host: your_server_ip
Username: your_username
Password: your_password
Database: finsmart_advisor
Port: 3306
```

### Update in `db_config.py`
```python
connection = mysql.connector.connect(
    host='your_server_ip',
    user='your_username',
    password='your_password',
    database='finsmart_advisor'
)
```

---

## 📊 Database Schema

Tables automatically created on first run:

```
users
├── id (PRIMARY KEY, AUTO_INCREMENT)
├── username (UNIQUE)
├── email (UNIQUE)
├── password (VARCHAR 255)
├── name
├── created_at
└── updated_at

transactions
├── id (PRIMARY KEY, AUTO_INCREMENT)
├── user_id (FOREIGN KEY)
├── date
├── category
├── amount (DECIMAL 10,2)
├── type (income/expense)
├── description
└── created_at

savings
├── id (PRIMARY KEY, AUTO_INCREMENT)
├── user_id (FOREIGN KEY)
├── goal_name
├── target_amount (DECIMAL 10,2)
├── saved_amount (DECIMAL 10,2)
└── status

budgets
├── id (PRIMARY KEY, AUTO_INCREMENT)
├── user_id (FOREIGN KEY)
├── category
├── limit_amount (DECIMAL 10,2)
├── spent_amount (DECIMAL 10,2)
└── month (YYYY-MM)

predictions
├── id (PRIMARY KEY, AUTO_INCREMENT)
├── user_id (FOREIGN KEY)
├── type
└── result
```

---

## ✨ Key Features

### ✅ Features Now Using MySQL
- User registration & authentication
- Transaction management (income/expenses)
- Savings goals tracking
- Budget management
- Financial predictions
- User isolation (per-user data)

### ✅ Data Integrity
- Foreign key constraints
- Unique constraints on username/email
- Automatic timestamps
- On delete cascade

### ✅ Performance
- Indexed columns
- Connection pooling ready
- Efficient queries
- MySQL-optimized syntax

---

## 🐛 Troubleshooting

### Error: "Access denied for user 'root'@'localhost'"
```
❌ Problem: Wrong password
✅ Solution: Update password in db_config.py
```

### Error: "Unknown database 'finsmart_advisor'"
```
❌ Problem: Database not created
✅ Solution: Run CREATE DATABASE finsmart_advisor;
```

### Error: "Connection timeout"
```
❌ Problem: MySQL not running
✅ Solution: Start MySQL service
```

### Error: "mysql.connector not installed"
```
✅ Solution: pip install mysql-connector-python
```

### Error: "Access denied" during table creation
```
❌ Problem: User lacks CREATE privileges
✅ Solution: GRANT ALL ON finsmart_advisor.* TO 'root'@'localhost';
```

---

## 🔐 Security Notes

### Plain Text Password (Currently)
- Passwords stored as plain text in database
- ⚠️ Not recommended for production

### Recommended for Production
```python
import bcrypt

# Hashing
password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

# Verification
bcrypt.checkpw(password.encode(), password_hash)
```

---

## 📝 Migration from SQLite (If Needed)

If you have data in `finsmart.db`:

```bash
python -c "
import sqlite3
import mysql.connector
from src.db_config import create_connection

# Connect to both
sqlite_conn = sqlite3.connect('finsmart.db')
mysql_conn = create_connection()

sqlite_cursor = sqlite_conn.cursor()
mysql_cursor = mysql_conn.cursor()

# Migrate users
sqlite_cursor.execute('SELECT username, email, password, name FROM users')
for user in sqlite_cursor.fetchall():
    try:
        mysql_cursor.execute(
            'INSERT INTO users (username, email, password, name) VALUES (%s, %s, %s, %s)',
            user
        )
    except:
        pass  # Skip duplicates

mysql_conn.commit()
print('✅ Data migrated to MySQL!')
"
```

---

## ✅ Verification Checklist

- [ ] MySQL installed and running
- [ ] Database created: `finsmart_advisor`
- [ ] `db_config.py` updated with credentials
- [ ] Connection test successful
- [ ] Application launches: `python src/main.py`
- [ ] Can register new user
- [ ] Can login with credentials
- [ ] Can add transactions
- [ ] Can view database data

---

## 🎯 Next Steps

1. ✅ Update `db_config.py` with your credentials
2. ✅ Ensure MySQL is running
3. ✅ Create database: `finsmart_advisor`
4. ✅ Test connection
5. ✅ Launch application
6. ✅ Register and test users

---

## 📞 Support Commands

```bash
# Test MySQL connection
mysql -u root -p

# Check if database exists
SHOW DATABASES;

# Check tables
USE finsmart_advisor;
SHOW TABLES;

# View users
SELECT * FROM users;

# View transactions
SELECT * FROM transactions;

# Delete test data
DELETE FROM users WHERE username = 'test';

# Restart MySQL (Windows)
net stop MySQL80
net start MySQL80
```

---

## Summary

| Item | Status |
|------|--------|
| **Database** | MySQL only |
| **SQLite** | Removed |
| **Credentials** | Needs to be updated |
| **Tables** | Auto-created on first run |
| **Status** | Ready to configure |

**Next Step:** Update credentials in `db_config.py` and run the app!

---

*MySQL Configuration Guide for FinSmart Advisor*
*Last Updated: March 21, 2026*
