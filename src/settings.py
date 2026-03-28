"""
FinSmart Settings System - Complete Settings Window
Implements account, appearance, financial, notifications, goals, and data management
"""

import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import json
from datetime import datetime
from user_session import get_user_session
from database import get_db
from data_manager import get_data_manager


class SettingsWindow:
    """Complete settings window with multiple sections"""
    
    def __init__(self, parent, user_id=None):
        """Initialize settings window"""
        self.parent = parent
        self.user_id = user_id
        self.db = get_db()
        self.session = get_user_session()
        self.data_mgr = get_data_manager(user_id=user_id)
        
        # Load user's currency preference
        self.currency_symbol = self.db.get_currency(user_id) if user_id else '€'
        print(f"✅ Settings loaded with currency: {self.currency_symbol}")
        
        self.window = tk.Toplevel(parent)
        self.window.title("Settings - FinSmart Advisor")
        self.window.geometry("700x800")
        self.window.resizable(True, True)
        self.window.transient(parent)
        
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
        
        self.create_ui()
        parent.wait_window(self.window)
    
    def create_ui(self):
        """Create settings UI with tabs"""
        self.window.config(bg=self.COLORS['bg'])
        
        # Header
        header = tk.Frame(self.window, bg=self.COLORS['header'], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="⚙️ Settings", 
                font=("Segoe UI", 18, "bold"), fg='#ffffff', 
                bg=self.COLORS['header']).pack(pady=12)
        
        # Tab buttons
        tab_frame = tk.Frame(self.window, bg=self.COLORS['bg'])
        tab_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.tabs = {
            'account': ('👤 Account', self.create_account_tab),
            'financial': ('💰 Financial', self.create_financial_tab),
            'appearance': ('🎨 Appearance', self.create_appearance_tab),
            'notifications': ('🔔 Notifications', self.create_notifications_tab),
            'goals': ('🎯 Goals', self.create_goals_tab),
            'data': ('📊 Data', self.create_data_tab),
        }
        
        self.tab_buttons = {}
        self.current_tab = 'account'
        
        for tab_id, (tab_name, _) in self.tabs.items():
            btn = tk.Button(tab_frame, text=tab_name, 
                          font=("Segoe UI", 10, "bold"),
                          bg=self.COLORS['accent'] if tab_id == 'account' else '#e0e0e0',
                          fg='#ffffff' if tab_id == 'account' else self.COLORS['text_dark'],
                          relief=tk.FLAT, padx=12, pady=8,
                          command=lambda t=tab_id: self.switch_tab(t))
            btn.pack(side=tk.LEFT, padx=2)
            self.tab_buttons[tab_id] = btn
        
        # Content frame
        self.content_frame = tk.Frame(self.window, bg=self.COLORS['card_bg'])
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Load initial tab
        self.switch_tab('account')
    
    def switch_tab(self, tab_id):
        """Switch to a different tab"""
        # Clear content
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Update tab buttons
        for tid, btn in self.tab_buttons.items():
            if tid == tab_id:
                btn.config(bg=self.COLORS['accent'], fg='#ffffff')
            else:
                btn.config(bg='#e0e0e0', fg=self.COLORS['text_dark'])
        
        # Load new tab
        self.current_tab = tab_id
        tab_name, tab_func = self.tabs[tab_id]
        
        # Create scrollable content
        canvas = tk.Canvas(self.content_frame, bg=self.COLORS['card_bg'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.content_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.COLORS['card_bg'])
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        tab_func(scrollable_frame)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def create_section_label(self, parent, title):
        """Create section label and divider"""
        frame = tk.Frame(parent, bg=self.COLORS['card_bg'])
        frame.pack(fill=tk.X, padx=20, pady=(20, 10))
        
        tk.Label(frame, text=title, font=("Segoe UI", 12, "bold"),
                fg=self.COLORS['text_dark'], bg=self.COLORS['card_bg']).pack(anchor='w')
        
        tk.Frame(frame, bg=self.COLORS['border'], height=2).pack(fill=tk.X, pady=(8, 0))
    
    # ============ ACCOUNT TAB ============
    
    def create_account_tab(self, parent):
        """Account settings"""
        user = self.session.get_current_user()
        user_data = self.db.get_user(self.user_id)
        
        self.create_section_label(parent, "👤 Account Information")
        
        content = tk.Frame(parent, bg=self.COLORS['card_bg'])
        content.pack(fill=tk.X, padx=40, pady=15)
        
        # Current user info
        tk.Label(content, text=f"Name: {user['full_name']}", 
                font=("Segoe UI", 11), fg=self.COLORS['text_dark'],
                bg=self.COLORS['card_bg']).pack(anchor='w', pady=5)
        
        tk.Label(content, text=f"Email: {user['email']}", 
                font=("Segoe UI", 11), fg=self.COLORS['text_dark'],
                bg=self.COLORS['card_bg']).pack(anchor='w', pady=5)
        
        tk.Label(content, text=f"Joined: {user_data['created_at']}", 
                font=("Segoe UI", 9), fg=self.COLORS['text_muted'],
                bg=self.COLORS['card_bg']).pack(anchor='w', pady=5)
        
        # Change password section
        self.create_section_label(parent, "🔐 Security")
        
        sec_frame = tk.Frame(parent, bg=self.COLORS['card_bg'])
        sec_frame.pack(fill=tk.X, padx=40, pady=10)
        
        btn_frame = tk.Frame(sec_frame, bg=self.COLORS['card_bg'])
        btn_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(btn_frame, text="Change Password", 
                font=("Segoe UI", 10, "bold"),
                bg=self.COLORS['accent'], fg='#ffffff',
                relief=tk.FLAT, padx=15, pady=8,
                command=self.change_password).pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Logout", 
                font=("Segoe UI", 10, "bold"),
                bg=self.COLORS['error'], fg='#ffffff',
                relief=tk.FLAT, padx=15, pady=8,
                command=self.logout).pack(side=tk.LEFT, padx=5)
    
    def change_password(self):
        """Handle password change"""
        messagebox.showinfo("Change Password", 
                          "Password change feature coming soon!\n\n"
                          "You will be able to securely change your password here.")
    
    def logout(self):
        """Handle logout"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.session.clear_session()
            messagebox.showinfo("Logout Successful", "You have been logged out.")
            self.window.destroy()
            self.parent.destroy()
    
    # ============ FINANCIAL TAB ============
    
    def create_financial_tab(self, parent):
        """Financial settings"""
        self.create_section_label(parent, "💰 Financial Information")
        
        content = tk.Frame(parent, bg=self.COLORS['card_bg'])
        content.pack(fill=tk.X, padx=40, pady=15)
        
        profile = self.db.get_financial_profile(self.user_id)
        currency = self.db.get_currency(self.user_id)
        
        if profile:
            tk.Label(content, text=f"Monthly Income: {currency}{profile['monthly_income']:,.2f}", 
                    font=("Segoe UI", 11), fg=self.COLORS['text_dark'],
                    bg=self.COLORS['card_bg']).pack(anchor='w', pady=5)
            
            tk.Label(content, text=f"Income Source: {profile['income_source']}", 
                    font=("Segoe UI", 11), fg=self.COLORS['text_dark'],
                    bg=self.COLORS['card_bg']).pack(anchor='w', pady=5)
            
            tk.Label(content, text=f"Current Balance: {currency}{self.db.get_balance(self.user_id):,.2f}", 
                    font=("Segoe UI", 11), fg=self.COLORS['text_dark'],
                    bg=self.COLORS['card_bg']).pack(anchor='w', pady=5)
        
        self.create_section_label(parent, "🎯 Budget Settings")
        
        budget_frame = tk.Frame(parent, bg=self.COLORS['card_bg'])
        budget_frame.pack(fill=tk.X, padx=40, pady=15)
        
        user = self.db.get_user(self.user_id)
        current_budget = user.get('monthly_budget') if user else None
        
        tk.Label(budget_frame, text=f"Monthly Budget Limit ({currency})", 
                font=("Segoe UI", 10), fg=self.COLORS['text_dark'],
                bg=self.COLORS['card_bg']).pack(anchor='w', pady=(0, 5))
        
        self.budget_entry = tk.Entry(budget_frame, font=("Segoe UI", 10),
                                     relief=tk.FLAT, bg='#ffffff', width=30)
        self.budget_entry.pack(fill=tk.X, ipady=6)
        self.budget_entry.config(borderwidth=1, highlightthickness=1, 
                                highlightcolor=self.COLORS['accent'], 
                                highlightbackground=self.COLORS['border'])
        
        if current_budget:
            self.budget_entry.insert(0, str(current_budget))
        
        # Save button
        btn_frame = tk.Frame(budget_frame, bg=self.COLORS['card_bg'])
        btn_frame.pack(fill=tk.X, pady=(15, 0))
        
        tk.Button(btn_frame, text="Save Budget Settings", 
                font=("Segoe UI", 10, "bold"),
                bg=self.COLORS['success'], fg='#ffffff',
                relief=tk.FLAT, padx=15, pady=8,
                command=self.save_budget).pack(side=tk.LEFT)
        
        # Currency selection
        self.create_section_label(parent, "💱 Currency Preference")
        
        currency_frame = tk.Frame(parent, bg=self.COLORS['card_bg'])
        currency_frame.pack(fill=tk.X, padx=40, pady=15)
        
        tk.Label(currency_frame, text="Display Currency", 
                font=("Segoe UI", 10), fg=self.COLORS['text_dark'],
                bg=self.COLORS['card_bg']).pack(anchor='w', pady=(0, 5))
        
        from tkinter import ttk
        self.currency_combo = ttk.Combobox(currency_frame, 
                                          values=("€ (Euro)", "$ (USD)", "₹ (INR)", "£ (GBP)", "¥ (JPY)"),
                                          state="readonly", width=30)
        self.currency_combo.pack(fill=tk.X, ipady=6)
        
        # Load current currency
        current_currency = self.db.get_currency(self.user_id)
        currency_map = {'€': '€ (Euro)', '$': '$ (USD)', '₹': '₹ (INR)', '£': '£ (GBP)', '¥': '¥ (JPY)'}
        if current_currency in currency_map:
            self.currency_combo.set(currency_map[current_currency])
        
        # Save button
        curr_btn_frame = tk.Frame(currency_frame, bg=self.COLORS['card_bg'])
        curr_btn_frame.pack(fill=tk.X, pady=(15, 0))
        
        tk.Button(curr_btn_frame, text="Save Currency", 
                font=("Segoe UI", 10, "bold"),
                bg=self.COLORS['accent'], fg='#ffffff',
                relief=tk.FLAT, padx=15, pady=8,
                command=self.save_currency).pack(side=tk.LEFT)
    
    def save_budget(self):
        """Save budget settings"""
        try:
            budget = float(self.budget_entry.get()) if self.budget_entry.get() else None
            if budget is not None and budget <= 0:
                messagebox.showerror("Invalid", "Budget must be greater than 0")
                return
            
            self.db.update_user_settings(self.user_id, monthly_budget=budget)
            messagebox.showinfo("Success", "Budget settings saved successfully!")
        except ValueError:
            messagebox.showerror("Invalid", "Please enter a valid number")
    
    def save_currency(self):
        """Save currency preference"""
        try:
            currency_str = self.currency_combo.get()
            currency_symbol = currency_str.split()[0]
            self.db.update_currency(self.user_id, currency_symbol)
            self.currency_symbol = currency_symbol  # Update local currency
            messagebox.showinfo("✅ Success", f"Currency changed to {currency_symbol}\n\nDashboard will update automatically.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save currency: {str(e)}")
    
    # ============ APPEARANCE TAB ============
    
    def create_appearance_tab(self, parent):
        """Appearance settings"""
        self.create_section_label(parent, "🎨 Theme Settings")
        
        content = tk.Frame(parent, bg=self.COLORS['card_bg'])
        content.pack(fill=tk.X, padx=40, pady=15)
        
        tk.Label(content, text="Current Theme: Professional Blue (Light)", 
                font=("Segoe UI", 11), fg=self.COLORS['text_dark'],
                bg=self.COLORS['card_bg']).pack(anchor='w', pady=10)
        
        tk.Label(content, text="Available Themes:", 
                font=("Segoe UI", 10, "bold"), fg=self.COLORS['text_dark'],
                bg=self.COLORS['card_bg']).pack(anchor='w', pady=(10, 5))
        
        themes = ["Professional Blue (Light)", "Dark Mode", "High Contrast", "Forest Green", "Ocean Blue"]
        for theme in themes:
            tk.Label(content, text=f"  • {theme}", 
                    font=("Segoe UI", 10), fg=self.COLORS['text_light'],
                    bg=self.COLORS['card_bg']).pack(anchor='w', pady=2)
        
        self.create_section_label(parent, "📏 Font Size")
        
        size_frame = tk.Frame(parent, bg=self.COLORS['card_bg'])
        size_frame.pack(fill=tk.X, padx=40, pady=15)
        
        tk.Label(size_frame, text="Font Size: Normal", 
                font=("Segoe UI", 10), fg=self.COLORS['text_dark'],
                bg=self.COLORS['card_bg']).pack(anchor='w', pady=5)
        
        size_options = ["Small", "Normal", "Large", "Extra Large"]
        size_combo = ttk.Combobox(size_frame, values=size_options, state="readonly", width=25)
        size_combo.pack(fill=tk.X, pady=(5, 10))
        size_combo.current(1)
        
        tk.Button(size_frame, text="Theme & Appearance Features Coming Soon!", 
                font=("Segoe UI", 9),
                bg='#f0f0f0', fg=self.COLORS['text_light'],
                relief=tk.FLAT, padx=15, pady=8).pack(side=tk.LEFT, pady=(10, 0))
    
    # ============ NOTIFICATIONS TAB ============
    
    def create_notifications_tab(self, parent):
        """Notification settings"""
        self.create_section_label(parent, "🔔 Notification Preferences")
        
        content = tk.Frame(parent, bg=self.COLORS['card_bg'])
        content.pack(fill=tk.X, padx=40, pady=15)
        
        user = self.db.get_user(self.user_id)
        notif_enabled = user.get('notifications_enabled', 1) if user else 1
        
        self.notif_var = tk.BooleanVar(value=bool(notif_enabled))
        
        tk.Checkbutton(content, text="Enable All Notifications", variable=self.notif_var,
                      font=("Segoe UI", 11), bg=self.COLORS['card_bg'],
                      fg=self.COLORS['text_dark'], activebackground=self.COLORS['card_bg'],
                      selectcolor='#ffffff').pack(anchor='w', pady=10)
        
        self.create_section_label(parent, "📬 Notification Types")
        
        notif_frame = tk.Frame(parent, bg=self.COLORS['card_bg'])
        notif_frame.pack(fill=tk.X, padx=40, pady=15)
        
        notification_types = [
            ("Budget Alerts", "Alert when spending exceeds budget"),
            ("Transaction Reminders", "Remind about upcoming bills"),
            ("Goal Milestones", "Notify when savings goals are reached"),
            ("Weekly Summary", "Send weekly financial summary"),
        ]
        
        self.notif_checks = {}
        for notif_id, (title, desc) in enumerate(notification_types):
            var = tk.BooleanVar(value=True)
            frame = tk.Frame(notif_frame, bg=self.COLORS['card_bg'])
            frame.pack(fill=tk.X, pady=8)
            
            tk.Checkbutton(frame, text=title, variable=var,
                          font=("Segoe UI", 10), bg=self.COLORS['card_bg'],
                          fg=self.COLORS['text_dark'], activebackground=self.COLORS['card_bg'],
                          selectcolor='#ffffff').pack(anchor='w', side=tk.LEFT)
            
            tk.Label(frame, text=desc, font=("Segoe UI", 9), 
                    fg=self.COLORS['text_muted'], bg=self.COLORS['card_bg']).pack(anchor='w', side=tk.LEFT, padx=20)
            
            self.notif_checks[notif_id] = var
        
        # Save button
        btn_frame = tk.Frame(notif_frame, bg=self.COLORS['card_bg'])
        btn_frame.pack(fill=tk.X, pady=(15, 0))
        
        tk.Button(btn_frame, text="Save Notification Settings", 
                font=("Segoe UI", 10, "bold"),
                bg=self.COLORS['success'], fg='#ffffff',
                relief=tk.FLAT, padx=15, pady=8,
                command=self.save_notifications).pack(side=tk.LEFT)
    
    def save_notifications(self):
        """Save notification settings"""
        self.db.update_user_settings(self.user_id, notifications=self.notif_var.get())
        messagebox.showinfo("Success", "Notification settings saved!")
    
    # ============ GOALS TAB ============
    
    def create_goals_tab(self, parent):
        """Goals management"""
        self.create_section_label(parent, "🎯 Your Savings Goals")
        
        content = tk.Frame(parent, bg=self.COLORS['card_bg'])
        content.pack(fill=tk.BOTH, expand=True, padx=40, pady=15)
        
        # Get goals
        goals = self.db.get_savings_goals(self.user_id)
        
        if goals:
            for goal in goals:
                goal_frame = tk.Frame(content, bg='#f5f5f5', relief=tk.FLAT, bd=1)
                goal_frame.pack(fill=tk.X, pady=8)
                
                inner_frame = tk.Frame(goal_frame, bg='#f5f5f5')
                inner_frame.pack(fill=tk.X, padx=12, pady=10)
                
                progress_pct = (goal['saved_amount'] / goal['target_amount'] * 100) if goal['target_amount'] > 0 else 0
                
                tk.Label(inner_frame, text=goal['goal_name'], 
                        font=("Segoe UI", 11, "bold"), fg=self.COLORS['text_dark'],
                        bg='#f5f5f5').pack(anchor='w')
                
                tk.Label(inner_frame, text=f"{self.currency_symbol}{goal['saved_amount']:,.2f} / {self.currency_symbol}{goal['target_amount']:,.2f} ({progress_pct:.0f}%)", 
                        font=("Segoe UI", 10), fg=self.COLORS['text_light'],
                        bg='#f5f5f5').pack(anchor='w', pady=(2, 5))
                
                # Progress bar
                progress_frame = tk.Frame(inner_frame, bg=self.COLORS['border'], height=8)
                progress_frame.pack(fill=tk.X)
                
                if progress_pct > 0:
                    tk.Frame(progress_frame, bg=self.COLORS['success'], 
                            width=int(230 * progress_pct / 100), height=8).pack(side=tk.LEFT)
        else:
            tk.Label(content, text="No savings goals yet. Create one to start tracking!", 
                    font=("Segoe UI", 11), fg=self.COLORS['text_muted'],
                    bg=self.COLORS['card_bg']).pack(pady=20)
        
        # Add goal button
        btn_frame = tk.Frame(parent, bg=self.COLORS['card_bg'])
        btn_frame.pack(fill=tk.X, padx=40, pady=(0, 15))
        
        tk.Button(btn_frame, text="➕ Add New Goal", 
                font=("Segoe UI", 10, "bold"),
                bg=self.COLORS['success'], fg='#ffffff',
                relief=tk.FLAT, padx=15, pady=8,
                command=self.add_goal).pack(side=tk.LEFT)
    
    def add_goal(self):
        """Add new savings goal"""
        messagebox.showinfo("Add Goal", 
                          "Add goal feature coming soon!\n\n"
                          "You will be able to create and track new savings goals here.")
    
    # ============ DATA TAB ============
    
    def create_data_tab(self, parent):
        """Data management"""
        self.create_section_label(parent, "💾 Data Management")
        
        content = tk.Frame(parent, bg=self.COLORS['card_bg'])
        content.pack(fill=tk.X, padx=40, pady=15)
        
        tk.Label(content, text="Actions:", 
                font=("Segoe UI", 11, "bold"), fg=self.COLORS['text_dark'],
                bg=self.COLORS['card_bg']).pack(anchor='w', pady=(0, 10))
        
        btn_frame = tk.Frame(content, bg=self.COLORS['card_bg'])
        btn_frame.pack(fill=tk.X)
        
        # Export button
        tk.Button(btn_frame, text="📥 Export Data (JSON)", 
                font=("Segoe UI", 10, "bold"),
                bg='#2196F3', fg='#ffffff',
                relief=tk.FLAT, padx=12, pady=8,
                command=self.export_data).pack(side=tk.LEFT, padx=5, pady=5)
        
        # Backup button
        tk.Button(btn_frame, text="💾 Create Backup", 
                font=("Segoe UI", 10, "bold"),
                bg='#FF9800', fg='#ffffff',
                relief=tk.FLAT, padx=12, pady=8,
                command=self.create_backup).pack(side=tk.LEFT, padx=5, pady=5)
        
        self.create_section_label(parent, "⚠️ Danger Zone")
        
        danger_frame = tk.Frame(parent, bg=self.COLORS['card_bg'])
        danger_frame.pack(fill=tk.X, padx=40, pady=15)
        
        tk.Button(danger_frame, text="🗑️ Reset All Data", 
                font=("Segoe UI", 10, "bold"),
                bg=self.COLORS['error'], fg='#ffffff',
                relief=tk.FLAT, padx=15, pady=8,
                command=self.reset_data).pack(side=tk.LEFT)
        
        tk.Label(danger_frame, text="(This action cannot be undone!)", 
                font=("Segoe UI", 9), fg=self.COLORS['error'],
                bg=self.COLORS['card_bg']).pack(side=tk.LEFT, padx=10)
    
    def export_data(self):
        """Export user data to JSON"""
        messagebox.showinfo("Export Data", 
                          "Export feature coming soon!\n\n"
                          "You will be able to download your financial data as JSON.")
    
    def create_backup(self):
        """Create data backup"""
        messagebox.showinfo("Create Backup", 
                          "Backup feature coming soon!\n\n"
                          "Your data will be automatically backed up.")
    
    def reset_data(self):
        """Reset all user data"""
        if messagebox.askyesno("Reset Data", 
                              "Are you sure? This will delete ALL your financial data!\n\n"
                              "This action cannot be undone."):
            messagebox.showinfo("Data Reset", 
                              "Data reset feature coming soon!\n\n"
                              "You will be able to safely reset your account.")
