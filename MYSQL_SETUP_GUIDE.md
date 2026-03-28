# 🔧 MySQL Setup Guide for FinSmart Advisor

## Step 1: Get Your MySQL Credentials

### If MySQL is Already Running:
You need:
- **Host:** localhost (or your server IP)
- **Username:** root (default) or your custom username
- **Password:** Your MySQL password
- **Port:** 3306 (default)

### If MySQL is NOT Installed:

**Windows:**
1. Download: https://dev.mysql.com/downloads/mysql/
2. Run installer
3. Remember the root password you set
4. MySQL will run as a service

**Mac:**
```bash
brew install mysql
brew services start mysql
mysql_secure_installation  # Set root password
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install mysql-server
sudo mysql_secure_installation
```

---

## Step 2: Verify MySQL is Running

### Windows:
```bash
# Check if MySQL service is running
Services > MySQL80 (should be green/running)

# Or test connection:
mysql -u root -p
# Enter your password
```

### Mac/Linux:
```bash
mysql -u root -p
# Enter your password
```

---

## Step 3: Create the Database

### Option A: Using MySQL Command Line

```bash
# Connect to MySQL
mysql -u root -p

# Enter your password, then run:
CREATE DATABASE IF NOT EXISTS finsmart_advisor;
USE finsmart_advisor;

# Create tables (see step 4 below)
```

### Option B: Using MySQL Workbench (GUI)
1. Download: https://dev.mysql.com/downloads/workbench/
2. Connect with your credentials
3. Right-click Databases → Create New Database
4. Name it: `finsmart_advisor`
5. Run the SQL script (see step 4)

---

## Step 4: Create Database Tables

Run this SQL in MySQL:

```sql
USE finsmart_advisor;

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Transactions Table
CREATE TABLE IF NOT EXISTS transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    date DATE NOT NULL,
    category VARCHAR(50),
    amount DECIMAL(10, 2),
    type VARCHAR(10),  -- 'income' or 'expense'
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Budgets Table
CREATE TABLE IF NOT EXISTS budgets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    category VARCHAR(50),
    limit_amount DECIMAL(10, 2),
    spent_amount DECIMAL(10, 2) DEFAULT 0,
    month VARCHAR(7),  -- 'YYYY-MM'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Savings Table
CREATE TABLE IF NOT EXISTS savings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    goal_name VARCHAR(100),
    target_amount DECIMAL(10, 2),
    saved_amount DECIMAL(10, 2) DEFAULT 0,
    status VARCHAR(20),  -- 'active' or 'completed'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Predictions Table
CREATE TABLE IF NOT EXISTS predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    type VARCHAR(50),
    result VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Create indexes for better performance
CREATE INDEX idx_user_id ON transactions(user_id);
CREATE INDEX idx_user_id_budgets ON budgets(user_id);
CREATE INDEX idx_user_id_savings ON savings(user_id);
CREATE INDEX idx_user_id_predictions ON predictions(user_id);
```

---

## Step 5: Update FinSmart Application

### Update: `src/db_config.py`

Replace credentials with your MySQL info:

```python
def create_connection():
    """Create a database connection to MySQL"""
    connection = None
    try:
        connection = mysql.connector.connect(
            host='localhost',          # Your MySQL host
            user='root',               # Your MySQL username
            password='your_password',  # Your MySQL password
            database='finsmart_advisor'
        )
        print("✅ Connected to MySQL successfully!")
        return connection
    except Error as e:
        print(f"❌ MySQL Connection Error: {e}")
        raise Exception(f"Failed to connect to MySQL: {e}")
```

---

## Step 6: Verify Connection

Run this test:

```bash
cd c:\Users\Santhosh\OneDrive\Desktop\finsmart\FinSmart_Advisor

python -c "from src.db_config import create_connection; conn = create_connection(); print('✅ MySQL connection successful!'); conn.close()"
```

Expected output:
```
✅ Connected to MySQL successfully!
✅ MySQL connection successful!
```

---

## Step 7: Migrate Data (Optional)

If you have data in SQLite, migrate it to MySQL:

```bash
python -c "
import sqlite3
import mysql.connector
from src.db_config import create_connection

# Connect to both databases
sqlite_conn = sqlite3.connect('finsmart.db')
mysql_conn = create_connection()

# Migrate users
sqlite_cursor = sqlite_conn.cursor()
mysql_cursor = mysql_conn.cursor()

# Get SQLite users
sqlite_cursor.execute('SELECT username, email, password, name FROM users')
users = sqlite_cursor.fetchall()

# Insert to MySQL
for user in users:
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

## Troubleshooting

### Error: "Access denied for user 'root'@'localhost'"
- ❌ Wrong password
- ✅ Solution: Use correct MySQL password

### Error: "Unknown database 'finsmart_advisor'"
- ❌ Database not created
- ✅ Solution: Run CREATE DATABASE command (Step 4)

### Error: "Connection timeout"
- ❌ MySQL not running
- ✅ Solution: Start MySQL service

### Error: "mysql.connector not installed"
```bash
pip install mysql-connector-python
```

---

## Quick Setup Checklist

- [ ] MySQL installed and running
- [ ] Database created: `finsmart_advisor`
- [ ] Tables created (run SQL script)
- [ ] `db_config.py` updated with credentials
- [ ] Connection test successful
- [ ] Application launched: `python src/main.py`
- [ ] Register/login test successful

---

## Common MySQL Commands

```bash
# Start MySQL (Windows)
net start MySQL80

# Connect to MySQL
mysql -u root -p

# List databases
SHOW DATABASES;

# Select database
USE finsmart_advisor;

# List tables
SHOW TABLES;

# Check table structure
DESCRIBE users;

# View all users
SELECT * FROM users;

# Exit MySQL
EXIT;
```

---

## MySQL Credentials Template

Fill this in with your info:

```
Host: localhost
Username: root
Password: _______________
Database: finsmart_advisor
Port: 3306
```

---

## Support

If you have issues:
1. Check MySQL is running
2. Verify credentials in `db_config.py`
3. Check database tables exist
4. Run the connection test
5. Check application error messages

**Next Step:** Reply with your MySQL credentials and I'll update the config for you!

---

*Setup Guide for FinSmart Advisor*
*Last Updated: March 21, 2026*
