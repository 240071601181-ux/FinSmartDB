"""
Data Manager for FinSmart Dashboard
Handles financial data persistence with support for both JSON and Database modes
"""

import json
import os
from datetime import datetime
from pathlib import Path


class DataManager:
    """Manages all financial data persistence (JSON-based for legacy support)"""
    
    DATA_FILE = Path(__file__).parent / "data" / "financial_data.json"
    
    def __init__(self, user_id=None):
        """Initialize data manager and ensure data file exists
        
        Args:
            user_id: If provided, will use database mode for that user
        """
        self.user_id = user_id
        self.use_database = user_id is not None
        
        if self.use_database:
            try:
                from database import get_db
                self.db = get_db()
            except ImportError:
                self.use_database = False
                self.DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
                self.ensure_data_file()
        else:
            self.DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
            self.ensure_data_file()
    
    def ensure_data_file(self):
        """Ensure data.json exists with default structure"""
        if not self.DATA_FILE.exists():
            # FIX #5: Spread transactions across multiple dates for meaningful graph
            default_data = {
                "transactions": [
                    # Week 1
                    {"type": "income", "category": "Salary", "amount": 2500.00, "date": "2026-03-16"},
                    {"type": "expense", "category": "Food & Dining", "amount": 65.50, "date": "2026-03-16"},
                    
                    # Week 2
                    {"type": "expense", "category": "Transportation", "amount": 45.00, "date": "2026-03-17"},
                    {"type": "expense", "category": "Food & Dining", "amount": 85.75, "date": "2026-03-18"},
                    
                    # Week 3
                    {"type": "expense", "category": "Shopping", "amount": 120.00, "date": "2026-03-19"},
                    {"type": "expense", "category": "Bills & Utilities", "amount": 150.00, "date": "2026-03-20"},
                    
                    # Week 4
                    {"type": "expense", "category": "Food & Dining", "amount": 95.50, "date": "2026-03-21"},
                    {"type": "expense", "category": "Entertainment", "amount": 75.00, "date": "2026-03-22"},
                ],
                "savings_goals": [
                    {"name": "Emergency Fund", "target": 5000.00, "saved": 2500.00},
                    {"name": "Vacation Fund", "target": 3000.00, "saved": 3000.00},
                    {"name": "Home Fund", "target": 50000.00, "saved": 0.00},
                ]
            }
            self.save_data(default_data)
    
    def load_data(self):
        """Load all data from JSON file"""
        try:
            with open(self.DATA_FILE, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return {"transactions": [], "savings_goals": []}
    
    def save_data(self, data):
        """Save data to JSON file"""
        try:
            self.DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(self.DATA_FILE, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"✅ Data saved to {self.DATA_FILE}")
        except Exception as e:
            print(f"❌ Error saving data: {e}")
    
    def add_transaction(self, trans_type, category, amount, date=None):
        """Add a new transaction"""
        if self.use_database:
            # MySQL signature: (user_id, category, amount, trans_type, description="")
            return self.db.add_transaction(self.user_id, category, amount, trans_type, "")
        
        data = self.load_data()
        
        # Validate amount
        try:
            amount = float(amount)
        except (ValueError, TypeError):
            print(f"❌ Invalid amount: {amount}")
            return False
        
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        transaction = {
            "type": trans_type,
            "category": category,
            "amount": amount,
            "date": date
        }
        
        data["transactions"].append(transaction)
        self.save_data(data)
        print(f"✅ Transaction added: {category} - €{amount:,.2f}")
        return True
    
    def get_transactions(self, limit=None):
        """Get recent transactions"""
        if self.use_database:
            results = self.db.get_transactions(self.user_id, limit)
            # Convert to compatible format
            return [{'type': t.get('trans_type'), 'category': t.get('category'),
                    'amount': float(t.get('amount', 0) or 0), 'date': str(t.get('date'))} for t in results]
        
        data = self.load_data()
        transactions = data.get("transactions", [])
        
        # Sort by date descending
        transactions = sorted(transactions, key=lambda x: x.get("date", ""), reverse=True)
        
        if limit:
            transactions = transactions[:limit]
        
        return transactions
    
    def get_balance(self):
        """Calculate current balance"""
        if self.use_database:
            return self.db.get_balance(self.user_id)
        
        data = self.load_data()
        transactions = data.get("transactions", [])
        
        balance = 0
        for trans in transactions:
            amount = float(trans.get("amount", 0))
            if trans.get("type") == "income":
                balance += amount
            else:
                balance -= amount
        
        return balance
    
    def get_income(self):
        """Get total income"""
        if self.use_database:
            return self.db.get_income(self.user_id)
        
        data = self.load_data()
        transactions = data.get("transactions", [])
        
        total = sum(float(t.get("amount", 0)) for t in transactions if t.get("type") == "income")
        return total
    
    def get_expenses(self):
        """Get total expenses"""
        if self.use_database:
            return self.db.get_expenses(self.user_id)
        
        data = self.load_data()
        transactions = data.get("transactions", [])
        
        total = sum(float(t.get("amount", 0)) for t in transactions if t.get("type") == "expense")
        return total
    
    def get_expenses_by_category(self):
        """Get expenses grouped by category"""
        if self.use_database:
            return self.db.get_expenses_by_category(self.user_id)
        
        data = self.load_data()
        transactions = data.get("transactions", [])
        
        categories = {}
        for trans in transactions:
            if trans.get("type") == "expense":
                cat = trans.get("category", "Other")
                amount = float(trans.get("amount", 0))
                categories[cat] = categories.get(cat, 0) + amount
        
        return categories
    
    def get_expenses_by_date(self):
        """Get expenses grouped by date"""
        if self.use_database:
            return self.db.get_expenses_by_date(self.user_id)
        
        data = self.load_data()
        transactions = data.get("transactions", [])
        
        dates = {}
        for trans in transactions:
            if trans.get("type") == "expense":
                date = trans.get("date", "")
                amount = float(trans.get("amount", 0))
                dates[date] = dates.get(date, 0) + amount
        
        return dates
    
    def get_savings_goals(self):
        """Get all savings goals"""
        if self.use_database:
            goals = self.db.get_savings_goals(self.user_id)
            return [{'name': g['goal_name'], 'target': g['target_amount'], 
                    'saved': g['saved_amount']} for g in goals]
        
        data = self.load_data()
        return data.get("savings_goals", [])
    
    def get_total_savings(self):
        """Get total amount saved across all goals"""
        if self.use_database:
            return self.db.get_total_savings(self.user_id)
        
        goals = self.get_savings_goals()
        return sum(float(g.get("saved", 0)) for g in goals)


# Global instance
_data_manager = None

def get_data_manager(user_id=None):
    """Get or create data manager instance
    
    Args:
        user_id: Optional user ID for database mode. If None, uses JSON mode.
    
    Returns:
        DataManager instance
    """
    global _data_manager
    if _data_manager is None or user_id != getattr(_data_manager, 'user_id', None):
        _data_manager = DataManager(user_id=user_id)
    return _data_manager
