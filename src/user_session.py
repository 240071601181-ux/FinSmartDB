"""
User Session Manager
Tracks currently logged-in user and session state
"""

import json
from pathlib import Path


class UserSession:
    """Manages current user session state"""
    
    SESSION_FILE = Path(__file__).parent / "data" / "session.json"
    
    def __init__(self):
        """Initialize session manager"""
        self.current_user = None
        self.SESSION_FILE.parent.mkdir(parents=True, exist_ok=True)
        self.load_session()
    
    def create_session(self, user_id, full_name, email, currency='€'):
        """Create a new session for logged-in user"""
        self.current_user = {
            'id': user_id,
            'full_name': full_name,
            'email': email,
            'currency': currency
        }
        self.save_session()
        print(f"✅ Session created for {email}")
        return True
    
    def get_current_user(self):
        """Get current user data"""
        return self.current_user
    
    def get_current_user_id(self):
        """Get current user ID"""
        return self.current_user['id'] if self.current_user else None
    
    def is_logged_in(self):
        """Check if user is logged in"""
        return self.current_user is not None
    
    def save_session(self):
        """Save session to file"""
        try:
            self.SESSION_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(self.SESSION_FILE, 'w') as f:
                json.dump(self.current_user, f, indent=2)
            print(f"✅ Session saved")
            return True
        except Exception as e:
            print(f"❌ Error saving session: {e}")
            return False
    
    def load_session(self):
        """Load session from file"""
        try:
            if self.SESSION_FILE.exists():
                with open(self.SESSION_FILE, 'r') as f:
                    self.current_user = json.load(f)
                print(f"✅ Session loaded: {self.current_user.get('email', 'Unknown')}")
                return True
        except Exception as e:
            print(f"⚠️  Could not load session: {e}")
        
        self.current_user = None
        return False
    
    def clear_session(self):
        """Clear current session"""
        self.current_user = None
        try:
            if self.SESSION_FILE.exists():
                self.SESSION_FILE.unlink()
            print(f"✅ Session cleared")
            return True
        except Exception as e:
            print(f"❌ Error clearing session: {e}")
            return False


# Global session instance
_session_instance = None


def get_user_session():
    """Get or create global session instance"""
    global _session_instance
    if _session_instance is None:
        _session_instance = UserSession()
    return _session_instance
