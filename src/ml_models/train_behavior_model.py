"""
Financial Behavior Model - Predicts user financial behavior
This module trains a model to classify user financial behavior based on sentiment and spending patterns.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import joblib
import os
from datetime import datetime

class BehaviorModel:
    def __init__(self, model_path='src/ml_models/behavior_model.pkl'):
        self.model_path = model_path
        self.label_encoders = {}
        self.model = None
        self.feature_names = None
        
    def load_or_train(self, dataset_path='datasets/behavior.csv'):
        """
        Load existing model or train a new one if it doesn't exist.
        AUTOPILOT: Automatically trains on first run, then loads.
        """
        if os.path.exists(self.model_path):
            print(f"✅ Loading behavior model from {self.model_path}")
            self.load_model()
            return True
        
        print(f"🔄 Training behavior model (first time only)...")
        return self.train(dataset_path)
    
    def train(self, dataset_path):
        """Train the financial behavior prediction model"""
        try:
            # Load dataset
            df = pd.read_csv(dataset_path)
            print(f"📊 Loaded {len(df)} records from {dataset_path}")
            
            # Feature engineering
            df['topic_count'] = df['topic_tags'].fillna('').apply(lambda x: len(str(x).split(';')))
            
            # Prepare features and target
            X = df[['sentiment_score', 'topic_count']].copy()
            y = df['financial_behavior'].copy()
            
            # Handle missing values
            X = X.fillna(X.mean(numeric_only=True))
            
            # Store feature names
            self.feature_names = X.columns.tolist()
            
            # Split data
            if len(X) < 5:
                print("⚠️ Dataset too small, using all data for training")
                X_train, X_test = X, X
                y_train, y_test = y, y
            else:
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=0.2, random_state=42
                )
            
            # Train model
            self.model = RandomForestClassifier(
                n_estimators=50,
                max_depth=8,
                random_state=42,
                n_jobs=-1
            )
            self.model.fit(X_train, y_train)
            
            # Evaluate
            train_score = self.model.score(X_train, y_train)
            test_score = self.model.score(X_test, y_test)
            
            print(f"📈 Model trained successfully!")
            print(f"   Train accuracy: {train_score:.2%}")
            print(f"   Test accuracy: {test_score:.2%}")
            
            # Feature importance
            print(f"\n🎯 Feature importance:")
            for feat, imp in zip(self.feature_names, self.model.feature_importances_):
                print(f"   {feat}: {imp:.2%}")
            
            # Save model
            self.save_model()
            return True
            
        except Exception as e:
            print(f"❌ Error training behavior model: {str(e)}")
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
            print(f"✅ Behavior model loaded (trained: {data['timestamp']})")
        except Exception as e:
            print(f"❌ Error loading model: {str(e)}")
    
    def predict(self, sentiment_score, topic_count=1):
        """
        Predict user financial behavior
        
        Args:
            sentiment_score (float): Sentiment score (0.0 to 1.0)
            topic_count (int): Number of financial topics of interest
        
        Returns:
            tuple: (behavior_type: str, confidence: float)
        """
        if self.model is None:
            return "Unknown", 0.0
        
        try:
            features = np.array([[sentiment_score, topic_count]])
            prediction = self.model.predict(features)[0]
            confidence = max(self.model.predict_proba(features)[0])
            return prediction, confidence
        except Exception as e:
            print(f"❌ Prediction error: {str(e)}")
            return "Unknown", 0.0
    
    def get_behavior_emoji(self, behavior_type):
        """Get emoji for behavior type"""
        emoji_map = {
            'Disciplined': '✅',
            'Conservative': '🛡️',
            'Moderate': '⚖️',
            'Risky': '⚠️',
            'Problematic': '🚨',
            'Progressive': '📈',
            'Optimistic': '😊',
            'Prepared': '📋',
            'Expert': '🎓',
            'Generous': '🤝',
            'Balanced': '⚡',
            'Responsible': '👍',
            'Occasional': '🎉',
            'Cautious': '🤔',
            'Critical': '❌',
            'Impulsive': '⚡',
            'Average': '➖'
        }
        return emoji_map.get(behavior_type, '❓')


if __name__ == "__main__":
    # Test the behavior model
    behavior = BehaviorModel()
    behavior.load_or_train()
    
    # Example prediction
    behavior_type, confidence = behavior.predict(sentiment_score=0.85, topic_count=3)
    emoji = behavior.get_behavior_emoji(behavior_type)
    print(f"\n🎯 Behavior Prediction: {emoji} {behavior_type} (confidence: {confidence:.2%})")
