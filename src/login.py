"""
User Login Window - Tkinter UI
Simple login interface for existing users with password visibility toggle
"""

import tkinter as tk
from tkinter import messagebox, simpledialog
from database import get_db
from user_session import get_user_session
from forgot_password import ForgotPasswordWindow


class LoginWindow:
    """User login interface"""
    
    def __init__(self, parent):
        """Initialize login window"""
        self.parent = parent
        self.db = get_db()  # MySQL Database Manager
        self.session = get_user_session()
        self.result = None
        
        self.window = tk.Toplevel(parent)
        self.window.title("FinSmart - Login")
        self.window.geometry("450x400")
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
            'error': '#d32f2f',
        }
        
        self.create_ui()
        
        parent.wait_window(self.window)
    
    def create_ui(self):
        """Create login UI"""
        self.window.config(bg=self.COLORS['bg'])
        
        # Header
        header = tk.Frame(self.window, bg=self.COLORS['header'], height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="FinSmart Login", 
                font=("Segoe UI", 20, "bold"), fg='#ffffff', 
                bg=self.COLORS['header']).pack(pady=15)
        
        tk.Label(header, text="Sign in to your account", 
                font=("Segoe UI", 10), fg='#a8c5dd', 
                bg=self.COLORS['header']).pack()
        
        # Login form
        form_frame = tk.Frame(self.window, bg=self.COLORS['bg'])
        form_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)
        
        # Email field
        tk.Label(form_frame, text="Email Address", font=("Segoe UI", 10),
                fg=self.COLORS['text_dark'], bg=self.COLORS['bg']).pack(anchor='w', pady=(0, 5))
        
        self.email_entry = tk.Entry(form_frame, font=("Segoe UI", 11),
                                   relief=tk.FLAT, bg='#ffffff', fg=self.COLORS['text_dark'],
                                   insertbackground=self.COLORS['accent'], width=40)
        self.email_entry.pack(fill=tk.X, ipady=10, pady=(0, 20))
        self.email_entry.config(borderwidth=1, highlightthickness=1, 
                               highlightcolor=self.COLORS['accent'], 
                               highlightbackground=self.COLORS['border'])
        
        # Password field
        tk.Label(form_frame, text="Password", font=("Segoe UI", 10),
                fg=self.COLORS['text_dark'], bg=self.COLORS['bg']).pack(anchor='w', pady=(0, 5))
        
        pwd_frame = tk.Frame(form_frame, bg=self.COLORS['bg'])
        pwd_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.password_entry = tk.Entry(pwd_frame, font=("Segoe UI", 11), show='●',
                                      relief=tk.FLAT, bg='#ffffff', fg=self.COLORS['text_dark'],
                                      insertbackground=self.COLORS['accent'])
        self.password_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, ipady=10)
        self.password_entry.config(borderwidth=1, highlightthickness=1, 
                                  highlightcolor=self.COLORS['accent'], 
                                  highlightbackground=self.COLORS['border'])
        
        # Eye icon for password visibility
        self.show_password = False
        self.eye_btn = tk.Button(pwd_frame, text="👁", font=("Segoe UI", 10),
                               bg=self.COLORS['bg'], relief=tk.FLAT, 
                               command=self.toggle_password_visibility,
                               cursor='hand2', padx=5)
        self.eye_btn.pack(side=tk.LEFT, padx=(5, 0))
        
        # Bind Enter key
        self.password_entry.bind('<Return>', lambda e: self.login())
        
        # Forgot password link
        forgot_frame = tk.Frame(form_frame, bg=self.COLORS['bg'])
        forgot_frame.pack(fill=tk.X, pady=(0, 20))
        
        forgot_link = tk.Label(forgot_frame, text="Forgot Password?", font=("Segoe UI", 9, "underline"),
                              fg=self.COLORS['accent'], bg=self.COLORS['bg'], cursor='hand2')
        forgot_link.pack(anchor='e')
        forgot_link.bind('<Button-1>', lambda e: self.show_forgot_password())
        
        # Login button
        login_btn = tk.Button(form_frame, text="Sign In", 
                            command=self.login,
                            font=("Segoe UI", 11, "bold"),
                            bg=self.COLORS['accent'], fg='#ffffff',
                            relief=tk.FLAT, padx=30, pady=12,
                            activebackground='#0052a3', activeforeground='#ffffff',
                            cursor='hand2')
        login_btn.pack(fill=tk.X, pady=(0, 15))
        
        # Message label
        self.message_label = tk.Label(form_frame, text="", font=("Segoe UI", 9),
                                     fg=self.COLORS['error'], bg=self.COLORS['bg'])
        self.message_label.pack(anchor='w', pady=(10, 0))
    
    def login(self):
        """Attempt login with MySQL"""
        print("UI Email Input:", self.email_entry.get())
        email = self.email_entry.get().strip().lower()
        password = self.password_entry.get().strip()
        
        print(f"\n📝 Login button clicked")
        print(f"   Email: '{email}'")
        print(f"   Password: {len(password)} chars")
        
        if not email:
            messagebox.showerror("Login Error", "Please enter email")
            return

        if not password:
            messagebox.showerror("Login Error", "Please enter password")
            return
        
        # Authenticate with MySQL (email is used as username)
        print(f"\n🔄 Authenticating with database...")
        success, result = self.db.authenticate_user(email, password)
        
        print(f"   Success: {success}")
        print(f"   Result: {result}")
        
        if success:
            user_id = result
            print(f"   User ID: {user_id}")
            
            # Get user info from database
            user_info = self.db.get_user_info(user_id)
            if user_info:
                print(f"   User Name: {user_info['name']}")

                # Demo account: ask onboarding questions (same style as registration)
                demo_emails = {"demo@gmail.com", "demo@finsmart.com"}
                if user_info['email'].strip().lower() in demo_emails and not self.db.is_onboarding_completed(user_id):
                    self.ask_demo_onboarding_questions(user_id)
                
                # Create session
                self.session.create_session(user_id, user_info['name'], user_info['email'])
                print(f"   ✅ Session created")
                
                messagebox.showinfo("✅ Login Successful", f"Welcome back, {user_info['name']}!")
                self.result = True
                self.window.destroy()
            else:
                messagebox.showerror("❌ Login Error", "Could not retrieve user information")
        else:
            # Show the detailed error message from database
            error_msg = result if isinstance(result, str) else "Authentication failed"
            print(f"   ❌ Login failed: {error_msg}")

            if "Email not found" in error_msg:
                create_now = messagebox.askyesno(
                    "No Account Found",
                    "No account found with this email.\n\n"
                    "Do you want to create an account now using the entered email and password?"
                )
                if create_now:
                    self.quick_register_from_login(email, password)
                    return

            messagebox.showerror("❌ Login Failed", error_msg)
            self.password_entry.delete(0, tk.END)

    def quick_register_from_login(self, email, password):
        """Create user directly from login when email is missing."""
        try:
            full_name = simpledialog.askstring("Create Account", "Enter your full name:")
            if not full_name or not full_name.strip():
                messagebox.showerror("Registration Error", "Name is required to create account")
                return

            email = (email or "").strip().lower()
            password = (password or "").strip()
            full_name = full_name.strip()

            print("\n🛠️ QUICK REGISTER FROM LOGIN")
            print(f"   Email: {email}")
            print(f"   Name: {full_name}")

            success, result = self.db.register_user(email, email, password, full_name)
            if not success:
                messagebox.showerror("Registration Error", str(result))
                return

            user_id = result
            self.session.create_session(user_id, full_name, email)
            messagebox.showinfo("✅ Account Created", "Account created successfully. You are now logged in.")
            self.result = True
            self.window.destroy()
        except Exception as e:
            print(f"❌ Quick register error: {e}")
            messagebox.showerror("Registration Error", f"Failed to create account: {e}")

    def ask_demo_onboarding_questions(self, user_id):
        """Ask onboarding questions for demo login and persist available answers."""
        messagebox.showinfo(
            "Demo Onboarding",
            "You are logging in with the demo account.\n"
            "Please answer the onboarding questions (same as registration)."
        )

        # Step 1 style: basic financial profile
        monthly_income = simpledialog.askfloat("Onboarding", "Monthly Income:", minvalue=0.0)
        income_source = simpledialog.askstring("Onboarding", "Income Source (e.g., Salary/Freelance):")
        average_expenses = simpledialog.askfloat("Onboarding", "Average Monthly Expenses:", minvalue=0.0)
        initial_balance = simpledialog.askfloat("Onboarding", "Initial Balance:", minvalue=0.0)
        savings_account = simpledialog.askfloat("Onboarding", "Savings Account Balance:", minvalue=0.0)
        wallet_balance = simpledialog.askfloat("Onboarding", "Wallet Balance:", minvalue=0.0)
        monthly_budget = simpledialog.askfloat("Onboarding", "Monthly Budget:", minvalue=0.0)

        # Step 2 style: currency and categories
        currency = simpledialog.askstring("Onboarding", "Preferred Currency Symbol (€, $, ₹, £, ¥):")
        selected_categories = simpledialog.askstring(
            "Onboarding",
            "Expense Categories (comma-separated, e.g., Food,Bills,Transport):"
        )

        # Step 3 style: savings goals
        goal1_name = simpledialog.askstring("Onboarding", "Savings Goal 1 Name:")
        goal1_amount = simpledialog.askfloat("Onboarding", "Savings Goal 1 Target Amount:", minvalue=0.0)
        goal2_name = simpledialog.askstring("Onboarding", "Savings Goal 2 Name:")
        goal2_amount = simpledialog.askfloat("Onboarding", "Savings Goal 2 Target Amount:", minvalue=0.0)

        print("\n📋 Demo onboarding answers captured")
        print(f"   income={monthly_income}, source={income_source}, avg_expenses={average_expenses}")
        print(f"   initial_balance={initial_balance}, savings={savings_account}, wallet={wallet_balance}")
        print(f"   budget={monthly_budget}, currency={currency}, categories={selected_categories}")

        # Persist what maps to current MySQL schema
        try:
            if initial_balance and initial_balance > 0:
                self.db.add_transaction(user_id, "Opening Balance", initial_balance, "income", "Demo onboarding")

            if monthly_income and monthly_income > 0:
                source = income_source.strip() if income_source else "Income"
                self.db.add_transaction(user_id, f"Income - {source}", monthly_income, "income", "Demo onboarding")

            if average_expenses and average_expenses > 0:
                self.db.add_transaction(user_id, "Planned Expenses", average_expenses, "expense", "Demo onboarding")

            if savings_account and savings_account > 0:
                self.db.add_transaction(user_id, "Savings Account", savings_account, "income", "Demo onboarding")

            if wallet_balance and wallet_balance > 0:
                self.db.add_transaction(user_id, "Wallet", wallet_balance, "income", "Demo onboarding")

            if monthly_budget and monthly_budget > 0:
                self.db.upsert_monthly_budget(user_id, monthly_budget, "General")

            if selected_categories:
                categories = [c.strip() for c in selected_categories.split(',') if c.strip()]
                if categories and monthly_budget and monthly_budget > 0:
                    per_cat_limit = float(monthly_budget) / len(categories)
                    for category in categories:
                        self.db.upsert_monthly_budget(user_id, per_cat_limit, category)

            if currency and currency.strip():
                self.db.update_currency(user_id, currency.strip())

            if goal1_name and goal1_amount and goal1_amount > 0:
                self.db.add_savings_goal(user_id, goal1_name.strip(), goal1_amount)

            if goal2_name and goal2_amount and goal2_amount > 0:
                self.db.add_savings_goal(user_id, goal2_name.strip(), goal2_amount)

            # Mark onboarding complete so it never repeats for demo account
            self.db.set_onboarding_completed(user_id, True)

            messagebox.showinfo("Onboarding Saved", "Demo onboarding answers saved successfully.")
        except Exception as e:
            print(f"❌ Error saving demo onboarding data: {e}")
            messagebox.showwarning("Onboarding Warning", f"Some answers could not be saved: {e}")
    
    def toggle_password_visibility(self):
        """Toggle password visibility with eye icon"""
        self.show_password = not self.show_password
        self.password_entry.config(show='' if self.show_password else '●')
        self.eye_btn.config(text='🔒' if self.show_password else '👁')
    
    def show_forgot_password(self):
        """Show forgot password dialog"""
        ForgotPasswordWindow(self.parent)
