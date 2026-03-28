# 🎨 Dashboard Customization Guide

## Quick Customization Tips

### 1. Change Colors

All colors are defined in the stylesheets. Find and replace these hex codes:

**Primary Action Color** (Yellow):
```python
# Change from: #ffc107 (Yellow)
# Change to: #007bff (Blue), #17a2b8 (Cyan), #28a745 (Green), etc.
```

**Location examples**:
```python
# In create_top_bar():
'color: #ffc107;'                    # Change to your color

# In create_balance_card():
'background-color: #ffc107;'         # Change card background

# In create_stat_card():
# Backgrounds: #fff9e6, #ffe6e6, #e6f5e6, #e6f0ff
```

### 2. Change Card Values

**Financial Amounts**:
```python
# In create_financial_cards():
self.create_stat_card(cards_layout, 0, 1, "Income", "€ 3.200", "This Month ↓", "#fff9e6")
                                                      # Change this amount
```

**Update specific values**:
```python
# Balance Card
amount = QLabel("€ 8.250,75")  # Change the amount here
subinfo = QLabel("Total Balance:  € 24.540,75")  # Change here too

# Other amounts
"€ 3.200"    # Income
"€ 1.750"    # Expenses
"€ 12.450"   # Savings
"€ 8.250,75" # Available
```

### 3. Add or Remove Transactions

**In create_recent_transactions()**:
```python
transactions = [
    ("Grocery Store", "Payment", "€ 85,20"),
    ("Salary", "Income", "€ 2.500,20"),
    ("Streaming Service", "Subscription", "€ 12,99"),
    ("ATM Wuthdrawal", "Cash Withdrawal", "€ 200,00"),
    # Add more like this:
    ("Coffee Shop", "Payment", "€ 5,50"),
    ("Refund", "Income", "€ 50,00"),
]
```

### 4. Modify Quick Payment Buttons

**In create_quick_payments()**:
```python
quick_actions = [
    ("📋", "Pay bills"),
    ("💸", "Send Money"),
    ("📱", "Mobile Top-Up"),
    ("💳", "Transfer to Card"),
    # Change emojis and text:
    ("💰", "Invest Now"),
    ("📈", "View Assets"),
]
```

### 5. Update Savings Goals

**In create_savings_goals()**:
```python
goals = [
    ("Vacation Fund", "€ 3.600 / € 5.000", 0.72),
    ("New Laptop", "€ 1.200 / € 2.000", 0.60),
    # Add more goals:
    ("Car Fund", "€ 5.000 / € 15.000", 0.33),
    ("House Down Payment", "€ 20.000 / € 100.000", 0.20),
]
```

**Progress formula**:
```python
progress = current_amount / target_amount
# Example: 3600 / 5000 = 0.72 (72%)
```

### 6. Modify Spending Chart Data

**In create_charts_section()**:
```python
categories = ['Food', 'Transport', 'Utilities', 'Entertainment', 'Shopping']
amounts = [450, 200, 180, 250, 320]
# Change categories and amounts to match your data
```

### 7. Change Card Layout

**Add more cards**:
```python
# In create_financial_cards():
# Current: 5 cards in one row
# Option 1: Make 2 rows of cards
self.create_stat_card(cards_layout, 0, 1, ...)  # Row 0
self.create_stat_card(cards_layout, 1, 0, ...)  # Row 1
```

**Change card positions**:
```python
# Format: cards_layout.addWidget(card, row, col)
self.create_balance_card(cards_layout, 0, 0)    # Position in grid
```

### 8. Change Font Sizes

**In any create method**:
```python
# Change from:
header_font.setPointSize(12)  # 12pt font

# To:
header_font.setPointSize(14)  # Larger
header_font.setPointSize(10)  # Smaller
```

**Font size scale**:
- Headers: 16-24pt
- Section titles: 12pt
- Body text: 10pt
- Small text: 9pt

### 9. Change Card Dimensions

**Card heights**:
```python
card.setMinimumHeight(180)  # Change to 150, 200, 250, etc.
```

**Button sizes**:
```python
btn.setMinimumHeight(80)   # Height
btn.setMinimumWidth(80)    # Width
```

### 10. Modify Top Navigation

**Change tab names**:
```python
# In create_top_bar():
tabs = ["Account", "Cards", "Transfers", "Service"]
# Change to:
tabs = ["Home", "Accounts", "Transfer", "Settings"]
```

**Change app name**:
```python
app_name = QLabel("FinSmart Advisor")
# Change to:
app_name = QLabel("My Financial App")
```

## Common Customization Scenarios

### Scenario 1: Dark Mode

Replace all colors:
```python
# Light colors → Dark colors
"#ffffff" → "#1a1a1a"  # White → Black
"#f8f9fa" → "#2a2a2a"  # Light gray → Dark gray
"#1a1a1a" → "#ffffff"  # Dark text → Light text

# Update stylesheet:
"background-color: #ffffff;" → "background-color: #1a1a1a;"
"color: #1a1a1a;" → "color: #ffffff;"
```

### Scenario 2: Different Currency

Change all EUR symbols:
```python
# Find: "€"
# Replace with: "$" (USD), "£" (GBP), "₹" (INR), "¥" (CNY), etc.
```

### Scenario 3: Add More Cards

```python
# In create_financial_cards():
# Option 1: Add to the same row
self.create_stat_card(cards_layout, 0, 5, "Credit Score", "750", "", "#fff0e6")

# Option 2: Add to a new row
self.create_stat_card(cards_layout, 1, 0, "Loans", "€ 5.000", "", "#e6f5ff")
self.create_stat_card(cards_layout, 1, 1, "Investments", "€ 25.000", "", "#e6ffe6")
```

### Scenario 4: Real Data Integration

```python
# Connect to database:
from src.db_config import DatabaseConfig

def create_financial_cards(self, layout):
    # Get data from database
    db = DatabaseConfig()
    balance = db.get_user_balance(self.username)
    income = db.get_monthly_income(self.username)
    # etc...
    
    # Use in cards:
    self.create_stat_card(cards_layout, 0, 1, "Income", f"€ {income}", ...)
```

### Scenario 5: Interactive Buttons

```python
# In create_quick_payments():
btn.clicked.connect(lambda: self.on_button_clicked(text))

def on_button_clicked(self, action):
    if action == "Pay bills":
        # Open bill payment dialog
        pass
```

## Advanced Customization

### Create New Card Type

```python
def create_custom_card(self, layout, title, content_widget):
    """Create a custom card with any content"""
    card = QFrame()
    card.setStyleSheet("""
        QFrame {
            background-color: #ffffff;
            border-radius: 15px;
            padding: 20px;
        }
    """)
    
    card_layout = QVBoxLayout()
    
    # Add title
    title_label = QLabel(title)
    card_layout.addWidget(title_label)
    
    # Add custom content
    card_layout.addWidget(content_widget)
    
    card.setLayout(card_layout)
    layout.addWidget(card)
```

### Create New Section

```python
def create_new_section(self, layout):
    """Add a new dashboard section"""
    section = QFrame()
    section.setStyleSheet("""
        QFrame {
            background-color: #ffffff;
            border-radius: 15px;
            padding: 20px;
        }
    """)
    
    section_layout = QVBoxLayout()
    section_layout.setContentsMargins(20, 20, 20, 20)
    section_layout.setSpacing(15)
    
    # Add content here
    
    section.setLayout(section_layout)
    layout.addWidget(section)
```

### Modify Chart

```python
def create_charts_section(self, layout):
    # ... existing code ...
    
    # Change chart type:
    ax = self.figure.add_subplot(111)
    
    # Bar chart instead of area:
    ax.bar(categories, amounts, color='#ffc107', alpha=0.7)
    
    # Or pie chart:
    ax.pie(amounts, labels=categories, colors=colors)
    
    # Or scatter plot:
    ax.scatter(categories, amounts, s=100, c='#ffc107')
```

## File Structure for Customization

```
src/ui/dashboard_window.py
├── init_ui()                      # Main layout setup
├── create_top_bar()               # Navigation bar
├── create_welcome_section()       # Welcome message
├── create_financial_cards()       # Card grid
│   ├── create_balance_card()      # Primary card
│   └── create_stat_card()         # Secondary cards
├── create_transactions_section()  # Main transaction area
│   ├── create_recent_transactions() # Transaction list
│   └── create_quick_payments()    # Payment buttons
├── create_savings_goals()         # Goals with progress
└── create_charts_section()        # Spending overview
```

## Testing Your Changes

After making changes:

```bash
# Run the app
cd FinSmart_Advisor
python src/main.py

# Check for errors
# Make sure the app launches without crashing
# Verify visual appearance matches your design
```

## Common Errors & Fixes

**Error**: Text not showing
- Check color contrast
- Verify text color is different from background

**Error**: Button not responding to clicks
- Ensure `clicked.connect()` is called
- Check function name spelling

**Error**: Cards overlapping
- Check grid row/col positions
- Verify spacing values

**Error**: Text too small
- Increase font size: `setPointSize(12)`
- Check `setMinimumHeight()` for containers

**Error**: Colors look wrong
- Verify hex code format: `#RRGGBB`
- Check RGB values (0-255)
- Use a color picker tool

## Resources

- PyQt5 Documentation: https://doc.qt.io/qt-5/
- Color Picker: https://htmlcolorcodes.com/
- Font Awesome Emojis: https://fontawesome.com/
- Matplotlib Charts: https://matplotlib.org/

## Summary

You can customize:
✅ Colors (all hex codes)
✅ Text (amounts, labels, titles)
✅ Layout (card positions, sizes)
✅ Fonts (sizes, families)
✅ Data (transactions, goals, cards)
✅ Charts (types, data)
✅ Buttons (icons, text, actions)
✅ Sections (add, remove, modify)

The dashboard is fully customizable to match your brand and data!
