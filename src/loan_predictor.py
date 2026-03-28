import joblib
import numpy as np

class LoanPredictor:
    def __init__(self, model_path='src/ml_model/loan_model.pkl'):
        self.model = joblib.load(model_path)

    def predict_risk(self, age, income, loan_amount, employment_status, credit_score):
        input_data = np.array([[age, income, loan_amount, employment_status, credit_score]])
        prediction = self.model.predict(input_data)

        risk_levels = {0: 'Low', 1: 'Medium', 2: 'High'}
        return risk_levels[prediction[0]]

    def validate_input(self, age, income, loan_amount, employment_status, credit_score):
        if not (0 <= age <= 120):
            raise ValueError("Age must be between 0 and 120.")
        if income <= 0:
            raise ValueError("Income must be a positive number.")
        if loan_amount <= 0:
            raise ValueError("Loan amount must be a positive number.")
        if employment_status not in [0, 1]:  # Assuming 0 for unemployed, 1 for employed
            raise ValueError("Employment status must be 0 (unemployed) or 1 (employed).")
        if not (300 <= credit_score <= 850):
            raise ValueError("Credit score must be between 300 and 850.")

        return True

def main():
    predictor = LoanPredictor()
    # Example usage
    try:
        age = 30
        income = 50000
        loan_amount = 20000
        employment_status = 1  # Employed
        credit_score = 700

        predictor.validate_input(age, income, loan_amount, employment_status, credit_score)
        risk = predictor.predict_risk(age, income, loan_amount, employment_status, credit_score)
        print(f"Loan risk level: {risk}")
    except ValueError as e:
        print(f"Input error: {e}")

if __name__ == "__main__":
    main()