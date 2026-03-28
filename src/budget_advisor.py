from db_config import create_connection

def calculate_savings(income, expenses):
    return income - expenses

def get_budget_recommendations(income, rent, food, transport, others):
    total_expenses = rent + food + transport + others
    savings = calculate_savings(income, total_expenses)
    
    recommendations = []
    
    if savings < 0:
        recommendations.append("You are exceeding your budget. Consider reducing your expenses.")
    elif savings < income * 0.2:
        recommendations.append("Try to save at least 20% of your income.")
    else:
        recommendations.append("Great job! You're saving a good amount.")
    
    return savings, recommendations

def store_budget_data(user_id, income, rent, food, transport, others, savings):
    connection = create_connection()
    cursor = connection.cursor()
    
    query = """
    INSERT INTO budget_data (user_id, income, rent, food, transport, others, savings)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    cursor.execute(query, (user_id, income, rent, food, transport, others, savings))
    connection.commit()
    
    cursor.close()
    connection.close()