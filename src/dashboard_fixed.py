"""
FinSmart Advisor - Professional Corporate Dashboard Design
Enhanced with Modern UI, Hover Effects & Professional Styling
"""

import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from data_manager import get_data_manager
from datetime import datetime
from settings import SettingsWindow
from analytics import AnalyticsWindow
from database import get_db


class TransactionDialog:
    """Dialog for adding transactions"""
    
    def __init__(self, parent, currency_symbol='€'):
        self.currency_symbol = currency_symbol
        self.result = None
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Add Transaction")
        self.dialog.geometry("400x300")
        self.dialog.resizable(False, False)
        self.create_ui()
        self.dialog.transient(parent)
        self.dialog.grab_set()
        parent.wait_window(self.dialog)
    
    def create_ui(self):
        """Create transaction form"""
        frame = tk.Frame(self.dialog, bg="#ffffff", padx=20, pady=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(frame, text="Type", font=("Segoe UI", 10), bg="#ffffff").pack(anchor='w', pady=(0, 5))
        self.trans_type = ttk.Combobox(frame, values=["Income", "Expense"], state="readonly", width=30)
        self.trans_type.pack(fill=tk.X, pady=(0, 15))
        self.trans_type.current(1)
        
        tk.Label(frame, text="Category", font=("Segoe UI", 10), bg="#ffffff").pack(anchor='w', pady=(0, 5))
        self.category = tk.Entry(frame, font=("Segoe UI", 10), width=30)
        self.category.pack(fill=tk.X, pady=(0, 15))
        self.category.insert(0, "Food & Dining")
        
        tk.Label(frame, text=f"Amount ({self.currency_symbol})", font=("Segoe UI", 10), bg="#ffffff").pack(anchor='w', pady=(0, 5))
        self.amount = tk.Entry(frame, font=("Segoe UI", 10), width=30)
        self.amount.pack(fill=tk.X, pady=(0, 15))
        
        btn_frame = tk.Frame(frame, bg="#ffffff")
        btn_frame.pack(fill=tk.X, pady=(20, 0))
        
        tk.Button(btn_frame, text="Add", font=("Segoe UI", 10, "bold"), 
                 bg="#0066cc", fg="#fff", relief=tk.FLAT, padx=20, pady=8,
                 command=self.on_add).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(btn_frame, text="Cancel", font=("Segoe UI", 10), 
                 bg="#e0e0e0", fg="#000", relief=tk.FLAT, padx=20, pady=8,
                 command=self.dialog.destroy).pack(side=tk.LEFT)
    
    def on_add(self):
        """Handle add button"""
        try:
            trans_type = "income" if self.trans_type.get() == "Income" else "expense"
            category = self.category.get().strip()
            amount = float(self.amount.get())
            
            if not category or amount <= 0:
                messagebox.showwarning("Validation", "Please enter valid category and amount")
                return
            
            self.result = (trans_type, category, amount)
            self.dialog.destroy()
        except ValueError:
            messagebox.showerror("Error", "Invalid amount")


class FinTechDashboard:
    """Professional Corporate FinTech Dashboard"""
    
    COLORS = {
        'dark_header': '#1a3a52',
        'accent_primary': '#0066cc',
        'accent_secondary': '#00a86b',
        'white_bg': '#ffffff',
        'light_bg': '#f8fafb',
        'text_dark': '#1a1a1a',
        'text_light': '#5a5a5a',
        'text_muted': '#8a8a8a',
        'border_color': '#e0e0e0',
        'income': '#00a86b',
        'expense': '#d32f2f',
    }
    
    def __init__(self, root, user_id=None):
        self.root = root
        self.user_id = user_id
        self.data_manager = get_data_manager(user_id=user_id)
        self.db = get_db()
        
        # Load user's currency preference
        self.currency_symbol = self.db.get_currency(user_id) if user_id else '€'
        
        try:
            current_scaling = float(self.root.tk.call('tk', 'scaling'))
            print(f"✅ Native DPI scaling detected: {current_scaling}")
        except:
            print("✅ Using default DPI scaling")
        
        self.root.title("FinSmart Advisor - Dashboard")
        self.root.geometry("1400x900")
        self.root.resizable(True, True)
        self.root.config(bg=self.COLORS['light_bg'])
        
        print("✅ Professional Corporate Dashboard Loaded")
        self.create_ui()
    
    def create_ui(self):
        """Create dashboard UI"""
        self.create_header()
        
        main_frame = tk.Frame(self.root, bg=self.COLORS['light_bg'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        canvas = tk.Canvas(main_frame, bg=self.COLORS['light_bg'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.COLORS['light_bg'])
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        self.create_welcome_section(scrollable_frame)
        self.create_financial_cards_section(scrollable_frame)
        self.create_transactions_section(scrollable_frame)
        self.create_spending_chart(scrollable_frame)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def create_header(self):
        """Create professional header"""
        header = tk.Frame(self.root, bg=self.COLORS['dark_header'], height=100)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        container = tk.Frame(header, bg=self.COLORS['dark_header'])
        container.pack(fill=tk.BOTH, expand=True, padx=40, pady=25)
        
        left = tk.Frame(container, bg=self.COLORS['dark_header'])
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        tk.Label(left, text="FinSmart Advisor", font=("Segoe UI", 32, "bold"), 
                fg=self.COLORS['white_bg'], bg=self.COLORS['dark_header']).pack(anchor='w', pady=(0, 5))
        
        tk.Label(left, text="Financial Dashboard & Advisory", font=("Segoe UI", 11), 
                fg='#a8c5dd', bg=self.COLORS['dark_header']).pack(anchor='w')
        
        right = tk.Frame(container, bg=self.COLORS['dark_header'])
        right.pack(side=tk.RIGHT)
        
        # Analytics button
        analytics_btn = tk.Button(right, text="📊 Analytics", font=("Segoe UI", 10, "bold"),
                                 bg=self.COLORS['accent_primary'], fg='#ffffff',
                                 relief=tk.FLAT, padx=15, pady=8,
                                 command=self.open_analytics, cursor='hand2')
        analytics_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Analytics hover effects
        def on_analytics_enter(e):
            analytics_btn.config(bg='#0052a3')
        def on_analytics_leave(e):
            analytics_btn.config(bg=self.COLORS['accent_primary'])
        analytics_btn.bind("<Enter>", on_analytics_enter)
        analytics_btn.bind("<Leave>", on_analytics_leave)
        
        # Settings button
        settings_btn = tk.Button(right, text="⚙️ Settings", font=("Segoe UI", 10, "bold"),
                                bg=self.COLORS['accent_primary'], fg='#ffffff',
                                relief=tk.FLAT, padx=15, pady=8,
                                command=self.open_settings, cursor='hand2')
        settings_btn.pack(side=tk.LEFT, padx=(0, 15))
        
        # Settings hover effects
        def on_settings_enter(e):
            settings_btn.config(bg='#0052a3')
        def on_settings_leave(e):
            settings_btn.config(bg=self.COLORS['accent_primary'])
        settings_btn.bind("<Enter>", on_settings_enter)
        settings_btn.bind("<Leave>", on_settings_leave)
        
        date_str = datetime.now().strftime("%A, %B %d, %Y")
        tk.Label(right, text=date_str, font=("Segoe UI", 10), fg='#a8c5dd', 
                bg=self.COLORS['dark_header']).pack(side=tk.LEFT)
    
    def create_welcome_section(self, parent):
        """Create welcome section"""
        frame = tk.Frame(parent, bg=self.COLORS['light_bg'])
        frame.pack(fill=tk.X, padx=0, pady=(0, 30))
        
        container = tk.Frame(frame, bg=self.COLORS['light_bg'])
        container.pack(fill=tk.X, padx=40, pady=20)
        
        tk.Label(container, text="Overview", font=("Segoe UI", 18, "bold"),
                fg=self.COLORS['text_dark'], bg=self.COLORS['light_bg']).pack(anchor='w', pady=(0, 8))
        
        tk.Frame(container, bg=self.COLORS['border_color'], height=2).pack(fill=tk.X)
    
    def create_financial_cards_section(self, parent):
        """Create financial cards"""
        container = tk.Frame(parent, bg=self.COLORS['light_bg'])
        container.pack(fill=tk.X, padx=40, pady=(0, 40))
        
        balance = self.data_manager.get_balance()
        income = self.data_manager.get_income()
        expenses = self.data_manager.get_expenses()
        total_savings = self.data_manager.get_total_savings()
        
        print(f"📊 Financial Data:")
        print(f"   Balance: {self.currency_symbol}{balance:,.2f}")
        print(f"   Income: {self.currency_symbol}{income:,.2f}")
        print(f"   Expenses: {self.currency_symbol}{expenses:,.2f}")
        print(f"   Savings: {self.currency_symbol}{total_savings:,.2f}")
        
        cards_data = [
            ("Current Balance", balance, self.COLORS['accent_primary'], "#ffffff"),
            ("This Month Income", income, self.COLORS['income'], "#ffffff"),
            ("This Month Expenses", expenses, self.COLORS['expense'], "#ffffff"),
            ("Total Savings", total_savings, self.COLORS['accent_secondary'], "#ffffff"),
            ("Available Funds", balance, "#4a5568", "#ffffff"),
        ]
        
        cards_frame = tk.Frame(container, bg=self.COLORS['light_bg'])
        cards_frame.pack(fill=tk.X)
        
        for col in range(len(cards_data)):
            cards_frame.grid_columnconfigure(col, weight=1)
        
        for idx, (title, value, bg_color, value_color) in enumerate(cards_data):
            self.create_card(cards_frame, title, value, bg_color, value_color, idx)
    
    def create_card(self, parent, title, value, bg_color, value_color, col):
        """Create professional card with hover effect"""
        shadow_frame = tk.Frame(parent, bg=self.COLORS['light_bg'])
        shadow_frame.grid(row=0, column=col, sticky='nsew', padx=10, pady=12)
        
        card = tk.Frame(shadow_frame, bg=bg_color, relief=tk.FLAT)
        card.pack(fill=tk.BOTH, expand=True)
        
        inner = tk.Frame(card, bg=bg_color)
        inner.pack(fill=tk.BOTH, expand=True)
        
        title_label = tk.Label(inner, text=title, font=("Segoe UI", 11, "bold"), 
                              fg=value_color, bg=bg_color, anchor='w', justify=tk.LEFT, wraplength=150)
        title_label.pack(anchor='w', padx=20, pady=(20, 12))
        
        try:
            amount_float = float(value)
            formatted_value = f"{self.currency_symbol}{amount_float:,.0f}" if amount_float >= 1000 else f"{self.currency_symbol}{amount_float:.2f}"
        except:
            formatted_value = f"{self.currency_symbol}0.00"
        
        print(f"  Card [{title}]: {formatted_value}")
        
        value_label = tk.Label(inner, text=formatted_value, font=("Segoe UI", 24, "bold"),
                              fg=value_color, bg=bg_color, anchor='center', justify=tk.CENTER)
        value_label.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Hover effect
        def on_enter(e):
            light_color = self._lighten_color(bg_color)
            card.config(bg=light_color)
            inner.config(bg=light_color)
            title_label.config(bg=light_color)
            value_label.config(bg=light_color)
        
        def on_leave(e):
            card.config(bg=bg_color)
            inner.config(bg=bg_color)
            title_label.config(bg=bg_color)
            value_label.config(bg=bg_color)
        
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
        inner.bind("<Enter>", on_enter)
        inner.bind("<Leave>", on_leave)
        title_label.bind("<Enter>", on_enter)
        title_label.bind("<Leave>", on_leave)
        value_label.bind("<Enter>", on_enter)
        value_label.bind("<Leave>", on_leave)
    
    def _lighten_color(self, color):
        """Lighten color for hover effect"""
        try:
            color = color.lstrip('#')
            r = min(255, int(int(color[0:2], 16) * 1.12))
            g = min(255, int(int(color[2:4], 16) * 1.12))
            b = min(255, int(int(color[4:6], 16) * 1.12))
            return f"#{r:02x}{g:02x}{b:02x}"
        except:
            return color
    
    def create_transactions_section(self, parent):
        """Create transactions and actions section"""
        main_container = tk.Frame(parent, bg=self.COLORS['light_bg'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=40, pady=(0, 40))
        
        # Left - Transactions
        left_frame = tk.Frame(main_container, bg=self.COLORS['white_bg'])
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 20))
        
        trans_header_container = tk.Frame(left_frame, bg=self.COLORS['white_bg'])
        trans_header_container.pack(fill=tk.X, padx=24, pady=(24, 0))
        
        tk.Label(trans_header_container, text="Recent Transactions", font=("Segoe UI", 14, "bold"),
                fg=self.COLORS['text_dark'], bg=self.COLORS['white_bg']).pack(anchor='w', pady=(0, 12))
        
        tk.Frame(trans_header_container, bg=self.COLORS['border_color'], height=2).pack(fill=tk.X)
        
        transactions = self.data_manager.get_transactions(limit=5)
        
        if not transactions:
            tk.Label(left_frame, text="No transactions yet", font=("Segoe UI", 11),
                    fg=self.COLORS['text_muted'], bg=self.COLORS['white_bg']).pack(padx=20, pady=40)
        else:
            trans_container = tk.Frame(left_frame, bg=self.COLORS['white_bg'])
            trans_container.pack(fill=tk.BOTH, expand=True, padx=24, pady=15)
            for trans in transactions:
                self.create_transaction_item(trans_container, trans)
        
        # Right - Quick Actions
        right_frame = tk.Frame(main_container, bg=self.COLORS['white_bg'])
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(20, 0))
        
        action_header_container = tk.Frame(right_frame, bg=self.COLORS['white_bg'])
        action_header_container.pack(fill=tk.X, padx=24, pady=(24, 0))
        
        tk.Label(action_header_container, text="Quick Actions", font=("Segoe UI", 14, "bold"),
                fg=self.COLORS['text_dark'], bg=self.COLORS['white_bg']).pack(anchor='w', pady=(0, 12))
        
        tk.Frame(action_header_container, bg=self.COLORS['border_color'], height=2).pack(fill=tk.X)
        
        actions = [
            ("Add Transaction", self.on_add_transaction),
            ("Pay Bills", self.on_pay_bills),
            ("Send Money", self.on_send_money),
            ("Mobile Top-Up", self.on_mobile_topup),
        ]
        
        buttons_container = tk.Frame(right_frame, bg=self.COLORS['white_bg'])
        buttons_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=24)
        
        for idx, (action_text, cmd) in enumerate(actions):
            row, col = idx // 2, idx % 2
            self.create_action_button(buttons_container, action_text, cmd, row, col)
    
    def create_transaction_item(self, parent, transaction):
        """Create transaction item"""
        item_frame = tk.Frame(parent, bg=self.COLORS['white_bg'])
        item_frame.pack(fill=tk.X, pady=10)
        
        tk.Frame(item_frame, bg=self.COLORS['border_color'], height=1).pack(fill=tk.X, pady=(0, 10))
        
        content_frame = tk.Frame(item_frame, bg=self.COLORS['white_bg'])
        content_frame.pack(fill=tk.X)
        
        info_frame = tk.Frame(content_frame, bg=self.COLORS['white_bg'])
        info_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        icon = "📈" if transaction['type'] == 'income' else "📉"
        tk.Label(info_frame, text=icon, font=('Arial', 16), bg=self.COLORS['white_bg']).pack(side=tk.LEFT, padx=(0, 12))
        
        tk.Label(info_frame, text=transaction['category'], font=("Segoe UI", 11),
                fg=self.COLORS['text_dark'], bg=self.COLORS['white_bg']).pack(side=tk.LEFT)
        
        amount_float = float(transaction['amount'])
        sign = "+" if transaction['type'] == 'income' else "−"
        amount_text = f"{sign} {self.currency_symbol}{amount_float:.2f}"
        color = self.COLORS['income'] if transaction['type'] == 'income' else self.COLORS['expense']
        
        tk.Label(content_frame, text=amount_text, font=("Segoe UI", 11, "bold"),
                fg=color, bg=self.COLORS['white_bg'], anchor='e').pack(side=tk.RIGHT, padx=(12, 0))
    
    def create_action_button(self, parent, text, command, row, col):
        """Create professional action button"""
        btn_frame = tk.Frame(parent, bg=self.COLORS['white_bg'])
        btn_frame.grid(row=row, column=col, sticky='nesw', padx=8, pady=8)
        
        btn = tk.Button(btn_frame, text=text, font=("Segoe UI", 11, "bold"),
                       bg=self.COLORS['accent_primary'], fg=self.COLORS['white_bg'],
                       relief=tk.FLAT, bd=0, padx=20, pady=16,
                       activebackground='#0052a3', activeforeground=self.COLORS['white_bg'],
                       cursor='hand2', command=command)
        btn.pack(fill=tk.BOTH, expand=True)
        
        parent.grid_rowconfigure(row, weight=1)
        parent.grid_columnconfigure(col, weight=1)
        
        def on_enter(e):
            btn.config(bg='#0052a3')
        
        def on_leave(e):
            btn.config(bg=self.COLORS['accent_primary'])
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
    
    def create_spending_chart(self, parent):
        """Create spending chart"""
        chart_frame = tk.Frame(parent, bg=self.COLORS['white_bg'])
        chart_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=(0, 40))
        
        header_container = tk.Frame(chart_frame, bg=self.COLORS['white_bg'])
        header_container.pack(fill=tk.X, padx=24, pady=(24, 0))
        
        # Title and controls on same line
        title_row = tk.Frame(header_container, bg=self.COLORS['white_bg'])
        title_row.pack(fill=tk.X, pady=(0, 12))
        
        # Title on left
        tk.Label(title_row, text="Spending Overview", font=("Segoe UI", 14, "bold"),
                fg=self.COLORS['text_dark'], bg=self.COLORS['white_bg']).pack(side=tk.LEFT, anchor='w')
        
        # Controls on right (space-like buttons)
        controls_frame = tk.Frame(title_row, bg=self.COLORS['white_bg'])
        controls_frame.pack(side=tk.RIGHT)
        
        # View options button
        view_btn = tk.Button(controls_frame, text="📊 View Options", 
                            font=("Segoe UI", 9, "bold"),
                            bg='#f0f0f0', fg=self.COLORS['text_dark'],
                            relief=tk.FLAT, bd=1, padx=12, pady=6,
                            activebackground='#e0e0e0', activeforeground=self.COLORS['text_dark'],
                            cursor='hand2', command=self.on_graph_options)
        view_btn.pack(side=tk.LEFT, padx=(0, 8))
        
        # Settings button
        settings_btn = tk.Button(controls_frame, text="⚙️ Settings", 
                                font=("Segoe UI", 9, "bold"),
                                bg='#f0f0f0', fg=self.COLORS['text_dark'],
                                relief=tk.FLAT, bd=1, padx=12, pady=6,
                                activebackground='#e0e0e0', activeforeground=self.COLORS['text_dark'],
                                cursor='hand2', command=self.on_graph_settings)
        settings_btn.pack(side=tk.LEFT)
        
        # Add hover effects
        def view_on_enter(e):
            view_btn.config(bg='#e0e0e0')
        def view_on_leave(e):
            view_btn.config(bg='#f0f0f0')
        def settings_on_enter(e):
            settings_btn.config(bg='#e0e0e0')
        def settings_on_leave(e):
            settings_btn.config(bg='#f0f0f0')
        
        view_btn.bind("<Enter>", view_on_enter)
        view_btn.bind("<Leave>", view_on_leave)
        settings_btn.bind("<Enter>", settings_on_enter)
        settings_btn.bind("<Leave>", settings_on_leave)
        
        tk.Frame(header_container, bg=self.COLORS['border_color'], height=2).pack(fill=tk.X)
        
        tk.Label(header_container, text="Expenses by Date - Last 8 Days", font=("Segoe UI", 10),
                fg=self.COLORS['text_muted'], bg=self.COLORS['white_bg']).pack(anchor='w', pady=(12, 0))
        
        expenses_by_date = self.data_manager.get_expenses_by_date()
        print(f"📈 Chart data: {expenses_by_date}")
        
        fig = Figure(figsize=(12, 4), dpi=100, facecolor=self.COLORS['white_bg'])
        ax = fig.add_subplot(111)
        
        if expenses_by_date and any(expenses_by_date.values()):
            dates = sorted(expenses_by_date.keys())
            values = [expenses_by_date[d] for d in dates]
            
            print(f"  Dates: {dates}")
            print(f"  Values: {values}")
            
            ax.plot(range(len(dates)), values, marker='o', color=self.COLORS['accent_primary'],
                   linewidth=3, markersize=10, markerfacecolor=self.COLORS['white_bg'],
                   markeredgecolor=self.COLORS['accent_primary'], markeredgewidth=2)
            ax.fill_between(range(len(dates)), values, alpha=0.15, color=self.COLORS['accent_primary'])
            
            if values:
                min_val = min(values) * 0.8
                max_val = max(values) * 1.2
                if min_val == max_val:
                    max_val = max_val * 1.5 if max_val > 0 else 1
                ax.set_ylim(max(0, min_val), max_val)
            
            ax.set_xticks(range(len(dates)))
            ax.set_xticklabels(dates, fontfamily='Segoe UI', fontsize=10, rotation=45, ha='right')
            ax.set_ylabel(f'Amount ({self.currency_symbol})', fontfamily='Segoe UI', fontsize=11, fontweight='bold')
            
            ax.grid(True, alpha=0.2, linestyle='--', color=self.COLORS['border_color'], linewidth=1)
            ax.set_facecolor(self.COLORS['light_bg'])
            
            for spine in ax.spines.values():
                spine.set_color(self.COLORS['border_color'])
                spine.set_linewidth(1.5)
            
            ax.tick_params(colors=self.COLORS['text_light'], labelsize=10, width=1.5, length=6)
        else:
            ax.text(0.5, 0.5, 'No expense data available', ha='center', va='center',
                   transform=ax.transAxes, fontsize=13, color=self.COLORS['text_light'], fontfamily='Segoe UI')
            ax.set_xticks([])
            ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_visible(False)
        
        fig.tight_layout(pad=1.5)
        
        canvas_container = tk.Frame(chart_frame, bg=self.COLORS['white_bg'])
        canvas_container.pack(fill=tk.BOTH, expand=True, padx=24, pady=(8, 24))
        
        canvas = FigureCanvasTkAgg(fig, canvas_container)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def on_graph_options(self):
        """Handle graph view options"""
        messagebox.showinfo("📊 View Options", 
                          "View Options:\n\n"
                          "• Last 8 Days (Current)\n"
                          "• Last 30 Days\n"
                          "• This Month\n"
                          "• Last 3 Months\n\n"
                          "More options coming soon!")
    
    def on_graph_settings(self):
        """Handle graph settings"""
        messagebox.showinfo("⚙️ Graph Settings", 
                          "Graph Settings:\n\n"
                          "• Chart Type: Line Chart (Current)\n"
                          "• Bar Chart\n"
                          "• Area Chart\n"
                          "• Pie Chart\n\n"
                          "Color Theme: Professional Blue\n"
                          "Show Grid: Yes\n"
                          "Show Markers: Yes\n\n"
                          "Settings will be customizable soon!")
    
    def on_add_transaction(self):
        """Handle add transaction"""
        dialog = TransactionDialog(self.root, self.currency_symbol)
        if dialog.result:
            trans_type, category, amount = dialog.result
            self.data_manager.add_transaction(trans_type, category, amount)
            self.refresh_dashboard()
    
    def on_pay_bills(self):
        """Handle pay bills"""
        amount = simpledialog.askfloat("Pay Bills", f"Enter amount ({self.currency_symbol}):", minvalue=0.01)
        if amount:
            self.data_manager.add_transaction("expense", "Bills & Utilities", amount)
            messagebox.showinfo("Success", f"Bill paid: {self.currency_symbol}{amount:.2f}")
            self.refresh_dashboard()
    
    def on_send_money(self):
        """Handle send money"""
        amount = simpledialog.askfloat("Send Money", f"Enter amount ({self.currency_symbol}):", minvalue=0.01)
        if amount:
            self.data_manager.add_transaction("expense", "Transfer", amount)
            messagebox.showinfo("Success", f"Money sent: {self.currency_symbol}{amount:.2f}")
            self.refresh_dashboard()
    
    def on_mobile_topup(self):
        """Handle mobile top-up"""
        amount = simpledialog.askfloat("Mobile Top-Up", f"Enter amount ({self.currency_symbol}):", minvalue=0.01)
        if amount:
            self.data_manager.add_transaction("expense", "Mobile Top-Up", amount)
            messagebox.showinfo("Success", f"Top-up completed: {self.currency_symbol}{amount:.2f}")
            self.refresh_dashboard()
    
    def refresh_dashboard(self):
        """Refresh dashboard after transaction or settings change"""
        print("🔄 Refreshing dashboard...")
        
        # Reload currency preference in case it changed in settings
        self.currency_symbol = self.db.get_currency(self.user_id) if self.user_id else '€'
        print(f"   Currency reloaded: {self.currency_symbol}")
        
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Frame):
                widget.destroy()
        
        self.create_ui()
        print("✅ Dashboard refreshed with updated currency")
    
    def open_settings(self):
        """Open settings window with error handling"""
        try:
            print("🔧 Opening Settings window...")
            SettingsWindow(self.root, self.user_id)
            print("✅ Settings window closed, refreshing dashboard...")
            self.refresh_dashboard()
        except Exception as e:
            print(f"❌ Error opening settings: {e}")
            messagebox.showerror("Settings Error", 
                               f"Failed to open settings:\n{str(e)}")
    
    def open_analytics(self):
        """Open analytics window with error handling"""
        try:
            print("📊 Opening Analytics window...")
            AnalyticsWindow(self.root, self.user_id)
            print("✅ Analytics window closed")
        except Exception as e:
            print(f"❌ Error opening analytics: {e}")
            messagebox.showerror("Analytics Error", 
                               f"Failed to open analytics:\n{str(e)}")


def main():
    """Main entry point"""
    print("=" * 60)
    print("🚀 FinSmart Advisor - Professional Corporate Dashboard")
    print("=" * 60)
    
    root = tk.Tk()
    dashboard = FinTechDashboard(root)
    root.mainloop()


if __name__ == "__main__":
    main()
