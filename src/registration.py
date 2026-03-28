"""
User Registration System - Tkinter UI
Complete registration window with multi-step form and validation
"""

import tkinter as tk
from tkinter import messagebox, ttk
from database import get_db
from user_session import get_user_session
import re
from datetime import datetime


class RegistrationWindow:
    """Complete registration UI with form validation"""
    
    def __init__(self, parent):
        """Initialize registration window"""
        self.parent = parent
        self.db = get_db()  # MySQL Database Manager
        self.session = get_user_session()
        self.result = None
        
        self.window = tk.Toplevel(parent)
        self.window.title("FinSmart - User Registration")
        self.window.geometry("600x800")
        self.window.resizable(False, False)
        self.window.transient(parent)
        self.window.grab_set()
        
        # Color scheme
        self.COLORS = {
            'bg': '#f8fafb',
            'card_bg': '#ffffff',
            'header': '#1a3a52',
            'accent': '#0066cc',
            'text_dark': '#1a1a1a',
            'text_light': '#5a5a5a',
            'text_muted': '#8a8a8a',
            'border': '#e0e0e0',
            'success': '#00a86b',
            'error': '#d32f2f',
        }
        
        self.current_step = 1
        self.form_data = {}
        
        self.create_ui()
        
        parent.wait_window(self.window)
    
    def create_ui(self):
        """Create main UI structure"""
        self.window.config(bg=self.COLORS['bg'])
        
        # Header
        header = tk.Frame(self.window, bg=self.COLORS['header'], height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="FinSmart Registration", 
                font=("Segoe UI", 20, "bold"), fg='#ffffff', 
                bg=self.COLORS['header']).pack(pady=15)
        
        tk.Label(header, text=f"Step {self.current_step} of 5", 
                font=("Segoe UI", 10), fg='#a8c5dd', 
                bg=self.COLORS['header']).pack()
        
        # Progress bar
        progress_frame = tk.Frame(self.window, bg=self.COLORS['bg'], height=8)
        progress_frame.pack(fill=tk.X, pady=(15, 0))
        progress_frame.pack_propagate(False)
        
        progress_width = (self.current_step / 5) * 600
        tk.Frame(progress_frame, bg=self.COLORS['accent'], 
                width=progress_width, height=8).pack(side=tk.LEFT)
        
        # Scrollable content
        canvas = tk.Canvas(self.window, bg=self.COLORS['bg'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.window, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.COLORS['bg'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Create appropriate form based on current step
        if self.current_step == 1:
            self.create_step1(scrollable_frame)  # Basic Info
        elif self.current_step == 2:
            self.create_step2(scrollable_frame)  # Financial Profile
        elif self.current_step == 3:
            self.create_step3(scrollable_frame)  # Expenses & Goals
        elif self.current_step == 4:
            self.create_step4(scrollable_frame)  # Account Details
        elif self.current_step == 5:
            self.create_step5(scrollable_frame)  # Review & Complete
        
        # Navigation buttons
        nav_frame = tk.Frame(self.window, bg=self.COLORS['bg'])
        nav_frame.pack(fill=tk.X, padx=20, pady=20)
        
        if self.current_step > 1:
            back_btn = tk.Button(nav_frame, text="← Back", 
                               command=self.go_back,
                               font=("Segoe UI", 10, "bold"),
                               bg='#5a5a5a', fg='#ffffff',
                               relief=tk.FLAT, padx=30, pady=10, cursor='hand2')
            back_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        if self.current_step < 5:
            next_btn = tk.Button(nav_frame, text="Next →", 
                               command=self.go_next,
                               font=("Segoe UI", 10, "bold"),
                               bg=self.COLORS['accent'], fg='#ffffff',
                               relief=tk.FLAT, padx=30, pady=10, cursor='hand2')
            next_btn.pack(side=tk.RIGHT)
        else:
            finish_btn = tk.Button(nav_frame, text="Complete Registration", 
                                 command=self.complete_registration,
                                 font=("Segoe UI", 10, "bold"),
                                 bg=self.COLORS['success'], fg='#ffffff',
                                 relief=tk.FLAT, padx=30, pady=10, cursor='hand2')
            finish_btn.pack(side=tk.RIGHT)
    
    def create_section(self, parent, title):
        """Create a form section with title and divider"""
        section = tk.Frame(parent, bg=self.COLORS['bg'])
        section.pack(fill=tk.X, padx=20, pady=(20, 15))
        
        tk.Label(section, text=title, font=("Segoe UI", 12, "bold"),
                fg=self.COLORS['text_dark'], bg=self.COLORS['bg']).pack(anchor='w', pady=(0, 8))
        
        tk.Frame(section, bg=self.COLORS['border'], height=2).pack(fill=tk.X)
        
        content = tk.Frame(parent, bg=self.COLORS['bg'])
        content.pack(fill=tk.X, padx=40, pady=(0, 20))
        
        return content
    
    def create_input_field(self, parent, label, field_key, field_type="entry"):
        """Create an input field (entry or dropdown)"""
        frame = tk.Frame(parent, bg=self.COLORS['bg'])
        frame.pack(fill=tk.X, pady=10)
        
        tk.Label(frame, text=label, font=("Segoe UI", 10),
                fg=self.COLORS['text_dark'], bg=self.COLORS['bg']).pack(anchor='w', pady=(0, 5))
        
        if field_type == "entry":
            entry = tk.Entry(frame, font=("Segoe UI", 10),
                           relief=tk.FLAT, bg='#ffffff', fg=self.COLORS['text_dark'],
                           insertbackground=self.COLORS['accent'], width=40)
            entry.pack(fill=tk.X, ipady=8)
            entry.config(borderwidth=1, highlightthickness=1, 
                        highlightcolor=self.COLORS['accent'], 
                        highlightbackground=self.COLORS['border'])
            
            # Load existing value if available
            if field_key in self.form_data:
                entry.insert(0, str(self.form_data[field_key]))
            
            self.form_data[field_key] = {'widget': entry, 'type': 'entry'}
            return entry
        
        elif field_type == "password":
            pwd_frame = tk.Frame(frame, bg=self.COLORS['bg'])
            pwd_frame.pack(fill=tk.X, pady=0)
            
            entry = tk.Entry(pwd_frame, font=("Segoe UI", 10), show='●',
                           relief=tk.FLAT, bg='#ffffff', fg=self.COLORS['text_dark'],
                           insertbackground=self.COLORS['accent'])
            entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, ipady=8)
            entry.config(borderwidth=1, highlightthickness=1, 
                        highlightcolor=self.COLORS['accent'], 
                        highlightbackground=self.COLORS['border'])
            
            # Eye icon for password visibility
            show_pwd = [False]  # Use list to make it mutable in nested function
            
            def toggle_pwd_visibility():
                show_pwd[0] = not show_pwd[0]
                entry.config(show='' if show_pwd[0] else '●')
                eye_btn.config(text='🔒' if show_pwd[0] else '👁')
            
            eye_btn = tk.Button(pwd_frame, text="👁", font=("Segoe UI", 10),
                              bg=self.COLORS['bg'], relief=tk.FLAT, 
                              command=toggle_pwd_visibility,
                              cursor='hand2', padx=5)
            eye_btn.pack(side=tk.LEFT, padx=(5, 0))
            
            self.form_data[field_key] = {'widget': entry, 'type': 'password'}
            return entry
        
        elif field_type == "dropdown":
            combo = ttk.Combobox(frame, font=("Segoe UI", 10), state="readonly", width=37)
            combo.pack(fill=tk.X, ipady=8)
            combo.config(style='TCombobox')
            
            self.form_data[field_key] = {'widget': combo, 'type': 'dropdown'}
            return combo
        
        elif field_type == "spinbox":
            spinbox = tk.Spinbox(frame, font=("Segoe UI", 10), from_=0, to=999999,
                               relief=tk.FLAT, bg='#ffffff', fg=self.COLORS['text_dark'],
                               insertbackground=self.COLORS['accent'], width=40)
            spinbox.pack(fill=tk.X, ipady=8)
            spinbox.config(borderwidth=1, highlightthickness=1, 
                          highlightcolor=self.COLORS['accent'], 
                          highlightbackground=self.COLORS['border'])
            
            if field_key in self.form_data:
                spinbox.delete(0, tk.END)
                spinbox.insert(0, str(self.form_data[field_key]))
            
            self.form_data[field_key] = {'widget': spinbox, 'type': 'spinbox'}
            return spinbox
    
    # ============ STEP 1: BASIC INFO ============
    
    def create_step1(self, parent):
        """Step 1: Basic Information (Name, Email, Password)"""
        content = self.create_section(parent, "📋 Personal Information")
        
        self.create_input_field(content, "Full Name *", "full_name")
        self.create_input_field(content, "Email Address *", "email")
        self.create_input_field(content, "Password (min 6 chars) *", "password", "password")
        self.create_input_field(content, "Confirm Password *", "confirm_password", "password")
    
    # ============ STEP 2: FINANCIAL PROFILE ============
    
    def create_step2(self, parent):
        """Step 2: Financial Profile (Income, Source, Currency)"""
        content = self.create_section(parent, "💰 Financial Profile")
        
        self.create_input_field(content, "Monthly Income (€) *", "monthly_income", "spinbox")
        
        income_source = self.create_input_field(content, "Income Source *", "income_source", "dropdown")
        income_source['values'] = ("Salary", "Business", "Freelance", "Investment", "Other")
        income_source.current(0)
        
        currency = self.create_input_field(content, "Currency Preference *", "currency", "dropdown")
        currency['values'] = ("€ (Euro)", "$ (USD)", "₹ (INR)", "£ (GBP)", "¥ (JPY)")
        currency.current(0)
        
        self.create_input_field(content, "Average Monthly Expenses (€) *", "average_expenses", "spinbox")
    
    # ============ STEP 3: EXPENSES & GOALS ============
    
    def create_step3(self, parent):
        """Step 3: Expense Categories & Savings Goals"""
        # Expense Categories
        content1 = self.create_section(parent, "📊 Expense Categories")
        
        tk.Label(content1, text="Select your expense categories:", 
                font=("Segoe UI", 9), fg=self.COLORS['text_light'],
                bg=self.COLORS['bg']).pack(anchor='w', pady=(0, 10))
        
        categories_frame = tk.Frame(content1, bg=self.COLORS['bg'])
        categories_frame.pack(fill=tk.X)
        
        default_categories = ['Food', 'Transport', 'Bills', 'Entertainment', 'Others']
        self.selected_categories = {}
        
        for cat in default_categories:
            var = tk.BooleanVar(value=True)
            cb = tk.Checkbutton(categories_frame, text=cat, variable=var,
                              font=("Segoe UI", 10), bg=self.COLORS['bg'],
                              fg=self.COLORS['text_dark'], activebackground=self.COLORS['bg'],
                              selectcolor='#ffffff')
            cb.pack(anchor='w', pady=3)
            self.selected_categories[cat] = var
        
        self.form_data['expense_categories'] = self.selected_categories
        
        # Savings Goals
        content2 = self.create_section(parent, "🎯 Savings Goals")
        
        tk.Label(content2, text="Add your savings goals (optional):", 
                font=("Segoe UI", 9), fg=self.COLORS['text_light'],
                bg=self.COLORS['bg']).pack(anchor='w', pady=(0, 10))
        
        self.goals_list = []
        
        # Goal 1
        g1_frame = tk.Frame(content2, bg=self.COLORS['bg'])
        g1_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(g1_frame, text="Goal 1 Name:", font=("Segoe UI", 9),
                fg=self.COLORS['text_dark'], bg=self.COLORS['bg']).pack(anchor='w', pady=(0, 3))
        g1_name = tk.Entry(g1_frame, font=("Segoe UI", 10), width=40,
                          relief=tk.FLAT, bg='#ffffff')
        g1_name.pack(fill=tk.X, ipady=6)
        g1_name.insert(0, "Vacation Fund")
        
        tk.Label(g1_frame, text="Target Amount (€):", font=("Segoe UI", 9),
                fg=self.COLORS['text_dark'], bg=self.COLORS['bg']).pack(anchor='w', pady=(8, 3))
        g1_amount = tk.Spinbox(g1_frame, font=("Segoe UI", 10), from_=0, to=999999,
                              relief=tk.FLAT, bg='#ffffff', width=40)
        g1_amount.pack(fill=tk.X, ipady=6)
        g1_amount.insert(0, "5000")
        
        self.goals_list.append((g1_name, g1_amount))
        
        # Goal 2
        g2_frame = tk.Frame(content2, bg=self.COLORS['bg'])
        g2_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(g2_frame, text="Goal 2 Name:", font=("Segoe UI", 9),
                fg=self.COLORS['text_dark'], bg=self.COLORS['bg']).pack(anchor='w', pady=(0, 3))
        g2_name = tk.Entry(g2_frame, font=("Segoe UI", 10), width=40,
                          relief=tk.FLAT, bg='#ffffff')
        g2_name.pack(fill=tk.X, ipady=6)
        g2_name.insert(0, "Emergency Fund")
        
        tk.Label(g2_frame, text="Target Amount (€):", font=("Segoe UI", 9),
                fg=self.COLORS['text_dark'], bg=self.COLORS['bg']).pack(anchor='w', pady=(8, 3))
        g2_amount = tk.Spinbox(g2_frame, font=("Segoe UI", 10), from_=0, to=999999,
                              relief=tk.FLAT, bg='#ffffff', width=40)
        g2_amount.pack(fill=tk.X, ipady=6)
        g2_amount.insert(0, "10000")
        
        self.goals_list.append((g2_name, g2_amount))
        
        self.form_data['goals'] = self.goals_list
    
    # ============ STEP 4: ACCOUNT DETAILS ============
    
    def create_step4(self, parent):
        """Step 4: Account Balances"""
        content = self.create_section(parent, "🏦 Account Details")
        
        self.create_input_field(content, "Initial Balance (€) *", "initial_balance", "spinbox")
        self.create_input_field(content, "Savings Account Balance (€) *", "savings_account_balance", "spinbox")
        self.create_input_field(content, "Wallet Balance (€) *", "wallet_balance", "spinbox")
        
        # Optional Settings
        content2 = self.create_section(parent, "⚙️  Optional Settings")
        
        self.create_input_field(content2, "Monthly Budget Limit (€)", "monthly_budget", "spinbox")
        
        notif_frame = tk.Frame(content2, bg=self.COLORS['bg'])
        notif_frame.pack(fill=tk.X, pady=10)
        
        self.notif_var = tk.BooleanVar(value=True)
        tk.Checkbutton(notif_frame, text="Enable Notifications", variable=self.notif_var,
                      font=("Segoe UI", 10), bg=self.COLORS['bg'],
                      fg=self.COLORS['text_dark'], activebackground=self.COLORS['bg'],
                      selectcolor='#ffffff').pack(anchor='w')
        
        self.form_data['notifications'] = self.notif_var
    
    # ============ STEP 5: REVIEW & COMPLETE ============
    
    def create_step5(self, parent):
        """Step 5: Review Registration Data"""
        content = self.create_section(parent, "✅ Review Your Information")
        
        # Build goals display
        goals_text = ""
        goals_values = self.form_data.get('goals_values', [])
        if goals_values:
            for goal in goals_values:
                goal_name = (goal.get('name') or '').strip()
                try:
                    raw_amount = (goal.get('amount') or '').strip()
                    goal_amount = float(raw_amount) if raw_amount else 0
                    if goal_name:
                        goals_text += f"  • {goal_name}: €{goal_amount:,.2f}\n"
                except Exception:
                    continue
        elif hasattr(self, 'goals_list'):
            # Fallback if user just arrived from step 3 and widgets still exist
            for _, (goal_name_widget, goal_amount_widget) in enumerate(self.goals_list, 1):
                try:
                    goal_name = goal_name_widget.get().strip()
                    goal_amount = float(goal_amount_widget.get()) if goal_amount_widget.get() else 0
                    if goal_name:
                        goals_text += f"  • {goal_name}: €{goal_amount:,.2f}\n"
                except Exception:
                    continue
        
        if not goals_text:
            goals_text = "  • (No goals added)\n"
        
        # Build expense categories display
        categories_text = ""
        categories_map = self.form_data.get('expense_categories_values', {})
        if categories_map:
            for cat, selected in categories_map.items():
                if selected:
                    categories_text += f"  • {cat}\n"
        elif hasattr(self, 'selected_categories'):
            for cat, var in self.selected_categories.items():
                try:
                    if var.get():
                        categories_text += f"  • {cat}\n"
                except Exception:
                    continue
        
        if not categories_text:
            categories_text = "  • (None selected)\n"
        
        # Extract data for display
        currency_str = self.get_field_value('currency')
        currency_symbol = currency_str.split()[0] if currency_str else '€'
        
        data_str = f"""PERSONAL INFORMATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Full Name:    {self.get_field_value('full_name')}
Email:        {self.get_field_value('email')}

FINANCIAL PROFILE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Monthly Income:     {currency_symbol}{self.get_field_value('monthly_income')}
Income Source:      {self.get_field_value('income_source')}
Avg. Expenses:      {currency_symbol}{self.get_field_value('average_expenses')}
Currency:           {currency_str}

ACCOUNT DETAILS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Initial Balance:    {currency_symbol}{self.get_field_value('initial_balance')}
Savings Account:    {currency_symbol}{self.get_field_value('savings_account_balance')}
Wallet Balance:     {currency_symbol}{self.get_field_value('wallet_balance')}

EXPENSE CATEGORIES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{categories_text}

SAVINGS GOALS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{goals_text}

SETTINGS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Monthly Budget:     {currency_symbol}{self.get_field_value('monthly_budget')}
Notifications:      {'Enabled' if self.notif_var.get() else 'Disabled'}
        """
        
        text_box = tk.Text(content, font=("Courier New", 9), height=22, width=70,
                          relief=tk.FLAT, bg='#f0f0f0', fg=self.COLORS['text_dark'],
                          state=tk.NORMAL)
        text_box.pack(fill=tk.BOTH, expand=True, pady=10)
        text_box.insert(tk.END, data_str)
        text_box.config(state=tk.DISABLED)
        
        info_label = tk.Label(content, 
                            text="✓ Review your information above. Click 'Complete Registration' to finish.",
                            font=("Segoe UI", 9), fg=self.COLORS['success'],
                            bg=self.COLORS['bg'])
        info_label.pack(anchor='w', pady=(15, 0))
    
    # ============ VALIDATION & NAVIGATION ============
    
    def get_field_value(self, field_key):
        """Get value from a form field"""
        if field_key not in self.form_data:
            return ""
        
        if isinstance(self.form_data[field_key], dict) and 'widget' in self.form_data[field_key]:
            widget = self.form_data[field_key]['widget']
            if isinstance(widget, (tk.Entry, tk.Spinbox, ttk.Combobox)):
                try:
                    return widget.get()
                except tk.TclError:
                    return str(self.form_data[field_key].get('value', ''))
        
        if isinstance(self.form_data[field_key], dict) and 'value' in self.form_data[field_key]:
            return str(self.form_data[field_key].get('value', ''))
        
        return ""

    def capture_current_step_data(self):
        """Cache current step values before widgets are destroyed."""
        for key, meta in self.form_data.items():
            if isinstance(meta, dict) and 'widget' in meta:
                widget = meta['widget']
                if isinstance(widget, (tk.Entry, tk.Spinbox, ttk.Combobox)):
                    try:
                        meta['value'] = widget.get()
                    except tk.TclError:
                        pass

        if hasattr(self, 'selected_categories'):
            self.form_data['expense_categories_values'] = {
                cat: bool(var.get()) for cat, var in self.selected_categories.items()
            }

        if hasattr(self, 'goals_list'):
            goals_values = []
            for goal_name_widget, goal_amount_widget in self.goals_list:
                try:
                    goals_values.append({
                        'name': goal_name_widget.get().strip(),
                        'amount': goal_amount_widget.get().strip(),
                    })
                except tk.TclError:
                    continue
            self.form_data['goals_values'] = goals_values
    
    def validate_step1(self):
        """Validate step 1 data"""
        full_name = self.get_field_value('full_name').strip()
        email = self.get_field_value('email').strip()
        password = self.get_field_value('password').strip()  # Strip whitespace
        confirm = self.get_field_value('confirm_password').strip()  # Strip whitespace
        
        if not full_name:
            messagebox.showerror("Validation Error", "Please enter your full name")
            return False
        
        if not email or '@' not in email:
            messagebox.showerror("Validation Error", "Please enter a valid email address")
            return False
        
        if len(password) < 6:
            messagebox.showerror("Validation Error", "Password must be at least 6 characters")
            return False
        
        if password != confirm:
            messagebox.showerror("Validation Error", "Passwords do not match")
            return False
        
        return True
    
    def validate_step2(self):
        """Validate step 2 data"""
        try:
            income = float(self.get_field_value('monthly_income'))
            expenses = float(self.get_field_value('average_expenses'))
            
            if income < 0 or expenses < 0:
                messagebox.showerror("Validation Error", "Income and expenses must be positive")
                return False
            
            return True
        except ValueError:
            messagebox.showerror("Validation Error", "Please enter valid numbers for income and expenses")
            return False
    
    def validate_step4(self):
        """Validate step 4 data"""
        try:
            initial = float(self.get_field_value('initial_balance'))
            savings = float(self.get_field_value('savings_account_balance'))
            wallet = float(self.get_field_value('wallet_balance'))
            
            if initial < 0 or savings < 0 or wallet < 0:
                messagebox.showerror("Validation Error", "Balances must be positive or zero")
                return False
            
            return True
        except ValueError:
            messagebox.showerror("Validation Error", "Please enter valid amounts for account balances")
            return False
    
    def go_next(self):
        """Move to next step"""
        # Validate current step
        if self.current_step == 1 and not self.validate_step1():
            return
        elif self.current_step == 2 and not self.validate_step2():
            return
        elif self.current_step == 4 and not self.validate_step4():
            return

        # Cache values from current widgets before destroying step UI.
        self.capture_current_step_data()
        
        # Save current step data (already done by widgets)
        if self.current_step < 5:
            self.current_step += 1
            # Destroy and recreate UI
            for widget in self.window.winfo_children():
                widget.destroy()
            self.create_ui()
    
    def go_back(self):
        """Move to previous step"""
        if self.current_step > 1:
            self.current_step -= 1
            for widget in self.window.winfo_children():
                widget.destroy()
            self.create_ui()
    
    def complete_registration(self):
        """Complete registration and save user to MySQL"""
        print("\n" + "="*70)
        print("🚀 MYSQL REGISTRATION - complete_registration() called")
        print("="*70)

        # Ensure latest values are captured from widgets before final submit.
        self.capture_current_step_data()
        
        # Validate step 4
        if not self.validate_step4():
            print("❌ Step 4 validation FAILED!")
            messagebox.showerror("Validation Error", "Please complete all required fields")
            return
        
        try:
            print("\n[1] Collecting user data...")
            
            # Get form fields
            full_name = self.get_field_value('full_name').strip()
            email = self.get_field_value('email').strip().lower()
            password = self.get_field_value('password').strip()
            
            # Validate required fields
            if not full_name or not email or not password:
                messagebox.showerror("Validation Error", "Name, email, and password are required")
                return
            
            print(f"✅ Name: {full_name}")
            print(f"✅ Email: {email}")
            print(f"✅ Password: {len(password)} characters")
            print(f"✅ UI Email Input (normalized): {email}")
            
            # MySQL username = email (unique identifier)
            username = email
            
            # Register user in MySQL
            print("\n[2] Registering user in MySQL database...")
            success, user_id = self.db.register_user(username, email, password, full_name)
            
            if not success:
                error_msg = str(user_id) if isinstance(user_id, str) else "Unknown error"
                print(f"❌ MySQL registration failed: {error_msg}")
                messagebox.showerror("Registration Failed", f"Registration failed:\n{error_msg}")
                return
            
            print(f"✅ User registered successfully in MySQL!")
            print(f"   User ID: {user_id}")
            print(f"   Username: {username}")
            print(f"   Email: {email}")

            print("\n[2.5] Saving registration financial inputs for dashboard...")
            def parse_amount(field_key, default=0.0):
                try:
                    raw = str(self.get_field_value(field_key)).replace(',', '').strip()
                    if raw == "":
                        return float(default)
                    return float(raw)
                except Exception:
                    return float(default)

            monthly_income = parse_amount('monthly_income', 0.0)
            average_expenses = parse_amount('average_expenses', 0.0)
            initial_balance = parse_amount('initial_balance', 0.0)
            savings_account_balance = parse_amount('savings_account_balance', 0.0)
            wallet_balance = parse_amount('wallet_balance', 0.0)
            monthly_budget = parse_amount('monthly_budget', 0.0)

            income_source = (self.get_field_value('income_source') or 'Income').strip() or 'Income'
            currency_str = self.get_field_value('currency')
            currency_symbol = currency_str.split()[0] if currency_str else '€'

            try:
                notifications_enabled = bool(self.notif_var.get()) if hasattr(self, 'notif_var') else True
            except Exception:
                notifications_enabled = True

            print("   Parsed profile values:")
            print(f"   - monthly_income={monthly_income}")
            print(f"   - average_expenses={average_expenses}")
            print(f"   - initial_balance={initial_balance}")
            print(f"   - savings_account_balance={savings_account_balance}")
            print(f"   - wallet_balance={wallet_balance}")
            print(f"   - monthly_budget={monthly_budget}")
            print(f"   - currency={currency_symbol}")

            # Persist user-level settings from registration.
            total_initial_savings = savings_account_balance + wallet_balance
            try:
                conn = self.db.get_connection()
                cursor = conn.cursor()
                today = datetime.now().strftime('%Y-%m-%d')
                month = datetime.now().strftime('%Y-%m')

                # 1) Save user-level settings.
                cursor.execute('''
                    UPDATE users
                    SET currency = %s,
                        monthly_budget = %s,
                        notifications_enabled = %s
                    WHERE id = %s
                ''', (currency_symbol, monthly_budget, 1 if notifications_enabled else 0, user_id))

                # 2) Upsert monthly budget row.
                cursor.execute('''
                    SELECT id FROM budgets
                    WHERE user_id = %s AND category = %s AND month = %s
                    LIMIT 1
                ''', (user_id, 'General', month))
                existing_budget = cursor.fetchone()
                if existing_budget:
                    cursor.execute('''
                        UPDATE budgets
                        SET limit_amount = %s
                        WHERE id = %s
                    ''', (monthly_budget, existing_budget[0]))
                else:
                    cursor.execute('''
                        INSERT INTO budgets (user_id, category, limit_amount, month)
                        VALUES (%s, %s, %s, %s)
                    ''', (user_id, 'General', monthly_budget, month))

                # 3) Seed income/expense transactions from registration.
                if initial_balance > 0:
                    cursor.execute('''
                        INSERT INTO transactions (user_id, date, category, amount, type, description)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    ''', (user_id, today, 'Opening Balance', initial_balance, 'income',
                          'Initial balance from registration'))

                if monthly_income > 0:
                    cursor.execute('''
                        INSERT INTO transactions (user_id, date, category, amount, type, description)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    ''', (user_id, today, income_source, monthly_income, 'income',
                          'Monthly income from registration'))

                if average_expenses > 0:
                    selected_categories = [
                        cat for cat, selected in self.form_data.get('expense_categories_values', {}).items()
                        if selected
                    ]
                    if not selected_categories:
                        selected_categories = ['General']

                    per_category = round(average_expenses / len(selected_categories), 2)
                    remaining = average_expenses
                    for index, category in enumerate(selected_categories):
                        amount = remaining if index == len(selected_categories) - 1 else per_category
                        remaining = round(remaining - amount, 2)
                        cursor.execute('''
                            INSERT INTO transactions (user_id, date, category, amount, type, description)
                            VALUES (%s, %s, %s, %s, %s, %s)
                        ''', (user_id, today, category, max(amount, 0), 'expense',
                              'Average expenses from registration'))

                # 4) Seed savings progress using first goal.
                if total_initial_savings > 0:
                    cursor.execute('''
                        SELECT id FROM savings
                        WHERE user_id = %s
                        ORDER BY id ASC
                        LIMIT 1
                    ''', (user_id,))
                    first_goal = cursor.fetchone()
                    if first_goal:
                        cursor.execute('''
                            UPDATE savings
                            SET saved_amount = %s
                            WHERE id = %s AND user_id = %s
                        ''', (total_initial_savings, first_goal[0], user_id))

                conn.commit()
                print("✅ Registration financial inputs committed to database tables")
            except Exception as persistence_error:
                print(f"⚠️ Could not persist registration financial inputs: {persistence_error}")

            print("✅ Registration financial inputs save attempt completed")
            print(f"   Currency: {currency_symbol}")
            print(f"   Monthly Income: {monthly_income}")
            print(f"   Average Expenses: {average_expenses}")
            print(f"   Initial Balance: {initial_balance}")
            print(f"   Initial Savings: {total_initial_savings}")
            
            # Verify user exists in MySQL
            print("\n[3] Verifying user in database...")
            try:
                conn = self.db.get_connection()
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, username, email, name 
                    FROM users 
                    WHERE id = %s
                ''', (user_id,))
                result = cursor.fetchone()
                
                if result:
                    print(f"✅✅✅ USER VERIFIED IN MYSQL DATABASE!")
                    print(f"    ID: {result[0]}")
                    print(f"    Username: {result[1]}")
                    print(f"    Email: {result[2]}")
                    print(f"    Name: {result[3]}")
                else:
                    print(f"❌ User verification failed - user not found in database")
                    messagebox.showerror("Database Error", "User was not saved to database correctly")
                    return
            except Exception as verify_error:
                print(f"⚠️  Verification warning: {verify_error}")
            
            # Create session
            print("\n[4] Creating user session...")
            self.session.create_session(user_id, full_name, email)
            print(f"✅ Session created for {email}")
            
            print("\n" + "="*70)
            print("✅ MYSQL REGISTRATION COMPLETE - SUCCESS!")
            print("="*70 + "\n")
            
            messagebox.showinfo("✅ Registration Complete", 
                              f"Welcome {full_name}!\n\nYour account has been created successfully.\n\nYou will now be logged in.")
            
            self.result = True
            self.window.destroy()
            
        except Exception as e:
            print(f"\n❌ EXCEPTION DURING MYSQL REGISTRATION")
            print(f"Error: {str(e)}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("❌ Registration Error", f"An error occurred:\n\n{str(e)}")

