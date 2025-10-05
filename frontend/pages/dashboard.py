"""
Dashboard Page - Main overview of finances
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import asyncio
from datetime import date, timedelta
import pandas as pd
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


def render_dashboard():
    """Render dashboard page"""
    st.header("📊 Financial Dashboard")
    
    # Get user data
    user_id = st.session_state.user_id
    base_currency = st.session_state.base_currency
    
    # Fetch data
    with st.spinner("Loading dashboard..."):
        try:
            accounts = asyncio.run(
                st.session_state.api_client.get_accounts(user_id=user_id)
            )
            
            # Get transactions for last 30 days
            end_date = date.today()
            start_date = end_date - timedelta(days=30)
            transactions = asyncio.run(
                st.session_state.api_client.get_transactions(
                    user_id=user_id,
                    start_date=start_date,
                    end_date=end_date
                )
            )
            
            # Get balance sheet
            balance_sheet = asyncio.run(
                st.session_state.api_client.get_balance_sheet(
                    user_id=user_id,
                    base_currency=base_currency
                )
            )
            
        except Exception as e:
            st.error(f"Error loading dashboard: {str(e)}")
            st.info("💡 Make sure the backend API is running on http://localhost:8000")
            return
    
    # Key Metrics Row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="💰 Net Worth",
            value=f"{base_currency} {balance_sheet.get('net_worth', 0):,.2f}",
            delta="+5.2%"
        )
    
    with col2:
        total_assets = balance_sheet.get('total_assets', 0)
        st.metric(
            label="📈 Total Assets",
            value=f"{base_currency} {total_assets:,.2f}"
        )
    
    with col3:
        total_liabilities = balance_sheet.get('total_liabilities', 0)
        st.metric(
            label="📉 Total Liabilities",
            value=f"{base_currency} {total_liabilities:,.2f}"
        )
    
    with col4:
        num_accounts = len(accounts)
        st.metric(
            label="🏦 Accounts",
            value=num_accounts
        )
    
    st.markdown("---")
    
    # Charts Row
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("💼 Asset Allocation")
        
        if accounts:
            # Group by account type
            account_types = {}
            for acc in accounts:
                acc_type = acc.get('account_type', 'other')
                balance = acc.get('balance', 0)
                if acc_type not in account_types:
                    account_types[acc_type] = 0
                account_types[acc_type] += balance
            
            # Create pie chart
            fig = go.Figure(data=[go.Pie(
                labels=list(account_types.keys()),
                values=list(account_types.values()),
                hole=0.4,
                marker=dict(colors=px.colors.qualitative.Set3)
            )])
            fig.update_layout(height=300, margin=dict(t=0, b=0, l=0, r=0))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No accounts yet. Create your first account!")
    
    with col2:
        st.subheader("📊 Income vs Expenses (Last 30 Days)")
        
        if transactions:
            # Calculate income and expenses
            income = sum(t['amount'] * t['fx_rate_to_base'] 
                        for t in transactions if t['transaction_type'] == 'income')
            expenses = sum(t['amount'] * t['fx_rate_to_base'] 
                          for t in transactions if t['transaction_type'] == 'expense')
            
            # Create bar chart
            fig = go.Figure(data=[
                go.Bar(name='Income', x=['Income'], y=[income], marker_color='#4CAF50'),
                go.Bar(name='Expenses', x=['Expenses'], y=[expenses], marker_color='#F44336')
            ])
            fig.update_layout(
                height=300,
                margin=dict(t=0, b=0, l=0, r=0),
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Show net
            net = income - expenses
            net_color = "green" if net >= 0 else "red"
            st.markdown(f"**Net:** <span style='color:{net_color}'>{base_currency} {net:,.2f}</span>", 
                       unsafe_allow_html=True)
        else:
            st.info("No transactions in the last 30 days.")
    
    st.markdown("---")
    
    # Recent Transactions
    st.subheader("📝 Recent Transactions")
    
    if transactions:
        # Convert to DataFrame
        df = pd.DataFrame(transactions[:10])
        
        # Format for display
        display_df = pd.DataFrame({
            'Date': pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d'),
            'Description': df['description'].fillna('N/A'),
            'Amount': df.apply(lambda x: f"{x['currency_code']} {x['amount']:,.2f}", axis=1),
            'Type': df['transaction_type'].str.capitalize(),
            'Account': df.get('account_name', 'N/A')
        })
        
        st.dataframe(display_df, use_container_width=True, hide_index=True)
    else:
        st.info("No recent transactions.")
    
    # Quick Actions
    st.markdown("---")
    st.subheader("⚡ Quick Actions")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("➕ Add Transaction", use_container_width=True):
            st.session_state.page = "💳 Transactions"
            st.rerun()
    
    with col2:
        if st.button("🏦 New Account", use_container_width=True):
            st.session_state.page = "🏦 Accounts"
            st.rerun()
    
    with col3:
        if st.button("📈 View Reports", use_container_width=True):
            st.session_state.page = "📈 Reports"
            st.rerun()
    
    with col4:
        if st.button("💱 Sync FX Rates", use_container_width=True):
            with st.spinner("Syncing exchange rates..."):
                try:
                    asyncio.run(
                        st.session_state.api_client.sync_fx_rates(
                            base_currency=base_currency,
                            target_currencies=["EUR", "GBP", "JPY", "AED", "INR"]
                        )
                    )
                    st.success("✅ Exchange rates synced!")
                except Exception as e:
                    st.error(f"Error syncing rates: {str(e)}")
