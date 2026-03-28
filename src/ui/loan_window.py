from PyQt5 import QtWidgets, QtGui
from PyQt5.QtWidgets import QMessageBox
from loan_predictor import LoanPredictor  # Assuming this is the ML model for loan prediction

class LoanWindow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Loan Risk Predictor")
        self.setGeometry(100, 100, 400, 300)
        self.initUI()

    def initUI(self):
        layout = QtWidgets.QVBoxLayout()

        self.age_input = QtWidgets.QLineEdit(self)
        self.age_input.setPlaceholderText("Enter your age")
        layout.addWidget(self.age_input)

        self.income_input = QtWidgets.QLineEdit(self)
        self.income_input.setPlaceholderText("Enter your income")
        layout.addWidget(self.income_input)

        self.loan_amount_input = QtWidgets.QLineEdit(self)
        self.loan_amount_input.setPlaceholderText("Enter loan amount")
        layout.addWidget(self.loan_amount_input)

        self.employment_input = QtWidgets.QLineEdit(self)
        self.employment_input.setPlaceholderText("Enter employment status")
        layout.addWidget(self.employment_input)

        self.credit_score_input = QtWidgets.QLineEdit(self)
        self.credit_score_input.setPlaceholderText("Enter credit score")
        layout.addWidget(self.credit_score_input)

        self.predict_button = QtWidgets.QPushButton("Predict Risk", self)
        self.predict_button.clicked.connect(self.predict_risk)
        layout.addWidget(self.predict_button)

        self.result_label = QtWidgets.QLabel("", self)
        layout.addWidget(self.result_label)

        self.setLayout(layout)

    def predict_risk(self):
        try:
            age = int(self.age_input.text())
            income = float(self.income_input.text())
            loan_amount = float(self.loan_amount_input.text())
            employment = self.employment_input.text()
            credit_score = int(self.credit_score_input.text())

            predictor = LoanPredictor()
            risk = predictor.predict(age, income, loan_amount, employment, credit_score)

            self.result_label.setText(f"Risk Level: {risk}")
        except ValueError:
            QMessageBox.warning(self, "Input Error", "Please enter valid inputs.")

# To use this class, you would typically create an instance of LoanWindow in your main application file.