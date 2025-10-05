"""
Account Details Page - View and manage individual account with holdings
"""
import streamlit as st
import asyncio
import pandas as pd
from datetime import date
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils.currencies import format_currency


def render_account_details(account_id: int):
    """Render detailed account view"""
    
    # Fetch account data
    try:
        response = asyncio.run(
            st.session_state.api_client._request("GET", f"/api/accounts/{account_id}")
        )
        account = response
    except Exception as e:
        st.error(f"Error loading account: {str(e)}")
        return
    
    # Header
    st.header(f"🏦 {account['name']}")
    
    # Account info
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Balance", format_currency(account['balance'], account['currency_code']))
    with col2:
        st.metric("Type", account['account_type'].replace('_', ' ').title())
    with col3:
        st.metric("Currency", account['currency_code'])
    with col4:
        status = "✅ Active" if account['is_active'] else "❌ Inactive"
        st.metric("Status", status)
    
    st.markdown("---")
    
    # Type-specific details
    if account['account_type'] == 'investment':
        render_investment_details(account)
    elif account['account_type'] == 'crypto':
        render_crypto_details(account)
    elif account['account_type'] == 'credit_card':
        render_credit_card_details(account)
    elif account['account_type'] == 'loan':
        render_loan_details(account)
    else:
        render_basic_account_details(account)


def render_investment_details(account):
    """Render investment account details with stock holdings"""
    st.subheader("📈 Investment Portfolio")
    
    # Provider info
    if account.get('provider_name'):
        st.info(f"**Provider:** {account['provider_name']}")
    
    # Tabs for holdings and transactions
    tab1, tab2 = st.tabs(["📊 Stock Holdings", "➕ Add Stock"])
    
    with tab1:
        # Fetch stock holdings
        try:
            holdings = asyncio.run(
                st.session_state.api_client._request(
                    "GET", 
                    f"/api/holdings/stocks?account_id={account['id']}"
                )
            )
            
            if holdings:
                # Portfolio summary
                try:
                    portfolio = asyncio.run(
                        st.session_state.api_client._request(
                            "GET",
                            f"/api/holdings/stocks/account/{account['id']}/portfolio"
                        )
                    )
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total Invested", f"${portfolio['total_invested']:,.2f}")
                    with col2:
                        st.metric("Current Value", f"${portfolio['current_value']:,.2f}")
                    with col3:
                        gain_loss = portfolio['gain_loss']
                        delta_color = "normal" if gain_loss >= 0 else "inverse"
                        st.metric("Gain/Loss", f"${gain_loss:,.2f}", 
                                delta=f"{portfolio['gain_loss_percentage']:.2f}%")
                    with col4:
                        st.metric("Holdings", portfolio['holdings_count'])
                except:
                    pass
                
                st.markdown("---")
                
                # Holdings table
                df = pd.DataFrame(holdings)
                display_df = pd.DataFrame({
                    'Stock': df['stock_name'] + ' (' + df['stock_code'] + ')',
                    'Shares': df['number_of_shares'],
                    'Buy Price': df['purchase_price'].apply(lambda x: f"${x:,.2f}"),
                    'Current Price': df['current_price'].apply(lambda x: f"${x:,.2f}" if x else "N/A"),
                    'Purchase Date': df['purchase_date'],
                    'Total Value': df.apply(lambda x: f"${x['number_of_shares'] * (x['current_price'] or x['purchase_price']):,.2f}", axis=1)
                })
                
                st.dataframe(display_df, use_container_width=True, hide_index=True)
            else:
                st.info("No stock holdings yet. Add your first stock!")
        except Exception as e:
            st.error(f"Error loading holdings: {str(e)}")
    
    with tab2:
        render_add_stock_form(account['id'])


def render_crypto_details(account):
    """Render crypto account details with crypto holdings"""
    st.subheader("₿ Crypto Portfolio")
    
    # Wallet info
    if account.get('provider_name'):
        st.info(f"**Wallet/Exchange:** {account['provider_name']}")
    
    # Tabs for holdings and transactions
    tab1, tab2 = st.tabs(["💰 Crypto Holdings", "➕ Add Crypto"])
    
    with tab1:
        # Fetch crypto holdings
        try:
            holdings = asyncio.run(
                st.session_state.api_client._request(
                    "GET",
                    f"/api/holdings/crypto?account_id={account['id']}"
                )
            )
            
            if holdings:
                # Portfolio summary
                try:
                    portfolio = asyncio.run(
                        st.session_state.api_client._request(
                            "GET",
                            f"/api/holdings/crypto/account/{account['id']}/portfolio"
                        )
                    )
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total Invested", f"${portfolio['total_invested']:,.2f}")
                    with col2:
                        st.metric("Current Value", f"${portfolio['current_value']:,.2f}")
                    with col3:
                        gain_loss = portfolio['gain_loss']
                        st.metric("Gain/Loss", f"${gain_loss:,.2f}",
                                delta=f"{portfolio['gain_loss_percentage']:.2f}%")
                    with col4:
                        st.metric("Holdings", portfolio['holdings_count'])
                except:
                    pass
                
                st.markdown("---")
                
                # Holdings table
                df = pd.DataFrame(holdings)
                display_df = pd.DataFrame({
                    'Crypto': df['crypto_name'] + ' (' + df['crypto_symbol'] + ')',
                    'Amount': df['number_of_coins'].apply(lambda x: f"{x:.8f}"),
                    'Buy Price': df['purchase_price'].apply(lambda x: f"${x:,.2f}"),
                    'Current Price': df['current_price'].apply(lambda x: f"${x:,.2f}" if x else "N/A"),
                    'Purchase Date': df['purchase_date'],
                    'Total Value': df.apply(lambda x: f"${x['number_of_coins'] * (x['current_price'] or x['purchase_price']):,.2f}", axis=1)
                })
                
                st.dataframe(display_df, use_container_width=True, hide_index=True)
            else:
                st.info("No crypto holdings yet. Add your first crypto!")
        except Exception as e:
            st.error(f"Error loading holdings: {str(e)}")
    
    with tab2:
        render_add_crypto_form(account['id'])


def render_credit_card_details(account):
    """Render credit card details"""
    st.subheader("💳 Credit Card Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Card Information")
        st.write(f"**Issuer:** {account.get('bank_name', 'N/A')}")
        st.write(f"**Card Number:** {account.get('account_number', 'N/A')}")
        st.write(f"**Credit Limit:** ${account.get('credit_limit', 0):,.2f}")
        st.write(f"**Interest Rate (APR):** {account.get('interest_rate', 0)}%")
    
    with col2:
        st.markdown("### Current Status")
        current_balance = abs(account['balance'])
        credit_limit = account.get('credit_limit', 0)
        available = credit_limit - current_balance
        utilization = (current_balance / credit_limit * 100) if credit_limit > 0 else 0
        
        st.metric("Current Balance", f"${current_balance:,.2f}")
        st.metric("Available Credit", f"${available:,.2f}")
        st.metric("Utilization", f"{utilization:.1f}%")
        
        # Progress bar for utilization
        st.progress(min(utilization / 100, 1.0))


def render_loan_details(account):
    """Render loan details"""
    st.subheader("🏦 Loan Details")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### Loan Information")
        st.write(f"**Lender:** {account.get('bank_name', 'N/A')}")
        st.write(f"**Loan Amount:** ${account.get('loan_amount', 0):,.2f}")
        st.write(f"**Start Date:** {account.get('loan_start_date', 'N/A')}")
        st.write(f"**Duration:** {account.get('loan_duration_months', 0)} months")
    
    with col2:
        st.markdown("### Payment Details")
        st.write(f"**Monthly EMI:** ${account.get('monthly_emi', 0):,.2f}")
        st.write(f"**Interest Rate:** {account.get('interest_rate', 0)}%")
        
        # Calculate remaining
        if account.get('loan_start_date'):
            from datetime import datetime
            start = datetime.strptime(str(account['loan_start_date']), '%Y-%m-%d').date()
            today = date.today()
            months_elapsed = (today.year - start.year) * 12 + (today.month - start.month)
            months_remaining = max(0, account.get('loan_duration_months', 0) - months_elapsed)
            st.write(f"**Months Elapsed:** {months_elapsed}")
            st.write(f"**Months Remaining:** {months_remaining}")
    
    with col3:
        st.markdown("### Balance Status")
        # Fetch loan balance calculation from backend
        try:
            loan_info = asyncio.run(
                st.session_state.api_client._request(
                    "GET",
                    f"/api/accounts/{account['id']}/loan-status"
                )
            )
            st.metric("Remaining Balance", f"${loan_info.get('remaining_balance', 0):,.2f}")
            st.metric("Total Paid", f"${loan_info.get('total_paid', 0):,.2f}")
        except:
            st.metric("Remaining Balance", f"${account.get('loan_amount', 0):,.2f}")


def render_basic_account_details(account):
    """Render basic account details"""
    st.subheader("📋 Account Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if account.get('bank_name'):
            st.write(f"**Bank:** {account['bank_name']}")
        if account.get('branch_name'):
            st.write(f"**Branch:** {account['branch_name']}")
        if account.get('account_number'):
            st.write(f"**Account Number:** {account['account_number']}")
    
    with col2:
        if account.get('description'):
            st.write(f"**Description:** {account['description']}")
        st.write(f"**Created:** {account.get('created_at', 'N/A')}")


def render_add_stock_form(account_id):
    """Render form to add stock holding"""
    st.markdown("### Add Stock Holding")
    
    with st.form("add_stock_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            stock_name = st.text_input("Stock Name *", placeholder="e.g., Apple Inc.")
            stock_code = st.text_input("Stock Symbol *", placeholder="e.g., AAPL")
            number_of_shares = st.number_input("Number of Shares *", min_value=0.0, step=0.01, value=1.0)
        
        with col2:
            purchase_price = st.number_input("Purchase Price per Share *", min_value=0.0, step=0.01, value=0.0)
            current_price = st.number_input("Current Price (optional)", min_value=0.0, step=0.01, value=0.0)
            purchase_date = st.date_input("Purchase Date *", value=date.today())
        
        currency_code = st.selectbox("Currency", ["USD", "EUR", "GBP", "INR", "JPY"], index=0)
        notes = st.text_area("Notes (optional)")
        
        submitted = st.form_submit_button("💾 Add Stock", use_container_width=True)
        
        if submitted:
            if not stock_name or not stock_code or number_of_shares <= 0 or purchase_price <= 0:
                st.error("Please fill all required fields")
                return
            
            try:
                holding_data = {
                    "account_id": account_id,
                    "stock_name": stock_name,
                    "stock_code": stock_code.upper(),
                    "number_of_shares": number_of_shares,
                    "purchase_price": purchase_price,
                    "current_price": current_price if current_price > 0 else None,
                    "purchase_date": str(purchase_date),
                    "currency_code": currency_code,
                    "notes": notes
                }
                
                asyncio.run(
                    st.session_state.api_client._request(
                        "POST",
                        "/api/holdings/stocks",
                        json=holding_data
                    )
                )
                
                st.success("✅ Stock holding added successfully!")
                st.rerun()
            except Exception as e:
                st.error(f"Error adding stock: {str(e)}")


def render_add_crypto_form(account_id):
    """Render form to add crypto holding"""
    st.markdown("### Add Crypto Holding")
    
    with st.form("add_crypto_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            crypto_name = st.text_input("Crypto Name *", placeholder="e.g., Bitcoin")
            crypto_symbol = st.text_input("Crypto Symbol *", placeholder="e.g., BTC")
            number_of_coins = st.number_input("Amount *", min_value=0.0, step=0.00000001, value=0.0, format="%.8f")
        
        with col2:
            purchase_price = st.number_input("Purchase Price per Coin *", min_value=0.0, step=0.01, value=0.0)
            current_price = st.number_input("Current Price (optional)", min_value=0.0, step=0.01, value=0.0)
            purchase_date = st.date_input("Purchase Date *", value=date.today())
        
        wallet_address = st.text_input("Wallet Address (optional)", placeholder="0x...")
        currency_code = st.selectbox("Price Currency", ["USD", "EUR", "GBP"], index=0)
        notes = st.text_area("Notes (optional)")
        
        submitted = st.form_submit_button("💾 Add Crypto", use_container_width=True)
        
        if submitted:
            if not crypto_name or not crypto_symbol or number_of_coins <= 0 or purchase_price <= 0:
                st.error("Please fill all required fields")
                return
            
            try:
                holding_data = {
                    "account_id": account_id,
                    "crypto_name": crypto_name,
                    "crypto_symbol": crypto_symbol.upper(),
                    "wallet_address": wallet_address,
                    "number_of_coins": number_of_coins,
                    "purchase_price": purchase_price,
                    "current_price": current_price if current_price > 0 else None,
                    "purchase_date": str(purchase_date),
                    "currency_code": currency_code,
                    "notes": notes
                }
                
                asyncio.run(
                    st.session_state.api_client._request(
                        "POST",
                        "/api/holdings/crypto",
                        json=holding_data
                    )
                )
                
                st.success("✅ Crypto holding added successfully!")
                st.rerun()
            except Exception as e:
                st.error(f"Error adding crypto: {str(e)}")
