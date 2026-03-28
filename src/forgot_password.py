"""
Forgot Password Dialog - Password Reset
Allows users to reset their password with email verification
"""

import tkinter as tk
from tkinter import messagebox
from user_database import get_user_db
import hashlib


class ForgotPasswordWindow:
    """Forgot password dialog for password reset"""
    
    def __init__(self, parent):
        """Initialize forgot password window"""
        self.parent = parent
        self.db = get_user_db()
        self.result = None
        
        self.window = tk.Toplevel(parent)
        self.window.title("Reset Password")
        self.window.geometry("500x550")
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
            'success': '#00a86b',
        }
        
        self.create_ui()
        
        parent.wait_window(self.window)
    
    def create_ui(self):
        """Create password reset UI"""
        self.window.config(bg=self.COLORS['bg'])
        
        # Header
        header = tk.Frame(self.window, bg=self.COLORS['header'], height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="Reset Password", 
                font=("Segoe UI", 20, "bold"), fg='#ffffff', 
                bg=self.COLORS['header']).pack(pady=15)
        
        tk.Label(header, text="Enter your email to reset password", 
                font=("Segoe UI", 10), fg='#a8c5dd', 
                bg=self.COLORS['header']).pack()
        
        # Scrollable form
        canvas = tk.Canvas(self.window, bg=self.COLORS['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(self.window, orient="vertical", command=canvas.yview)
        form_frame = tk.Frame(canvas, bg=self.COLORS['bg'])
        
        form_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=form_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Email field
        content = tk.Frame(form_frame, bg=self.COLORS['bg'])
        content.pack(fill=tk.X, padx=40, pady=20)
        
        tk.Label(content, text="Email Address", font=("Segoe UI", 10),
                fg=self.COLORS['text_dark'], bg=self.COLORS['bg']).pack(anchor='w', pady=(0, 5))
        
        self.email_entry = tk.Entry(content, font=("Segoe UI", 11),
                                   relief=tk.FLAT, bg='#ffffff', fg=self.COLORS['text_dark'],
                                   insertbackground=self.COLORS['accent'], width=40)
        self.email_entry.pack(fill=tk.X, ipady=10, pady=(0, 20))
        self.email_entry.config(borderwidth=1, highlightthickness=1, 
                               highlightcolor=self.COLORS['accent'], 
                               highlightbackground=self.COLORS['border'])
        
        # New password field
        tk.Label(content, text="New Password", font=("Segoe UI", 10),
                fg=self.COLORS['text_dark'], bg=self.COLORS['bg']).pack(anchor='w', pady=(0, 5))
        
        pwd_frame = tk.Frame(content, bg=self.COLORS['bg'])
        pwd_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.new_password_entry = tk.Entry(pwd_frame, font=("Segoe UI", 11), show='●',
                                          relief=tk.FLAT, bg='#ffffff', fg=self.COLORS['text_dark'],
                                          insertbackground=self.COLORS['accent'])
        self.new_password_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, ipady=10)
        self.new_password_entry.config(borderwidth=1, highlightthickness=1, 
                                      highlightcolor=self.COLORS['accent'], 
                                      highlightbackground=self.COLORS['border'])
        
        # Eye icon for new password
        self.show_pwd = False
        self.pwd_eye_btn = tk.Button(pwd_frame, text="👁", font=("Segoe UI", 10),
                                    bg=self.COLORS['bg'], relief=tk.FLAT, 
                                    command=self.toggle_new_password,
                                    cursor='hand2', padx=5)
        self.pwd_eye_btn.pack(side=tk.LEFT, padx=(5, 0))
        
        # Confirm password field
        tk.Label(content, text="Confirm Password", font=("Segoe UI", 10),
                fg=self.COLORS['text_dark'], bg=self.COLORS['bg']).pack(anchor='w', pady=(0, 5))
        
        confirm_frame = tk.Frame(content, bg=self.COLORS['bg'])
        confirm_frame.pack(fill=tk.X, pady=(0, 30))
        
        self.confirm_password_entry = tk.Entry(confirm_frame, font=("Segoe UI", 11), show='●',
                                              relief=tk.FLAT, bg='#ffffff', fg=self.COLORS['text_dark'],
                                              insertbackground=self.COLORS['accent'])
        self.confirm_password_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, ipady=10)
        self.confirm_password_entry.config(borderwidth=1, highlightthickness=1, 
                                          highlightcolor=self.COLORS['accent'], 
                                          highlightbackground=self.COLORS['border'])
        
        # Eye icon for confirm password
        self.show_confirm_pwd = False
        self.confirm_eye_btn = tk.Button(confirm_frame, text="👁", font=("Segoe UI", 10),
                                        bg=self.COLORS['bg'], relief=tk.FLAT, 
                                        command=self.toggle_confirm_password,
                                        cursor='hand2', padx=5)
        self.confirm_eye_btn.pack(side=tk.LEFT, padx=(5, 0))
        
        # Buttons frame
        btn_frame = tk.Frame(content, bg=self.COLORS['bg'])
        btn_frame.pack(fill=tk.X, pady=(20, 0))
        
        # Reset button
        reset_btn = tk.Button(btn_frame, text="Reset Password", 
                            command=self.reset_password,
                            font=("Segoe UI", 11, "bold"),
                            bg=self.COLORS['success'], fg='#ffffff',
                            relief=tk.FLAT, padx=30, pady=12,
                            activebackground='#008450', activeforeground='#ffffff',
                            cursor='hand2')
        reset_btn.pack(fill=tk.X, pady=(0, 10))
        
        # Cancel button
        cancel_btn = tk.Button(btn_frame, text="Back to Login", 
                            command=self.window.destroy,
                            font=("Segoe UI", 10),
                            bg='#e0e0e0', fg=self.COLORS['text_dark'],
                            relief=tk.FLAT, padx=30, pady=10,
                            activebackground='#d0d0d0',
                            cursor='hand2')
        cancel_btn.pack(fill=tk.X)
        
        # Message label
        self.message_label = tk.Label(content, text="", font=("Segoe UI", 9),
                                     fg=self.COLORS['error'], bg=self.COLORS['bg'])
        self.message_label.pack(anchor='w', pady=(10, 0))
    
    def toggle_new_password(self):
        """Toggle new password visibility"""
        self.show_pwd = not self.show_pwd
        self.new_password_entry.config(show='' if self.show_pwd else '●')
        self.pwd_eye_btn.config(text='🔒' if self.show_pwd else '👁')
    
    def toggle_confirm_password(self):
        """Toggle confirm password visibility"""
        self.show_confirm_pwd = not self.show_confirm_pwd
        self.confirm_password_entry.config(show='' if self.show_confirm_pwd else '●')
        self.confirm_eye_btn.config(text='🔒' if self.show_confirm_pwd else '👁')
    
    def reset_password(self):
        """Reset user password"""
        email = self.email_entry.get().strip()
        new_password = self.new_password_entry.get().strip()  # Strip whitespace from password
        confirm_password = self.confirm_password_entry.get().strip()  # Strip whitespace from password
        
        if not email or not new_password or not confirm_password:
            messagebox.showerror("Error", "Please fill in all fields")
            return
        
        if new_password != confirm_password:
            messagebox.showerror("Error", "Passwords do not match")
            return
        
        if len(new_password) < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters")
            return
        
        # Check if email exists
        is_email_valid = self.db.is_email_registered(email)
        
        if not is_email_valid:
            messagebox.showerror("Error", "Email not found in system")
            return
        
        # Reset password
        success = self.db.reset_password(email, new_password)
        
        if success:
            messagebox.showinfo("✅ Success", "Password reset successfully! Please login with your new password.")
            self.window.destroy()
        else:
            messagebox.showerror("❌ Error", "Failed to reset password. Please try again.")
