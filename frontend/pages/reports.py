"""
Reports Page - Financial reports and analytics
"""
import streamlit as st
import asyncio
import plotly.graph_objects as go
import plotly.express as px
from datetime import date, timedelta
import pandas as pd
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


def render_reports():
    """Render reports page"""
    st.header("📈 Financial Reports")
    
    # Report type selector
    report_type = st.selectbox(
        "Select Report",
        ["Income Statement", "Balance Sheet", "Category Summary", "Cash Flow", "Account-Specific Reports"]
    )
    
    st.markdown("---")
    
    if report_type == "Income Statement":
        render_income_statement()
    elif report_type == "Balance Sheet":
        render_balance_sheet()
    elif report_type == "Category Summary":
        render_category_summary()
    elif report_type == "Cash Flow":
        render_cash_flow()
    elif report_type == "Account-Specific Reports":
        from frontend.pages.account_reports_page import render_account_reports
        render_account_reports()


def render_income_statement():
    """Render income statement report"""
    st.subheader("💰 Income Statement")
    
    # Period selector
    col1, col2, col3 = st.columns(3)
    with col1:
        period = st.selectbox(
            "Period",
            ["this_month", "last_month", "this_quarter", "this_year", "last_year", "custom"]
        )
    
    start_date = None
    end_date = None
    if period == "custom":
        with col2:
            start_date = st.date_input("Start Date", value=date.today() - timedelta(days=30))
        with col3:
            end_date = st.date_input("End Date", value=date.today())
    
    # Fetch report
    with st.spinner("Generating report..."):
        try:
            report = asyncio.run(
                st.session_state.api_client.get_income_statement(
                    user_id=st.session_state.user_id,
                    period=period if period != "custom" else None,
                    start_date=start_date,
                    end_date=end_date,
                    base_currency=st.session_state.base_currency
                )
            )
        except Exception as e:
            st.error(f"Error generating report: {str(e)}")
            return
    
    # Display metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Total Income",
            f"{report['currency']} {report['total_income']:,.2f}",
            delta=None
        )
    
    with col2:
        st.metric(
            "Total Expenses",
            f"{report['currency']} {report['total_expenses']:,.2f}",
            delta=None
        )
    
    with col3:
        net_income = report['net_income']
        delta_color = "normal" if net_income >= 0 else "inverse"
        st.metric(
            "Net Income",
            f"{report['currency']} {net_income:,.2f}",
            delta=f"{'+' if net_income >= 0 else ''}{net_income:,.2f}",
            delta_color=delta_color
        )
    
    st.markdown("---")
    
    # Category breakdown
    if report.get('categories'):
        st.subheader("Category Breakdown")
        
        # Create DataFrame
        df = pd.DataFrame(report['categories'])
        
        # Pie chart
        fig = px.pie(
            df,
            values='total',
            names='name',
            title='Expenses by Category',
            hole=0.4
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
        
        # Table
        st.dataframe(df, use_container_width=True, hide_index=True)


def render_balance_sheet():
    """Render balance sheet report"""
    st.subheader("📊 Balance Sheet")
    
    # Fetch report
    with st.spinner("Generating report..."):
        try:
            report = asyncio.run(
                st.session_state.api_client.get_balance_sheet(
                    user_id=st.session_state.user_id,
                    base_currency=st.session_state.base_currency
                )
            )
        except Exception as e:
            st.error(f"Error generating report: {str(e)}")
            return
    
    # Display metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Total Assets",
            f"{report['currency']} {report['total_assets']:,.2f}"
        )
    
    with col2:
        st.metric(
            "Total Liabilities",
            f"{report['currency']} {report['total_liabilities']:,.2f}"
        )
    
    with col3:
        st.metric(
            "Net Worth",
            f"{report['currency']} {report['net_worth']:,.2f}"
        )
    
    st.markdown("---")
    
    # Account breakdown
    if report.get('accounts_by_type'):
        st.subheader("Accounts by Type")
        
        accounts_data = report['accounts_by_type']
        
        # Bar chart
        fig = go.Figure(data=[
            go.Bar(
                x=list(accounts_data.keys()),
                y=list(accounts_data.values()),
                marker_color=px.colors.qualitative.Set2
            )
        ])
        fig.update_layout(
            title="Account Balances by Type",
            xaxis_title="Account Type",
            yaxis_title=f"Balance ({report['currency']})",
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)


def render_category_summary():
    """Render category summary report"""
    st.subheader("📋 Category Summary")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        period = st.selectbox(
            "Period",
            ["this_month", "last_month", "this_quarter", "this_year", "custom"],
            key="category_period"
        )
    
    with col2:
        category_type = st.selectbox(
            "Category Type",
            ["All", "income", "expense", "investment"]
        )
    
    start_date = None
    end_date = None
    if period == "custom":
        with col3:
            start_date = st.date_input("Start Date", value=date.today() - timedelta(days=30), key="cat_start")
        end_date = st.date_input("End Date", value=date.today(), key="cat_end")
    
    # Fetch report
    with st.spinner("Generating report..."):
        try:
            report = asyncio.run(
                st.session_state.api_client.get_category_summary(
                    user_id=st.session_state.user_id,
                    period=period if period != "custom" else None,
                    start_date=start_date,
                    end_date=end_date,
                    category_type=None if category_type == "All" else category_type
                )
            )
        except Exception as e:
            st.error(f"Error generating report: {str(e)}")
            return
    
    if report.get('categories'):
        categories = report['categories']
        df = pd.DataFrame(categories)
        
        # Pie chart
        fig = px.pie(
            df,
            values='total_amount',
            names='category_name',
            title=f'Spending by Category - {report["period"]}',
            hole=0.4
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Table
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No data available for the selected period.")


def render_cash_flow():
    """Render cash flow report"""
    st.subheader("💸 Cash Flow")
    
    # Period selector
    period = st.selectbox(
        "Period",
        ["this_month", "last_month", "this_quarter", "this_year"],
        key="cashflow_period"
    )
    
    # Fetch report
    with st.spinner("Generating report..."):
        try:
            # Using income statement endpoint for cash flow
            report = asyncio.run(
                st.session_state.api_client.get_income_statement(
                    user_id=st.session_state.user_id,
                    period=period,
                    base_currency=st.session_state.base_currency
                )
            )
        except Exception as e:
            st.error(f"Error generating report: {str(e)}")
            return
    
    # Display metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "💰 Cash Inflow",
            f"{report['currency']} {report['total_income']:,.2f}"
        )
    
    with col2:
        st.metric(
            "💸 Cash Outflow",
            f"{report['currency']} {report['total_expenses']:,.2f}"
        )
    
    with col3:
        net_flow = report['net_income']
        st.metric(
            "📊 Net Cash Flow",
            f"{report['currency']} {net_flow:,.2f}",
            delta=f"{'+' if net_flow >= 0 else ''}{net_flow:,.2f}"
        )
    
    # Waterfall chart
    fig = go.Figure(go.Waterfall(
        name="Cash Flow",
        orientation="v",
        measure=["relative", "relative", "total"],
        x=["Cash Inflow", "Cash Outflow", "Net Cash Flow"],
        y=[report['total_income'], -report['total_expenses'], net_flow],
        connector={"line": {"color": "rgb(63, 63, 63)"}},
    ))
    
    fig.update_layout(
        title="Cash Flow Analysis",
        showlegend=False,
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
