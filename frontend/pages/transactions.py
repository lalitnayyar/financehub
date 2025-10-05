"""
Transactions Page - Manage financial transactions
"""
import streamlit as st
import asyncio
from datetime import date, timedelta
import pandas as pd
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils.currencies import get_all_currency_codes, get_currency_symbol


def render_transactions():
    """Render transactions page"""
    st.header("💳 Transactions")
    
    # Tabs
    tab1, tab2 = st.tabs(["📋 View Transactions", "➕ Add Transaction"])
    
    with tab1:
        render_transactions_list()
    
    with tab2:
        render_add_transaction()


def render_transactions_list():
    """Render transactions list with filters"""
    st.subheader("Transaction History")
    
    # Filters
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        transaction_type = st.selectbox(
            "Type",
            ["All", "income", "expense", "transfer", "investment"]
        )
    
    with col2:
        period = st.selectbox(
            "Period",
            ["Last 30 Days", "Last 90 Days", "This Month", "Last Month", "This Year", "All Time"]
        )
    
    with col3:
        # Get accounts for filter
        try:
            accounts = asyncio.run(
                st.session_state.api_client.get_accounts(user_id=st.session_state.user_id)
            )
            account_options = ["All"] + [f"{acc['name']} ({acc['currency_code']})" for acc in accounts]
            selected_account = st.selectbox("Account", account_options)
        except:
            selected_account = "All"
    
    with col4:
        show_base_currency = st.checkbox("Show in base currency", value=True)
    
    # Calculate date range
    end_date = date.today()
    if period == "Last 30 Days":
        start_date = end_date - timedelta(days=30)
    elif period == "Last 90 Days":
        start_date = end_date - timedelta(days=90)
    elif period == "This Month":
        start_date = end_date.replace(day=1)
    elif period == "Last Month":
        first_this_month = end_date.replace(day=1)
        start_date = (first_this_month - timedelta(days=1)).replace(day=1)
        end_date = first_this_month - timedelta(days=1)
    elif period == "This Year":
        start_date = date(end_date.year, 1, 1)
    else:
        start_date = None
    
    # Fetch transactions
    with st.spinner("Loading transactions..."):
        try:
            transactions = asyncio.run(
                st.session_state.api_client.get_transactions(
                    user_id=st.session_state.user_id,
                    transaction_type=None if transaction_type == "All" else transaction_type,
                    start_date=start_date,
                    end_date=end_date
                )
            )
        except Exception as e:
            st.error(f"Error loading transactions: {str(e)}")
            return
    
    if transactions:
        # Convert to DataFrame
        df = pd.DataFrame(transactions)
        
        # Format for display
        display_data = []
        for _, row in df.iterrows():
            amount_str = f"{row['currency_code']} {row['amount']:,.2f}"
            if show_base_currency and row.get('amount_base'):
                amount_str += f" ({st.session_state.base_currency} {row['amount_base']:,.2f})"
            
            display_data.append({
                'ID': row['id'],
                'Date': pd.to_datetime(row['date']).strftime('%Y-%m-%d'),
                'Description': row['description'] or 'N/A',
                'Amount': amount_str,
                'Type': row['transaction_type'].capitalize(),
                'Category': row.get('category_name', 'N/A'),
                'Account': row.get('account_name', 'N/A')
            })
        
        display_df = pd.DataFrame(display_data)
        
        # Show summary
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Transactions", len(transactions))
        with col2:
            total_income = sum(t.get('amount_base', 0) for t in transactions if t['transaction_type'] == 'income')
            st.metric("Total Income", f"{st.session_state.base_currency} {total_income:,.2f}")
        with col3:
            total_expenses = sum(t.get('amount_base', 0) for t in transactions if t['transaction_type'] == 'expense')
            st.metric("Total Expenses", f"{st.session_state.base_currency} {total_expenses:,.2f}")
        
        st.markdown("---")
        
        # Display table
        st.dataframe(display_df.drop('ID', axis=1), use_container_width=True, hide_index=True)
        
        # Actions
        st.markdown("### Actions")
        col1, col2 = st.columns([3, 1])
        with col1:
            transaction_id = st.number_input("Transaction ID", min_value=1, step=1)
        with col2:
            if st.button("🗑️ Delete", use_container_width=True):
                try:
                    asyncio.run(
                        st.session_state.api_client.delete_transaction(transaction_id)
                    )
                    st.success("Transaction deleted!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    else:
        st.info("No transactions found for the selected filters.")


def render_add_transaction():
    """Render add transaction form"""
    st.subheader("Add New Transaction")
    
    # Get accounts
    try:
        accounts = asyncio.run(
            st.session_state.api_client.get_accounts(user_id=st.session_state.user_id)
        )
        if not accounts:
            st.warning("⚠️ Please create an account first!")
            return
    except Exception as e:
        st.error(f"Error loading accounts: {str(e)}")
        return
    
    # Account selector OUTSIDE form for dynamic updates
    account_options = {f"{acc['name']} ({acc['currency_code']}) - {acc['account_type']}": acc for acc in accounts}
    selected_account_name = st.selectbox("Select Account", list(account_options.keys()), key="txn_account_selector")
    selected_account = account_options[selected_account_name]
    account_id = selected_account['id']
    account_type = selected_account['account_type']
    account_currency = selected_account['currency_code']
    
    st.markdown("---")
    
    # Show different forms based on account type
    if account_type == "investment":
        render_stock_transaction_form(account_id, account_currency)
    elif account_type == "crypto":
        render_crypto_transaction_form(account_id, account_currency)
    else:
        render_regular_transaction_form(account_id, account_currency, account_type)


def render_stock_transaction_form(account_id: int, account_currency: str):
    """Render stock buy/sell transaction form"""
    st.markdown("### 📈 Stock Transaction")
    
    with st.form("stock_transaction_form"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            stock_name = st.text_input("Stock Name *", placeholder="e.g., Apple Inc.")
            stock_code = st.text_input("Stock Symbol *", placeholder="e.g., AAPL")
            transaction_type = st.selectbox("Transaction Type *", ["buy", "sell"])
        
        with col2:
            quantity = st.number_input("Quantity *", min_value=0.01, step=0.01, value=1.0, format="%.4f")
            price_per_share = st.number_input("Price per Share *", min_value=0.01, step=0.01, value=0.0, format="%.2f")
            transaction_date = st.date_input("Date *", value=date.today())
        
        with col3:
            total_price = quantity * price_per_share
            st.metric("Total Price", f"${total_price:,.2f}")
            currency_code = st.selectbox("Currency", get_all_currency_codes(), 
                                        index=get_all_currency_codes().index(account_currency) if account_currency in get_all_currency_codes() else 0)
        
        notes = st.text_area("Notes (optional)")
        
        submitted = st.form_submit_button("💾 Add Stock Transaction", use_container_width=True)
        
        if submitted:
            if not stock_name or not stock_code or price_per_share <= 0:
                st.error("Please fill all required fields")
                return
            
            try:
                # Add to holdings if buy, or update if sell
                if transaction_type == "buy":
                    holding_data = {
                        "account_id": account_id,
                        "stock_name": stock_name,
                        "stock_code": stock_code.upper(),
                        "number_of_shares": quantity,
                        "purchase_price": price_per_share,
                        "purchase_date": str(transaction_date),
                        "currency_code": currency_code,
                        "notes": notes
                    }
                    
                    asyncio.run(
                        st.session_state.api_client._request("POST", "/api/holdings/stocks", json=holding_data)
                    )
                
                # Also create transaction record
                transaction_data = {
                    "account_id": account_id,
                    "amount": total_price,
                    "currency_code": currency_code,
                    "date": str(transaction_date),
                    "transaction_type": "expense" if transaction_type == "buy" else "income",
                    "description": f"{transaction_type.upper()}: {quantity} shares of {stock_name} ({stock_code}) @ ${price_per_share}",
                    "notes": notes
                }
                
                asyncio.run(
                    st.session_state.api_client.create_transaction(transaction_data)
                )
                
                st.success(f"✅ Stock {transaction_type} transaction added successfully!")
                st.balloons()
            except Exception as e:
                st.error(f"Error adding transaction: {str(e)}")


def render_crypto_transaction_form(account_id: int, account_currency: str):
    """Render crypto buy/sell transaction form"""
    st.markdown("### ₿ Crypto Transaction")
    
    with st.form("crypto_transaction_form"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            crypto_name = st.text_input("Crypto Name *", placeholder="e.g., Bitcoin")
            crypto_symbol = st.text_input("Crypto Symbol *", placeholder="e.g., BTC")
            transaction_type = st.selectbox("Transaction Type *", ["buy", "sell"])
        
        with col2:
            amount = st.number_input("Amount *", min_value=0.00000001, step=0.00000001, value=0.0, format="%.8f")
            price_per_coin = st.number_input("Price per Coin *", min_value=0.01, step=0.01, value=0.0, format="%.2f")
            transaction_date = st.date_input("Date *", value=date.today())
        
        with col3:
            total_price = amount * price_per_coin
            st.metric("Total Price", f"${total_price:,.2f}")
            currency_code = st.selectbox("Price Currency", ["USD", "EUR", "GBP"], index=0)
            wallet_address = st.text_input("Wallet Address (optional)", placeholder="0x...")
        
        notes = st.text_area("Notes (optional)")
        
        submitted = st.form_submit_button("💾 Add Crypto Transaction", use_container_width=True)
        
        if submitted:
            if not crypto_name or not crypto_symbol or price_per_coin <= 0 or amount <= 0:
                st.error("Please fill all required fields")
                return
            
            try:
                # Add to holdings if buy
                if transaction_type == "buy":
                    holding_data = {
                        "account_id": account_id,
                        "crypto_name": crypto_name,
                        "crypto_symbol": crypto_symbol.upper(),
                        "wallet_address": wallet_address,
                        "number_of_coins": amount,
                        "purchase_price": price_per_coin,
                        "purchase_date": str(transaction_date),
                        "currency_code": currency_code,
                        "notes": notes
                    }
                    
                    asyncio.run(
                        st.session_state.api_client._request("POST", "/api/holdings/crypto", json=holding_data)
                    )
                
                # Also create transaction record
                transaction_data = {
                    "account_id": account_id,
                    "amount": total_price,
                    "currency_code": currency_code,
                    "date": str(transaction_date),
                    "transaction_type": "expense" if transaction_type == "buy" else "income",
                    "description": f"{transaction_type.upper()}: {amount:.8f} {crypto_symbol} @ ${price_per_coin}",
                    "notes": notes
                }
                
                asyncio.run(
                    st.session_state.api_client.create_transaction(transaction_data)
                )
                
                st.success(f"✅ Crypto {transaction_type} transaction added successfully!")
                st.balloons()
            except Exception as e:
                st.error(f"Error adding transaction: {str(e)}")


def render_regular_transaction_form(account_id: int, account_currency: str, account_type: str):
    """Render regular transaction form for checking, savings, credit card, loan, cash"""
    st.markdown(f"### 💳 {account_type.replace('_', ' ').title()} Transaction")
    
    with st.form("regular_transaction_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            amount = st.number_input("Amount *", min_value=0.01, step=0.01, format="%.2f")
            transaction_date = st.date_input("Date *", value=date.today())
            description = st.text_input("Description *", placeholder="e.g., Grocery shopping")
        
        with col2:
            transaction_type = st.selectbox(
                "Type *",
                ["income", "expense", "transfer"]
            )
            
            currency_code = st.selectbox(
                "Currency",
                get_all_currency_codes(),
                index=get_all_currency_codes().index(account_currency) if account_currency in get_all_currency_codes() else 0
            )
        
        notes = st.text_area("Notes (optional)")
        
        submitted = st.form_submit_button("💾 Add Transaction", use_container_width=True)
        
        if submitted:
            if not description or amount <= 0:
                st.error("Please fill all required fields")
                return
            
            try:
                transaction_data = {
                    "account_id": account_id,
                    "amount": amount,
                    "currency_code": currency_code,
                    "date": str(transaction_date),
                    "transaction_type": transaction_type,
                    "description": description,
                    "notes": notes
                }
                
                asyncio.run(
                    st.session_state.api_client.create_transaction(transaction_data)
                )
                
                st.success("✅ Transaction added successfully!")
                st.balloons()
            except Exception as e:
                st.error(f"Error adding transaction: {str(e)}")
