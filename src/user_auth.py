import random
import smtplib
from email.mime.text import MIMEText
import sqlite3
import time
import os

# Database connection
from db_config import create_connection, init_database

def init_users_table():
    """Initialize the users table if it doesn't exist"""
    init_database()

def register_user(username, password, email):
    """Register a new user with plain text password"""
    connection = create_connection()
    if not connection:
        print("Database connection failed")
        return False
    
    try:
        cursor = connection.cursor()
        
        # Check if user already exists
        cursor.execute("SELECT username FROM users WHERE username = ? OR email = ?", 
                      (username, email))
        if cursor.fetchone():
            print("Username or email already exists")
            return False
        
        # Insert new user
        cursor.execute("INSERT INTO users (username, password, email) VALUES (?, ?, ?)", 
                       (username, password, email))
        connection.commit()
        print(f"User {username} registered successfully")
        return True
    except Exception as e:
        print(f"Error registering user: {e}")
        return False
    finally:
        cursor.close()
        connection.close()

def login_user(username, password):
    """Authenticate user login with plain text password"""
    connection = create_connection()
    if not connection:
        print("Database connection failed")
        return False
    
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", 
                       (username, password))
        user = cursor.fetchone()
        return user is not None
    except Exception as e:
        print(f"Error logging in: {e}")
        return False
    finally:
        cursor.close()
        connection.close()

def send_otp(email):
    """Send OTP via email (requires SMTP configuration)"""
    otp = random.randint(100000, 999999)
    msg = MIMEText(f"Your OTP is: {otp}")
    msg['Subject'] = 'Your OTP Code'
    msg['From'] = 'noreply@finsmartadvisor.com'
    msg['To'] = email

    try:
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login('your_email@gmail.com', 'your_password')  # Use environment variables for security
            server.send_message(msg)
    except Exception as e:
        print(f"Error sending OTP: {e}")
        return None

    return otp

def verify_otp(input_otp, actual_otp):
    """Verify OTP"""
    return input_otp == actual_otp

def forgot_password(username, email):
    """Handle forgot password request"""
    connection = create_connection()
    if not connection:
        print("Database connection failed")
        return None
    
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ? AND email = ?", 
                       (username, email))
        user = cursor.fetchone()
        if user:
            otp = send_otp(email)
            time.sleep(60)  # OTP expiry time
            return otp
        else:
            return None
    except Exception as e:
        print(f"Error in forgot password: {e}")
        return None
    finally:
        cursor.close()
        connection.close()

def update_password(username, email, new_password):
    """Update user password with plain text"""
    connection = create_connection()
    if not connection:
        print("Database connection failed")
        return False
    
    try:
        cursor = connection.cursor()
        cursor.execute("UPDATE users SET password = ? WHERE username = ? AND email = ?",
                      (new_password, username, email))
        connection.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Error updating password: {e}")
        return False
    finally:
        cursor.close()
        connection.close()