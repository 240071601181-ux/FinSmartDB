import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
import joblib

def load_data(file_path):
    data = pd.read_csv(file_path)
    return data

def train_model(data):
    X = data[['age', 'income', 'loan_amount', 'employment', 'credit_score']]
    y = data['risk_level']  # Assuming risk_level is the target variable

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = DecisionTreeClassifier()
    model.fit(X_train, y_train)

    return model

def save_model(model, file_path):
    joblib.dump(model, file_path)

if __name__ == "__main__":
    dataset_path = 'dataset.csv'  # Adjust the path as necessary
    model_path = 'loan_model.pkl'  # Adjust the path as necessary

    data = load_data(dataset_path)
    model = train_model(data)
    save_model(model, model_path)