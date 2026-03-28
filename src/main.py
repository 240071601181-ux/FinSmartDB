"""
FinSmart Advisor - Main Entry Point (Tkinter)
Modern Financial Dashboard Application
"""

import sys
from pathlib import Path

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from app_launcher import AppLauncher


def main():
    """Launch FinSmart Advisor application"""
    print("\n" + "="*60)
    print("🚀 FinSmart Advisor - Main Entry Point")
    print("="*60 + "\n")
    
    try:
        # Create and run app launcher
        launcher = AppLauncher()
        launcher.root.mainloop()
    except Exception as e:
        print(f"❌ Error launching application: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()