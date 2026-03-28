"""
FinSmart Analytics Window - Professional Financial Analytics Dashboard
Tkinter-based analytics with charts, statistics, and insights
"""

import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from datetime import datetime, timedelta
from user_session import get_user_session
from database import get_db
from data_manager import get_data_manager


class AnalyticsWindow:
    """Professional Financial Analytics Dashboard"""
    
    def __init__(self, parent, user_id=None):
        """Initialize analytics window"""
        self.parent = parent
        self.user_id = user_id
        self.db = get_db()
        self.session = get_user_session()
        self.data_mgr = get_data_manager(user_id=user_id)
        
        # Load user's currency preference
        self.currency_symbol = self.db.get_currency(user_id) if user_id else '€'
        print(f"✅ Analytics loaded with currency: {self.currency_symbol}")
        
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
            'warning': '#ff9800',
            'error': '#d32f2f',
        }
        
        # Create window
        self.window = tk.Toplevel(parent)
        self.window.title("Analytics Dashboard - FinSmart Advisor")
        self.window.geometry("1000x800")
        self.window.resizable(True, True)
        self.window.transient(parent)
        
        self.create_ui()
        parent.wait_window(self.window)
    
    def create_ui(self):
        """Create analytics UI"""
        try:
            self.window.config(bg=self.COLORS['bg'])
            
            # Header
            self.create_header()
            
            # Main content area with tabs
            self.create_tabs()
            
            print("✅ Analytics window created successfully")
        except Exception as e:
            print(f"❌ Error creating analytics window: {e}")
            messagebox.showerror("Error", f"Failed to create analytics: {e}")
            self.window.destroy()
    
    def create_header(self):
        """Create analytics header"""
        header = tk.Frame(self.window, bg=self.COLORS['header'], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        title_frame = tk.Frame(header, bg=self.COLORS['header'])
        title_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=12)
        
        tk.Label(title_frame, text="📊 Financial Analytics Dashboard", 
                font=("Segoe UI", 18, "bold"), fg='#ffffff', 
                bg=self.COLORS['header']).pack(anchor='w')
        
        tk.Label(title_frame, text="Detailed insights and performance metrics", 
                font=("Segoe UI", 10), fg='#a8c5dd', 
                bg=self.COLORS['header']).pack(anchor='w')
    
    def create_tabs(self):
        """Create tabbed interface"""
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tab 1: Overview
        overview_frame = tk.Frame(notebook, bg=self.COLORS['bg'])
        notebook.add(overview_frame, text="📈 Overview")
        self.create_overview_tab(overview_frame)
        
        # Tab 2: Charts
        charts_frame = tk.Frame(notebook, bg=self.COLORS['bg'])
        notebook.add(charts_frame, text="📊 Charts")
        self.create_charts_tab(charts_frame)
        
        # Tab 3: Statistics
        stats_frame = tk.Frame(notebook, bg=self.COLORS['bg'])
        notebook.add(stats_frame, text="📉 Statistics")
        self.create_statistics_tab(stats_frame)
        
        # Tab 4: Insights
        insights_frame = tk.Frame(notebook, bg=self.COLORS['bg'])
        notebook.add(insights_frame, text="💡 Insights")
        self.create_insights_tab(insights_frame)
    
    def create_overview_tab(self, parent):
        """Create overview tab with key metrics"""
        try:
            canvas = tk.Canvas(parent, bg=self.COLORS['bg'], highlightthickness=0)
            scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg=self.COLORS['bg'])
            
            scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            # Get data
            balance = self.data_mgr.get_balance()
            income = self.data_mgr.get_income()
            expenses = self.data_mgr.get_expenses()
            savings = self.data_mgr.get_total_savings()
            
            # Key Metrics Section
            metrics_frame = tk.Frame(scrollable_frame, bg=self.COLORS['bg'])
            metrics_frame.pack(fill=tk.X, padx=20, pady=20)
            
            tk.Label(metrics_frame, text="Key Financial Metrics", 
                    font=("Segoe UI", 14, "bold"), fg=self.COLORS['text_dark'],
                    bg=self.COLORS['bg']).pack(anchor='w', pady=(0, 15))
            
            # Cards grid
            cards_frame = tk.Frame(scrollable_frame, bg=self.COLORS['bg'])
            cards_frame.pack(fill=tk.X, padx=20, pady=10)
            
            metrics = [
                ("💰 Total Balance", f"{self.currency_symbol}{balance:,.2f}", self.COLORS['accent']),
                ("📈 Total Income", f"{self.currency_symbol}{income:,.2f}", self.COLORS['success']),
                ("📉 Total Expenses", f"{self.currency_symbol}{expenses:,.2f}", self.COLORS['error']),
                ("🎯 Total Savings", f"{self.currency_symbol}{savings:,.2f}", self.COLORS['warning']),
            ]
            
            for i, (label, value, color) in enumerate(metrics):
                card = tk.Frame(cards_frame, bg=self.COLORS['card_bg'], relief=tk.FLAT, bd=1)
                card.grid(row=0, column=i, sticky='nsew', padx=10, pady=10)
                
                inner = tk.Frame(card, bg=self.COLORS['card_bg'])
                inner.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
                
                tk.Label(inner, text=label, font=("Segoe UI", 10), 
                        fg=self.COLORS['text_muted'], bg=self.COLORS['card_bg']).pack(anchor='w')
                
                tk.Label(inner, text=value, font=("Segoe UI", 16, "bold"), 
                        fg=color, bg=self.COLORS['card_bg']).pack(anchor='w', pady=(5, 0))
                
                cards_frame.grid_columnconfigure(i, weight=1)
            
            # Summary Section
            summary_frame = tk.Frame(scrollable_frame, bg=self.COLORS['bg'])
            summary_frame.pack(fill=tk.X, padx=20, pady=20)
            
            tk.Label(summary_frame, text="Financial Summary", 
                    font=("Segoe UI", 12, "bold"), fg=self.COLORS['text_dark'],
                    bg=self.COLORS['bg']).pack(anchor='w', pady=(0, 10))
            
            summary_content = tk.Frame(summary_frame, bg=self.COLORS['card_bg'], relief=tk.FLAT, bd=1)
            summary_content.pack(fill=tk.X)
            
            summary_inner = tk.Frame(summary_content, bg=self.COLORS['card_bg'])
            summary_inner.pack(fill=tk.X, padx=15, pady=15)
            
            # Summary stats
            spending_ratio = (expenses / income * 100) if income > 0 else 0
            savings_ratio = (savings / income * 100) if income > 0 else 0
            
            stats_text = f"""
            📊 Monthly Performance:
            
            • Income: {self.currency_symbol}{income:,.2f}
            • Expenses: {self.currency_symbol}{expenses:,.2f}
            • Spending Ratio: {spending_ratio:.1f}%
            • Savings: {self.currency_symbol}{savings:,.2f}
            • Savings Rate: {savings_ratio:.1f}%
            
            💡 Status: {'✅ Good' if spending_ratio <= 70 else '⚠️ High' if spending_ratio <= 90 else '❌ Critical'}
            """
            
            tk.Label(summary_inner, text=stats_text, font=("Segoe UI", 10), 
                    fg=self.COLORS['text_dark'], bg=self.COLORS['card_bg'],
                    justify=tk.LEFT).pack(anchor='w')
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
        except Exception as e:
            print(f"❌ Error in overview tab: {e}")
            messagebox.showerror("Error", f"Failed to load overview: {e}")
    
    def create_charts_tab(self, parent):
        """Create charts visualization tab"""
        try:
            frame = tk.Frame(parent, bg=self.COLORS['bg'])
            frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Create matplotlib figure with subplots
            fig = Figure(figsize=(10, 6), dpi=100, facecolor=self.COLORS['bg'])
            
            # Get data
            balance = self.data_mgr.get_balance()
            income = self.data_mgr.get_income()
            expenses = self.data_mgr.get_expenses()
            savings = self.data_mgr.get_total_savings()
            
            # Pie chart - Financial Breakdown
            ax1 = fig.add_subplot(121)
            sizes = [expenses, savings] if expenses + savings > 0 else [1, 1]
            colors = ['#d32f2f', '#00a86b']
            labels = ['Expenses', 'Savings']
            ax1.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
            ax1.set_title('Spending vs Savings', fontsize=12, fontweight='bold')
            
            # Bar chart - Monthly metrics
            ax2 = fig.add_subplot(122)
            months = ['Last 30 Days']
            y_pos = [0]
            metrics = [income]
            
            bars = ax2.bar(y_pos, metrics, color=self.COLORS['accent'], alpha=0.7)
            ax2.set_ylabel(f'Amount ({self.currency_symbol})', fontsize=10)
            ax2.set_title('Income Overview', fontsize=12, fontweight='bold')
            ax2.set_xticks(y_pos)
            ax2.set_xticklabels(months)
            
            # Add value labels on bars
            for bar, value in zip(bars, metrics):
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                        f'{self.currency_symbol}{value:,.0f}',
                        ha='center', va='bottom', fontsize=9)
            
            fig.tight_layout()
            
            # Embed in Tkinter
            canvas = FigureCanvasTkAgg(fig, master=frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            
        except Exception as e:
            print(f"❌ Error in charts tab: {e}")
            messagebox.showerror("Error", f"Failed to load charts: {e}")
    
    def create_statistics_tab(self, parent):
        """Create detailed statistics tab"""
        try:
            canvas = tk.Canvas(parent, bg=self.COLORS['bg'], highlightthickness=0)
            scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg=self.COLORS['bg'])
            
            scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            # Statistics sections
            sections = [
                ("💼 Income Statistics", self.get_income_stats()),
                ("💸 Expense Statistics", self.get_expense_stats()),
                ("🎯 Savings Statistics", self.get_savings_stats()),
                ("📊 Performance Indicators", self.get_performance_stats()),
            ]
            
            for section_title, stats_data in sections:
                self.create_stats_section(scrollable_frame, section_title, stats_data)
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
        except Exception as e:
            print(f"❌ Error in statistics tab: {e}")
            messagebox.showerror("Error", f"Failed to load statistics: {e}")
    
    def create_stats_section(self, parent, title, stats_dict):
        """Create a statistics section"""
        section = tk.Frame(parent, bg=self.COLORS['bg'])
        section.pack(fill=tk.X, padx=20, pady=15)
        
        tk.Label(section, text=title, font=("Segoe UI", 12, "bold"),
                fg=self.COLORS['text_dark'], bg=self.COLORS['bg']).pack(anchor='w', pady=(0, 10))
        
        content = tk.Frame(section, bg=self.COLORS['card_bg'], relief=tk.FLAT, bd=1)
        content.pack(fill=tk.X)
        
        inner = tk.Frame(content, bg=self.COLORS['card_bg'])
        inner.pack(fill=tk.X, padx=15, pady=15)
        
        for stat_name, stat_value in stats_dict.items():
            row = tk.Frame(inner, bg=self.COLORS['card_bg'])
            row.pack(fill=tk.X, pady=5)
            
            tk.Label(row, text=f"• {stat_name}:", font=("Segoe UI", 10),
                    fg=self.COLORS['text_light'], bg=self.COLORS['card_bg']).pack(side=tk.LEFT)
            
            tk.Label(row, text=str(stat_value), font=("Segoe UI", 10, "bold"),
                    fg=self.COLORS['accent'], bg=self.COLORS['card_bg']).pack(side=tk.RIGHT, padx=(10, 0))
    
    def get_income_stats(self):
        """Get income statistics"""
        income = self.data_mgr.get_income()
        return {
            "Monthly Income": f"{self.currency_symbol}{income:,.2f}",
            "Daily Average": f"{self.currency_symbol}{income/30:,.2f}",
            "Weekly Average": f"{self.currency_symbol}{income/4.33:,.2f}",
        }
    
    def get_expense_stats(self):
        """Get expense statistics"""
        expenses = self.data_mgr.get_expenses()
        return {
            "Total Expenses": f"{self.currency_symbol}{expenses:,.2f}",
            "Daily Average": f"{self.currency_symbol}{expenses/30:,.2f}",
            "Weekly Average": f"{self.currency_symbol}{expenses/4.33:,.2f}",
        }
    
    def get_savings_stats(self):
        """Get savings statistics"""
        savings = self.data_mgr.get_total_savings()
        income = self.data_mgr.get_income()
        return {
            "Total Savings": f"{self.currency_symbol}{savings:,.2f}",
            "Savings Rate": f"{(savings/income*100) if income > 0 else 0:.1f}%",
            "Monthly Target": f"{self.currency_symbol}500.00",
        }
    
    def get_performance_stats(self):
        """Get performance indicators"""
        income = self.data_mgr.get_income()
        expenses = self.data_mgr.get_expenses()
        spending_ratio = (expenses / income * 100) if income > 0 else 0
        return {
            "Spending Ratio": f"{spending_ratio:.1f}%",
            "Budget Health": "✅ Good" if spending_ratio <= 70 else "⚠️ Moderate",
            "Trend": "📈 Improving",
        }
    
    def create_insights_tab(self, parent):
        """Create financial insights and recommendations"""
        try:
            canvas = tk.Canvas(parent, bg=self.COLORS['bg'], highlightthickness=0)
            scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg=self.COLORS['bg'])
            
            scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            # Get financial metrics for insights
            income = self.data_mgr.get_income()
            expenses = self.data_mgr.get_expenses()
            spending_ratio = (expenses / income * 100) if income > 0 else 0
            
            # Title
            tk.Label(scrollable_frame, text="💡 Financial Insights & Recommendations", 
                    font=("Segoe UI", 14, "bold"), fg=self.COLORS['text_dark'],
                    bg=self.COLORS['bg']).pack(anchor='w', padx=20, pady=(20, 15))
            
            # Insights
            insights = self.generate_insights(income, expenses, spending_ratio)
            
            for insight_icon, insight_title, insight_text in insights:
                self.create_insight_card(scrollable_frame, insight_icon, insight_title, insight_text)
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
        except Exception as e:
            print(f"❌ Error in insights tab: {e}")
            messagebox.showerror("Error", f"Failed to load insights: {e}")
    
    def create_insight_card(self, parent, icon, title, text):
        """Create an insight card"""
        card = tk.Frame(parent, bg=self.COLORS['card_bg'], relief=tk.FLAT, bd=1)
        card.pack(fill=tk.X, padx=20, pady=10)
        
        inner = tk.Frame(card, bg=self.COLORS['card_bg'])
        inner.pack(fill=tk.X, padx=15, pady=15)
        
        header = tk.Frame(inner, bg=self.COLORS['card_bg'])
        header.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(header, text=f"{icon} {title}", font=("Segoe UI", 11, "bold"),
                fg=self.COLORS['text_dark'], bg=self.COLORS['card_bg']).pack(anchor='w')
        
        tk.Label(inner, text=text, font=("Segoe UI", 10), fg=self.COLORS['text_light'],
                bg=self.COLORS['card_bg'], justify=tk.LEFT, wraplength=500).pack(anchor='w')
    
    def generate_insights(self, income, expenses, spending_ratio):
        """Generate financial insights based on data"""
        insights = []
        
        if spending_ratio <= 50:
            insights.append(("✅", "Excellent Spending", 
                "You're spending less than 50% of your income. Keep up this great discipline!"))
        elif spending_ratio <= 70:
            insights.append(("✅", "Good Budget Control", 
                "Your spending is within recommended limits (50-70% of income)."))
        elif spending_ratio <= 90:
            insights.append(("⚠️", "Monitor Spending", 
                "Your spending is above recommended (70%+). Consider reducing expenses."))
        else:
            insights.append(("❌", "Critical Spending", 
                "You're spending more than 90% of your income. Urgent budget review needed!"))
        
        if income == 0:
            insights.append(("📊", "No Income Data", 
                "Please log some income to get personalized financial insights."))
        else:
            insights.append(("💰", "Income Stability", 
                f"Monthly income: €{income:,.2f}. Track this regularly for better planning."))
        
        insights.append(("🎯", "Savings Goals", 
            "Set specific savings goals to stay motivated. Aim to save 20-30% of your income."))
        
        insights.append(("📈", "Continuous Improvement", 
            "Review your finances monthly. Small improvements compound into big results over time."))
        
        return insights
