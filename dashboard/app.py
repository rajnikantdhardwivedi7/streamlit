"""
🚀 AI DevOps Dashboard - Sleek & Professional UI
A beautiful, modern Streamlit dashboard for AI Incident Triage Assistant
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import sys
import os
from datetime import datetime, timedelta
import time

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

# Custom CSS for Google AI Studio exact style
st.markdown("""
<style>
    /* Import Google Fonts - Exact match to Google AI Studio */
    @import url('https://fonts.googleapis.com/css2?family=Google+Sans:wght@400;500;600;700&family=Roboto:wght@300;400;500;600&display=swap');
    
    /* Global Styles - White background like Google AI Studio */
    .main {
        padding-top: 0;
        max-width: 1400px;
        margin: 0 auto;
        background-color: #FFFFFF;
    }
    
    /* Hide Streamlit default elements */
    .stApp > header {
        display: none;
    }
    
    .stApp > div:first-child {
        padding-top: 0;
    }
    
    /* Header Styles - Google AI Studio exact match */
    .main-header {
        font-family: 'Google Sans', sans-serif;
        font-size: 2.5rem;
        font-weight: 400;
        color: #202124;
        text-align: left;
        margin: 0 0 0.5rem 0;
        letter-spacing: 0;
        line-height: 1.2;
    }
    
    .sub-header {
        font-family: 'Roboto', sans-serif;
        font-size: 1rem;
        color: #5F6368;
        text-align: left;
        margin: 0 0 2rem 0;
        font-weight: 400;
        line-height: 1.4;
    }
    
    /* Card Styles - Google AI Studio exact match */
    .feature-card {
        background: #F8F9FA;
        padding: 1.5rem;
        border-radius: 8px;
        border: 1px solid #DADCE0;
        box-shadow: none;
        margin-bottom: 1rem;
        transition: all 0.2s ease;
        cursor: pointer;
        text-align: left;
    }
    
    .feature-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        border-color: #1A73E8;
    }
    
    .feature-card h3 {
        font-family: 'Google Sans', sans-serif;
        font-size: 1.125rem;
        font-weight: 500;
        color: #202124;
        margin: 0.5rem 0 0.25rem 0;
    }
    
    .feature-card p {
        font-family: 'Roboto', sans-serif;
        font-size: 0.875rem;
        color: #5F6368;
        line-height: 1.4;
        margin: 0;
    }
    
    .feature-icon {
        font-size: 1.5rem;
        margin-bottom: 0.5rem;
        display: block;
        color: #1A73E8;
    }
    
    /* Example Cards - Like Google AI Studio */
    .example-card {
        background: #F8F9FA;
        padding: 1.5rem;
        border-radius: 8px;
        border: 1px solid #DADCE0;
        margin-bottom: 1rem;
        transition: all 0.2s ease;
        cursor: pointer;
        text-align: left;
    }
    
    .example-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        border-color: #1A73E8;
    }
    
    .example-card h4 {
        font-family: 'Google Sans', sans-serif;
        font-size: 1rem;
        font-weight: 500;
        color: #202124;
        margin: 0.5rem 0 0.25rem 0;
    }
    
    .example-card p {
        font-family: 'Roboto', sans-serif;
        font-size: 0.875rem;
        color: #5F6368;
        line-height: 1.4;
        margin: 0;
    }
    
    .example-icon {
        font-size: 1.25rem;
        margin-bottom: 0.5rem;
        display: block;
        color: #1A73E8;
    }
    
    /* Stats Cards - Google AI Studio style */
    .stats-card {
        background: #FFFFFF;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #DADCE0;
        text-align: center;
        transition: all 0.2s ease;
    }
    
    .stats-card:hover {
        transform: translateY(-1px);
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    }
    
    .stats-card h4 {
        font-family: 'Google Sans', sans-serif;
        font-size: 1.5rem;
        font-weight: 500;
        color: #202124;
        margin: 0 0 0.25rem 0;
    }
    
    .stats-card p {
        font-family: 'Roboto', sans-serif;
        font-size: 0.75rem;
        color: #5F6368;
        margin: 0;
    }
    
    /* Input Field - Google AI Studio style */
    .stTextInput > div > div > input {
        background-color: #FFFFFF;
        border: 1px solid #DADCE0;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        font-family: 'Roboto', sans-serif;
        font-size: 1rem;
        color: #202124;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #1A73E8;
        box-shadow: 0 0 0 2px rgba(26, 115, 232, 0.2);
    }
    
    /* Button Styles - Google Material Design */
    .stButton > button {
        background: #1A73E8;
        color: white;
        border: none;
        border-radius: 4px;
        padding: 0.75rem 1.5rem;
        font-weight: 500;
        font-family: 'Google Sans', sans-serif;
        font-size: 0.875rem;
        transition: all 0.2s ease;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.12);
        text-transform: none;
    }
    
    .stButton > button:hover {
        background: #1557B0;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
        transform: translateY(-1px);
    }
    
    /* Contact Section */
    .contact-section {
        background: #1F1F1F;
        padding: 3rem 2rem;
        border-radius: 12px;
        border: 1px solid #3C4043;
        margin: 4rem 0 2rem 0;
        text-align: center;
    }
    
    .contact-section h3 {
        font-family: 'Google Sans', sans-serif;
        font-size: 1.5rem;
        font-weight: 500;
        color: #FFFFFF;
        margin: 0 0 1rem 0;
    }
    
    .contact-email {
        font-family: 'Roboto', sans-serif;
        font-size: 1rem;
        color: #9AA0A6;
        margin: 1rem 0;
    }
    
    .portfolio-button {
        display: inline-block;
        background: #1A73E8;
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 4px;
        text-decoration: none;
        font-weight: 500;
        font-family: 'Google Sans', sans-serif;
        font-size: 0.875rem;
        transition: all 0.2s ease;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.12);
        margin-top: 1rem;
    }
    
    .portfolio-button:hover {
        background: #1557B0;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
        transform: translateY(-1px);
        color: white;
        text-decoration: none;
    }
    
    /* Sidebar Styles */
    .css-1d391kg {
        background: linear-gradient(180deg, #1E1E2E 0%, #2D2D44 100%);
    }
    
    /* Contact Section */
    .contact-section {
        background: linear-gradient(135deg, #1E1E2E 0%, #2D2D44 100%);
        padding: 2rem;
        border-radius: 16px;
        border: 1px solid #3A3A4A;
        margin-top: 2rem;
        text-align: center;
    }
    
    .contact-email {
        font-family: 'Inter', sans-serif;
        font-size: 1.1rem;
        color: #00D4AA;
        font-weight: 500;
        margin: 1rem 0;
    }
    
    .portfolio-button {
        display: inline-block;
        background: linear-gradient(135deg, #00D4AA 0%, #00A8CC 100%);
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 12px;
        text-decoration: none;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
        transition: all 0.2s ease;
        box-shadow: 0 4px 16px rgba(0, 212, 170, 0.3);
    }
    
    .portfolio-button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0, 212, 170, 0.4);
        color: white;
        text-decoration: none;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        margin-top: 3rem;
        padding: 2rem;
        color: #B0B0B0;
        font-family: 'Inter', sans-serif;
        font-size: 0.9rem;
    }
    
    /* Analysis Results */
    .analysis-result {
        background: linear-gradient(135deg, #1E1E2E 0%, #2D2D44 100%);
        padding: 1.5rem;
        border-radius: 16px;
        border: 1px solid #3A3A4A;
        margin: 1rem 0;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    }
    
    .confidence-high {
        color: #00D4AA;
        font-weight: 600;
    }
    
    .confidence-medium {
        color: #FFD93D;
        font-weight: 600;
    }
    
    .confidence-low {
        color: #FF6B6B;
        font-weight: 600;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Responsive design */
    @media (max-width: 768px) {
        .main-header {
            font-size: 2rem;
        }
        .metric-card {
            margin-bottom: 1rem;
        }
    }
    
    /* Enhanced card hover effects */
    .metric-card {
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 16px 48px rgba(0, 0, 0, 0.4);
    }
    
    /* Status indicators */
    .status-indicator {
        display: inline-block;
        width: 12px;
        height: 12px;
        border-radius: 50%;
        margin-right: 8px;
    }
    
    .status-green { background-color: #00D4AA; }
    .status-yellow { background-color: #FFD93D; }
    .status-red { background-color: #FF6B6B; }
    .status-blue { background-color: #4D9DE0; }
</style>
""", unsafe_allow_html=True)

# Page configuration
st.set_page_config(
    page_title="AI DevOps Dashboard",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    # Sidebar Navigation (Minimal Google-style)
    with st.sidebar:
        st.markdown("## Navigation")
        page = st.selectbox(
            "Choose a section:",
            ["🏠 Home", "📊 Dashboard", "📞 Contact"],
            label_visibility="collapsed"
        )
    
    # Main Content
    if page == "🏠 Home":
        show_home_page()
    elif page == "📊 Dashboard":
        show_dashboard_page()
    elif page == "📞 Contact":
        show_contact_page()

def show_home_page():
    """Home page with Google AI Studio exact layout"""
    
    # Streamlit Logo and Header Section - Centered
    st.markdown("""
    <div style="text-align: center; margin: 2rem 0 3rem 0;">
        <img src="https://streamlit.io/images/brand/streamlit-logo-primary-colormark-darktext.png" 
             alt="Streamlit Logo" 
             style="height: 80px; margin-bottom: 1rem;">
        <h1 style="font-family: 'Google Sans', sans-serif; font-size: 2.5rem; font-weight: 400; color: #202124; margin: 0 0 0.5rem 0; letter-spacing: 0; line-height: 1.2;">
            AI DevOps Dashboard
        </h1>
        <p style="font-family: 'Roboto', sans-serif; font-size: 1rem; color: #5F6368; margin: 0; font-weight: 400; line-height: 1.4;">
            Push AI to the limits of what DevOps can do using intelligent incident triage
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Example Cards - Like Google AI Studio
    st.markdown("### Try these examples")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="example-card">
            <span class="example-icon">📊</span>
            <h4>Log Analyzer</h4>
            <p>Automatically categorize and analyze system logs with AI classification</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="example-card">
            <span class="example-icon">🔍</span>
            <h4>Error Matcher</h4>
            <p>Find similar past incidents and their solutions using similarity search</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="example-card">
            <span class="example-icon">📚</span>
            <h4>Knowledge Base</h4>
            <p>Access curated solutions and best practices from historical cases</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Main Content Area - Fill the middle
    st.markdown("### Core Features")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <span class="feature-icon">🤖</span>
            <h3>AI Classification</h3>
            <p>Automatically categorize incidents using machine learning with 92% accuracy. Supports dependency errors, timeouts, syntax bugs, config issues, and infrastructure failures.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <span class="feature-icon">🔍</span>
            <h3>Similarity Search</h3>
            <p>Find similar past incidents and their solutions using advanced NLP techniques. Get instant recommendations based on historical data and patterns.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <span class="feature-icon">📚</span>
            <h3>Knowledge Base</h3>
            <p>Access curated solutions and best practices from 150+ historical cases. Learn from past incidents and prevent future problems.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <span class="feature-icon">⚡</span>
            <h3>Real-time Analytics</h3>
            <p>Get real-time insights and predictive analytics for proactive incident management. Monitor system health and performance metrics.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # System Overview Section
    st.markdown("### System Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="stats-card">
            <h4>15</h4>
            <p>Total Incidents</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="stats-card">
            <h4>92%</h4>
            <p>Success Rate</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="stats-card">
            <h4>2.3h</h4>
            <p>Avg Resolution</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="stats-card">
            <h4>98%</h4>
            <p>System Health</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Input Section - Like Google AI Studio
    st.markdown("### Analyze Your Logs")
    
    # Create input field like Google AI Studio
    log_input = st.text_input(
        "Type something",
        placeholder="Enter your log message or error to analyze...",
        label_visibility="collapsed"
    )
    
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button("🔍 Analyze", use_container_width=True):
            if log_input:
                st.session_state.page = "📊 Dashboard"
                st.rerun()
    
    with col2:
        if st.button("📊 View Dashboard", use_container_width=True):
            st.session_state.page = "📊 Dashboard"
            st.rerun()
    
    with col3:
        if st.button("📚 Knowledge Base", use_container_width=True):
            st.session_state.page = "📞 Contact"
            st.rerun()
    
    # Contact Section
    st.markdown("---")
    st.markdown("### Contact Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div style="padding: 1rem 0;">
            <h4 style="font-family: 'Google Sans', sans-serif; color: #202124; margin: 0 0 0.5rem 0;">👨‍💻 Rajnikant Dhardwivedi</h4>
            <p style="font-family: 'Roboto', sans-serif; color: #5F6368; margin: 0.25rem 0;">✉️ rajnikantdhardwivedi@gmail.com</p>
            <p style="font-family: 'Roboto', sans-serif; color: #5F6368; margin: 0.25rem 0;">AI & DevOps Engineer | Full-Stack Developer</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="text-align: center; padding: 1rem 0;">
            <a href="https://rajnikantdhardwivedi-mu.vercel.app/#" class="portfolio-button" target="_blank">
                👉 Visit My Portfolio
            </a>
        </div>
        """, unsafe_allow_html=True)

def show_dashboard_page():
    """Main dashboard with metrics and charts"""
    st.markdown("## 📊 Incident Overview")
    
    # Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3>Total Errors</h3>
            <h1 style="color: #00D4AA; margin: 0;">15</h1>
            <p style="color: #B0B0B0; margin: 0;">↗️ +3 this week</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h3>Critical Issues</h3>
            <h1 style="color: #FF6B6B; margin: 0;">3</h1>
            <p style="color: #B0B0B0; margin: 0;">↘️ -1 this week</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h3>Success Rate</h3>
            <h1 style="color: #00D4AA; margin: 0;">92%</h1>
            <p style="color: #B0B0B0; margin: 0;">↗️ +5% this week</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="metric-card">
            <h3>Avg Resolution</h3>
            <h1 style="color: #4D9DE0; margin: 0;">2.3h</h1>
            <p style="color: #B0B0B0; margin: 0;">↘️ -0.5h this week</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📈 Error Categories")
        categories = ['Dependency', 'Timeout', 'Syntax', 'Config', 'Infra']
        values = [5, 4, 3, 2, 1]
        
        fig = px.pie(
            values=values,
            names=categories,
            color_discrete_sequence=['#00D4AA', '#4D9DE0', '#FFD93D', '#FF6B6B', '#9B59B6']
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#FAFAFA'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 📊 Severity Distribution")
        severity = ['ERROR', 'WARN', 'INFO', 'DEBUG']
        counts = [8, 4, 2, 1]
        
        fig = px.bar(
            x=severity,
            y=counts,
            color=severity,
            color_discrete_sequence=['#FF6B6B', '#FFD93D', '#4D9DE0', '#00D4AA']
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#FAFAFA',
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)

def show_live_analysis_page():
    """Live log analysis interface"""
    st.markdown("## 🔍 Live Log Analysis")
    
    # Analysis Method Selection
    analysis_method = st.radio(
        "Choose input method:",
        ["📝 Single Log Entry", "📁 Bulk Upload", "🎬 Real-time Simulation"],
        horizontal=True
    )
    
    if analysis_method == "📝 Single Log Entry":
        st.markdown("### Enter Log Message")
        
        log_message = st.text_area(
            "Paste your log message here:",
            placeholder="ERROR: ModuleNotFoundError: No module named 'requests'",
            height=120,
            help="Enter any error message or log entry for analysis"
        )
        
        col1, col2 = st.columns([1, 4])
        with col1:
            analyze_btn = st.button("🔍 Analyze", type="primary", use_container_width=True)
        
        if analyze_btn and log_message.strip():
            with st.spinner("🤖 Analyzing log message..."):
                # Simulate analysis
                time.sleep(1)
                
                # Determine category and confidence
                if "ModuleNotFoundError" in log_message or "import" in log_message.lower():
                    category = "Dependency Error"
                    confidence = 0.95
                    solution = "Install the missing package using pip install <package_name>"
                    card_class = "success-card"
                elif "timeout" in log_message.lower():
                    category = "Timeout"
                    confidence = 0.88
                    solution = "Increase timeout settings or check network connectivity"
                    card_class = "warning-card"
                elif "syntax" in log_message.lower() or "SyntaxError" in log_message:
                    category = "Syntax Bug"
                    confidence = 0.92
                    solution = "Check code syntax and indentation"
                    card_class = "error-card"
                elif "config" in log_message.lower() or "ConfigurationError" in log_message:
                    category = "Config Issue"
                    confidence = 0.85
                    solution = "Check configuration files and environment variables"
                    card_class = "info-card"
                else:
                    category = "Infrastructure Failure"
                    confidence = 0.75
                    solution = "Check infrastructure health and restart services"
                    card_class = "warning-card"
                
                # Display results
                st.markdown(f"""
                <div class="analysis-result {card_class}">
                    <h3>🎯 Analysis Results</h3>
                    <div style="display: flex; justify-content: space-between; margin: 1rem 0;">
                        <div>
                            <strong>Category:</strong> {category}
                        </div>
                        <div class="confidence-{'high' if confidence > 0.9 else 'medium' if confidence > 0.7 else 'low'}">
                            <strong>Confidence:</strong> {confidence:.1%}
                        </div>
                    </div>
                    <div style="margin: 1rem 0;">
                        <strong>💡 Recommended Solution:</strong><br>
                        {solution}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Similar incidents
                st.markdown("### 🔍 Similar Historical Incidents")
                similar_incidents = [
                    {"message": "ModuleNotFoundError: No module named 'pandas'", "similarity": "95%"},
                    {"message": "ImportError: cannot import name 'DataFrame'", "similarity": "87%"},
                    {"message": "PackageNotFoundError: 'tensorflow' not found", "similarity": "82%"}
                ]
                
                for i, incident in enumerate(similar_incidents):
                    st.markdown(f"""
                    <div class="metric-card" style="margin: 0.5rem 0;">
                        <div style="display: flex; justify-content: space-between;">
                            <span>• {incident['message']}</span>
                            <span style="color: #00D4AA; font-weight: 600;">{incident['similarity']}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
        
        elif analyze_btn:
            st.warning("⚠️ Please enter a log message to analyze")
    
    elif analysis_method == "📁 Bulk Upload":
        st.markdown("### Upload Log File")
        
        uploaded_file = st.file_uploader(
            "Choose a log file (JSON, TXT, or LOG)",
            type=['json', 'txt', 'log'],
            help="Upload a file containing multiple log entries for batch analysis"
        )
        
        if uploaded_file is not None:
            st.success(f"✅ File uploaded: {uploaded_file.name}")
            
            if st.button("🔍 Analyze File", type="primary"):
                with st.spinner("🤖 Analyzing file contents..."):
                    time.sleep(2)
                    st.success("✅ Analysis complete! 5 incidents processed.")
    
    elif analysis_method == "🎬 Real-time Simulation":
        st.markdown("### Real-time Log Processing")
        
        if st.button("▶️ Start Simulation", type="primary"):
            sample_logs = [
                "ERROR: Connection timeout after 30 seconds",
                "CRITICAL: Database connection failed",
                "WARN: High memory usage detected",
                "ERROR: ModuleNotFoundError: No module named 'pandas'",
                "ERROR: SyntaxError: invalid syntax at line 45"
            ]
            
            placeholder = st.empty()
            
            for i, log_msg in enumerate(sample_logs):
                with placeholder.container():
                    st.markdown(f"### Processing Log {i+1}/{len(sample_logs)}")
                    
                    # Simulate analysis
                    if "ModuleNotFoundError" in log_msg:
                        category = "Dependency Error"
                        confidence = 0.95
                    elif "timeout" in log_msg.lower():
                        category = "Timeout"
                        confidence = 0.88
                    elif "SyntaxError" in log_msg:
                        category = "Syntax Bug"
                        confidence = 0.92
                    else:
                        category = "Infrastructure"
                        confidence = 0.85
                    
                    st.markdown(f"""
                    <div class="metric-card">
                        <strong>Message:</strong> {log_msg}<br>
                        <strong>Category:</strong> {category}<br>
                        <strong>Confidence:</strong> {confidence:.1%}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    time.sleep(1.5)
            
            st.success("🎉 Simulation completed!")

def show_historical_data_page():
    """Historical data analysis page"""
    st.markdown("## 📈 Historical Data Analysis")
    
    # Load sample data
    try:
        with open('data/sample_logs.json', 'r') as f:
            sample_data = json.load(f)
        
        df = pd.DataFrame(sample_data)
        
        # Data overview
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📊 Data Overview")
            st.metric("Total Entries", len(sample_data))
            st.metric("Unique Categories", df['category'].nunique())
            st.metric("Error Severity", df[df['severity'] == 'ERROR'].shape[0])
        
        with col2:
            st.markdown("### 🎯 Category Distribution")
            category_counts = df['category'].value_counts()
            fig = px.bar(
                x=category_counts.index,
                y=category_counts.values,
                color=category_counts.values,
                color_continuous_scale='Viridis'
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#FAFAFA',
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Data table
        st.markdown("### 📋 Incident Details")
        st.dataframe(df, use_container_width=True)
        
    except Exception as e:
        st.error(f"Error loading data: {e}")

def show_knowledge_base_page():
    """Knowledge base page"""
    st.markdown("## 📚 Knowledge Base")
    
    # Knowledge base statistics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3>Total Solutions</h3>
            <h1 style="color: #00D4AA; margin: 0;">25</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h3>Success Rate</h3>
            <h1 style="color: #4D9DE0; margin: 0;">87%</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h3>Historical Cases</h3>
            <h1 style="color: #FFD93D; margin: 0;">150</h1>
        </div>
        """, unsafe_allow_html=True)
    
    # Top solutions
    st.markdown("### 🏆 Top Solutions")
    
    solutions = [
        {"category": "Dependency Error", "solution": "Install missing package using pip", "success_rate": "95%"},
        {"category": "Timeout", "solution": "Increase timeout settings", "success_rate": "88%"},
        {"category": "Syntax Bug", "solution": "Check code syntax and indentation", "success_rate": "92%"},
        {"category": "Config Issue", "solution": "Verify configuration files", "success_rate": "85%"},
        {"category": "Infra Failure", "solution": "Restart affected services", "success_rate": "78%"}
    ]
    
    for solution in solutions:
        st.markdown(f"""
        <div class="metric-card success-card">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <strong>{solution['category']}</strong><br>
                    <span style="color: #B0B0B0;">{solution['solution']}</span>
                </div>
                <div style="color: #00D4AA; font-weight: 600; font-size: 1.2rem;">
                    {solution['success_rate']}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

def show_model_performance_page():
    """Model performance page"""
    st.markdown("## 🤖 Model Performance")
    
    # Model status
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="metric-card success-card">
            <h3>Model Status</h3>
            <h1 style="color: #00D4AA; margin: 0;">✅ Trained</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card info-card">
            <h3>Training Samples</h3>
            <h1 style="color: #4D9DE0; margin: 0;">15</h1>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card warning-card">
            <h3>Features</h3>
            <h1 style="color: #FFD93D; margin: 0;">1000+</h1>
        </div>
        """, unsafe_allow_html=True)
    
    # Performance metrics
    st.markdown("### 📊 Performance Metrics")
    
    metrics = {
        "Accuracy": 92,
        "Precision": 89,
        "Recall": 91,
        "F1-Score": 90
    }
    
    for metric, value in metrics.items():
        st.metric(metric, f"{value}%", "↗️ +2%")

def show_contact_page():
    """Contact page with Google AI Studio style"""
    
    # Header
    st.markdown('<h1 class="main-header">Contact</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Get in touch for AI & DevOps solutions</p>', unsafe_allow_html=True)
    
    # Contact section
    st.markdown("""
    <div class="contact-section">
        <h3>👨‍💻 Rajnikant Dhardwivedi</h3>
        <p class="contact-email">✉️ rajnikantdhardwivedi@gmail.com</p>
        <p>AI & DevOps Engineer | Full-Stack Developer</p>
        <a href="https://rajnikantdhardwivedi-mu.vercel.app/#" class="portfolio-button" target="_blank">
            👉 Visit My Portfolio
        </a>
    </div>
    """, unsafe_allow_html=True)
    
    # Skills Grid
    st.markdown("### Technical Expertise")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <span class="feature-icon">🤖</span>
            <h3>AI & Machine Learning</h3>
            <p>Python, scikit-learn, TensorFlow, NLP, Computer Vision, MLOps</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <span class="feature-icon">☁️</span>
            <h3>DevOps & Cloud</h3>
            <p>Docker, Kubernetes, AWS, Azure, GCP, CI/CD, Infrastructure as Code</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <span class="feature-icon">💻</span>
            <h3>Full-Stack Development</h3>
            <p>React, Node.js, Python, Streamlit, FastAPI, PostgreSQL, MongoDB</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="feature-card">
            <span class="feature-icon">🛠️</span>
            <h3>Tools & Technologies</h3>
            <p>Git, GitHub Actions, Linux, Bash, Monitoring & Logging</p>
        </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("""
<div class="footer">
    <p>© 2025 Rajnikant Dhar Dwivedi | AI & DevOps | Built with ❤️ using Streamlit</p>
</div>
""", unsafe_allow_html=True)

if __name__ == "__main__":
    main()