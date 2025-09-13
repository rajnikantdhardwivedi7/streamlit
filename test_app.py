"""
Minimal Streamlit test app
"""

import streamlit as st

st.title("🚨 AI Incident Triage Assistant - Test")
st.write("If you can see this, the app is working!")

st.header("Sample Analysis")
log_message = st.text_input("Enter a log message:", "ModuleNotFoundError: No module named 'requests'")

if st.button("Analyze"):
    st.success("✅ Analysis complete!")
    st.write(f"**Message:** {log_message}")
    st.write("**Category:** Dependency Error")
    st.write("**Solution:** Install the missing package using pip")

st.markdown("**Portfolio:** [https://rajnikantdhardwivedi-mu.vercel.app/#](https://rajnikantdhardwivedi-mu.vercel.app/#)")
