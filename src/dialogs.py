"""
Transaction Dialog - Popup for adding transactions
"""

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QComboBox, QDateEdit, QTextEdit, QPushButton, QMessageBox
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QColor
from database import get_db


class TransactionDialog(QDialog):
    """Dialog for adding/editing transactions"""
    
    EXPENSE_CATEGORIES = [
        "Select Category",
        "Food & Dining",
        "Transportation",
        "Shopping",
        "Entertainment",
        "Bills & Utilities",
        "Healthcare",
        "Education",
        "Other"
    ]
    
    INCOME_CATEGORIES = [
        "Select Category",
        "Salary",
        "Bonus",
        "Investment",
        "Freelance",
        "Other"
    ]
    
    def __init__(self, parent=None, user_id=None, trans_type="expense"):
        super().__init__(parent)
        self.user_id = user_id
        self.trans_type = trans_type
        self.db = get_db()
        
        self.setWindowTitle(f"Add {trans_type.capitalize()}")
        self.setGeometry(100, 100, 400, 500)
        self.setStyleSheet(self._get_stylesheet())
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel(f"New {self.trans_type.capitalize()}")
        title_font = QFont("Segoe UI", 14, QFont.Bold)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Date
        date_layout = QHBoxLayout()
        date_label = QLabel("Date:")
        date_label.setMinimumWidth(80)
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        date_layout.addWidget(date_label)
        date_layout.addWidget(self.date_input)
        layout.addLayout(date_layout)
        
        # Category
        category_layout = QHBoxLayout()
        category_label = QLabel("Category:")
        category_label.setMinimumWidth(80)
        self.category_combo = QComboBox()
        categories = self.INCOME_CATEGORIES if self.trans_type == "income" else self.EXPENSE_CATEGORIES
        self.category_combo.addItems(categories)
        category_layout.addWidget(category_label)
        category_layout.addWidget(self.category_combo)
        layout.addLayout(category_layout)
        
        # Amount
        amount_layout = QHBoxLayout()
        amount_label = QLabel("Amount (€):")
        amount_label.setMinimumWidth(80)
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("0.00")
        amount_layout.addWidget(amount_label)
        amount_layout.addWidget(self.amount_input)
        layout.addLayout(amount_layout)
        
        # Description
        desc_label = QLabel("Description:")
        layout.addWidget(desc_label)
        self.description_input = QTextEdit()
        self.description_input.setMinimumHeight(80)
        self.description_input.setPlaceholderText("Add notes (optional)")
        layout.addWidget(self.description_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        save_btn = QPushButton("Add Transaction")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        save_btn.clicked.connect(self.save_transaction)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #616161;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def save_transaction(self):
        """Save transaction to database"""
        # Validate inputs
        category = self.category_combo.currentText()
        if category == "Select Category":
            QMessageBox.warning(self, "Validation Error", "Please select a category")
            return
        
        try:
            amount = float(self.amount_input.text())
        except ValueError:
            QMessageBox.warning(self, "Validation Error", "Please enter a valid amount")
            return
        
        if amount <= 0:
            QMessageBox.warning(self, "Validation Error", "Amount must be greater than 0")
            return
        
        # Get date and description
        date = self.date_input.date().toString("yyyy-MM-dd")
        description = self.description_input.toPlainText()
        
        # Save to database
        success, message = self.db.add_transaction(
            self.user_id,
            category,
            amount,
            self.trans_type,
            description,
            date
        )
        
        if success:
            QMessageBox.information(self, "Success", f"{self.trans_type.capitalize()} added successfully!")
            self.accept()
        else:
            QMessageBox.critical(self, "Error", f"Failed to add transaction: {message}")
    
    def _get_stylesheet(self):
        """Get dialog stylesheet"""
        return """
            QDialog {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #333;
                font-weight: bold;
            }
            QLineEdit, QTextEdit, QComboBox, QDateEdit {
                padding: 8px;
                border: 1px solid #ccc;
                border-radius: 4px;
                background-color: white;
                selection-background-color: #2196F3;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
                border: 2px solid #2196F3;
            }
        """


class BillPaymentDialog(QDialog):
    """Dialog for bill payment"""
    
    BILL_CATEGORIES = [
        "Select Bill",
        "Electricity",
        "Water",
        "Internet",
        "Gas",
        "Phone",
        "Insurance",
        "Other"
    ]
    
    def __init__(self, parent=None, user_id=None):
        super().__init__(parent)
        self.user_id = user_id
        self.db = get_db()
        
        self.setWindowTitle("Pay Bills")
        self.setGeometry(100, 100, 400, 350)
        self.setStyleSheet(self._get_stylesheet())
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Pay Bills")
        title_font = QFont("Segoe UI", 14, QFont.Bold)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Bill Category
        bill_layout = QHBoxLayout()
        bill_label = QLabel("Bill Type:")
        bill_label.setMinimumWidth(100)
        self.bill_combo = QComboBox()
        self.bill_combo.addItems(self.BILL_CATEGORIES)
        bill_layout.addWidget(bill_label)
        bill_layout.addWidget(self.bill_combo)
        layout.addLayout(bill_layout)
        
        # Amount
        amount_layout = QHBoxLayout()
        amount_label = QLabel("Amount (€):")
        amount_label.setMinimumWidth(100)
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("0.00")
        amount_layout.addWidget(amount_label)
        amount_layout.addWidget(self.amount_input)
        layout.addLayout(amount_layout)
        
        # Reference
        ref_layout = QHBoxLayout()
        ref_label = QLabel("Reference:")
        ref_label.setMinimumWidth(100)
        self.ref_input = QLineEdit()
        self.ref_input.setPlaceholderText("Account/Reference number")
        ref_layout.addWidget(ref_label)
        ref_layout.addWidget(self.ref_input)
        layout.addLayout(ref_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        pay_btn = QPushButton("Pay Now")
        pay_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        pay_btn.clicked.connect(self.process_payment)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #616161;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(pay_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def process_payment(self):
        """Process bill payment"""
        bill_type = self.bill_combo.currentText()
        if bill_type == "Select Bill":
            QMessageBox.warning(self, "Validation Error", "Please select a bill type")
            return
        
        try:
            amount = float(self.amount_input.text())
        except ValueError:
            QMessageBox.warning(self, "Validation Error", "Please enter a valid amount")
            return
        
        if amount <= 0:
            QMessageBox.warning(self, "Validation Error", "Amount must be greater than 0")
            return
        
        # Save as expense
        success, _ = self.db.add_transaction(
            self.user_id,
            bill_type,
            amount,
            "expense",
            f"Bill Payment - {self.ref_input.text()}"
        )
        
        if success:
            QMessageBox.information(self, "Success", f"Bill payment of €{amount} processed successfully!")
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to process payment")
    
    def _get_stylesheet(self):
        return """
            QDialog {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #333;
                font-weight: bold;
            }
            QLineEdit, QComboBox {
                padding: 8px;
                border: 1px solid #ccc;
                border-radius: 4px;
                background-color: white;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 2px solid #2196F3;
            }
        """


class SendMoneyDialog(QDialog):
    """Dialog for sending money"""
    
    def __init__(self, parent=None, user_id=None):
        super().__init__(parent)
        self.user_id = user_id
        self.db = get_db()
        
        self.setWindowTitle("Send Money")
        self.setGeometry(100, 100, 400, 400)
        self.setStyleSheet(self._get_stylesheet())
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout()
        
        title = QLabel("Send Money")
        title_font = QFont("Segoe UI", 14, QFont.Bold)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Recipient
        recipient_layout = QHBoxLayout()
        recipient_label = QLabel("Recipient:")
        recipient_label.setMinimumWidth(100)
        self.recipient_input = QLineEdit()
        self.recipient_input.setPlaceholderText("Name or Account Number")
        recipient_layout.addWidget(recipient_label)
        recipient_layout.addWidget(self.recipient_input)
        layout.addLayout(recipient_layout)
        
        # Amount
        amount_layout = QHBoxLayout()
        amount_label = QLabel("Amount (€):")
        amount_label.setMinimumWidth(100)
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("0.00")
        amount_layout.addWidget(amount_label)
        amount_layout.addWidget(self.amount_input)
        layout.addLayout(amount_layout)
        
        # Message
        msg_label = QLabel("Message:")
        layout.addWidget(msg_label)
        self.message_input = QTextEdit()
        self.message_input.setMinimumHeight(80)
        self.message_input.setPlaceholderText("Add a message (optional)")
        layout.addWidget(self.message_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        send_btn = QPushButton("Send Now")
        send_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
        """)
        send_btn.clicked.connect(self.send_money)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #616161;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(send_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def send_money(self):
        """Send money"""
        recipient = self.recipient_input.text()
        if not recipient:
            QMessageBox.warning(self, "Validation Error", "Please enter recipient name/number")
            return
        
        try:
            amount = float(self.amount_input.text())
        except ValueError:
            QMessageBox.warning(self, "Validation Error", "Please enter a valid amount")
            return
        
        if amount <= 0:
            QMessageBox.warning(self, "Validation Error", "Amount must be greater than 0")
            return
        
        message = self.message_input.toPlainText()
        
        success, _ = self.db.add_transaction(
            self.user_id,
            "Transfer",
            amount,
            "expense",
            f"Sent to {recipient}: {message}"
        )
        
        if success:
            QMessageBox.information(self, "Success", f"€{amount} sent to {recipient}!")
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to send money")
    
    def _get_stylesheet(self):
        return """
            QDialog {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #333;
                font-weight: bold;
            }
            QLineEdit, QTextEdit {
                padding: 8px;
                border: 1px solid #ccc;
                border-radius: 4px;
                background-color: white;
            }
            QLineEdit:focus, QTextEdit:focus {
                border: 2px solid #2196F3;
            }
        """


class MobileTopUpDialog(QDialog):
    """Dialog for mobile top-up"""
    
    PROVIDERS = [
        "Select Provider",
        "Vodafone",
        "Orange",
        "Deutsche Telekom",
        "O2"
    ]
    
    AMOUNTS = [5, 10, 15, 20, 25, 50]
    
    def __init__(self, parent=None, user_id=None):
        super().__init__(parent)
        self.user_id = user_id
        self.db = get_db()
        
        self.setWindowTitle("Mobile Top-Up")
        self.setGeometry(100, 100, 400, 350)
        self.setStyleSheet(self._get_stylesheet())
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout()
        
        title = QLabel("Mobile Top-Up")
        title_font = QFont("Segoe UI", 14, QFont.Bold)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Provider
        provider_layout = QHBoxLayout()
        provider_label = QLabel("Provider:")
        provider_label.setMinimumWidth(100)
        self.provider_combo = QComboBox()
        self.provider_combo.addItems(self.PROVIDERS)
        provider_layout.addWidget(provider_label)
        provider_layout.addWidget(self.provider_combo)
        layout.addLayout(provider_layout)
        
        # Phone Number
        phone_layout = QHBoxLayout()
        phone_label = QLabel("Phone Number:")
        phone_label.setMinimumWidth(100)
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("+49...")
        phone_layout.addWidget(phone_label)
        phone_layout.addWidget(self.phone_input)
        layout.addLayout(phone_layout)
        
        # Amount
        amount_layout = QHBoxLayout()
        amount_label = QLabel("Amount (€):")
        amount_label.setMinimumWidth(100)
        self.amount_combo = QComboBox()
        self.amount_combo.addItems([str(a) for a in self.AMOUNTS])
        amount_layout.addWidget(amount_label)
        amount_layout.addWidget(self.amount_combo)
        layout.addLayout(amount_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        topup_btn = QPushButton("Top-Up Now")
        topup_btn.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #7B1FA2;
            }
        """)
        topup_btn.clicked.connect(self.process_topup)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #616161;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(topup_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def process_topup(self):
        """Process mobile top-up"""
        provider = self.provider_combo.currentText()
        if provider == "Select Provider":
            QMessageBox.warning(self, "Validation Error", "Please select a provider")
            return
        
        phone = self.phone_input.text()
        if not phone:
            QMessageBox.warning(self, "Validation Error", "Please enter phone number")
            return
        
        amount = float(self.amount_combo.currentText())
        
        success, _ = self.db.add_transaction(
            self.user_id,
            provider,
            amount,
            "expense",
            f"Mobile Top-Up: {phone}"
        )
        
        if success:
            QMessageBox.information(self, "Success", f"€{amount} top-up sent to {phone}!")
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to process top-up")
    
    def _get_stylesheet(self):
        return """
            QDialog {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #333;
                font-weight: bold;
            }
            QLineEdit, QComboBox {
                padding: 8px;
                border: 1px solid #ccc;
                border-radius: 4px;
                background-color: white;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 2px solid #2196F3;
            }
        """
