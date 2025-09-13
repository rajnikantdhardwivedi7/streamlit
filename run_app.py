#!/usr/bin/env python3
"""
Main script to run the AI Incident Triage Assistant
"""

import sys
import os
import logging
from datetime import datetime

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from incident_triage_app import IncidentTriageApp

def setup_logging():
    """Set up logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/app.log'),
            logging.StreamHandler()
        ]
    )

def main():
    """Main application entry point"""
    print("🚨 AI Incident Triage Assistant")
    print("=" * 50)
    
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    
    # Set up logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        # Initialize the application
        print("Initializing AI Incident Triage Assistant...")
        app = IncidentTriageApp()
        
        # Initialize with sample data
        result = app.initialize()
        
        if result['status'] == 'success':
            print("✅ Application initialized successfully!")
            print(f"📊 Training accuracy: {result['training_accuracy']:.3f}")
            print(f"📈 Data points: {result['data_points']}")
            print(f"🏷️  Categories: {', '.join(result['categories'])}")
            
            # Test the application with sample logs
            print("\n🧪 Testing with sample logs...")
            test_logs = [
                {
                    'message': 'ModuleNotFoundError: No module named pandas',
                    'timestamp': datetime.now().isoformat(),
                    'source': 'pipeline'
                },
                {
                    'message': 'Connection timeout after 60 seconds',
                    'timestamp': datetime.now().isoformat(),
                    'source': 'api'
                }
            ]
            
            results = app.analyze_new_logs(test_logs)
            
            print("\n📋 Analysis Results:")
            for i, result in enumerate(results, 1):
                if 'error' not in result:
                    print(f"\nLog {i}:")
                    print(f"  Message: {result['original_log']['message']}")
                    print(f"  Predicted Category: {result['prediction']['predicted_category']}")
                    print(f"  Confidence: {result['prediction']['confidence']:.1%}")
                    print(f"  Recommended Action: {result['recommended_action']}")
                else:
                    print(f"\nLog {i}: Error - {result['error']}")
            
            # Get dashboard data
            dashboard_data = app.get_dashboard_data()
            print(f"\n📊 Dashboard Statistics:")
            print(f"  Total Incidents: {dashboard_data.get('total_incidents', 0)}")
            print(f"  Knowledge Base Solutions: {dashboard_data.get('kb_statistics', {}).get('total_solutions', 0)}")
            print(f"  Historical Cases: {dashboard_data.get('kb_statistics', {}).get('total_historical_cases', 0)}")
            
            print("\n🎉 Application is ready!")
            print("🌐 Start the dashboard with: streamlit run dashboard/app.py")
            print("🐳 Or use Docker: docker-compose up")
            print("🔗 Portfolio: https://rajnikantdhardwivedi-mu.vercel.app/#")
            
        else:
            print(f"❌ Failed to initialize application: {result.get('message', 'Unknown error')}")
            return 1
            
    except Exception as e:
        logger.error(f"Error running application: {e}")
        print(f"❌ Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
