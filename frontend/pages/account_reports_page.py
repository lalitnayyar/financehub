"""
Account-Specific Reports Page
Comprehensive reports for each account type
"""
import streamlit as st
import asyncio
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import date, timedelta
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils.currencies import format_currency


def render_account_reports():
    """Render account-specific reports page"""
    st.header("📊 Account Reports")
    
    # Fetch accounts
    try:
        accounts = asyncio.run(
            st.session_state.api_client.get_accounts(user_id=st.session_state.user_id)
        )
    except Exception as e:
        st.error(f"Error loading accounts: {str(e)}")
        return
    
    if not accounts:
        st.info("No accounts found. Create an account first!")
        return
    
    # Account selection
    account_options = {f"{acc['name']} ({acc['account_type']})": acc for acc in accounts}
    selected_account_name = st.selectbox("Select Account", list(account_options.keys()))
    selected_account = account_options[selected_account_name]
    
    account_type = selected_account['account_type']
    account_id = selected_account['id']
    
    st.markdown("---")
    
    # Render appropriate report based on account type
    if account_type in ["checking", "savings"]:
        render_checking_savings_report(account_id, selected_account)
    elif account_type == "investment":
        render_investment_report(account_id, selected_account)
    elif account_type == "crypto":
        render_crypto_report(account_id, selected_account)
    elif account_type == "credit_card":
        render_credit_card_report(account_id, selected_account)
    elif account_type == "loan":
        render_loan_report(account_id, selected_account)
    else:
        st.info(f"Reports for {account_type} accounts coming soon!")


def render_checking_savings_report(account_id: int, account: dict):
    """Render checking/savings account report"""
    st.subheader(f"💳 {account['name']} - Detailed Report")
    
    # Date range selector
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", value=date.today() - timedelta(days=365))
    with col2:
        end_date = st.date_input("End Date", value=date.today())
    
    # Fetch report
    with st.spinner("Generating report..."):
        try:
            report = asyncio.run(
                st.session_state.api_client._request(
                    "GET",
                    f"/api/account-reports/checking-savings/{account_id}",
                    params={"start_date": str(start_date), "end_date": str(end_date)}
                )
            )
        except Exception as e:
            st.error(f"Error generating report: {str(e)}")
            return
    
    # Summary metrics
    st.markdown("### 📈 Summary")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Deposits", f"${report['summary']['total_deposits']:,.2f}")
    with col2:
        st.metric("Total Withdrawals", f"${report['summary']['total_withdrawals']:,.2f}")
    with col3:
        st.metric("Net Change", f"${report['summary']['net_change']:,.2f}")
    with col4:
        st.metric("Transactions", report['summary']['transaction_count'])
    
    st.markdown("---")
    
    # Monthly breakdown chart
    st.markdown("### 📊 Monthly Breakdown")
    if report['monthly_breakdown']:
        df_monthly = pd.DataFrame(report['monthly_breakdown'])
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name='Deposits',
            x=df_monthly['month_name'],
            y=df_monthly['deposits'],
            marker_color='#4CAF50'
        ))
        fig.add_trace(go.Bar(
            name='Withdrawals',
            x=df_monthly['month_name'],
            y=df_monthly['withdrawals'],
            marker_color='#F44336'
        ))
        fig.update_layout(
            barmode='group',
            xaxis_title="Month",
            yaxis_title="Amount",
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Monthly table
        st.dataframe(df_monthly, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # Category breakdown
    st.markdown("### 🏷️ Category Breakdown")
    if report['category_breakdown']:
        df_categories = pd.DataFrame(report['category_breakdown'])
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Pie chart
            fig = px.pie(
                df_categories,
                values='total',
                names='category',
                title='Spending by Category'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Category table
            st.dataframe(
                df_categories.sort_values('total', ascending=False),
                use_container_width=True,
                hide_index=True
            )
    
    st.markdown("---")
    
    # Top transactions
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 💰 Top Deposits")
        if report['top_deposits']:
            df_deposits = pd.DataFrame(report['top_deposits'])
            st.dataframe(df_deposits, use_container_width=True, hide_index=True)
    
    with col2:
        st.markdown("### 💸 Top Withdrawals")
        if report['top_withdrawals']:
            df_withdrawals = pd.DataFrame(report['top_withdrawals'])
            st.dataframe(df_withdrawals, use_container_width=True, hide_index=True)


def render_investment_report(account_id: int, account: dict):
    """Render investment account report"""
    st.subheader(f"📈 {account['name']} - Investment Report")
    
    # Fetch report
    with st.spinner("Generating report..."):
        try:
            report = asyncio.run(
                st.session_state.api_client._request(
                    "GET",
                    f"/api/account-reports/investment/{account_id}"
                )
            )
        except Exception as e:
            st.error(f"Error generating report: {str(e)}")
            return
    
    # Portfolio summary
    st.markdown("### 💼 Portfolio Summary")
    col1, col2, col3, col4 = st.columns(4)
    
    portfolio = report['portfolio_summary']
    with col1:
        st.metric("Total Invested", f"${portfolio['total_invested']:,.2f}")
    with col2:
        st.metric("Current Value", f"${portfolio['current_value']:,.2f}")
    with col3:
        gain_loss = portfolio['total_gain_loss']
        st.metric("Gain/Loss", f"${gain_loss:,.2f}", delta=f"{portfolio['total_return_percentage']:.2f}%")
    with col4:
        st.metric("Holdings", portfolio['number_of_holdings'])
    
    st.markdown("---")
    
    # Performance analysis
    st.markdown("### 🎯 Performance Analysis")
    perf = report['performance_analysis']
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Average Return", f"{perf['average_return']:.2f}%")
    with col2:
        st.metric("Unrealized Gains", f"${perf['total_unrealized_gains']:,.2f}")
    with col3:
        st.metric("Unrealized Losses", f"${perf['total_unrealized_losses']:,.2f}")
    
    # Best and worst performers
    col1, col2 = st.columns(2)
    with col1:
        if perf['best_performer']:
            st.success(f"**🏆 Best Performer:** {perf['best_performer']['stock_name']} (+{perf['best_performer']['gain_loss_percentage']:.2f}%)")
    with col2:
        if perf['worst_performer']:
            st.error(f"**📉 Worst Performer:** {perf['worst_performer']['stock_name']} ({perf['worst_performer']['gain_loss_percentage']:.2f}%)")
    
    st.markdown("---")
    
    # Holdings table
    st.markdown("### 📊 Holdings Details")
    if report['holdings']:
        df_holdings = pd.DataFrame(report['holdings'])
        display_df = pd.DataFrame({
            'Stock': df_holdings['stock_name'] + ' (' + df_holdings['stock_code'] + ')',
            'Shares': df_holdings['shares'],
            'Buy Price': df_holdings['purchase_price'].apply(lambda x: f"${x:,.2f}"),
            'Current Price': df_holdings['current_price'].apply(lambda x: f"${x:,.2f}"),
            'Total Cost': df_holdings['total_cost'].apply(lambda x: f"${x:,.2f}"),
            'Current Value': df_holdings['current_value'].apply(lambda x: f"${x:,.2f}"),
            'Gain/Loss': df_holdings['gain_loss'].apply(lambda x: f"${x:,.2f}"),
            'Return %': df_holdings['gain_loss_percentage'].apply(lambda x: f"{x:.2f}%"),
            'Weight': df_holdings['weight_in_portfolio'].apply(lambda x: f"{x:.1f}%"),
            'Days Held': df_holdings['days_held']
        })
        st.dataframe(display_df, use_container_width=True, hide_index=True)
        
        # Portfolio allocation pie chart
        st.markdown("### 🥧 Portfolio Allocation")
        fig = px.pie(
            df_holdings,
            values='current_value',
            names='stock_name',
            title='Holdings by Value'
        )
        st.plotly_chart(fig, use_container_width=True)


def render_crypto_report(account_id: int, account: dict):
    """Render crypto account report"""
    st.subheader(f"₿ {account['name']} - Crypto Report")
    
    # Fetch report
    with st.spinner("Generating report..."):
        try:
            report = asyncio.run(
                st.session_state.api_client._request(
                    "GET",
                    f"/api/account-reports/crypto/{account_id}"
                )
            )
        except Exception as e:
            st.error(f"Error generating report: {str(e)}")
            return
    
    # Portfolio summary
    st.markdown("### 💰 Portfolio Summary")
    col1, col2, col3, col4 = st.columns(4)
    
    portfolio = report['portfolio_summary']
    with col1:
        st.metric("Total Invested", f"${portfolio['total_invested']:,.2f}")
    with col2:
        st.metric("Current Value", f"${portfolio['current_value']:,.2f}")
    with col3:
        gain_loss = portfolio['total_gain_loss']
        st.metric("Gain/Loss", f"${gain_loss:,.2f}", delta=f"{portfolio['total_return_percentage']:.2f}%")
    with col4:
        st.metric("Coins", portfolio['number_of_coins'])
    
    st.markdown("---")
    
    # Performance analysis
    st.markdown("### 🎯 Performance Analysis")
    perf = report['performance_analysis']
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Average Return", f"{perf['average_return']:.2f}%")
    with col2:
        st.metric("Unrealized Gains", f"${perf['total_unrealized_gains']:,.2f}")
    with col3:
        st.metric("Unrealized Losses", f"${perf['total_unrealized_losses']:,.2f}")
    
    # Best and worst performers
    col1, col2 = st.columns(2)
    with col1:
        if perf['best_performer']:
            st.success(f"**🏆 Best Performer:** {perf['best_performer']['crypto_name']} (+{perf['best_performer']['gain_loss_percentage']:.2f}%)")
    with col2:
        if perf['worst_performer']:
            st.error(f"**📉 Worst Performer:** {perf['worst_performer']['crypto_name']} ({perf['worst_performer']['gain_loss_percentage']:.2f}%)")
    
    st.markdown("---")
    
    # Holdings table
    st.markdown("### 📊 Holdings Details")
    if report['holdings']:
        df_holdings = pd.DataFrame(report['holdings'])
        display_df = pd.DataFrame({
            'Crypto': df_holdings['crypto_name'] + ' (' + df_holdings['crypto_symbol'] + ')',
            'Amount': df_holdings['amount'].apply(lambda x: f"{x:.8f}"),
            'Buy Price': df_holdings['purchase_price'].apply(lambda x: f"${x:,.2f}"),
            'Current Price': df_holdings['current_price'].apply(lambda x: f"${x:,.2f}"),
            'Total Cost': df_holdings['total_cost'].apply(lambda x: f"${x:,.2f}"),
            'Current Value': df_holdings['current_value'].apply(lambda x: f"${x:,.2f}"),
            'Gain/Loss': df_holdings['gain_loss'].apply(lambda x: f"${x:,.2f}"),
            'Return %': df_holdings['gain_loss_percentage'].apply(lambda x: f"{x:.2f}%"),
            'Weight': df_holdings['weight_in_portfolio'].apply(lambda x: f"{x:.1f}%"),
            'Days Held': df_holdings['days_held']
        })
        st.dataframe(display_df, use_container_width=True, hide_index=True)
        
        # Portfolio allocation pie chart
        st.markdown("### 🥧 Portfolio Allocation")
        fig = px.pie(
            df_holdings,
            values='current_value',
            names='crypto_name',
            title='Holdings by Value'
        )
        st.plotly_chart(fig, use_container_width=True)


def render_credit_card_report(account_id: int, account: dict):
    """Render credit card report"""
    st.subheader(f"💳 {account['name']} - Credit Card Report")
    
    # Date range selector
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", value=date.today() - timedelta(days=365))
    with col2:
        end_date = st.date_input("End Date", value=date.today())
    
    # Fetch report
    with st.spinner("Generating report..."):
        try:
            report = asyncio.run(
                st.session_state.api_client._request(
                    "GET",
                    f"/api/account-reports/credit-card/{account_id}",
                    params={"start_date": str(start_date), "end_date": str(end_date)}
                )
            )
        except Exception as e:
            st.error(f"Error generating report: {str(e)}")
            return
    
    # Credit status
    st.markdown("### 💳 Credit Status")
    credit = report['credit_status']
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Credit Limit", f"${credit['credit_limit']:,.2f}")
    with col2:
        st.metric("Current Balance", f"${credit['current_balance']:,.2f}")
    with col3:
        st.metric("Available Credit", f"${credit['available_credit']:,.2f}")
    with col4:
        st.metric("Utilization", f"{credit['utilization_percentage']:.1f}%")
    
    # Utilization progress bar
    st.progress(min(credit['utilization_percentage'] / 100, 1.0))
    
    st.markdown("---")
    
    # Spending summary
    st.markdown("### 💸 Spending Summary")
    spending = report['spending_summary']
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Charges", f"${spending['total_charges']:,.2f}")
    with col2:
        st.metric("Total Payments", f"${spending['total_payments']:,.2f}")
    with col3:
        st.metric("Net Change", f"${spending['net_change']:,.2f}")
    with col4:
        st.metric("Avg Monthly", f"${spending['average_monthly_spending']:,.2f}")
    
    st.markdown("---")
    
    # Monthly breakdown
    st.markdown("### 📊 Monthly Breakdown")
    if report['monthly_breakdown']:
        df_monthly = pd.DataFrame(report['monthly_breakdown'])
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name='Charges',
            x=df_monthly['month_name'],
            y=df_monthly['charges'],
            marker_color='#F44336'
        ))
        fig.add_trace(go.Bar(
            name='Payments',
            x=df_monthly['month_name'],
            y=df_monthly['payments'],
            marker_color='#4CAF50'
        ))
        fig.update_layout(
            barmode='group',
            xaxis_title="Month",
            yaxis_title="Amount",
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Category breakdown
    st.markdown("### 🏷️ Spending by Category")
    if report['category_breakdown']:
        df_categories = pd.DataFrame(report['category_breakdown'])
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.pie(
                df_categories,
                values='total',
                names='category',
                title='Category Distribution'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.dataframe(
                df_categories.sort_values('total', ascending=False),
                use_container_width=True,
                hide_index=True
            )
    
    st.markdown("---")
    
    # Recommendations
    st.markdown("### 💡 Recommendations")
    for rec in report['recommendations']:
        if "⚠️" in rec:
            st.warning(rec)
        elif "💡" in rec:
            st.info(rec)
        else:
            st.success(rec)
    
    st.markdown("---")
    
    # Top transactions
    st.markdown("### 💰 Top Transactions")
    if report['top_transactions']:
        df_top = pd.DataFrame(report['top_transactions'])
        st.dataframe(df_top, use_container_width=True, hide_index=True)


def render_loan_report(account_id: int, account: dict):
    """Render loan report"""
    st.subheader(f"🏦 {account['name']} - Loan Report")
    
    # Fetch report
    with st.spinner("Generating report..."):
        try:
            report = asyncio.run(
                st.session_state.api_client._request(
                    "GET",
                    f"/api/account-reports/loan/{account_id}"
                )
            )
        except Exception as e:
            st.error(f"Error generating report: {str(e)}")
            return
    
    # Loan details
    st.markdown("### 📋 Loan Details")
    details = report['loan_details']
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Original Amount", f"${details['original_amount']:,.2f}")
    with col2:
        st.metric("Interest Rate", f"{details['interest_rate']}%")
    with col3:
        st.metric("Monthly EMI", f"${details['monthly_emi']:,.2f}")
    with col4:
        st.metric("Duration", f"{details['duration_months']} months")
    
    st.markdown("---")
    
    # Current status
    st.markdown("### 📊 Current Status")
    status = report['current_status']
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Remaining Balance", f"${status['remaining_balance']:,.2f}")
    with col2:
        st.metric("Total Paid", f"${status['total_paid']:,.2f}")
    with col3:
        st.metric("Months Remaining", status['months_remaining'])
    with col4:
        st.metric("Completion", f"{status['completion_percentage']:.1f}%")
    
    # Progress bar
    st.progress(status['completion_percentage'] / 100)
    
    st.markdown("---")
    
    # Interest analysis
    st.markdown("### 💰 Interest Analysis")
    interest = report['interest_analysis']
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Interest Paid", f"${interest['total_interest_paid']:,.2f}")
    with col2:
        st.metric("Interest Remaining", f"${interest['total_interest_remaining']:,.2f}")
    with col3:
        st.metric("Total Interest", f"${interest['total_interest_over_life']:,.2f}")
    with col4:
        st.metric("Effective Cost", f"${interest['effective_cost']:,.2f}")
    
    st.markdown("---")
    
    # Amortization schedule
    st.markdown("### 📅 Amortization Schedule (Next 12 Months)")
    if report['amortization_schedule_next_12_months']:
        df_amort = pd.DataFrame(report['amortization_schedule_next_12_months'])
        df_amort['payment'] = df_amort['payment'].apply(lambda x: f"${x:,.2f}")
        df_amort['principal'] = df_amort['principal'].apply(lambda x: f"${x:,.2f}")
        df_amort['interest'] = df_amort['interest'].apply(lambda x: f"${x:,.2f}")
        df_amort['remaining_balance'] = df_amort['remaining_balance'].apply(lambda x: f"${x:,.2f}")
        
        st.dataframe(df_amort, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # Payment history
    st.markdown("### 📜 Payment History")
    if report['payment_history']:
        df_payments = pd.DataFrame(report['payment_history'])
        st.dataframe(df_payments, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # Projections
    st.markdown("### 🔮 Projections")
    proj = report['projections']
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info(f"**Estimated Payoff Date:** {proj['estimated_payoff_date']}")
    with col2:
        st.info(f"**Total Remaining Payments:** ${proj['total_remaining_payments']:,.2f}")
    with col3:
        st.info(f"**Avg Monthly Principal:** ${proj['average_monthly_principal']:,.2f}")
