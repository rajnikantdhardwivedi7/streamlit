"""
Simple Streamlit Dashboard for AI Incident Triage Assistant
A minimal version to test the app functionality
"""

import streamlit as st
import json
import pandas as pd
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="AI Incident Triage Assistant",
    page_icon="🚨",
    layout="wide"
)

# Header
st.title("🚨 AI Incident Triage Assistant")
st.markdown("**Portfolio:** [https://rajnikantdhardwivedi-mu.vercel.app/#](https://rajnikantdhardwivedi-mu.vercel.app/#)")

# Sidebar
st.sidebar.header("🔧 Controls")
page = st.sidebar.selectbox(
    "Navigate to:",
    ["Dashboard", "Live Analysis", "Sample Data"]
)

if page == "Dashboard":
    st.header("📈 Incident Overview")
    
    # Sample metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Errors", "15")
    
    with col2:
        st.metric("Critical Issues", "3")
    
    with col3:
        st.metric("Success Rate", "85%")
    
    with col4:
        st.metric("Solutions", "25")
    
    # Sample chart
    st.subheader("Error Categories")
    categories = ['Dependency Error', 'Timeout', 'Syntax Bug', 'Config Issue', 'Infra Failure']
    values = [5, 4, 3, 2, 1]
    
    chart_data = pd.DataFrame({
        'Category': categories,
        'Count': values
    })
    
    st.bar_chart(chart_data.set_index('Category'))

elif page == "Live Analysis":
    st.header("🔍 Live Log Analysis")
    
    # Input method
    analysis_method = st.radio(
        "Choose input method:",
        ["Single Log Entry", "Sample Analysis"]
    )
    
    if analysis_method == "Single Log Entry":
        log_message = st.text_area(
            "Enter your log message:",
            placeholder="ERROR: ModuleNotFoundError: No module named 'requests'",
            height=100
        )
        
        if st.button("Analyze Log", type="primary"):
            if log_message.strip():
                # Simple analysis logic
                if "ModuleNotFoundError" in log_message or "import" in log_message.lower():
                    category = "Dependency Error"
                    confidence = 0.95
                    solution = "Install the missing package using pip install <package_name>"
                elif "timeout" in log_message.lower():
                    category = "Timeout"
                    confidence = 0.88
                    solution = "Increase timeout settings or check network connectivity"
                elif "syntax" in log_message.lower() or "SyntaxError" in log_message:
                    category = "Syntax Bug"
                    confidence = 0.92
                    solution = "Check code syntax and indentation"
                elif "config" in log_message.lower() or "ConfigurationError" in log_message:
                    category = "Config Issue"
                    confidence = 0.85
                    solution = "Check configuration files and environment variables"
                elif "infra" in log_message.lower() or "infrastructure" in log_message.lower():
                    category = "Infra Failure"
                    confidence = 0.90
                    solution = "Check infrastructure health and restart services"
                else:
                    category = "Unknown"
                    confidence = 0.50
                    solution = "Manual review recommended"
                
                # Display results
                st.success(f"✅ Analysis Complete!")
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Predicted Category", category)
                with col2:
                    st.metric("Confidence", f"{confidence:.1%}")
                
                st.info(f"💡 **Recommended Solution:** {solution}")
                
                # Similar incidents
                st.subheader("🔍 Similar Historical Incidents")
                similar_incidents = [
                    {"message": "ModuleNotFoundError: No module named 'pandas'", "similarity": "95%"},
                    {"message": "ImportError: cannot import name 'DataFrame'", "similarity": "87%"},
                    {"message": "PackageNotFoundError: 'tensorflow' not found", "similarity": "82%"}
                ]
                
                for incident in similar_incidents:
                    st.write(f"• {incident['message']} (Similarity: {incident['similarity']})")
            else:
                st.warning("Please enter a log message")
    
    else:  # Sample Analysis
        st.subheader("Sample Log Analysis")
        
        sample_logs = [
            "ModuleNotFoundError: No module named 'requests'",
            "Connection timeout after 30 seconds",
            "SyntaxError: invalid syntax at line 45",
            "ConfigurationError: Invalid API key format",
            "Infrastructure failure: Kubernetes pod crashed"
        ]
        
        for i, log in enumerate(sample_logs, 1):
            with st.expander(f"Sample Log {i}: {log[:50]}..."):
                st.code(log)
                
                if st.button(f"Analyze Sample {i}", key=f"sample_{i}"):
                    # Simple categorization
                    if "ModuleNotFoundError" in log:
                        category = "Dependency Error"
                        solution = "Install missing package"
                    elif "timeout" in log.lower():
                        category = "Timeout"
                        solution = "Increase timeout settings"
                    elif "SyntaxError" in log:
                        category = "Syntax Bug"
                        solution = "Fix syntax error"
                    elif "ConfigurationError" in log:
                        category = "Config Issue"
                        solution = "Fix configuration"
                    else:
                        category = "Infra Failure"
                        solution = "Check infrastructure"
                    
                    st.success(f"Category: {category}")
                    st.info(f"Solution: {solution}")

elif page == "Sample Data":
    st.header("📊 Sample Data")
    
    # Load and display sample data
    try:
        with open('data/sample_logs.json', 'r') as f:
            sample_data = json.load(f)
        
        st.subheader("Sample Log Entries")
        
        # Convert to DataFrame for better display
        df = pd.DataFrame(sample_data)
        st.dataframe(df, use_container_width=True)
        
        # Statistics
        st.subheader("Data Statistics")
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Total Entries", len(sample_data))
            st.metric("Unique Categories", df['category'].nunique())
        
        with col2:
            st.metric("Error Severity", df[df['severity'] == 'ERROR'].shape[0])
            st.metric("Warning Severity", df[df['severity'] == 'WARN'].shape[0])
        
        # Category distribution
        st.subheader("Category Distribution")
        category_counts = df['category'].value_counts()
        st.bar_chart(category_counts)
        
    except Exception as e:
        st.error(f"Error loading sample data: {e}")

# Footer
st.markdown("---")
st.markdown("**Built with ❤️ by Rajnikant Dhardwivedi**")
st.markdown("**Portfolio:** [https://rajnikantdhardwivedi-mu.vercel.app/#](https://rajnikantdhardwivedi-mu.vercel.app/#)")
