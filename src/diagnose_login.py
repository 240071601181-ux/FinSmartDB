"""
Diagnostic script to debug login authentication issues
"""

import sqlite3
import hashlib
from pathlib import Path

DB_FILE = Path(__file__).parent / "data" / "users.db"

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def diagnose():
    """Diagnose login issues"""
    try:
        connection = sqlite3.connect(str(DB_FILE))
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()
        
        # Get all users
        cursor.execute('SELECT id, full_name, email, password_hash FROM users')
        users = cursor.fetchall()
        
        print("\n" + "="*70)
        print("🔍 DATABASE DIAGNOSIS - User Authentication Check")
        print("="*70)
        
        if not users:
            print("⚠️  No users found in database!")
            return
        
        print(f"\n📊 Found {len(users)} user(s) in database:\n")
        
        for i, user in enumerate(users, 1):
            print(f"{i}. {user['full_name']}")
            print(f"   Email: {user['email']}")
            print(f"   Hash (first 20 chars): {user['password_hash'][:20]}...")
            print()
        
        # Test authentication with known credentials
        print("\n" + "="*70)
        print("🧪 AUTHENTICATION TEST")
        print("="*70)
        print("\nTo test your login, enter your credentials:")
        
        test_email = input("\n📧 Enter email: ").strip()
        test_password = input("🔐 Enter password: ")
        
        print(f"\n📝 Testing with:")
        print(f"   Email: '{test_email}'")
        print(f"   Password: {len(test_password)} characters")
        
        # Query user
        cursor.execute('SELECT * FROM users WHERE LOWER(email) = LOWER(?)', (test_email.strip(),))
        user = cursor.fetchone()
        
        if user is None:
            print(f"\n❌ User not found with email: {test_email}")
            print(f"\n✅ Available emails in database:")
            cursor.execute('SELECT email FROM users')
            for u in cursor.fetchall():
                print(f"   - {u[0]}")
        else:
            print(f"✅ User found: {user['full_name']}")
            
            # Hash entered password
            entered_hash = hash_password(test_password)
            db_hash = user['password_hash']
            
            print(f"\n🔐 Password Verification:")
            print(f"   Stored hash (first 20): {db_hash[:20]}...")
            print(f"   Entered hash (first 20): {entered_hash[:20]}...")
            
            if entered_hash == db_hash:
                print(f"\n✅ ✅ ✅ PASSWORD MATCHES - Login should work!")
            else:
                print(f"\n❌ ❌ ❌ PASSWORD DOES NOT MATCH")
                print(f"\n   Possible reasons:")
                print(f"   1. Password is incorrect")
                print(f"   2. Database password_hash is corrupted")
                print(f"   3. Password has extra spaces/whitespace")
                
                # Check for whitespace issues
                print(f"\n   Debug info:")
                print(f"   - Password length: {len(test_password)}")
                print(f"   - Password repr: {repr(test_password)}")
                print(f"   - Password (stripped) length: {len(test_password.strip())}")
                
                stripped_hash = hash_password(test_password.strip())
                print(f"   - Stripped hash match: {stripped_hash == db_hash}")
        
        connection.close()
        print("\n" + "="*70 + "\n")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    diagnose()
