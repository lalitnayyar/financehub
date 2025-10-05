"""
Accounts Page - Manage financial accounts
"""
import streamlit as st
import asyncio
import pandas as pd
import sys
from pathlib import Path
from datetime import date
from typing import List

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils.currencies import get_all_currency_codes, format_currency
from utils.constants import ACCOUNT_TYPES


@st.cache_data(ttl=10, show_spinner=False)
def _cached_load_accounts(user_id: int) -> List[dict]:
    """Load accounts with a short-lived cache to avoid flicker.
    Cached for 10 seconds; call with a different cache_key to force refresh.
    """
    # Use the API client stored in session_state
    return asyncio.run(
        st.session_state.api_client.get_accounts(user_id=user_id)
    )


def render_accounts():
    """Render accounts page"""
    st.header("🏦 Accounts")
    
    # Check if we should show account details
    if st.session_state.get('show_account_details', False):
        from frontend.pages.account_details import render_account_details
        
        if st.button("← Back to Accounts"):
            st.session_state.show_account_details = False
            st.rerun()
        
        render_account_details(st.session_state.selected_account_id)
        return
    
    # Tabs
    tab1, tab2 = st.tabs(["📋 View Accounts", "➕ Add Account"])
    
    with tab1:
        render_accounts_list()
    
    with tab2:
        render_add_account()


def render_accounts_list():
    """Render accounts list"""
    st.subheader("Your Accounts")

    # Manual refresh to avoid full-page reruns causing flicker
    colr1, colr2 = st.columns([6, 1])
    with colr2:
        refresh = st.button("🔄 Refresh", use_container_width=True)

    try:
        # Use cached loader; bump cache_key when refresh is clicked
        cache_key = f"{st.session_state.user_id}:{int(refresh)}"
        accounts = _cached_load_accounts(st.session_state.user_id, _cache_key=cache_key)  # type: ignore[arg-type]
    except Exception as e:
        st.error(f"Error loading accounts: {str(e)}")
        return
    
    if accounts:
        # Group by currency
        currencies = {}
        for acc in accounts:
            curr = acc['currency_code']
            if curr not in currencies:
                currencies[curr] = []
            currencies[curr].append(acc)
        
        # Display by currency (lightweight cards to reduce re-render cost)
        for currency, accs in currencies.items():
            st.markdown(f"### {currency} Accounts")
            
            cols = st.columns(min(len(accs), 3))
            for idx, acc in enumerate(accs):
                with cols[idx % 3]:
                    # Account type icon
                    type_icons = {
                        "checking": "💳",
                        "savings": "🏦",
                        "investment": "📈",
                        "crypto": "₿",
                        "credit_card": "💳",
                        "loan": "🏦",
                        "cash": "💵",
                        "other": "📊"
                    }
                    icon = type_icons.get(acc['account_type'], "📊")
                    
                    st.markdown(
                        f"**{icon} {acc['name']}**  "+
                        f"{acc['account_type'].replace('_', ' ').title()} • {acc['currency_code']}  "+
                        f"{format_currency(acc['balance'], acc['currency_code'])}"
                    )
            
            st.markdown("---")
        
        # Summary table
        st.subheader("Account Details")
        df = pd.DataFrame(accounts)
        display_df = pd.DataFrame({
            'ID': df['id'],
            'Name': df['name'],
            'Type': df['account_type'].str.replace('_', ' ').str.title(),
            'Currency': df['currency_code'],
            'Balance': df.apply(lambda x: format_currency(x['balance'], x['currency_code']), axis=1),
            'Status': df['is_active'].apply(lambda x: '✅ Active' if x else '❌ Inactive')
        })
        
        st.dataframe(display_df.drop('ID', axis=1), use_container_width=True, hide_index=True)
        
        # Actions
        st.markdown("### Actions")
        col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
        with col1:
            account_id = st.number_input("Account ID", min_value=1, step=1)
        with col2:
            if st.button("👁️ View Details", use_container_width=True):
                st.session_state.selected_account_id = account_id
                st.session_state.show_account_details = True
                st.rerun()
        with col3:
            if st.button("✏️ Edit", use_container_width=True):
                st.info("Edit functionality coming soon!")
        with col4:
            if st.button("🗑️ Delete", use_container_width=True):
                try:
                    asyncio.run(
                        st.session_state.api_client.delete_account(account_id)
                    )
                    st.success("Account deleted!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    else:
        st.info("No accounts yet. Create your first account!")


def render_add_account():
    """Render add account form"""
    st.subheader("Create New Account")
    
    # Account type selector OUTSIDE form for dynamic updates
    account_type = st.selectbox(
        "Account Type",
        ACCOUNT_TYPES,
        key="account_type_selector"
    )
    
    st.markdown("---")
    
    with st.form("add_account_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            account_name = st.text_input("Account Name", placeholder="e.g., Main Checking")
            
            currency_code = st.selectbox(
                "Currency",
                get_all_currency_codes(),
                index=get_all_currency_codes().index(st.session_state.base_currency)
            )
        
        with col2:
            initial_balance = st.number_input(
                "Initial Balance",
                min_value=0.0,
                step=0.01,
                format="%.2f",
                value=0.0
            )
            
            description = st.text_area("Description (optional)")
        
        # Conditional fields based on account type
        st.markdown("### Additional Details")
        
        # Initialize all variables
        bank_name = branch_name = account_number = provider_name = None
        credit_limit = loan_amount = loan_start_date = loan_duration_months = None
        interest_rate = monthly_emi = None
        
        # Bank/Institution fields (for checking, savings)
        if account_type in ["checking", "savings"]:
            col1, col2 = st.columns(2)
            with col1:
                bank_name = st.text_input("Bank Name", placeholder="e.g., Chase Bank")
                account_number = st.text_input("Account Number (optional)", placeholder="****1234")
            with col2:
                branch_name = st.text_input("Branch Name (optional)", placeholder="e.g., Downtown Branch")
        
        # Investment provider (for investment accounts)
        elif account_type == "investment":
            st.markdown("#### Investment Account Details")
            st.info("💡 After creating the account, you can add stock holdings in the account details view.")
            col1, col2 = st.columns(2)
            with col1:
                provider_name = st.text_input("Investment Provider *", placeholder="e.g., Fidelity, Vanguard, TD Ameritrade")
            with col2:
                account_number = st.text_input("Account Number (optional)", placeholder="****5678")
        
        # Crypto wallet (for crypto accounts)
        elif account_type == "crypto":
            st.markdown("#### Crypto Wallet Details")
            st.info("💡 After creating the account, you can add crypto holdings in the account details view.")
            col1, col2 = st.columns(2)
            with col1:
                provider_name = st.text_input("Wallet/Exchange Name", placeholder="e.g., Coinbase, Binance, Hardware Wallet")
            with col2:
                account_number = st.text_input("Wallet Address (optional)", placeholder="0x...")
        
        # Credit card details
        elif account_type == "credit_card":
            st.markdown("#### Credit Card Details")
            col1, col2 = st.columns(2)
            with col1:
                bank_name = st.text_input("Card Issuer/Bank *", placeholder="e.g., American Express, Chase")
                credit_limit = st.number_input("Credit Limit *", min_value=0.0, step=100.0, value=0.0)
            with col2:
                account_number = st.text_input("Card Number (Last 4 digits)", placeholder="****1234")
                interest_rate = st.number_input("Interest Rate (APR %)", min_value=0.0, step=0.1, value=0.0)
        
        # Loan details
        elif account_type == "loan":
            st.markdown("#### Loan Details")
            col1, col2, col3 = st.columns(3)
            with col1:
                bank_name = st.text_input("Lender/Bank Name *", placeholder="e.g., Wells Fargo")
                loan_amount = st.number_input("Loan Amount *", min_value=0.0, step=1000.0, value=0.0)
            with col2:
                loan_start_date = st.date_input("Loan Start Date *", value=date.today())
                loan_duration_months = st.number_input("Duration (months) *", min_value=1, step=1, value=12)
            with col3:
                interest_rate = st.number_input("Interest Rate (%) *", min_value=0.0, step=0.1, value=0.0)
                monthly_emi = st.number_input("Monthly EMI *", min_value=0.0, step=10.0, value=0.0)
        
        # Cash wallet
        elif account_type == "cash":
            st.markdown("#### Cash Wallet")
            st.info("💵 Track physical cash or petty cash.")
        
        submitted = st.form_submit_button("💾 Create Account", use_container_width=True)
        
        if submitted:
            if not account_name:
                st.error("Please enter an account name")
                return
            
            # Validate required fields based on account type
            if account_type == "investment" and not provider_name:
                st.error("Investment provider is required for investment accounts")
                return
            if account_type == "credit_card" and (not bank_name or not credit_limit):
                st.error("Bank name and credit limit are required for credit cards")
                return
            if account_type == "loan" and (not bank_name or not loan_amount or not monthly_emi):
                st.error("Bank name, loan amount, and monthly EMI are required for loans")
                return
            
            try:
                account_data = {
                    "user_id": st.session_state.user_id,
                    "name": account_name,
                    "currency_code": currency_code,
                    "account_type": account_type,
                    "description": description,
                    "is_active": True,
                    "bank_name": bank_name,
                    "branch_name": branch_name,
                    "account_number": account_number,
                    "provider_name": provider_name,
                    "credit_limit": credit_limit,
                    "loan_amount": loan_amount,
                    "loan_start_date": str(loan_start_date) if loan_start_date else None,
                    "loan_duration_months": loan_duration_months,
                    "monthly_emi": monthly_emi,
                    "interest_rate": interest_rate
                }
                
                # Create account
                new_account = asyncio.run(
                    st.session_state.api_client.create_account(account_data)
                )
                
                # If initial balance > 0, create opening balance transaction
                if initial_balance > 0:
                    transaction_data = {
                        "account_id": new_account['id'],
                        "amount": initial_balance,
                        "currency_code": currency_code,
                        "date": str(date.today()),
                        "transaction_type": "income",
                        "description": "Opening Balance"
                    }
                    asyncio.run(
                        st.session_state.api_client.create_transaction(transaction_data)
                    )
                
                st.success("✅ Account created successfully!")
                st.balloons()
            except Exception as e:
                st.error(f"Error creating account: {str(e)}")
