#!/usr/bin/env python3
"""
Quick Database Viewer for FinSmart Advisor
Run this to see all database tables and their data
"""

from src.database import get_db

def print_header(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def view_users():
    print_header("👤 USERS TABLE")
    db = get_db()
    conn = db.get_connection()
    cursor = conn.execute("SELECT id, username, email, name FROM users")
    
    users = cursor.fetchall()
    if users:
        print(f"{'ID':<5} {'Username':<15} {'Email':<30} {'Name':<15}")
        print("-"*70)
        for user in users:
            print(f"{user[0]:<5} {user[1]:<15} {user[2]:<30} {user[3]:<15}")
    else:
        print("No users found")

def view_transactions():
    print_header("💰 TRANSACTIONS TABLE")
    db = get_db()
    conn = db.get_connection()
    cursor = conn.execute("""
        SELECT id, user_id, date, category, amount, type, description 
        FROM transactions 
        ORDER BY date DESC
    """)
    
    transactions = cursor.fetchall()
    if transactions:
        print(f"{'ID':<5} {'User':<5} {'Date':<12} {'Category':<20} {'Amount':<10} {'Type':<10} {'Description':<20}")
        print("-"*100)
        for trans in transactions:
            desc = trans[6] if trans[6] else ""
            print(f"{trans[0]:<5} {trans[1]:<5} {trans[2]:<12} {trans[3]:<20} €{trans[4]:<9.2f} {trans[5]:<10} {desc:<20}")
    else:
        print("No transactions found")

def view_savings():
    print_header("🎯 SAVINGS GOALS TABLE")
    db = get_db()
    conn = db.get_connection()
    cursor = conn.execute("""
        SELECT id, user_id, goal_name, target_amount, saved_amount, status 
        FROM savings
    """)
    
    goals = cursor.fetchall()
    if goals:
        print(f"{'ID':<5} {'User':<5} {'Goal Name':<25} {'Target':<12} {'Saved':<12} {'Progress':<12} {'Status':<10}")
        print("-"*95)
        for goal in goals:
            progress = (goal[4] / goal[3] * 100) if goal[3] > 0 else 0
            print(f"{goal[0]:<5} {goal[1]:<5} {goal[2]:<25} €{goal[3]:<11.2f} €{goal[4]:<11.2f} {progress:>6.1f}% {goal[5]:<10}")
    else:
        print("No savings goals found")

def view_budgets():
    print_header("📊 BUDGETS TABLE")
    db = get_db()
    conn = db.get_connection()
    cursor = conn.execute("""
        SELECT id, user_id, category, limit_amount, spent_amount, month 
        FROM budgets
    """)
    
    budgets = cursor.fetchall()
    if budgets:
        print(f"{'ID':<5} {'User':<5} {'Category':<20} {'Limit':<12} {'Spent':<12} {'Month':<10}")
        print("-"*75)
        for budget in budgets:
            print(f"{budget[0]:<5} {budget[1]:<5} {budget[2]:<20} €{budget[3]:<11.2f} €{budget[4]:<11.2f} {budget[5]:<10}")
    else:
        print("No budgets found")

def view_statistics():
    print_header("📈 STATISTICS")
    db = get_db()
    conn = db.get_connection()
    
    # Total users
    cursor = conn.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]
    print(f"Total Users: {user_count}")
    
    # Total transactions
    cursor = conn.execute("SELECT COUNT(*) FROM transactions")
    trans_count = cursor.fetchone()[0]
    print(f"Total Transactions: {trans_count}")
    
    # Total income
    cursor = conn.execute("SELECT SUM(amount) FROM transactions WHERE type = 'income'")
    total_income = cursor.fetchone()[0] or 0
    print(f"Total Income: €{total_income:.2f}")
    
    # Total expenses
    cursor = conn.execute("SELECT SUM(amount) FROM transactions WHERE type = 'expense'")
    total_expenses = cursor.fetchone()[0] or 0
    print(f"Total Expenses: €{total_expenses:.2f}")
    
    # Net balance
    balance = total_income - total_expenses
    print(f"Net Balance: €{balance:.2f}")
    
    # Savings goals
    cursor = conn.execute("SELECT COUNT(*) FROM savings WHERE status = 'active'")
    goals_count = cursor.fetchone()[0]
    print(f"Active Savings Goals: {goals_count}")

def main():
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*15 + "FinSmart Advisor - Database Viewer" + " "*19 + "║")
    print("╚" + "="*68 + "╝")
    
    try:
        view_statistics()
        view_users()
        view_transactions()
        view_savings()
        view_budgets()
        
        print("\n" + "="*70)
        print("✅ Database view complete!")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure you've run: python src/main.py")
        print("This creates the database and demo user.\n")

if __name__ == "__main__":
    main()
