"""
Database Module - Core data management for FinSmart Advisor
Handles MySQL database operations and transaction management
"""

import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta
from db_config import create_connection, close_connection

# Global database instance
_db_instance = None

def get_db():
    """Get or create global database instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = DatabaseManager()
    return _db_instance

class DatabaseManager:
    """Manages all database operations for FinSmart Advisor"""

    REQUIRED_DATABASE = "finsmart_advisor"
    
    def __init__(self):
        """Initialize database manager"""
        self.connection = None
        self.initialize_database()
    
    def get_connection(self):
        """Get or create database connection"""
        if self.connection is None:
            try:
                self.connection = create_connection()
                # Safety check: ensure this manager always points to finsmart_advisor
                cursor = self.connection.cursor()
                cursor.execute("SELECT DATABASE()")
                active_db = cursor.fetchone()[0]
                cursor.close()
                if active_db != self.REQUIRED_DATABASE:
                    raise RuntimeError(
                        f"Wrong database selected: {active_db}. Expected: {self.REQUIRED_DATABASE}"
                    )
            except Exception as e:
                print(f"Failed to get MySQL connection: {e}")
                raise
        return self.connection
    
    def initialize_database(self):
        """Initialize database tables if they don't exist"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Create all required tables
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    name VARCHAR(100),
                    currency VARCHAR(8) DEFAULT '€',
                    onboarding_completed TINYINT(1) DEFAULT 0,
                    monthly_budget DECIMAL(12, 2) NULL,
                    notifications_enabled TINYINT(1) DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            ''')

            # Ensure new columns exist for existing databases
            self._ensure_user_columns(cursor)
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    date DATE NOT NULL,
                    category VARCHAR(50),
                    amount DECIMAL(10, 2),
                    type VARCHAR(10),
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS budgets (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    category VARCHAR(50),
                    limit_amount DECIMAL(10, 2),
                    spent_amount DECIMAL(10, 2) DEFAULT 0,
                    month VARCHAR(7),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS savings (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    goal_name VARCHAR(100),
                    target_amount DECIMAL(10, 2),
                    saved_amount DECIMAL(10, 2) DEFAULT 0,
                    status VARCHAR(20),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS predictions (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    type VARCHAR(50),
                    result VARCHAR(255),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            ''')
            
            conn.commit()
            print("✅ Database tables initialized successfully")
        except Error as e:
            print(f"Error initializing database: {e}")
            raise

    def _ensure_user_columns(self, cursor):
        """Add missing columns in users table for backward compatibility."""
        try:
            cursor.execute("SHOW COLUMNS FROM users")
            existing = {row[0] for row in cursor.fetchall()}

            alterations = []
            if 'currency' not in existing:
                alterations.append("ADD COLUMN currency VARCHAR(8) DEFAULT '€'")
            if 'onboarding_completed' not in existing:
                alterations.append("ADD COLUMN onboarding_completed TINYINT(1) DEFAULT 0")
            if 'monthly_budget' not in existing:
                alterations.append("ADD COLUMN monthly_budget DECIMAL(12, 2) NULL")
            if 'notifications_enabled' not in existing:
                alterations.append("ADD COLUMN notifications_enabled TINYINT(1) DEFAULT 1")

            for alter in alterations:
                cursor.execute(f"ALTER TABLE users {alter}")
                print(f"✅ users table altered: {alter}")
        except Error as e:
            print(f"⚠️ Could not ensure users columns: {e}")
    
    # ==================== USER MANAGEMENT ====================
    
    def register_user(self, username, email, password, name):
        """Register a new user with plain text password in MySQL users table."""
        cursor = None
        try:
            # Normalize and validate input
            name = (name or "").strip()
            email = (email or "").strip().lower()
            username = (username or email).strip().lower()
            password = (password or "").strip()

            print("\n🧾 REGISTER ATTEMPT")
            print(f"   Name: {name}")
            print(f"   Email: {email}")
            print(f"   Username: {username}")
            print(f"   Password length: {len(password)}")

            if not name or not email or not password:
                return False, "Name, email, and password are required"

            conn = self.get_connection()
            cursor = conn.cursor()

            # Check duplicate email (case-insensitive)
            cursor.execute(
                "SELECT id FROM users WHERE LOWER(email) = LOWER(%s)",
                (email,)
            )
            existing = cursor.fetchone()
            if existing:
                print(f"   ❌ Duplicate email detected: {email}")
                return False, "Email already registered. Please login or use another email."

            # Insert into authentication users table
            cursor.execute('''
                INSERT INTO users (username, email, password, name)
                VALUES (%s, %s, %s, %s)
            ''', (username, email, password, name))

            conn.commit()
            user_id = cursor.lastrowid
            print(f"   ✅ Insert committed. user_id={user_id}")

            # Post-insert verification (critical)
            cursor.execute('''
                SELECT id, username, email, name
                FROM users
                WHERE id = %s
            ''', (user_id,))
            verify = cursor.fetchone()
            if not verify:
                return False, "Registration failed: user not found after insert"

            # Create initial savings goals
            self._create_default_savings_goals(user_id)

            print(f"✅ User {username} registered successfully!")
            return True, user_id
        except Error as e:
            print(f"❌ Registration error: {str(e)}")
            return False, str(e)
        finally:
            if cursor is not None:
                try:
                    cursor.close()
                except Exception:
                    pass
    
    def authenticate_user(self, identifier, password):
        """Authenticate user by email OR username and return user_id.

        Args:
            identifier: User email or username
            password: User password

        Returns:
            (success: bool, result: user_id or error_message)
        """
        cursor = None
        try:
            identifier = (identifier or "").strip().lower()
            password = (password or "").strip()

            print(f"\n🔐 LOGIN ATTEMPT")
            print("Entered identifier:", identifier)
            print(f"   Password length: {len(password)} chars")

            conn = self.get_connection()
            cursor = conn.cursor()

            # Try email first (UI asks for email), then username for backward compatibility.
            sql = '''
                SELECT id, name, password
                FROM users
                WHERE LOWER(email) = LOWER(%s)
                   OR LOWER(username) = LOWER(%s)
                ORDER BY CASE WHEN LOWER(email) = LOWER(%s) THEN 0 ELSE 1 END
                LIMIT 1
            '''

            print(f"   SQL: {sql}")
            cursor.execute(sql, (identifier, identifier, identifier))
            result = cursor.fetchone()
            print("DB result:", result)

            if not result:
                print(f"   ❌ User not found in database: {identifier}")
                print(f"\n   Available users in database:")
                cursor.execute('SELECT id, username, email, name FROM users')
                all_users = cursor.fetchall()
                if all_users:
                    for user in all_users:
                        print(f"      - ID {user[0]}: username={user[1]}, email={user[2]} ({user[3]})")
                else:
                    print(f"      - No users found in database")
                return False, "User not found. Please register first."

            user_id, user_name, db_password = result
            print(f"   ✅ User found: {user_name} (ID: {user_id})")

            if password == db_password:
                print(f"   ✅ Password correct!")
                print(f"   ✅ Authentication successful\n")
                return True, user_id

            print(f"   ❌ Password incorrect!\n")
            return False, "Incorrect password"

        except Error as e:
            print(f"❌ Database error during authentication: {str(e)}")
            return False, f"Database error: {str(e)}"
        finally:
            if cursor is not None:
                try:
                    cursor.close()
                except Exception:
                    pass
    
    def get_user_info(self, user_id):
        """Get user information"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, username, email, name 
                FROM users 
                WHERE id = %s
            ''', (user_id,))
            
            result = cursor.fetchone()
            if result:
                return {
                    'id': result[0],
                    'username': result[1],
                    'email': result[2],
                    'name': result[3]
                }
            return None
        except Error as e:
            print(f"Error getting user info: {e}")
            return None

    def get_user(self, user_id):
        """Get full user record compatible with settings UI."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute('''
                SELECT id, username, email, name, created_at, currency,
                       monthly_budget, notifications_enabled
                FROM users
                WHERE id = %s
            ''', (user_id,))
            row = cursor.fetchone()
            if not row:
                return None

            # Normalize keys expected by legacy UI code
            row['full_name'] = row.get('name')
            return row
        except Error as e:
            print(f"Error getting user: {e}")
            return None

    def get_financial_profile(self, user_id):
        """Return a computed financial profile compatible with settings UI."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            month_start = datetime.now().strftime('%Y-%m-01')

            cursor.execute('''
                SELECT COALESCE(SUM(amount), 0)
                FROM transactions
                WHERE user_id = %s AND type = 'income' AND date >= %s
            ''', (user_id, month_start))
            monthly_income = float(cursor.fetchone()[0] or 0)

            cursor.execute('''
                SELECT COALESCE(SUM(amount), 0)
                FROM transactions
                WHERE user_id = %s AND type = 'expense' AND date >= %s
            ''', (user_id, month_start))
            average_expenses = float(cursor.fetchone()[0] or 0)

            profile = {
                'monthly_income': monthly_income,
                'income_source': 'Recorded Transactions',
                'average_expenses': average_expenses,
            }
            return profile
        except Error as e:
            print(f"Error getting financial profile: {e}")
            return None

    def get_currency(self, user_id):
        """Get user currency preference."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT currency FROM users WHERE id = %s", (user_id,))
            row = cursor.fetchone()
            return row[0] if row and row[0] else '€'
        except Error as e:
            print(f"Error getting currency: {e}")
            return '€'

    def update_currency(self, user_id, currency):
        """Update user currency preference."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET currency = %s WHERE id = %s", (currency, user_id))
            conn.commit()
            print(f"✅ Currency updated: user={user_id}, currency={currency}")
            return True
        except Error as e:
            print(f"Error updating currency: {e}")
            return False

    def is_onboarding_completed(self, user_id):
        """Check whether onboarding is completed for a user."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT onboarding_completed FROM users WHERE id = %s", (user_id,))
            row = cursor.fetchone()
            return bool(row[0]) if row else False
        except Error as e:
            print(f"Error checking onboarding flag: {e}")
            return False

    def set_onboarding_completed(self, user_id, completed=True):
        """Set onboarding completion status for a user."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE users SET onboarding_completed = %s WHERE id = %s",
                (1 if completed else 0, user_id)
            )
            conn.commit()
            print(f"✅ Onboarding status updated: user={user_id}, completed={completed}")
            return True
        except Error as e:
            print(f"Error updating onboarding flag: {e}")
            return False

    def update_user_settings(self, user_id, monthly_budget=None, notifications=None):
        """Update user-level settings in users table."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            updates = []
            params = []
            if monthly_budget is not None:
                updates.append("monthly_budget = %s")
                params.append(monthly_budget)
                self.upsert_monthly_budget(user_id, float(monthly_budget), "General")
            if notifications is not None:
                updates.append("notifications_enabled = %s")
                params.append(1 if notifications else 0)

            if not updates:
                return True

            params.append(user_id)
            sql = f"UPDATE users SET {', '.join(updates)} WHERE id = %s"
            cursor.execute(sql, tuple(params))
            conn.commit()
            return True
        except Error as e:
            print(f"Error updating user settings: {e}")
            return False
    
    # ==================== TRANSACTION MANAGEMENT ====================
    
    def add_transaction(self, user_id, category, amount, trans_type, description=""):
        """Add a new transaction"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            today = datetime.now().strftime('%Y-%m-%d')
            
            cursor.execute('''
                INSERT INTO transactions (user_id, date, category, amount, type, description)
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (user_id, today, category, amount, trans_type, description))
            
            conn.commit()
            print(f"✅ Transaction added: {category} - €{amount}")
            return True
        except Error as e:
            print(f"Error adding transaction: {e}")
            return False

    def get_transactions(self, user_id, limit=None):
        """Compatibility wrapper for consumers expecting get_transactions()."""
        rows = self.get_recent_transactions(user_id, limit) if limit else self.get_all_transactions(user_id)
        normalized = []
        for row in rows:
            normalized.append({
                'id': row.get('id'),
                'date': row.get('date'),
                'category': row.get('category'),
                'amount': float(row.get('amount', 0) or 0),
                'trans_type': row.get('type'),
                'description': row.get('description')
            })
        return normalized

    def get_balance(self, user_id):
        """Compatibility alias for current balance."""
        return self.get_current_balance(user_id)

    def get_income(self, user_id):
        """Compatibility alias for total income."""
        return self.get_total_income(user_id)

    def get_expenses(self, user_id):
        """Compatibility alias for total expenses."""
        return self.get_total_expenses(user_id)

    def get_total_savings(self, user_id):
        """Get total saved amount across all savings goals."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT COALESCE(SUM(saved_amount), 0)
                FROM savings
                WHERE user_id = %s
            ''', (user_id,))
            result = cursor.fetchone()[0]
            return float(result) if result else 0
        except Error as e:
            print(f"Error getting total savings: {e}")
            return 0

    def get_expenses_by_date(self, user_id):
        """Get expenses grouped by date."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT date, COALESCE(SUM(amount), 0)
                FROM transactions
                WHERE user_id = %s AND type = 'expense'
                GROUP BY date
                ORDER BY date
            ''', (user_id,))
            rows = cursor.fetchall()
            return {str(row[0]): float(row[1] or 0) for row in rows}
        except Error as e:
            print(f"Error getting expenses by date: {e}")
            return {}
    
    def get_recent_transactions(self, user_id, limit=10):
        """Get recent transactions for a user"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute('''
                SELECT id, date, category, amount, type, description
                FROM transactions
                WHERE user_id = %s
                ORDER BY date DESC
                LIMIT %s
            ''', (user_id, limit))
            
            return cursor.fetchall()
        except Error as e:
            print(f"Error getting transactions: {e}")
            return []
    
    def get_all_transactions(self, user_id):
        """Get all transactions for a user"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute('''
                SELECT id, date, category, amount, type, description
                FROM transactions
                WHERE user_id = %s
                ORDER BY date DESC
            ''', (user_id,))
            
            return cursor.fetchall()
        except Error as e:
            print(f"Error getting all transactions: {e}")
            return []
    
    def get_current_balance(self, user_id):
        """Get current balance (income - expenses)"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Get total income
            cursor.execute('''
                SELECT COALESCE(SUM(amount), 0) FROM transactions
                WHERE user_id = %s AND type = 'income'
            ''', (user_id,))
            income = cursor.fetchone()[0] or 0
            
            # Get total expenses
            cursor.execute('''
                SELECT COALESCE(SUM(amount), 0) FROM transactions
                WHERE user_id = %s AND type = 'expense'
            ''', (user_id,))
            expenses = cursor.fetchone()[0] or 0
            
            balance = float(income) - float(expenses)
            return balance
        except Error as e:
            print(f"Error calculating balance: {e}")
            return 0
    
    def get_total_income(self, user_id):
        """Get total income"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT COALESCE(SUM(amount), 0) FROM transactions
                WHERE user_id = %s AND type = 'income'
            ''', (user_id,))
            
            result = cursor.fetchone()[0]
            return float(result) if result else 0
        except Error as e:
            print(f"Error getting total income: {e}")
            return 0
    
    def get_total_expenses(self, user_id):
        """Get total expenses"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT COALESCE(SUM(amount), 0) FROM transactions
                WHERE user_id = %s AND type = 'expense'
            ''', (user_id,))
            
            result = cursor.fetchone()[0]
            return float(result) if result else 0
        except Error as e:
            print(f"Error getting total expenses: {e}")
            return 0
    
    def get_expenses_by_category(self, user_id):
        """Get expenses breakdown by category"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute('''
                SELECT category, SUM(amount) as total
                FROM transactions
                WHERE user_id = %s AND type = 'expense'
                GROUP BY category
            ''', (user_id,))
            
            results = cursor.fetchall()
            return {row['category']: float(row['total']) for row in results}
        except Error as e:
            print(f"Error getting expenses by category: {e}")
            return {}
    
    # ==================== SAVINGS MANAGEMENT ====================
    
    def add_savings_goal(self, user_id, goal_name, target_amount):
        """Add a new savings goal"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO savings (user_id, goal_name, target_amount, status)
                VALUES (%s, %s, %s, 'active')
            ''', (user_id, goal_name, target_amount))
            
            conn.commit()
            print(f"✅ Savings goal created: {goal_name}")
            return True
        except Error as e:
            print(f"Error adding savings goal: {e}")
            return False
    
    def get_savings_goals(self, user_id):
        """Get all savings goals for a user"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute('''
                SELECT id, goal_name, target_amount, saved_amount, status
                FROM savings
                WHERE user_id = %s
            ''', (user_id,))
            
            return cursor.fetchall()
        except Error as e:
            print(f"Error getting savings goals: {e}")
            return []
    
    def update_savings(self, user_id, goal_id, saved_amount):
        """Update savings goal progress"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE savings
                SET saved_amount = %s
                WHERE id = %s AND user_id = %s
            ''', (saved_amount, goal_id, user_id))
            
            conn.commit()
            return True
        except Error as e:
            print(f"Error updating savings: {e}")
            return False
    
    def _create_default_savings_goals(self, user_id):
        """Create default savings goals for new user"""
        default_goals = [
            ("Emergency Fund", 5000),
            ("Vacation Fund", 3000),
            ("Home Fund", 50000)
        ]
        
        for goal_name, target_amount in default_goals:
            self.add_savings_goal(user_id, goal_name, target_amount)
    
    # ==================== BUDGET MANAGEMENT ====================
    
    def add_budget(self, user_id, category, limit_amount):
        """Add a new budget"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            month = datetime.now().strftime('%Y-%m')
            
            cursor.execute('''
                INSERT INTO budgets (user_id, category, limit_amount, month)
                VALUES (%s, %s, %s, %s)
            ''', (user_id, category, limit_amount, month))
            
            conn.commit()
            return True
        except Error as e:
            print(f"Error adding budget: {e}")
            return False

    def upsert_monthly_budget(self, user_id, limit_amount, category="General"):
        """Create or update budget for a category in the current month."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            month = datetime.now().strftime('%Y-%m')
            cursor.execute('''
                SELECT id FROM budgets
                WHERE user_id = %s AND category = %s AND month = %s
            ''', (user_id, category, month))
            row = cursor.fetchone()

            if row:
                cursor.execute('''
                    UPDATE budgets
                    SET limit_amount = %s
                    WHERE id = %s
                ''', (limit_amount, row[0]))
            else:
                cursor.execute('''
                    INSERT INTO budgets (user_id, category, limit_amount, month)
                    VALUES (%s, %s, %s, %s)
                ''', (user_id, category, limit_amount, month))

            conn.commit()
            print(f"✅ Budget saved: {category} = {limit_amount} ({month})")
            return True
        except Error as e:
            print(f"Error upserting budget: {e}")
            return False
    
    def get_budgets(self, user_id):
        """Get budgets for current month"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor(dictionary=True)
            
            month = datetime.now().strftime('%Y-%m')
            
            cursor.execute('''
                SELECT id, category, limit_amount, spent_amount
                FROM budgets
                WHERE user_id = %s AND month = %s
            ''', (user_id, month))
            
            return cursor.fetchall()
        except Error as e:
            print(f"Error getting budgets: {e}")
            return []
    
    # ==================== PREDICTION MANAGEMENT ====================
    
    def save_prediction(self, user_id, prediction_type, result):
        """Save prediction result"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO predictions (user_id, type, result)
                VALUES (%s, %s, %s)
            ''', (user_id, prediction_type, result))
            
            conn.commit()
            return True
        except Error as e:
            print(f"Error saving prediction: {e}")
            return False
    
    def get_latest_predictions(self, user_id, limit=5):
        """Get latest predictions"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute('''
                SELECT type, result, created_at
                FROM predictions
                WHERE user_id = %s
                ORDER BY created_at DESC
                LIMIT %s
            ''', (user_id, limit))
            
            return cursor.fetchall()
        except Error as e:
            print(f"Error getting predictions: {e}")
            return []
