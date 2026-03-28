from PyQt5 import QtWidgets, QtGui
from PyQt5.QtWidgets import QMessageBox
from budget_advisor import calculate_savings, get_budget_recommendations
import sys

class BudgetWindow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Budget Advisor")
        self.setGeometry(100, 100, 600, 400)
        self.init_ui()

    def init_ui(self):
        layout = QtWidgets.QVBoxLayout()

        self.income_input = QtWidgets.QLineEdit(self)
        self.income_input.setPlaceholderText("Enter your income")
        layout.addWidget(self.income_input)

        self.rent_input = QtWidgets.QLineEdit(self)
        self.rent_input.setPlaceholderText("Enter your rent")
        layout.addWidget(self.rent_input)

        self.food_input = QtWidgets.QLineEdit(self)
        self.food_input.setPlaceholderText("Enter your food expenses")
        layout.addWidget(self.food_input)

        self.transport_input = QtWidgets.QLineEdit(self)
        self.transport_input.setPlaceholderText("Enter your transport expenses")
        layout.addWidget(self.transport_input)

        self.others_input = QtWidgets.QLineEdit(self)
        self.others_input.setPlaceholderText("Enter other expenses")
        layout.addWidget(self.others_input)

        self.calculate_button = QtWidgets.QPushButton("Calculate Savings", self)
        self.calculate_button.clicked.connect(self.calculate_budget)
        layout.addWidget(self.calculate_button)

        self.recommendations_label = QtWidgets.QLabel(self)
        layout.addWidget(self.recommendations_label)

        self.setLayout(layout)

    def calculate_budget(self):
        try:
            income = float(self.income_input.text())
            rent = float(self.rent_input.text())
            food = float(self.food_input.text())
            transport = float(self.transport_input.text())
            others = float(self.others_input.text())

            savings = calculate_savings(income, rent, food, transport, others)
            recommendations = get_budget_recommendations(income, rent, food, transport, others)

            self.recommendations_label.setText(f"Savings: {savings}\nRecommendations: {recommendations}")
        except ValueError:
            QMessageBox.warning(self, "Input Error", "Please enter valid numeric values.")

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = BudgetWindow()
    window.show()
    sys.exit(app.exec_())