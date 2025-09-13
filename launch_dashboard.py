#!/usr/bin/env python3
"""
Launch script for the AI DevOps Dashboard
"""

import subprocess
import sys
import os

def main():
    print("🚀 Launching AI DevOps Dashboard...")
    print("=" * 50)
    
    # Change to project directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Check if virtual environment exists
    if not os.path.exists('venv'):
        print("❌ Virtual environment not found. Please run setup first.")
        return 1
    
    # Activate virtual environment and run streamlit
    try:
        if sys.platform == "win32":
            # Windows
            subprocess.run([
                'venv\\Scripts\\python.exe', '-m', 'streamlit', 'run', 
                'dashboard/app.py', '--server.port=8501'
            ], check=True)
        else:
            # macOS/Linux
            subprocess.run([
                'venv/bin/python', '-m', 'streamlit', 'run', 
                'dashboard/app.py', '--server.port=8501'
            ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error launching dashboard: {e}")
        return 1
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped.")
        return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
