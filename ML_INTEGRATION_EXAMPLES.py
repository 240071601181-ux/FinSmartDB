"""
Integration Examples - How to use ML predictions in UI windows
Copy these examples into your actual UI files
"""

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from predictor import get_predictor
from datetime import datetime

# ==================== Example 1: Budget Window ====================

class BudgetWindowExample(QWidget):
    """
    Example: Add ML predictions to budget window
    Shows how to use budget category prediction
    """
    
    def __init__(self):
        super().__init__()
        self.predictor = get_predictor()  # Get ML predictor
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI with prediction features"""
        layout = QVBoxLayout()
        
        # Transaction amount input
        layout.addWidget(QLabel("Transaction Amount:"))
        self.amount_input = QLineEdit()
        layout.addWidget(self.amount_input)
        
        # Predict category button
        predict_btn = QPushButton("Predict Category (ML)")
        predict_btn.clicked.connect(self.predict_category)
        layout.addWidget(predict_btn)
        
        # Result label
        self.result_label = QLabel("Category prediction will appear here")
        layout.addWidget(self.result_label)
        
        # Budget recommendations
        recommend_btn = QPushButton("Get Budget Recommendations (ML)")
        recommend_btn.clicked.connect(self.show_recommendations)
        layout.addWidget(recommend_btn)
        
        self.recommend_label = QLabel("")
        layout.addWidget(self.recommend_label)
        
        self.setLayout(layout)
    
    def predict_category(self):
        """Use ML to predict spending category"""
        try:
            amount = float(self.amount_input.text())
            
            # Get current date info
            now = datetime.now()
            month = now.month
            day_of_week = now.weekday()
            
            # Predict using ML
            result = self.predictor.predict_budget_category(
                amount=amount,
                month=month,
                day_of_week=day_of_week
            )
            
            # Display result
            text = f"📊 Predicted Category: {result['category']}\n"
            text += f"Confidence: {result['confidence']:.1%}"
            self.result_label.setText(text)
            
        except ValueError:
            QMessageBox.warning(self, "Error", "Please enter a valid amount")
    
    def show_recommendations(self):
        """Get budget recommendations"""
        try:
            income = 3000  # Get from database/user input
            spending = 1500  # Calculate from transactions
            
            # Get recommendations using ML
            rec = self.predictor.get_budget_recommendations(income, spending)
            
            # Display recommendations
            text = f"Status: {rec['status']}\n"
            text += f"Spending Ratio: {rec['spending_ratio']:.1f}%\n\n"
            text += "Recommendations:\n"
            for i, r in enumerate(rec['recommendations'], 1):
                text += f"{i}. {r}\n"
            
            self.recommend_label.setText(text)
            
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Error: {str(e)}")


# ==================== Example 2: Loan Window ====================

class LoanWindowExample(QWidget):
    """
    Example: Add ML loan risk prediction to loan window
    Shows how to use loan default risk prediction
    """
    
    def __init__(self):
        super().__init__()
        self.predictor = get_predictor()  # Get ML predictor
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI with loan prediction features"""
        layout = QVBoxLayout()
        
        # Input fields
        layout.addWidget(QLabel("Age:"))
        self.age_input = QLineEdit()
        layout.addWidget(self.age_input)
        
        layout.addWidget(QLabel("Annual Income:"))
        self.income_input = QLineEdit()
        layout.addWidget(self.income_input)
        
        layout.addWidget(QLabel("Loan Amount:"))
        self.loan_input = QLineEdit()
        layout.addWidget(self.loan_input)
        
        # Assess button
        assess_btn = QPushButton("Assess Loan Risk (ML)")
        assess_btn.clicked.connect(self.assess_loan_risk)
        layout.addWidget(assess_btn)
        
        # Result label
        self.risk_label = QLabel("Risk assessment will appear here")
        layout.addWidget(self.risk_label)
        
        # Recommendations
        self.recommend_label = QLabel("")
        layout.addWidget(self.recommend_label)
        
        self.setLayout(layout)
    
    def assess_loan_risk(self):
        """Use ML to predict loan default risk"""
        try:
            age = int(self.age_input.text())
            income = float(self.income_input.text())
            loan_amount = float(self.loan_input.text())
            
            # Calculate derived fields
            loan_interest_rate = 8.5  # Or get from input
            loan_percent_income = (loan_amount / income) if income > 0 else 0
            
            # Predict loan risk using ML
            risk = self.predictor.predict_loan_risk(
                person_age=age,
                person_income=income,
                loan_amnt=loan_amount,
                loan_interest_rate=loan_interest_rate,
                loan_percent_income=loan_percent_income,
                cb_person_default_hist_count=0,
                cb_person_credit_history_length=5,
                credit_mix='Good',
                employment_length=3,
                loan_intent='Personal'
            )
            
            # Display risk level
            text = f"Risk Level: {risk['risk_level']}\n"
            text += f"Confidence: {risk['confidence']:.1%}\n"
            text += f"Status: {risk['status']}"
            self.risk_label.setText(text)
            
            # Display recommendations
            rec_text = "Recommendations:\n"
            for i, r in enumerate(risk['recommendations'], 1):
                rec_text += f"{i}. {r}\n"
            self.recommend_label.setText(rec_text)
            
        except ValueError:
            QMessageBox.warning(self, "Error", "Please enter valid numbers")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Error: {str(e)}")


# ==================== Example 3: Analytics Window ====================

class AnalyticsWindowExample(QWidget):
    """
    Example: Add ML financial behavior analysis to analytics window
    Shows how to predict user behavior and calculate health score
    """
    
    def __init__(self):
        super().__init__()
        self.predictor = get_predictor()  # Get ML predictor
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI with behavior analysis"""
        layout = QVBoxLayout()
        
        # Behavior analysis button
        behavior_btn = QPushButton("Analyze Financial Behavior (ML)")
        behavior_btn.clicked.connect(self.analyze_behavior)
        layout.addWidget(behavior_btn)
        
        self.behavior_label = QLabel("Behavior analysis will appear here")
        layout.addWidget(self.behavior_label)
        
        # Health score button
        health_btn = QPushButton("Calculate Financial Health (ML)")
        health_btn.clicked.connect(self.calculate_health)
        layout.addWidget(health_btn)
        
        self.health_label = QLabel("Health score will appear here")
        layout.addWidget(self.health_label)
        
        self.setLayout(layout)
    
    def analyze_behavior(self):
        """Analyze user financial behavior"""
        try:
            # Calculate sentiment from user data
            # This is a simplified example
            sentiment_score = 0.85  # Get from analysis of user data
            topic_count = 5  # Count of financial topics user engages with
            
            # Predict behavior using ML
            behavior = self.predictor.predict_financial_behavior(
                sentiment_score=sentiment_score,
                topic_count=topic_count
            )
            
            # Display behavior
            text = f"Financial Behavior: {behavior['emoji']} {behavior['behavior']}\n"
            text += f"Confidence: {behavior['confidence']:.1%}\n"
            text += f"Sentiment Score: {behavior['sentiment_score']}\n\n"
            text += "Personalized Recommendations:\n"
            
            for i, rec in enumerate(behavior['recommendations'], 1):
                text += f"{i}. {rec}\n"
            
            self.behavior_label.setText(text)
            
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Error: {str(e)}")
    
    def calculate_health(self):
        """Calculate financial health score"""
        try:
            # Get metrics from user data
            # This is a simplified example
            savings_ratio = 30  # % of income saved
            debt_ratio = 20     # % of income for debt
            income_stability = 0.85  # Stability score
            
            # Calculate health score using ML
            health = self.predictor.get_financial_health_score(
                savings_ratio=savings_ratio,
                debt_ratio=debt_ratio,
                income_stability=income_stability
            )
            
            # Display health score
            text = f"Financial Health Score: {health['score']}/100\n"
            text += f"Status: {health['status']}\n"
            text += f"Color: {health['color']}\n\n"
            text += f"Breakdown:\n"
            text += f"  Savings Ratio: {health['savings_ratio']}%\n"
            text += f"  Debt Ratio: {health['debt_ratio']}%\n"
            text += f"  Income Stability: {health['income_stability']:.1%}"
            
            self.health_label.setText(text)
            
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Error: {str(e)}")


# ==================== Example 4: Dashboard Integration ====================

class DashboardWindowExample(QWidget):
    """
    Example: Add ML predictions to main dashboard
    Shows how to display all predictions in one place
    """
    
    def __init__(self, username=None):
        super().__init__()
        self.username = username
        self.predictor = get_predictor()  # Get ML predictor
        self.init_ui()
        self.load_predictions()
    
    def init_ui(self):
        """Initialize dashboard UI"""
        layout = QVBoxLayout()
        
        # Welcome
        layout.addWidget(QLabel(f"Welcome, {self.username}!"))
        
        # Budget section
        layout.addWidget(QLabel("💰 Budget Analysis (ML)"))
        self.budget_label = QLabel("Loading...")
        layout.addWidget(self.budget_label)
        
        # Loan section
        layout.addWidget(QLabel("💳 Loan Assessment (ML)"))
        self.loan_label = QLabel("Loading...")
        layout.addWidget(self.loan_label)
        
        # Behavior section
        layout.addWidget(QLabel("👤 Behavior Analysis (ML)"))
        self.behavior_label = QLabel("Loading...")
        layout.addWidget(self.behavior_label)
        
        # Health section
        layout.addWidget(QLabel("❤️ Health Score (ML)"))
        self.health_label = QLabel("Loading...")
        layout.addWidget(self.health_label)
        
        self.setLayout(layout)
    
    def load_predictions(self):
        """Load and display all ML predictions"""
        try:
            # Budget prediction
            budget = self.predictor.predict_budget_category(50, 3, 2)
            self.budget_label.setText(
                f"Category: {budget['category']} ({budget['confidence']:.1%})"
            )
            
            # Loan prediction
            loan = self.predictor.predict_loan_risk(
                35, 75000, 15000, 8.5, 0.20, 1, 10
            )
            self.loan_label.setText(
                f"Risk: {loan['risk_level']} ({loan['confidence']:.1%})"
            )
            
            # Behavior prediction
            behavior = self.predictor.predict_financial_behavior(0.85, 3)
            self.behavior_label.setText(
                f"Behavior: {behavior['emoji']} {behavior['behavior']} ({behavior['confidence']:.1%})"
            )
            
            # Health score
            health = self.predictor.get_financial_health_score(30, 20, 0.85)
            self.health_label.setText(
                f"Score: {health['score']}/100 - {health['status']}"
            )
            
        except Exception as e:
            print(f"Error loading predictions: {str(e)}")


# ==================== Usage ====================

if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication, QMainWindow, QTabWidget
    import sys
    
    app = QApplication(sys.argv)
    
    # Create main window with tabs
    main = QMainWindow()
    tabs = QTabWidget()
    
    # Add example windows
    tabs.addTab(BudgetWindowExample(), "Budget (ML)")
    tabs.addTab(LoanWindowExample(), "Loan (ML)")
    tabs.addTab(AnalyticsWindowExample(), "Analytics (ML)")
    tabs.addTab(DashboardWindowExample("TestUser"), "Dashboard (ML)")
    
    main.setCentralWidget(tabs)
    main.setWindowTitle("FinSmart Advisor - ML Integration Examples")
    main.resize(600, 500)
    main.show()
    
    sys.exit(app.exec_())
