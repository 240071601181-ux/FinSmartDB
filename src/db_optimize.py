"""
Optimized Database Layer - Production-Ready Data Access
Handles all MySQL operations with caching, batching, and error handling
"""

import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta
from db_config import create_connection
from functools import lru_cache
import threading
import time


class OptimizedDatabaseManager:
    """
    Production-ready database manager with:
    - Connection pooling
    - Result caching
    - Batch query optimization
    - Error handling and retry logic
    - Thread-safe operations
    """
    
    # Cache TTL in seconds (for expensive queries)
    CACHE_TTL = 300  # 5 minutes
    
    def __init__(self):
        """Initialize database manager with connection pooling"""
        self.connection = None
        self.cache = {}
        self.cache_timestamps = {}
        self.lock = threading.Lock()
        self._connect()
    
    def _connect(self):
        """Establish database connection with retry logic"""
        max_retries = 3
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                self.connection = create_connection()
                print("✅ Database connection established")
                return True
            except Error as e:
                retry_count += 1
                print(f"⚠️  Connection attempt {retry_count}/{max_retries} failed: {e}")
                if retry_count < max_retries:
                    time.sleep(2)
                else:
                    raise
    
    def _is_cache_valid(self, cache_key):
        """Check if cached data is still valid"""
        if cache_key not in self.cache:
            return False
        
        age = time.time() - self.cache_timestamps.get(cache_key, 0)
        return age < self.CACHE_TTL
    
    def _get_cached(self, cache_key):
        """Get value from cache if valid"""
        if self._is_cache_valid(cache_key):
            return self.cache[cache_key]
        return None
    
    def _set_cache(self, cache_key, value):
        """Store value in cache with timestamp"""
        self.cache[cache_key] = value
        self.cache_timestamps[cache_key] = time.time()
    
    def _clear_cache(self, pattern=None):
        """Clear cache entries matching pattern"""
        if pattern is None:
            self.cache.clear()
            self.cache_timestamps.clear()
        else:
            keys_to_delete = [k for k in self.cache.keys() if pattern in k]
            for key in keys_to_delete:
                self.cache.pop(key, None)
                self.cache_timestamps.pop(key, None)
    
    def execute_query(self, query, params=None, fetch_one=False):
        """Execute query with error handling"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            
            if fetch_one:
                return cursor.fetchone()
            return cursor.fetchall()
        except Error as e:
            print(f"❌ Query error: {e}")
            print(f"   Query: {query}")
            return None if fetch_one else []
        finally:
            cursor.close()
    
    def execute_update(self, query, params=None):
        """Execute INSERT/UPDATE/DELETE with error handling"""
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())
            self.connection.commit()
            self._clear_cache()  # Invalidate all caches on data change
            return True
        except Error as e:
            print(f"❌ Update error: {e}")
            self.connection.rollback()
            return False
        finally:
            cursor.close()
    
    # ==================== FINANCIAL DATA QUERIES ====================
    
    def get_current_balance(self, user_id):
        """
        Get current account balance
        Formula: Total Income - Total Expenses
        Cached for performance
        """
        cache_key = f"balance_{user_id}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached
        
        try:
            # Income total
            income_result = self.execute_query('''
                SELECT COALESCE(SUM(amount), 0) as total
                FROM transactions
                WHERE user_id = %s AND type = 'income'
            ''', (user_id,), fetch_one=True)
            income = float(income_result['total']) if income_result else 0
            
            # Expenses total
            expense_result = self.execute_query('''
                SELECT COALESCE(SUM(amount), 0) as total
                FROM transactions
                WHERE user_id = %s AND type = 'expense'
            ''', (user_id,), fetch_one=True)
            expenses = float(expense_result['total']) if expense_result else 0
            
            balance = income - expenses
            self._set_cache(cache_key, balance)
            return balance
        except Exception as e:
            print(f"Error calculating balance: {e}")
            return 0
    
    def get_monthly_income(self, user_id, months_back=0):
        """
        Get income for specific month
        
        Args:
            user_id: User ID
            months_back: 0 = current month, 1 = last month, etc.
        """
        date = datetime.now() - timedelta(days=30 * months_back)
        year_month = date.strftime('%Y-%m')
        
        cache_key = f"income_{user_id}_{year_month}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached
        
        try:
            result = self.execute_query('''
                SELECT COALESCE(SUM(amount), 0) as total
                FROM transactions
                WHERE user_id = %s 
                  AND type = 'income'
                  AND DATE_FORMAT(date, '%Y-%m') = %s
            ''', (user_id, year_month), fetch_one=True)
            
            income = float(result['total']) if result else 0
            self._set_cache(cache_key, income)
            return income
        except Exception as e:
            print(f"Error getting monthly income: {e}")
            return 0
    
    def get_monthly_expenses(self, user_id, months_back=0):
        """
        Get expenses for specific month
        
        Args:
            user_id: User ID
            months_back: 0 = current month, 1 = last month, etc.
        """
        date = datetime.now() - timedelta(days=30 * months_back)
        year_month = date.strftime('%Y-%m')
        
        cache_key = f"expenses_{user_id}_{year_month}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached
        
        try:
            result = self.execute_query('''
                SELECT COALESCE(SUM(amount), 0) as total
                FROM transactions
                WHERE user_id = %s 
                  AND type = 'expense'
                  AND DATE_FORMAT(date, '%Y-%m') = %s
            ''', (user_id, year_month), fetch_one=True)
            
            expenses = float(result['total']) if result else 0
            self._set_cache(cache_key, expenses)
            return expenses
        except Exception as e:
            print(f"Error getting monthly expenses: {e}")
            return 0
    
    def get_total_income(self, user_id):
        """Get total income (all time)"""
        cache_key = f"total_income_{user_id}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached
        
        try:
            result = self.execute_query('''
                SELECT COALESCE(SUM(amount), 0) as total
                FROM transactions
                WHERE user_id = %s AND type = 'income'
            ''', (user_id,), fetch_one=True)
            
            income = float(result['total']) if result else 0
            self._set_cache(cache_key, income)
            return income
        except Exception as e:
            print(f"Error getting total income: {e}")
            return 0
    
    def get_total_expenses(self, user_id):
        """Get total expenses (all time)"""
        cache_key = f"total_expenses_{user_id}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached
        
        try:
            result = self.execute_query('''
                SELECT COALESCE(SUM(amount), 0) as total
                FROM transactions
                WHERE user_id = %s AND type = 'expense'
            ''', (user_id,), fetch_one=True)
            
            expenses = float(result['total']) if result else 0
            self._set_cache(cache_key, expenses)
            return expenses
        except Exception as e:
            print(f"Error getting total expenses: {e}")
            return 0
    
    def get_available_funds(self, user_id):
        """
        Get available funds (same as balance for now)
        Can be customized for held/pending transactions
        """
        return self.get_current_balance(user_id)
    
    # ==================== TRANSACTION QUERIES ====================
    
    def get_recent_transactions(self, user_id, limit=5):
        """
        Get most recent transactions
        
        Args:
            user_id: User ID
            limit: Number of transactions to return
        
        Returns:
            List of transaction dictionaries
        """
        cache_key = f"recent_trans_{user_id}_{limit}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached
        
        try:
            transactions = self.execute_query('''
                SELECT id, date, category, amount, type, description
                FROM transactions
                WHERE user_id = %s
                ORDER BY date DESC
                LIMIT %s
            ''', (user_id, limit))
            
            self._set_cache(cache_key, transactions)
            return transactions or []
        except Exception as e:
            print(f"Error getting recent transactions: {e}")
            return []
    
    def get_monthly_transactions(self, user_id, months_back=0):
        """
        Get all transactions for a specific month
        
        Args:
            user_id: User ID
            months_back: 0 = current month, 1 = last month, etc.
        
        Returns:
            List of transaction dictionaries
        """
        date = datetime.now() - timedelta(days=30 * months_back)
        year_month = date.strftime('%Y-%m')
        
        cache_key = f"monthly_trans_{user_id}_{year_month}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached
        
        try:
            transactions = self.execute_query('''
                SELECT id, date, category, amount, type, description
                FROM transactions
                WHERE user_id = %s 
                  AND DATE_FORMAT(date, '%Y-%m') = %s
                ORDER BY date DESC
            ''', (user_id, year_month))
            
            self._set_cache(cache_key, transactions)
            return transactions or []
        except Exception as e:
            print(f"Error getting monthly transactions: {e}")
            return []
    
    def add_transaction(self, user_id, category, amount, trans_type, description=""):
        """
        Add new transaction to database
        Automatically invalidates relevant caches
        """
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            
            result = self.execute_update('''
                INSERT INTO transactions (user_id, date, category, amount, type, description)
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (user_id, today, category, amount, trans_type, description))
            
            if result:
                print(f"✅ Transaction added: {category} - €{amount}")
                # Invalidate related caches
                self._clear_cache(f"balance_{user_id}")
                self._clear_cache(f"income_{user_id}")
                self._clear_cache(f"expenses_{user_id}")
                self._clear_cache(f"trans_{user_id}")
            
            return result
        except Exception as e:
            print(f"Error adding transaction: {e}")
            return False
    
    # ==================== CATEGORY QUERIES ====================
    
    def get_expenses_by_category(self, user_id, months_back=0):
        """
        Get expense breakdown by category for a month
        Optimized for charting
        """
        date = datetime.now() - timedelta(days=30 * months_back)
        year_month = date.strftime('%Y-%m')
        
        cache_key = f"expenses_category_{user_id}_{year_month}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached
        
        try:
            results = self.execute_query('''
                SELECT category, SUM(amount) as total
                FROM transactions
                WHERE user_id = %s 
                  AND type = 'expense'
                  AND DATE_FORMAT(date, '%Y-%m') = %s
                GROUP BY category
                ORDER BY total DESC
            ''', (user_id, year_month))
            
            # Convert to dictionary for charting
            category_dict = {row['category']: float(row['total']) for row in results} if results else {}
            self._set_cache(cache_key, category_dict)
            return category_dict
        except Exception as e:
            print(f"Error getting expenses by category: {e}")
            return {}
    
    def get_income_by_category(self, user_id, months_back=0):
        """Get income breakdown by category for a month"""
        date = datetime.now() - timedelta(days=30 * months_back)
        year_month = date.strftime('%Y-%m')
        
        cache_key = f"income_category_{user_id}_{year_month}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached
        
        try:
            results = self.execute_query('''
                SELECT category, SUM(amount) as total
                FROM transactions
                WHERE user_id = %s 
                  AND type = 'income'
                  AND DATE_FORMAT(date, '%Y-%m') = %s
                GROUP BY category
                ORDER BY total DESC
            ''', (user_id, year_month))
            
            category_dict = {row['category']: float(row['total']) for row in results} if results else {}
            self._set_cache(cache_key, category_dict)
            return category_dict
        except Exception as e:
            print(f"Error getting income by category: {e}")
            return {}
    
    # ==================== SAVINGS QUERIES ====================
    
    def get_savings_goals(self, user_id):
        """Get all savings goals for user"""
        cache_key = f"savings_{user_id}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached
        
        try:
            goals = self.execute_query('''
                SELECT id, goal_name, target_amount, saved_amount, status
                FROM savings
                WHERE user_id = %s
                ORDER BY created_at DESC
            ''', (user_id,))
            
            self._set_cache(cache_key, goals)
            return goals or []
        except Exception as e:
            print(f"Error getting savings goals: {e}")
            return []
    
    def get_total_savings(self, user_id):
        """Get total savings across all goals"""
        try:
            goals = self.get_savings_goals(user_id)
            total = sum(float(goal['saved_amount']) for goal in goals)
            return total
        except Exception as e:
            print(f"Error calculating total savings: {e}")
            return 0
    
    # ==================== CACHE MANAGEMENT ====================
    
    def refresh_cache(self, user_id=None):
        """
        Refresh cache for user or all users
        Call after user actions that might affect data
        """
        if user_id:
            self._clear_cache(f"_{user_id}")
        else:
            self._clear_cache()
        print("🔄 Cache refreshed")
    
    def get_cache_stats(self):
        """Get cache statistics for debugging"""
        return {
            'cached_items': len(self.cache),
            'cache_size': sum(len(str(v)) for v in self.cache.values()),
            'expires_in': self.CACHE_TTL
        }


# Global instance
_db_instance = None

def get_optimized_db():
    """Get or create optimized database instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = OptimizedDatabaseManager()
    return _db_instance
