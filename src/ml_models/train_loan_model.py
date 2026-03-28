"""
Loan Prediction Model - Predicts loan default risk
This module trains a machine learning model to predict whether a loan will be defaulted.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import joblib
import os
from datetime import datetime

class LoanPredictor:
    def __init__(self, model_path='src/ml_models/loan_model.pkl'):
        self.model_path = model_path
        self.label_encoders = {}
        self.model = None
        self.feature_names = None
        self.scaler_params = {}
        
    def load_or_train(self, dataset_path='datasets/credit.csv'):
        """
        Load existing model or train a new one if it doesn't exist.
        AUTOPILOT: Automatically trains on first run, then loads.
        """
        if os.path.exists(self.model_path):
            print(f"✅ Loading loan model from {self.model_path}")
            self.load_model()
            return True
        
        print(f"🔄 Training loan model (first time only)...")
        return self.train(dataset_path)
    
    def train(self, dataset_path):
        """Train the loan default prediction model"""
        try:
            # Load dataset
            df = pd.read_csv(dataset_path)
            print(f"📊 Loaded {len(df)} records from {dataset_path}")
            
            # Identify categorical and numerical columns
            categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
            numerical_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
            
            # Remove target from features
            if 'loan_status' in categorical_cols:
                categorical_cols.remove('loan_status')
            if 'loan_status' in numerical_cols:
                numerical_cols.remove('loan_status')
            
            # Encode categorical variables
            df_encoded = df.copy()
            for col in categorical_cols:
                le = LabelEncoder()
                df_encoded[col] = le.fit_transform(df[col].astype(str))
                self.label_encoders[col] = le
            
            # Prepare features and target
            X = df_encoded.drop('loan_status', axis=1)
            y = df_encoded['loan_status']
            
            # Handle missing values
            X = X.fillna(X.mean(numeric_only=True))
            
            # Store feature names for prediction
            self.feature_names = X.columns.tolist()
            
            # Store scaling parameters
            self.scaler_params = {
                'mean': X.mean().to_dict(),
                'std': X.std().to_dict()
            }
            
            # Split data
            if len(X) < 5:
                print("⚠️ Dataset too small, using all data for training")
                X_train, X_test = X, X
                y_train, y_test = y, y
            else:
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=0.2, random_state=42, stratify=y
                )
            
            # Train model
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=15,
                random_state=42,
                n_jobs=-1,
                class_weight='balanced'  # Handle imbalanced data
            )
            self.model.fit(X_train, y_train)
            
            # Evaluate
            train_score = self.model.score(X_train, y_train)
            test_score = self.model.score(X_test, y_test)
            
            print(f"📈 Model trained successfully!")
            print(f"   Train accuracy: {train_score:.2%}")
            print(f"   Test accuracy: {test_score:.2%}")
            
            # Feature importance
            feature_importance = pd.DataFrame({
                'feature': self.feature_names,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
            print(f"\n🎯 Top 5 important features:")
            print(feature_importance.head())
            
            # Save model
            self.save_model()
            return True
            
        except Exception as e:
            print(f"❌ Error training loan model: {str(e)}")
            return False
    
    def save_model(self):
        """Save trained model to disk"""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump({
            'model': self.model,
            'feature_names': self.feature_names,
            'label_encoders': self.label_encoders,
            'scaler_params': self.scaler_params,
            'timestamp': datetime.now().isoformat()
        }, self.model_path)
        print(f"💾 Model saved to {self.model_path}")
    
    def load_model(self):
        """Load model from disk"""
        try:
            data = joblib.load(self.model_path)
            self.model = data['model']
            self.feature_names = data['feature_names']
            self.label_encoders = data['label_encoders']
            self.scaler_params = data['scaler_params']
            print(f"✅ Loan model loaded (trained: {data['timestamp']})")
        except Exception as e:
            print(f"❌ Error loading model: {str(e)}")
    
    def predict(self, person_age, person_income, loan_amnt, 
                loan_interest_rate, loan_percent_income, 
                cb_person_default_hist_count, cb_person_credit_history_length,
                credit_mix='Good', employment_length=5, loan_intent='Personal'):
        """
        Predict loan default risk
        
        Args:
            person_age (int): Age of the person
            person_income (float): Annual income
            loan_amnt (float): Loan amount requested
            loan_interest_rate (float): Interest rate percentage
            loan_percent_income (float): Loan as percentage of income
            cb_person_default_hist_count (int): Number of defaults in history
            cb_person_credit_history_length (int): Credit history length in years
            credit_mix (str): Type of credit mix
            employment_length (int): Years of employment
            loan_intent (str): Purpose of loan
        
        Returns:
            tuple: (prediction: 0=safe/1=risky, probability, risk_level_str)
        """
        if self.model is None:
            return 0, 0.0, "Unknown"
        
        try:
            # Prepare data
            data = {
                'person_age': person_age,
                'person_income': person_income,
                'loan_amnt': loan_amnt,
                'loan_interest_rate': loan_interest_rate,
                'loan_percent_income': loan_percent_income,
                'cb_person_default_hist_count': cb_person_default_hist_count,
                'cb_person_credit_history_length': cb_person_credit_history_length,
                'credit_mix': credit_mix,
                'employment_length': employment_length,
                'loan_intent': loan_intent
            }
            
            # Create DataFrame
            df = pd.DataFrame([data])
            
            # Encode categorical variables
            for col in self.label_encoders:
                if col in df.columns:
                    df[col] = self.label_encoders[col].transform(df[col].astype(str))
            
            # Ensure all required features are present
            for col in self.feature_names:
                if col not in df.columns:
                    df[col] = 0
            
            # Select only required features
            X = df[self.feature_names]
            X = X.fillna(X.mean(numeric_only=True))
            
            # Predict
            prediction = self.model.predict(X)[0]
            probability = max(self.model.predict_proba(X)[0])
            
            # Determine risk level
            if prediction == 1:
                risk_level = "⚠️ HIGH RISK" if probability > 0.7 else "⚡ MEDIUM RISK"
            else:
                risk_level = "✅ LOW RISK"
            
            return prediction, probability, risk_level
            
        except Exception as e:
            print(f"❌ Prediction error: {str(e)}")
            return 0, 0.0, "Error"


if __name__ == "__main__":
    # Test the loan model
    loan = LoanPredictor()
    loan.load_or_train()
    
    # Example prediction
    prediction, probability, risk = loan.predict(
        person_age=35,
        person_income=75000,
        loan_amnt=15000,
        loan_interest_rate=8.5,
        loan_percent_income=0.20,
        cb_person_default_hist_count=1,
        cb_person_credit_history_length=10,
        credit_mix='Good',
        employment_length=5,
        loan_intent='Home'
    )
    print(f"\n🎯 Loan Prediction: {risk} (confidence: {probability:.2%})")
