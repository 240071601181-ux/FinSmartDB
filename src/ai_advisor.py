from typing import List, Dict

def analyze_income_vs_expenses(income: float, expenses: List[float]) -> Dict[str, float]:
    total_expenses = sum(expenses)
    savings = income - total_expenses
    expense_ratio = (total_expenses / income) * 100 if income > 0 else 0
    return {
        "total_expenses": total_expenses,
        "savings": savings,
        "expense_ratio": expense_ratio
    }

def provide_suggestions(income: float, expenses: List[float]) -> str:
    analysis = analyze_income_vs_expenses(income, expenses)
    expense_ratio = analysis["expense_ratio"]
    suggestions = []

    if expense_ratio > 60:
        suggestions.append("You are spending more than 60% of your income. Consider reducing your expenses.")
    if analysis["savings"] < 0:
        suggestions.append("Your expenses exceed your income. Review your spending.")
    elif analysis["savings"] < 0.2 * income:
        suggestions.append("Try saving at least 20% of your income for better financial health.")
    
    return " ".join(suggestions) if suggestions else "Your financial health looks good!"

def get_financial_health_score(income: float, expenses: List[float]) -> str:
    analysis = analyze_income_vs_expenses(income, expenses)
    savings = analysis["savings"]
    
    if savings < 0:
        return "Poor"
    elif savings < 0.2 * income:
        return "Fair"
    else:
        return "Good"