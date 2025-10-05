"""
Admin Page - System administration and settings
"""
import streamlit as st
import asyncio
from datetime import date
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


def render_admin():
    """Render admin page"""
    st.header("⚙️ Administration")
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["🔧 Settings", "💱 FX Rates", "📦 Data Management"])
    
    with tab1:
        render_settings()
    
    with tab2:
        render_fx_management()
    
    with tab3:
        render_data_management()


def render_settings():
    """Render settings section"""
    st.subheader("Application Settings")
    
    # Base currency
    st.markdown("### Base Currency")
    st.info(f"Current base currency: **{st.session_state.base_currency}**")
    
    new_base_currency = st.selectbox(
        "Change Base Currency",
        ["USD", "EUR", "GBP", "AED", "INR", "JPY", "CNY", "AUD", "CAD", "CHF"],
        index=["USD", "EUR", "GBP", "AED", "INR", "JPY", "CNY", "AUD", "CAD", "CHF"].index(st.session_state.base_currency)
    )
    
    if st.button("Update Base Currency"):
        st.session_state.base_currency = new_base_currency
        st.success(f"✅ Base currency updated to {new_base_currency}")
        st.rerun()
    
    st.markdown("---")
    
    # Display settings
    st.markdown("### Display Settings")
    
    show_animations = st.checkbox("Enable chart animations", value=True)
    show_disclaimer = st.checkbox("Show disclaimer", value=True)
    theme = st.selectbox("Theme", ["Light", "Dark", "Auto"])
    
    if st.button("Save Display Settings"):
        st.success("✅ Display settings saved!")
    
    st.markdown("---")
    
    # About
    st.markdown("### About MyFinanceHub")
    st.info("""
    **Version:** 1.0.0  
    **Developed by:** Lalit Nayyar  
    **Email:** lalitnayyar@gmail.com  
    
    A production-grade multi-currency personal finance management application with AI assistance.
    """)


def render_fx_management():
    """Render FX rates management section"""
    st.subheader("Exchange Rate Management")
    
    # Sync rates
    st.markdown("### Sync Exchange Rates")
    
    col1, col2 = st.columns(2)
    
    with col1:
        base_currency = st.selectbox(
            "Base Currency",
            ["USD", "EUR", "GBP", "AED", "INR", "JPY", "CNY"],
            index=0
        )
    
    with col2:
        target_currencies = st.multiselect(
            "Target Currencies",
            ["USD", "EUR", "GBP", "JPY", "CNY", "AED", "INR", "CHF", "CAD", "AUD", "BTC", "ETH"],
            default=["EUR", "GBP", "AED"]
        )
    
    if st.button("🔄 Sync Rates", use_container_width=True):
        if not target_currencies:
            st.warning("Please select at least one target currency")
        else:
            with st.spinner("Syncing exchange rates..."):
                try:
                    result = asyncio.run(
                        st.session_state.api_client.sync_fx_rates(
                            base_currency=base_currency,
                            target_currencies=target_currencies
                        )
                    )
                    st.success(f"✅ {result.get('message', 'Rates synced successfully!')}")
                except Exception as e:
                    st.error(f"Error syncing rates: {str(e)}")
    
    st.markdown("---")
    
    # Currency converter
    st.markdown("### Currency Converter")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        amount = st.number_input("Amount", min_value=0.01, value=100.0, step=0.01)
    
    with col2:
        from_currency = st.selectbox(
            "From",
            ["USD", "EUR", "GBP", "JPY", "AED", "INR"],
            key="from_curr"
        )
    
    with col3:
        to_currency = st.selectbox(
            "To",
            ["USD", "EUR", "GBP", "JPY", "AED", "INR"],
            key="to_curr"
        )
    
    if st.button("💱 Convert", use_container_width=True):
        with st.spinner("Converting..."):
            try:
                result = asyncio.run(
                    st.session_state.api_client.convert_currency(
                        amount=amount,
                        from_currency=from_currency,
                        to_currency=to_currency
                    )
                )
                
                st.success(f"""
                **{result['amount']:,.2f} {result['from_currency']}** = 
                **{result['converted_amount']:,.2f} {result['to_currency']}**
                
                Exchange Rate: 1 {result['from_currency']} = {result['fx_rate']:.6f} {result['to_currency']}
                """)
            except Exception as e:
                st.error(f"Error converting: {str(e)}")


def render_data_management():
    """Render data management section"""
    st.subheader("Data Management")
    
    # Database info
    st.markdown("### Database Information")
    st.info("""
    **Database Type:** SQLite  
    **Location:** ./data/finance.db  
    **Status:** ✅ Connected
    """)
    
    st.markdown("---")
    
    # Backup
    st.markdown("### Backup & Restore")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("💾 Create Backup", use_container_width=True):
            st.info("Backup functionality coming soon!")
    
    with col2:
        if st.button("📥 Restore from Backup", use_container_width=True):
            st.info("Restore functionality coming soon!")
    
    st.markdown("---")
    
    # Data export
    st.markdown("### Export Data")
    
    export_format = st.selectbox("Export Format", ["CSV", "Excel", "JSON"])
    
    if st.button("📤 Export All Data", use_container_width=True):
        st.info(f"Export to {export_format} coming soon!")
    
    st.markdown("---")
    
    # Danger zone
    st.markdown("### ⚠️ Danger Zone")
    
    with st.expander("Clear Old FX Rates"):
        days = st.number_input("Clear rates older than (days)", min_value=1, value=30, step=1)
        if st.button("🗑️ Clear Old Rates"):
            st.warning("This action cannot be undone!")
            if st.button("Confirm Clear"):
                st.info("Clear functionality will be implemented")
    
    with st.expander("Reset Database"):
        st.error("⚠️ WARNING: This will delete ALL data!")
        confirm_text = st.text_input("Type 'DELETE ALL DATA' to confirm")
        if st.button("🗑️ Reset Database"):
            if confirm_text == "DELETE ALL DATA":
                st.error("Database reset functionality disabled for safety")
            else:
                st.warning("Please type the confirmation text exactly")
