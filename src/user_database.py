"""
User Database Manager - SQLite Backend
Handles all user data persistence: profiles, transactions, goals, settings
"""

import sqlite3
import hashlib
import json
from pathlib import Path
from datetime import datetime
import re


class UserDatabase:
    """SQLite database management for user registration and financial data"""
    
    DB_FILE = Path(__file__).parent / "data" / "users.db"
    
    def __init__(self):
        """Initialize database connection"""
        self.DB_FILE.parent.mkdir(parents=True, exist_ok=True)
        self.connection = None
        self.connect()
        self.create_tables()
    
    def connect(self):
        """Create database connection"""
        try:
            self.connection = sqlite3.connect(str(self.DB_FILE))
            self.connection.row_factory = sqlite3.Row
            print(f"✅ Database connected: {self.DB_FILE}")
            return True
        except Exception as e:
            print(f"❌ Database connection failed: {e}")
            return False
    
    def create_tables(self):
        """Create all required tables"""
        cursor = self.connection.cursor()
        try:
            # Users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    currency TEXT DEFAULT '€',
                    monthly_budget REAL,
                    notifications_enabled INTEGER DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Financial Profile table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS financial_profiles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER UNIQUE NOT NULL,
                    monthly_income REAL NOT NULL,
                    income_source TEXT NOT NULL,
                    average_expenses REAL NOT NULL,
                    current_savings REAL NOT NULL,
                    initial_balance REAL NOT NULL,
                    savings_account_balance REAL NOT NULL,
                    wallet_balance REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                )
            ''')
            
            # Expense Categories table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS expense_categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    category_name TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                )
            ''')
            
            # Savings Goals table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS savings_goals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    goal_name TEXT NOT NULL,
                    target_amount REAL NOT NULL,
                    saved_amount REAL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                )
            ''')
            
            # Transactions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    trans_type TEXT NOT NULL,
                    category TEXT NOT NULL,
                    amount REAL NOT NULL,
                    date TEXT DEFAULT CURRENT_DATE,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                )
            ''')
            
            self.connection.commit()
            print("✅ Database tables created successfully")
            return True
        except Exception as e:
            print(f"❌ Error creating tables: {e}")
            return False
    
    def _hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _validate_email(self, email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    # ============ USER REGISTRATION & AUTHENTICATION ============
    
    def register_user(self, full_name, email, password, currency='EUR'):
        """
        Register a new user
        Returns: (success: bool, message: str, user_id: int or None)
        """
        if not self._validate_email(email):
            return False, "❌ Invalid email format", None
        
        # Strip whitespace from passwords to avoid accidental space mismatches
        password = password.strip()
        
        if len(password) < 6:
            return False, "❌ Password must be at least 6 characters", None
        
        cursor = self.connection.cursor()
        try:
            print(f"\n" + "="*60)
            print(f"📝 REGISTRATION PROCESS")
            print(f"="*60)
            print(f"Database file: {self.DB_FILE}")
            print(f"Connection status: {self.connection is not None}")
            
            password_hash = self._hash_password(password)
            print(f"\n📝 Registering user with:")
            print(f"   Full Name: '{full_name}'")
            print(f"   Email: '{email}'")
            print(f"   Password: '{password}'")
            print(f"   Hash: {password_hash[:40]}...")
            print(f"   Currency: {currency}")
            
            print(f"\n📝 Executing INSERT SQL...")
            cursor.execute('''
                INSERT INTO users (full_name, email, password_hash, currency)
                VALUES (?, ?, ?, ?)
            ''', (full_name, email, password_hash, currency))
            
            print(f"✅ INSERT executed, rows affected: {cursor.rowcount}")
            
            print(f"\n📝 Committing transaction...")
            self.connection.commit()
            print(f"✅ Transaction committed")
            
            user_id = cursor.lastrowid
            print(f"✅ New user ID: {user_id}")
            
            # Verify the insert by querying back
            print(f"\n📝 VERIFYING INSERT...")
            cursor.execute('SELECT id, full_name, email FROM users WHERE id = ?', (user_id,))
            verify = cursor.fetchone()
            
            if verify:
                print(f"✅ User verified in database!")
                print(f"   ID: {verify['id']}")
                print(f"   Name: {verify['full_name']}")
                print(f"   Email: {verify['email']}")
            else:
                print(f"❌ VERIFICATION FAILED - User not found after insert!")
                print(f"   This is a critical error!")
            
            print(f"\n" + "="*60)
            print(f"✅ User registered: {email} (ID: {user_id})")
            print(f"="*60 + "\n")
            
            return True, f"✅ Registration successful! User ID: {user_id}", user_id
        except sqlite3.IntegrityError as e:
            print(f"\n❌ INTEGRITY ERROR: {e}")
            print(f"   This usually means email already exists")
            return False, "❌ Email already registered", None
        except Exception as e:
            print(f"\n❌ REGISTRATION ERROR: {e}")
            import traceback
            traceback.print_exc()
            return False, f"❌ Registration error: {e}", None
    
    def authenticate_user(self, email, password):
        """
        Authenticate user login
        Returns: (success: bool, user_id: int or None, user_data: dict or None)
        """
        cursor = self.connection.cursor()
        # Strip whitespace from password to avoid accidental space mismatches
        password = password.strip()
        password_hash = self._hash_password(password)
        
        try:
            # Check if email exists
            cursor.execute('SELECT * FROM users WHERE LOWER(email) = LOWER(?)', (email.strip(),))
            user = cursor.fetchone()
            
            print(f"\n🔐 Authentication Attempt")
            print(f"   Email: '{email}'")
            print(f"   Password: '{password}'")
            print(f"   Hash: {password_hash[:40]}...")
            print(f"   User found in DB: {user is not None}")
            
            if user is None:
                print(f"   ❌ User not found")
                # Log all users for debugging
                cursor.execute('SELECT email FROM users')
                all_users = cursor.fetchall()
                if all_users:
                    print(f"   📝 Available users: {[u[0] for u in all_users]}")
                return False, None, None
            
            print(f"   ✅ User found: {user['full_name']}")
            print(f"   Stored Hash: {user['password_hash'][:40]}...")
            print(f"   Hash match: {user['password_hash'] == password_hash}")
            
            if user['password_hash'] != password_hash:
                print(f"   ❌ Password mismatch")
                print(f"   Stored (full): {user['password_hash']}")
                print(f"   Got (full):    {password_hash}")
                return False, None, None
            
            user_data = {
                'id': user['id'],
                'full_name': user['full_name'],
                'email': user['email'],
                'currency': user['currency']
            }
            
            print(f"   ✅ Authentication successful")
            return True, user['id'], user_data
        except Exception as e:
            print(f"❌ Authentication error: {e}")
            import traceback
            traceback.print_exc()
            return False, None, None
    
    def get_all_users(self):
        """DEBUG: Get all registered users"""
        cursor = self.connection.cursor()
        try:
            cursor.execute('SELECT id, full_name, email, currency FROM users')
            users = cursor.fetchall()
            return [dict(u) for u in users]
        except Exception as e:
            print(f"❌ Error fetching users: {e}")
            return []
    
    def get_user(self, user_id):
        """Get user data by ID"""
        cursor = self.connection.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        return dict(user) if user else None
    
    def is_email_registered(self, email):
        """Check if email is registered"""
        cursor = self.connection.cursor()
        cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
        return cursor.fetchone() is not None
    
    def reset_password(self, email, new_password):
        """Reset user password"""
        cursor = self.connection.cursor()
        # Strip whitespace from passwords to avoid accidental space mismatches
        new_password = new_password.strip()
        password_hash = self._hash_password(new_password)
        
        try:
            cursor.execute('UPDATE users SET password_hash = ? WHERE email = ?', 
                          (password_hash, email))
            self.connection.commit()
            print(f"✅ Password reset for {email}")
            return True
        except Exception as e:
            print(f"❌ Error resetting password: {e}")
            return False
    
    def update_currency(self, user_id, currency):
        """Update user's currency preference"""
        cursor = self.connection.cursor()
        try:
            cursor.execute('UPDATE users SET currency = ? WHERE id = ?', (currency, user_id))
            self.connection.commit()
            print(f"✅ Currency updated to {currency} for user {user_id}")
            return True
        except Exception as e:
            print(f"❌ Error updating currency: {e}")
            return False
    
    def get_currency(self, user_id):
        """Get user's currency preference"""
        cursor = self.connection.cursor()
        cursor.execute('SELECT currency FROM users WHERE id = ?', (user_id,))
        result = cursor.fetchone()
        return result['currency'] if result else '€'
    
    # ============ FINANCIAL PROFILE ============
    
    def save_financial_profile(self, user_id, monthly_income, income_source, 
                               average_expenses, current_savings, initial_balance,
                               savings_account_balance, wallet_balance):
        """Save user's financial profile"""
        cursor = self.connection.cursor()
        try:
            # Check if profile exists
            cursor.execute('SELECT id FROM financial_profiles WHERE user_id = ?', (user_id,))
            existing = cursor.fetchone()
            
            if existing:
                # Update
                cursor.execute('''
                    UPDATE financial_profiles SET
                    monthly_income = ?, income_source = ?, average_expenses = ?,
                    current_savings = ?, initial_balance = ?, savings_account_balance = ?,
                    wallet_balance = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE user_id = ?
                ''', (monthly_income, income_source, average_expenses, current_savings,
                      initial_balance, savings_account_balance, wallet_balance, user_id))
            else:
                # Insert
                cursor.execute('''
                    INSERT INTO financial_profiles (
                        user_id, monthly_income, income_source, average_expenses,
                        current_savings, initial_balance, savings_account_balance, wallet_balance
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (user_id, monthly_income, income_source, average_expenses,
                      current_savings, initial_balance, savings_account_balance, wallet_balance))
            
            self.connection.commit()
            print(f"✅ Financial profile saved for user {user_id}")
            return True
        except Exception as e:
            print(f"❌ Error saving financial profile: {e}")
            return False
    
    def get_financial_profile(self, user_id):
        """Get user's financial profile"""
        cursor = self.connection.cursor()
        cursor.execute('SELECT * FROM financial_profiles WHERE user_id = ?', (user_id,))
        profile = cursor.fetchone()
        return dict(profile) if profile else None
    
    # ============ EXPENSE CATEGORIES ============
    
    def save_expense_categories(self, user_id, categories):
        """Save user's expense categories"""
        cursor = self.connection.cursor()
        try:
            # Clear existing categories
            cursor.execute('DELETE FROM expense_categories WHERE user_id = ?', (user_id,))
            
            # Insert new categories
            for category in categories:
                if category.strip():
                    cursor.execute('''
                        INSERT INTO expense_categories (user_id, category_name)
                        VALUES (?, ?)
                    ''', (user_id, category.strip()))
            
            self.connection.commit()
            print(f"✅ Expense categories saved for user {user_id}: {categories}")
            return True
        except Exception as e:
            print(f"❌ Error saving categories: {e}")
            return False
    
    def get_expense_categories(self, user_id):
        """Get user's expense categories"""
        cursor = self.connection.cursor()
        cursor.execute('SELECT category_name FROM expense_categories WHERE user_id = ? ORDER BY id', (user_id,))
        categories = [row[0] for row in cursor.fetchall()]
        return categories if categories else ['Food', 'Transport', 'Bills', 'Entertainment', 'Others']
    
    # ============ SAVINGS GOALS ============
    
    def add_savings_goal(self, user_id, goal_name, target_amount, saved_amount=0):
        """Add a new savings goal"""
        cursor = self.connection.cursor()
        try:
            cursor.execute('''
                INSERT INTO savings_goals (user_id, goal_name, target_amount, saved_amount)
                VALUES (?, ?, ?, ?)
            ''', (user_id, goal_name, target_amount, saved_amount))
            
            self.connection.commit()
            print(f"✅ Savings goal added: {goal_name} (€{target_amount})")
            return True
        except Exception as e:
            print(f"❌ Error adding savings goal: {e}")
            return False
    
    def get_savings_goals(self, user_id):
        """Get all savings goals for user"""
        cursor = self.connection.cursor()
        cursor.execute('SELECT * FROM savings_goals WHERE user_id = ? ORDER BY id', (user_id,))
        goals = [dict(row) for row in cursor.fetchall()]
        return goals
    
    def delete_savings_goal(self, goal_id):
        """Delete a savings goal"""
        cursor = self.connection.cursor()
        try:
            cursor.execute('DELETE FROM savings_goals WHERE id = ?', (goal_id,))
            self.connection.commit()
            print(f"✅ Savings goal deleted: {goal_id}")
            return True
        except Exception as e:
            print(f"❌ Error deleting goal: {e}")
            return False
    
    # ============ TRANSACTIONS ============
    
    def add_transaction(self, user_id, trans_type, category, amount, date=None, description=""):
        """Add a transaction"""
        cursor = self.connection.cursor()
        try:
            if date is None:
                date = datetime.now().strftime("%Y-%m-%d")
            
            cursor.execute('''
                INSERT INTO transactions (user_id, trans_type, category, amount, date, description)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_id, trans_type, category, amount, date, description))
            
            self.connection.commit()
            print(f"✅ Transaction added: {category} - €{amount:.2f}")
            return True
        except Exception as e:
            print(f"❌ Error adding transaction: {e}")
            return False
    
    def get_transactions(self, user_id, limit=None):
        """Get user's recent transactions"""
        cursor = self.connection.cursor()
        if limit:
            cursor.execute('''
                SELECT * FROM transactions WHERE user_id = ?
                ORDER BY date DESC, created_at DESC LIMIT ?
            ''', (user_id, limit))
        else:
            cursor.execute('''
                SELECT * FROM transactions WHERE user_id = ?
                ORDER BY date DESC, created_at DESC
            ''', (user_id,))
        
        transactions = [dict(row) for row in cursor.fetchall()]
        return transactions
    
    def get_transactions_by_date(self, user_id, start_date=None, end_date=None):
        """Get transactions within a date range"""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT * FROM transactions WHERE user_id = ?
            AND date BETWEEN ? AND ?
            ORDER BY date DESC
        ''', (user_id, start_date, end_date))
        
        transactions = [dict(row) for row in cursor.fetchall()]
        return transactions
    
    def delete_transaction(self, transaction_id):
        """Delete a transaction"""
        cursor = self.connection.cursor()
        try:
            cursor.execute('DELETE FROM transactions WHERE id = ?', (transaction_id,))
            self.connection.commit()
            print(f"✅ Transaction deleted: {transaction_id}")
            return True
        except Exception as e:
            print(f"❌ Error deleting transaction: {e}")
            return False
    
    # ============ FINANCIAL CALCULATIONS ============
    
    def get_balance(self, user_id):
        """Get current balance"""
        profile = self.get_financial_profile(user_id)
        if not profile:
            return 0.0
        
        return float(profile['initial_balance']) + float(profile['savings_account_balance'])
    
    def get_income(self, user_id):
        """Get total income"""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT COALESCE(SUM(amount), 0) as total FROM transactions
            WHERE user_id = ? AND trans_type = 'income'
        ''', (user_id,))
        
        result = cursor.fetchone()
        return float(result[0]) if result else 0.0
    
    def get_expenses(self, user_id):
        """Get total expenses"""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT COALESCE(SUM(amount), 0) as total FROM transactions
            WHERE user_id = ? AND trans_type = 'expense'
        ''', (user_id,))
        
        result = cursor.fetchone()
        return float(result[0]) if result else 0.0
    
    def get_total_savings(self, user_id):
        """Get total savings including goals"""
        profile = self.get_financial_profile(user_id)
        if not profile:
            return 0.0
        
        current_savings = float(profile.get('current_savings', 0))
        wallet = float(profile.get('wallet_balance', 0))
        
        return current_savings + wallet
    
    def get_expenses_by_date(self, user_id, days=8):
        """Get expenses grouped by date for last N days"""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT date, COALESCE(SUM(amount), 0) as total FROM transactions
            WHERE user_id = ? AND trans_type = 'expense'
            GROUP BY date ORDER BY date DESC LIMIT ?
        ''', (user_id, days))
        
        results = cursor.fetchall()
        expenses_by_date = {row[0]: row[1] for row in results}
        
        return expenses_by_date
    
    # ============ SETTINGS ============
    
    def update_user_settings(self, user_id, monthly_budget=None, notifications=None):
        """Update user settings"""
        cursor = self.connection.cursor()
        try:
            updates = []
            params = []
            
            if monthly_budget is not None:
                updates.append('monthly_budget = ?')
                params.append(monthly_budget)
            
            if notifications is not None:
                updates.append('notifications_enabled = ?')
                params.append(1 if notifications else 0)
            
            if not updates:
                return True
            
            params.append(user_id)
            query = f'UPDATE users SET {", ".join(updates)} WHERE id = ?'
            cursor.execute(query, params)
            self.connection.commit()
            print(f"✅ User settings updated")
            return True
        except Exception as e:
            print(f"❌ Error updating settings: {e}")
            return False
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            print("✅ Database connection closed")


# Global database instance
_db_instance = None


def get_user_db():
    """Get or create global database instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = UserDatabase()
    return _db_instance
