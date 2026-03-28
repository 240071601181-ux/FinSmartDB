"""
Budget Advisor Model - Analyzes spending patterns and predicts budget categories
This module trains a machine learning model to categorize and predict spending patterns.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import joblib
import os
from datetime import datetime

class BudgetModel:
    def __init__(self, model_path='src/ml_models/budget_model.pkl'):
        self.model_path = model_path
        self.label_encoders = {}
        self.model = None
        self.feature_names = None
        
    def load_or_train(self, dataset_path='datasets/finance.csv'):
        """
        Load existing model or train a new one if it doesn't exist.
        This is the AUTOPILOT logic - no manual retraining needed.
        """
        # Check if model exists
        if os.path.exists(self.model_path):
            print(f"✅ Loading budget model from {self.model_path}")
            self.load_model()
            return True
        
        print(f"🔄 Training budget model (first time only)...")
        return self.train(dataset_path)
    
    def train(self, dataset_path):
        """Train the budget prediction model"""
        try:
            # Load dataset
            df = pd.read_csv(dataset_path)
            print(f"📊 Loaded {len(df)} records from {dataset_path}")
            
            # Data preprocessing
            df['Date'] = pd.to_datetime(df['Date'])
            df['Month'] = df['Date'].dt.month
            df['DayOfWeek'] = df['Date'].dt.dayofweek
            
            # Separate features and target
            # Target: predict the spending Category
            X = df[['Amount', 'Month', 'DayOfWeek']].copy()
            y = df['Category'].copy()
            
            # Filter only expense records for budget prediction
            expense_df = df[df['Type'] == 'Expense'].copy()
            if len(expense_df) > 0:
                X = expense_df[['Amount', 'Month', 'DayOfWeek']].copy()
                y = expense_df['Category'].copy()
            
            # Handle missing values
            X = X.fillna(X.mean(numeric_only=True))
            
            # Split data
            if len(X) < 5:
                print("⚠️ Warning: Dataset too small, using all data for training")
                X_train, X_test = X, X
                y_train, y_test = y, y
            else:
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=0.2, random_state=42
                )
            
            # Train model
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1
            )
            self.model.fit(X_train, y_train)
            self.feature_names = X.columns.tolist()
            
            # Evaluate
            train_score = self.model.score(X_train, y_train)
            test_score = self.model.score(X_test, y_test)
            
            print(f"📈 Model trained successfully!")
            print(f"   Train accuracy: {train_score:.2%}")
            print(f"   Test accuracy: {test_score:.2%}")
            
            # Save model
            self.save_model()
            return True
            
        except Exception as e:
            print(f"❌ Error training budget model: {str(e)}")
            return False
    
    def save_model(self):
        """Save trained model to disk"""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump({
            'model': self.model,
            'feature_names': self.feature_names,
            'timestamp': datetime.now().isoformat()
        }, self.model_path)
        print(f"💾 Model saved to {self.model_path}")
    
    def load_model(self):
        """Load model from disk"""
        try:
            data = joblib.load(self.model_path)
            self.model = data['model']
            self.feature_names = data['feature_names']
            print(f"✅ Budget model loaded (trained: {data['timestamp']})")
        except Exception as e:
            print(f"❌ Error loading model: {str(e)}")
    
    def predict(self, amount, month, day_of_week):
        """
        Predict spending category
        
        Args:
            amount (float): Spending amount
            month (int): Month (1-12)
            day_of_week (int): Day of week (0-6, Monday=0)
        
        Returns:
            str: Predicted category
        """
        if self.model is None:
            return "Unknown"
        
        try:
            features = np.array([[amount, month, day_of_week]])
            prediction = self.model.predict(features)[0]
            confidence = max(self.model.predict_proba(features)[0])
            return prediction, confidence
        except Exception as e:
            print(f"❌ Prediction error: {str(e)}")
            return "Unknown", 0.0


if __name__ == "__main__":
    # Test the budget model
    budget = BudgetModel()
    budget.load_or_train()
    
    # Example prediction
    category, confidence = budget.predict(amount=50, month=3, day_of_week=2)
    print(f"\n🎯 Prediction: {category} (confidence: {confidence:.2%})")
