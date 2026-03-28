from PyQt5 import QtWidgets, QtGui, QtCore
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import numpy as np

class AnalyticsWindow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Financial Analytics")
        self.setGeometry(100, 100, 800, 600)
        self.layout = QtWidgets.QVBoxLayout()

        self.initUI()
        
    def initUI(self):
        self.createDashboard()
        self.layout.addWidget(self.dashboard)
        self.setLayout(self.layout)

    def createDashboard(self):
        self.dashboard = QtWidgets.QGroupBox("Dashboard")
        self.dashboard_layout = QtWidgets.QVBoxLayout()

        self.balance_card = self.createCard("Balance", "0.00")
        self.income_card = self.createCard("Income", "0.00")
        self.expenses_card = self.createCard("Expenses", "0.00")
        self.savings_card = self.createCard("Savings", "0.00")

        self.dashboard_layout.addWidget(self.balance_card)
        self.dashboard_layout.addWidget(self.income_card)
        self.dashboard_layout.addWidget(self.expenses_card)
        self.dashboard_layout.addWidget(self.savings_card)

        self.chart_canvas = FigureCanvas(plt.Figure())
        self.dashboard_layout.addWidget(self.chart_canvas)

        self.dashboard.setLayout(self.dashboard_layout)
        self.plotCharts()

    def createCard(self, title, value):
        card = QtWidgets.QGroupBox(title)
        card_layout = QtWidgets.QVBoxLayout()
        label = QtWidgets.QLabel(value)
        label.setAlignment(QtCore.Qt.AlignCenter)
        card_layout.addWidget(label)
        card.setLayout(card_layout)
        return card

    def plotCharts(self):
        # Sample data for demonstration
        categories = ['Food', 'Transport', 'Entertainment', 'Savings']
        values = [200, 150, 100, 50]

        # Bar chart
        ax = self.chart_canvas.figure.add_subplot(211)
        ax.bar(categories, values, color='blue')
        ax.set_title('Expenses by Category')
        ax.set_ylabel('Amount ($)')

        # Line chart
        savings_trend = np.array([0, 50, 100, 150, 200])
        ax2 = self.chart_canvas.figure.add_subplot(212)
        ax2.plot(savings_trend, marker='o', color='green')
        ax2.set_title('Savings Trend')
        ax2.set_ylabel('Savings ($)')
        ax2.set_xlabel('Months')

        self.chart_canvas.draw()