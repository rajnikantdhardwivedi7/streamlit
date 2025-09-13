#!/usr/bin/env python3
"""
Basic test script to verify the AI Incident Triage Assistant structure
This script tests the core functionality without heavy ML dependencies
"""

import json
import os
import sys
from datetime import datetime

def test_project_structure():
    """Test that all required files and directories exist"""
    print("🔍 Testing project structure...")
    
    required_files = [
        'README.md',
        'requirements.txt',
        'Dockerfile',
        'docker-compose.yml',
        'run_app.py',
        'src/__init__.py',
        'src/log_parser.py',
        'src/incident_classifier.py',
        'src/knowledge_base.py',
        'src/similarity_search.py',
        'src/incident_triage_app.py',
        'dashboard/app.py',
        'data/sample_logs.json',
        'tests/__init__.py',
        'tests/test_log_parser.py',
        'tests/test_incident_classifier.py',
        'tests/test_knowledge_base.py',
        '.github/workflows/ci.yml',
        '.gitignore'
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    else:
        print("✅ All required files present")
        return True

def test_sample_data():
    """Test that sample data is valid JSON"""
    print("\n📊 Testing sample data...")
    
    try:
        with open('data/sample_logs.json', 'r') as f:
            data = json.load(f)
        
        if not isinstance(data, list):
            print("❌ Sample data should be a list")
            return False
        
        if len(data) == 0:
            print("❌ Sample data is empty")
            return False
        
        # Check structure of first item
        first_item = data[0]
        required_fields = ['timestamp', 'severity', 'message', 'source', 'category']
        
        for field in required_fields:
            if field not in first_item:
                print(f"❌ Missing field '{field}' in sample data")
                return False
        
        print(f"✅ Sample data valid with {len(data)} entries")
        return True
        
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in sample data: {e}")
        return False
    except Exception as e:
        print(f"❌ Error reading sample data: {e}")
        return False

def test_code_syntax():
    """Test that Python files have valid syntax"""
    print("\n🐍 Testing Python syntax...")
    
    python_files = [
        'src/log_parser.py',
        'src/incident_classifier.py',
        'src/knowledge_base.py',
        'src/similarity_search.py',
        'src/incident_triage_app.py',
        'dashboard/app.py',
        'run_app.py'
    ]
    
    syntax_errors = []
    
    for file_path in python_files:
        try:
            with open(file_path, 'r') as f:
                compile(f.read(), file_path, 'exec')
        except SyntaxError as e:
            syntax_errors.append(f"{file_path}: {e}")
        except Exception as e:
            syntax_errors.append(f"{file_path}: {e}")
    
    if syntax_errors:
        print("❌ Syntax errors found:")
        for error in syntax_errors:
            print(f"  - {error}")
        return False
    else:
        print("✅ All Python files have valid syntax")
        return True

def test_docker_config():
    """Test Docker configuration files"""
    print("\n🐳 Testing Docker configuration...")
    
    # Test Dockerfile
    try:
        with open('Dockerfile', 'r') as f:
            dockerfile_content = f.read()
        
        required_dockerfile_elements = [
            'FROM python:3.9-slim',
            'WORKDIR /app',
            'COPY requirements.txt',
            'RUN pip install',
            'EXPOSE 8501',
            'CMD ["streamlit"'
        ]
        
        for element in required_dockerfile_elements:
            if element not in dockerfile_content:
                print(f"❌ Missing element in Dockerfile: {element}")
                return False
        
        print("✅ Dockerfile configuration valid")
        
    except Exception as e:
        print(f"❌ Error reading Dockerfile: {e}")
        return False
    
    # Test docker-compose.yml
    try:
        with open('docker-compose.yml', 'r') as f:
            compose_content = f.read()
        
        required_compose_elements = [
            'version:',
            'services:',
            'ai-incident-triage:',
            'ports:',
            'volumes:'
        ]
        
        for element in required_compose_elements:
            if element not in compose_content:
                print(f"❌ Missing element in docker-compose.yml: {element}")
                return False
        
        print("✅ docker-compose.yml configuration valid")
        return True
        
    except Exception as e:
        print(f"❌ Error reading docker-compose.yml: {e}")
        return False

def test_github_actions():
    """Test GitHub Actions workflow"""
    print("\n🔄 Testing GitHub Actions workflow...")
    
    try:
        with open('.github/workflows/ci.yml', 'r') as f:
            workflow_content = f.read()
        
        required_workflow_elements = [
            'name:',
            'on:',
            'jobs:',
            'test:',
            'build:',
            'incident-analysis:'
        ]
        
        for element in required_workflow_elements:
            if element not in workflow_content:
                print(f"❌ Missing element in CI workflow: {element}")
                return False
        
        print("✅ GitHub Actions workflow valid")
        return True
        
    except Exception as e:
        print(f"❌ Error reading CI workflow: {e}")
        return False

def test_readme():
    """Test README content"""
    print("\n📖 Testing README content...")
    
    try:
        with open('README.md', 'r') as f:
            readme_content = f.read()
        
        required_readme_elements = [
            '# 🚨 AI Incident Triage Assistant',
            '## 🌟 Features',
            '## 🚀 Quick Start',
            '## 📁 Project Structure',
            '## 🔧 Usage',
            '## 🧪 Testing',
            '## 🐳 Docker Configuration',
            '## 🔄 CI/CD Pipeline',
            '## 👨‍💻 Portfolio',
            'https://rajnikantdhardwivedi-mu.vercel.app/#'
        ]
        
        for element in required_readme_elements:
            if element not in readme_content:
                print(f"❌ Missing element in README: {element}")
                return False
        
        print("✅ README content valid")
        return True
        
    except Exception as e:
        print(f"❌ Error reading README: {e}")
        return False

def main():
    """Run all tests"""
    print("🚨 AI Incident Triage Assistant - Basic Tests")
    print("=" * 60)
    
    tests = [
        test_project_structure,
        test_sample_data,
        test_code_syntax,
        test_docker_config,
        test_github_actions,
        test_readme
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The AI Incident Triage Assistant is ready.")
        print("\n🚀 Next steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run the app: python run_app.py")
        print("3. Start dashboard: streamlit run dashboard/app.py")
        print("4. Or use Docker: docker compose up")
        print("\n🔗 Portfolio: https://rajnikantdhardwivedi-mu.vercel.app/#")
        return 0
    else:
        print("❌ Some tests failed. Please check the issues above.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
