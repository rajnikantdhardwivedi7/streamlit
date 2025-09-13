#!/usr/bin/env python3
"""
Setup script for the AI DevOps Dashboard
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        if e.stdout:
            print(f"Output: {e.stdout}")
        if e.stderr:
            print(f"Error: {e.stderr}")
        return False

def main():
    print("🚀 Setting up AI DevOps Dashboard...")
    print("=" * 50)
    
    # Change to project directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Check if Python is available
    if not run_command("python3 --version", "Checking Python version"):
        print("❌ Python 3 is required but not found")
        return 1
    
    # Create virtual environment if it doesn't exist
    if not os.path.exists('venv'):
        if not run_command("python3 -m venv venv", "Creating virtual environment"):
            return 1
    else:
        print("✅ Virtual environment already exists")
    
    # Activate virtual environment and install dependencies
    if sys.platform == "win32":
        # Windows
        pip_cmd = "venv\\Scripts\\pip"
        python_cmd = "venv\\Scripts\\python"
    else:
        # macOS/Linux
        pip_cmd = "venv/bin/pip"
        python_cmd = "venv/bin/python"
    
    # Upgrade pip
    if not run_command(f"{pip_cmd} install --upgrade pip", "Upgrading pip"):
        return 1
    
    # Install core dependencies
    core_deps = [
        "streamlit>=1.28.0",
        "pandas>=2.0.0",
        "numpy>=1.24.0",
        "plotly>=5.15.0"
    ]
    
    for dep in core_deps:
        if not run_command(f"{pip_cmd} install {dep}", f"Installing {dep}"):
            print(f"⚠️  Warning: Failed to install {dep}, but continuing...")
    
    # Test streamlit installation
    if not run_command(f"{python_cmd} -c 'import streamlit; print(f\"Streamlit version: {streamlit.__version__}\")'", "Testing Streamlit installation"):
        return 1
    
    print("\n🎉 Setup completed successfully!")
    print("\n🚀 To launch the dashboard, run:")
    print("   python3 launch_dashboard.py")
    print("\n🌐 Or manually:")
    print("   source venv/bin/activate")
    print("   streamlit run dashboard/app.py")
    print("\n📱 Then open your browser to: http://localhost:8501")
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
