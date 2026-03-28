"""
ML Predictor - Unified interface for all ML models
This module provides a single entry point for all prediction functions.
It handles model loading, caching, and provides easy-to-use prediction functions.
"""

import os
import sys
from datetime import datetime

# Add src to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from ml_models.train_budget_model import BudgetModel
from ml_models.train_loan_model import LoanPredictor
from ml_models.train_behavior_model import BehaviorModel


class MLPredictor:
    """
    Unified ML Predictor - Manages all models
    
    Features:
    - Automatic model loading (lazy loading)
    - Caching to avoid reloading
    - Easy prediction interface
    - Error handling
    """
    
    def __init__(self):
        """Initialize the ML predictor"""
        self.budget_model = None
        self.loan_model = None
        self.behavior_model = None
        self.initialized = False
        print("🚀 ML Predictor initialized")
    
    def initialize(self):
        """
        Initialize all models (AUTOPILOT)
        - Loads existing models OR trains them on first run
        - Called once at application startup
        """
        if self.initialized:
            return True
        
        print("\n" + "="*50)
        print("🤖 AUTOPILOT ML SYSTEM - INITIALIZING")
        print("="*50)
        
        try:
            # Initialize Budget Model
            print("\n📊 [1/3] Budget Advisor Model")
            self.budget_model = BudgetModel()
            self.budget_model.load_or_train()
            
            # Initialize Loan Model
            print("\n💳 [2/3] Loan Prediction Model")
            self.loan_model = LoanPredictor()
            self.loan_model.load_or_train()
            
            # Initialize Behavior Model
            print("\n👤 [3/3] Financial Behavior Model")
            self.behavior_model = BehaviorModel()
            self.behavior_model.load_or_train()
            
            self.initialized = True
            print("\n" + "="*50)
            print("✅ ALL MODELS READY - AUTOPILOT ACTIVE")
            print("="*50 + "\n")
            
            return True
            
        except Exception as e:
            print(f"\n❌ Error initializing ML predictor: {str(e)}")
            return False
    
    # ==================== BUDGET PREDICTIONS ====================
    
    def predict_budget_category(self, amount, month, day_of_week):
        """
        Predict spending category for a given transaction
        
        Args:
            amount (float): Transaction amount
            month (int): Month (1-12)
            day_of_week (int): Day of week (0-6, Monday=0)
        
        Returns:
            dict: {'category': str, 'confidence': float}
        """
        if self.budget_model is None:
            return {'category': 'Unknown', 'confidence': 0.0}
        
        try:
            category, confidence = self.budget_model.predict(amount, month, day_of_week)
            return {
                'category': category,
                'confidence': confidence,
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"❌ Budget prediction error: {str(e)}")
            return {'category': 'Unknown', 'confidence': 0.0}
    
    def get_budget_recommendations(self, total_income, current_spending):
        """
        Get budget recommendations based on income and spending
        
        Args:
            total_income (float): Total monthly income
            current_spending (float): Current total spending
        
        Returns:
            dict: Budget recommendations
        """
        spending_ratio = (current_spending / total_income * 100) if total_income > 0 else 0
        
        recommendations = {
            'income': total_income,
            'current_spending': current_spending,
            'spending_ratio': spending_ratio,
            'status': '',
            'recommendations': []
        }
        
        if spending_ratio < 50:
            recommendations['status'] = '✅ Excellent'
            recommendations['recommendations'] = [
                '💰 You are spending less than 50% of income',
                '📈 Great opportunity to invest or save more',
                '🎯 Consider increasing emergency fund savings'
            ]
        elif spending_ratio < 70:
            recommendations['status'] = '👍 Good'
            recommendations['recommendations'] = [
                '⚖️ You are spending 50-70% of income (healthy)',
                '💾 Continue maintaining good spending habits',
                '📊 Monitor discretionary spending'
            ]
        elif spending_ratio < 90:
            recommendations['status'] = '⚠️ Caution'
            recommendations['recommendations'] = [
                '🔍 You are spending 70-90% of income',
                '✂️ Consider reducing non-essential expenses',
                '📋 Create a detailed budget plan'
            ]
        else:
            recommendations['status'] = '🚨 Critical'
            recommendations['recommendations'] = [
                '🚨 You are overspending (>90% of income)',
                '❌ Immediate action required to reduce spending',
                '💳 Review high-impact expense categories',
                '🤝 Consider seeking financial advice'
            ]
        
        return recommendations
    
    # ==================== LOAN PREDICTIONS ====================
    
    def predict_loan_risk(self, person_age, person_income, loan_amnt, 
                         loan_interest_rate, loan_percent_income, 
                         cb_person_default_hist_count, cb_person_credit_history_length,
                         credit_mix='Good', employment_length=5, loan_intent='Personal'):
        """
        Predict loan default risk
        
        Returns:
            dict: Detailed loan risk assessment
        """
        if self.loan_model is None:
            return {
                'status': 'Unknown',
                'risk_level': '❓ Unknown',
                'confidence': 0.0,
                'recommendations': []
            }
        
        try:
            prediction, probability, risk_level = self.loan_model.predict(
                person_age, person_income, loan_amnt, loan_interest_rate,
                loan_percent_income, cb_person_default_hist_count,
                cb_person_credit_history_length, credit_mix,
                employment_length, loan_intent
            )
            
            # Generate recommendations
            recommendations = []
            if prediction == 1:  # High risk
                recommendations = [
                    '⚠️ High default risk detected',
                    '💡 Consider improving credit score first',
                    '📉 Reduce loan amount or increase down payment',
                    '🤝 Look for a co-signer to strengthen application'
                ]
            else:  # Low risk
                recommendations = [
                    '✅ Low default risk - good candidate for loan',
                    '📊 Favorable loan terms likely available',
                    '💰 Consider locking in interest rates now',
                    '🎯 Maintain current financial discipline'
                ]
            
            return {
                'status': 'Safe' if prediction == 0 else 'Risky',
                'risk_level': risk_level,
                'confidence': probability,
                'loan_amount': loan_amnt,
                'income': person_income,
                'recommendations': recommendations,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ Loan prediction error: {str(e)}")
            return {'status': 'Error', 'risk_level': '❓ Error', 'confidence': 0.0}
    
    # ==================== BEHAVIOR PREDICTIONS ====================
    
    def predict_financial_behavior(self, sentiment_score, topic_count=1):
        """
        Predict user financial behavior
        
        Args:
            sentiment_score (float): Sentiment score (0.0-1.0)
            topic_count (int): Number of financial topics
        
        Returns:
            dict: Behavior prediction with recommendations
        """
        if self.behavior_model is None:
            return {'behavior': 'Unknown', 'emoji': '❓', 'confidence': 0.0}
        
        try:
            behavior, confidence = self.behavior_model.predict(sentiment_score, topic_count)
            emoji = self.behavior_model.get_behavior_emoji(behavior)
            
            # Generate tailored recommendations
            recommendations = self._get_behavior_recommendations(behavior)
            
            return {
                'behavior': behavior,
                'emoji': emoji,
                'confidence': confidence,
                'sentiment_score': sentiment_score,
                'recommendations': recommendations,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ Behavior prediction error: {str(e)}")
            return {'behavior': 'Unknown', 'emoji': '❓', 'confidence': 0.0}
    
    def _get_behavior_recommendations(self, behavior_type):
        """Get personalized recommendations based on behavior type"""
        recommendations_map = {
            'Disciplined': [
                '✅ Maintain your excellent financial discipline',
                '📈 You are well-positioned for wealth building',
                '🎯 Set ambitious financial goals'
            ],
            'Conservative': [
                '🛡️ Your cautious approach protects your finances',
                '💾 Build more on your strong foundation',
                '⚠️ Don\'t be overly cautious with growth investments'
            ],
            'Moderate': [
                '⚖️ Balanced approach is sustainable',
                '📊 Monitor your spending patterns regularly',
                '🎓 Learn more about investment options'
            ],
            'Risky': [
                '⚠️ Your spending is risky',
                '🔍 Review major expense categories',
                '📋 Create a formal budget plan'
            ],
            'Problematic': [
                '🚨 Immediate action needed',
                '💬 Consider financial counseling',
                '🤝 Seek help from financial advisors'
            ],
            'Progressive': [
                '📈 Great mindset for growth',
                '🚀 Invest in your development',
                '💡 Explore new income opportunities'
            ],
            'Optimistic': [
                '😊 Positive financial outlook',
                '🎯 Use optimism to drive goals',
                '⚠️ Stay realistic in planning'
            ]
        }
        return recommendations_map.get(behavior_type, ['Continue monitoring your finances'])
    
    # ==================== DASHBOARD SUMMARY ====================
    
    def get_financial_health_score(self, savings_ratio, debt_ratio, income_stability):
        """
        Calculate overall financial health score
        
        Args:
            savings_ratio (float): Savings as % of income
            debt_ratio (float): Debt as % of income
            income_stability (float): 0-1, stability score
        
        Returns:
            dict: Health score with breakdown
        """
        # Calculate weighted score
        score = (savings_ratio * 0.4 + (100 - debt_ratio) * 0.4 + income_stability * 100 * 0.2) / 100
        score = max(0, min(100, score))  # Clamp between 0-100
        
        # Determine health status
        if score >= 80:
            status = '🌟 Excellent'
            color = 'green'
        elif score >= 60:
            status = '✅ Good'
            color = 'blue'
        elif score >= 40:
            status = '⚠️ Fair'
            color = 'orange'
        else:
            status = '🚨 Poor'
            color = 'red'
        
        return {
            'score': round(score, 2),
            'status': status,
            'color': color,
            'savings_ratio': savings_ratio,
            'debt_ratio': debt_ratio,
            'income_stability': income_stability
        }
    
    # ==================== MODEL INFO ====================
    
    def get_model_info(self):
        """Get information about loaded models"""
        return {
            'budget_model': 'Loaded' if self.budget_model else 'Not loaded',
            'loan_model': 'Loaded' if self.loan_model else 'Not loaded',
            'behavior_model': 'Loaded' if self.behavior_model else 'Not loaded',
            'all_ready': self.initialized,
            'timestamp': datetime.now().isoformat()
        }


# ==================== GLOBAL INSTANCE ====================

# Create global predictor instance (singleton pattern)
_predictor_instance = None

def get_predictor():
    """Get or create the ML predictor singleton"""
    global _predictor_instance
    if _predictor_instance is None:
        _predictor_instance = MLPredictor()
    return _predictor_instance


def initialize_autopilot():
    """Initialize AUTOPILOT ML system"""
    predictor = get_predictor()
    return predictor.initialize()


if __name__ == "__main__":
    # Test the predictor
    predictor = get_predictor()
    predictor.initialize()
    
    print("\n" + "="*50)
    print("🧪 TESTING PREDICTIONS")
    print("="*50)
    
    # Test budget prediction
    print("\n📊 Budget Prediction:")
    budget = predictor.predict_budget_category(amount=50, month=3, day_of_week=2)
    print(f"  Category: {budget['category']} ({budget['confidence']:.2%})")
    
    # Test loan prediction
    print("\n💳 Loan Prediction:")
    loan = predictor.predict_loan_risk(
        person_age=35, person_income=75000, loan_amnt=15000,
        loan_interest_rate=8.5, loan_percent_income=0.20,
        cb_person_default_hist_count=1, cb_person_credit_history_length=10
    )
    print(f"  Risk: {loan['risk_level']} ({loan['confidence']:.2%})")
    
    # Test behavior prediction
    print("\n👤 Behavior Prediction:")
    behavior = predictor.predict_financial_behavior(sentiment_score=0.85, topic_count=3)
    print(f"  Behavior: {behavior['emoji']} {behavior['behavior']} ({behavior['confidence']:.2%})")
    
    print("\n✅ All tests completed!")
