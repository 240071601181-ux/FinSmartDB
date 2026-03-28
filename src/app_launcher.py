"""
FinSmart App Launcher - Main Entry Point
Handles registration, login, and dashboard initialization
"""

import tkinter as tk
from tkinter import messagebox
from user_session import get_user_session
from database import get_db
from registration import RegistrationWindow
from login import LoginWindow
from dashboard_fixed import FinTechDashboard


class AppLauncher:
    """Main application launcher"""
    
    def __init__(self):
        """Initialize application launcher"""
        self.root = tk.Tk()
        self.root.title("FinSmart Advisor - Initializing...")
        self.root.geometry("800x600")
        self.root.withdraw()  # Hide while checking session
        
        self.session = get_user_session()
        self.db = get_db()  # MySQL Database Manager
        
        self.check_user_session()
    
    def check_user_session(self):
        """Check if user is already logged in"""
        if self.session.is_logged_in():
            print(f"✅ User already logged in: {self.session.get_current_user()['email']}")
            self.launch_dashboard()
        else:
            print("⚠️  No active session found")
            self.show_auth_menu()
    
    def show_auth_menu(self):
        """Show initial authentication menu"""
        self.root.deiconify()
        self.root.title("FinSmart Advisor - Welcome")
        self.root.geometry("500x300")
        self.root.config(bg='#f8fafb')
        
        # Clear any existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Header
        header = tk.Frame(self.root, bg='#1a3a52', height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="FinSmart Advisor", 
                font=("Segoe UI", 24, "bold"), fg='#ffffff', 
                bg='#1a3a52').pack(pady=15)
        
        tk.Label(header, text="Your Complete Financial Dashboard", 
                font=("Segoe UI", 11), fg='#a8c5dd', 
                bg='#1a3a52').pack()
        
        # Content
        content = tk.Frame(self.root, bg='#f8fafb')
        content.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)
        
        tk.Label(content, text="Welcome to FinSmart", 
                font=("Segoe UI", 16, "bold"), fg='#1a1a1a',
                bg='#f8fafb').pack(pady=(0, 20))
        
        tk.Label(content, text="Manage your finances with ease.\nTrack income, expenses, and achieve your savings goals.",
                font=("Segoe UI", 11), fg='#5a5a5a',
                bg='#f8fafb', justify=tk.CENTER).pack(pady=(0, 40))
        
        # Buttons
        btn_frame = tk.Frame(content, bg='#f8fafb')
        btn_frame.pack(fill=tk.X, pady=(20, 0))
        
        login_btn = tk.Button(btn_frame, text="Sign In", 
                            command=self.show_login,
                            font=("Segoe UI", 12, "bold"),
                            bg='#0066cc', fg='#ffffff',
                            relief=tk.FLAT, padx=40, pady=12,
                            activebackground='#0052a3', 
                            cursor='hand2')
        login_btn.pack(fill=tk.X, pady=(0, 10))
        
        register_btn = tk.Button(btn_frame, text="New User? Register Here", 
                               command=self.show_registration,
                               font=("Segoe UI", 12, "bold"),
                               bg='#00a86b', fg='#ffffff',
                               relief=tk.FLAT, padx=40, pady=12,
                               activebackground='#008450',
                               cursor='hand2')
        register_btn.pack(fill=tk.X)
    
    def show_login(self):
        """Show login window"""
        print("🔐 Showing login window...")
        login_window = LoginWindow(self.root)
        
        if login_window.result:
            print("✅ Login successful - launching dashboard")
            self.launch_dashboard()
        else:
            print("❌ Login cancelled")
            self.show_auth_menu()
    
    def show_registration(self):
        """Show registration window"""
        print("📋 Showing registration window...")
        reg_window = RegistrationWindow(self.root)
        
        if reg_window.result:
            print("✅ Registration successful - launching dashboard")
            self.launch_dashboard()
        else:
            print("❌ Registration cancelled")
            self.show_auth_menu()
    
    def launch_dashboard(self):
        """Launch the main dashboard with user's data"""
        try:
            user_id = self.session.get_current_user_id()
            user_data = self.session.get_current_user()
            
            if not user_id:
                messagebox.showerror("Error", "User session not found")
                self.show_auth_menu()
                return
            
            print(f"\n{'='*60}")
            print(f"🚀 Launching FinSmart Dashboard for {user_data['email']}")
            print(f"{'='*60}\n")
            
            # Hide auth window
            self.root.withdraw()
            
            # Create new window for dashboard
            dashboard_root = tk.Tk()
            dashboard = FinTechDashboard(dashboard_root, user_id=user_id)
            
            # Handle window close - return to auth menu
            def on_close():
                print("\n📴 Dashboard closed - session active")
                self.session.clear_session()
                dashboard_root.destroy()
                self.root.deiconify()
                self.show_auth_menu()
            
            dashboard_root.protocol("WM_DELETE_WINDOW", on_close)
            dashboard_root.mainloop()
            
        except Exception as e:
            print(f"❌ Dashboard launch error: {e}")
            messagebox.showerror("Dashboard Error", f"Failed to launch dashboard: {str(e)}")
            self.show_auth_menu()
    
    def run(self):
        """Run the application"""
        self.root.mainloop()


def main():
    """Main entry point"""
    print("\n" + "="*60)
    print("🚀 FinSmart Advisor - Application Starting")
    print("="*60 + "\n")
    
    try:
        app = AppLauncher()
        app.run()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        messagebox.showerror("Fatal Error", f"Application error: {str(e)}")


if __name__ == "__main__":
    main()
