"""
Disclaimer component
"""
import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path to import from utils
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from utils.constants import GLOBAL_DISCLAIMER


def show_disclaimer():
    """Display global disclaimer"""
    st.markdown(f"""
    <div style="background-color: #fff3cd; border-left: 4px solid #ffc107; padding: 1rem; border-radius: 4px; font-size: 0.85rem;">
        {GLOBAL_DISCLAIMER}
    </div>
    """, unsafe_allow_html=True)


def show_disclaimer_expander():
    """Display disclaimer in expander"""
    with st.expander("⚠️ Important Disclaimer"):
        st.warning(GLOBAL_DISCLAIMER)
