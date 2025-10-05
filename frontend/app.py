"""
MyFinanceHub - Streamlit Frontend Application
Multi-Currency Personal Finance Manager with AI Assistant
"""
import streamlit as st
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="MyFinanceHub",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import components and pages
from frontend.components.disclaimer import show_disclaimer
from frontend.components.ai_chat import render_floating_chat
from frontend.utils.api_client import APIClient
from utils.constants import AUTHOR_NAME, AUTHOR_EMAIL

# Initialize API client
if "api_client" not in st.session_state:
    api_base_url = os.getenv("API_BASE_URL", "http://localhost:8000")
    st.session_state.api_client = APIClient(api_base_url)

# Initialize session state
if "user_id" not in st.session_state:
    st.session_state.user_id = 1  # Default user for demo
if "base_currency" not in st.session_state:
    st.session_state.base_currency = "USD"
if "chat_open" not in st.session_state:
    st.session_state.chat_open = False

# Custom CSS
st.markdown("""
<style>
    /* Main content styling */
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1976D2;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .disclaimer-box {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 4px;
    }
    
    /* Hide Streamlit's auto-generated page navigation */
    [data-testid="stSidebarNav"] {
        display: none !important;
    }
    section[data-testid="stSidebarNav"] {
        display: none !important;
    }
    .css-1544g2n {
        display: none !important;
    }
    
    /* Sidebar styling */
    .stRadio > label {
        font-size: 1.1rem !important;
        font-weight: 500 !important;
        padding: 8px 0 !important;
    }
    .stRadio > div {
        gap: 0.5rem !important;
    }
    .stRadio > div > label {
        background: #f8f9fa;
        padding: 10px 15px;
        border-radius: 8px;
        cursor: pointer;
        transition: all 0.3s;
    }
    .stRadio > div > label:hover {
        background: #e9ecef;
        transform: translateX(5px);
    }
    
    /* Button styling */
    .stButton>button {
        border-radius: 8px;
        font-weight: 500;
        width: 100%;
    }
    
    /* Footer */
    .author-info {
        position: fixed;
        bottom: 10px;
        right: 10px;
        background: white;
        padding: 10px;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        font-size: 0.8rem;
        z-index: 999;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    # App logo/title
    st.markdown("""
    <div style='text-align: center; padding: 20px 0;'>
        <h1 style='color: #1976D2; margin: 0;'>💰</h1>
        <h2 style='color: #1976D2; margin: 5px 0; font-size: 1.5rem;'>MyFinanceHub</h2>
        <p style='color: #666; margin: 0; font-size: 0.8rem;'>Personal Finance Manager</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Navigation
    st.markdown("### 📍 Navigation")
    page = st.radio(
        "Select Page",
        ["📊 Dashboard", "💳 Transactions", "🏦 Accounts", "📈 Reports", "⚙️ Admin"],
        label_visibility="collapsed",
        key="navigation_radio"
    )
    
    st.markdown("---")
    
    # User settings
    st.subheader("Settings")
    base_currency = st.selectbox(
        "Base Currency",
        ["USD", "EUR", "GBP", "AED", "INR", "JPY", "CNY", "AUD", "CAD", "CHF"],
        index=0
    )
    st.session_state.base_currency = base_currency
    
    st.markdown("---")
    
    # Author info
    st.markdown(f"""
    **Developed by:**  
    {AUTHOR_NAME}  
    📧 {AUTHOR_EMAIL}
    """)
    
    st.markdown("---")
    
    # AI Chat Assistant in Sidebar
    st.subheader("🤖 AI Assistant")
    if st.button("💬 Open AI Chat", use_container_width=True):
        st.session_state.show_ai_chat = True
    
    st.markdown("---")
    
    # Disclaimer
    show_disclaimer()

# Clear any URL parameters (Streamlit doesn't use URL routing)
st.query_params.clear()

# Main content area
st.markdown('<div class="main-header">💰 MyFinanceHub</div>', unsafe_allow_html=True)

# Route to appropriate page based on sidebar selection
try:
    if page == "📊 Dashboard":
        from frontend.pages.dashboard import render_dashboard
        render_dashboard()
    elif page == "💳 Transactions":
        from frontend.pages.transactions import render_transactions
        render_transactions()
    elif page == "🏦 Accounts":
        from frontend.pages.accounts import render_accounts
        render_accounts()
    elif page == "📈 Reports":
        from frontend.pages.reports import render_reports
        render_reports()
    elif page == "⚙️ Admin":
        from frontend.pages.admin import render_admin
        render_admin()
except Exception as e:
    st.error(f"Error loading page: {str(e)}")
    st.info("💡 Make sure the backend API is running on http://localhost:8000")

# AI Chat Assistant Section
st.markdown("---")
st.markdown("""
<div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
            padding: 20px; border-radius: 10px; margin: 20px 0;'>
    <h2 style='color: white; margin: 0;'>🤖 AI Financial Assistant</h2>
    <p style='color: white; margin: 5px 0 0 0;'>Ask me anything about your finances!</p>
</div>
""", unsafe_allow_html=True)

# Render the chat component
try:
    render_floating_chat()
except Exception as e:
    st.error(f"❌ Error loading AI chat: {str(e)}")
    import traceback
    st.code(traceback.format_exc())

# Footer with author info (floating)
st.markdown(f"""
<div class="author-info">
    <strong>MyFinanceHub v1.0</strong><br>
    By {AUTHOR_NAME}
</div>
""", unsafe_allow_html=True)
