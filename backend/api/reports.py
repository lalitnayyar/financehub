"""
Reports API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date, datetime, timedelta

from ..database import get_db
from ..schemas import (
    IncomeStatementReport, BalanceSheetReport, NetWorthReport,
    ReportRequest, DateRangeFilter
)
from ..crud import (
    get_income_statement, get_balance_sheet,
    get_category_summary, get_net_worth_over_time,
    get_user
)

router = APIRouter()


def parse_date_range(period: Optional[str], start_date: Optional[date], end_date: Optional[date]):
    """Parse date range from period or explicit dates"""
    today = date.today()
    
    if period:
        if period == "today":
            return today, today
        elif period == "yesterday":
            yesterday = today - timedelta(days=1)
            return yesterday, yesterday
        elif period == "this_week":
            start = today - timedelta(days=today.weekday())
            return start, today
        elif period == "last_week":
            start = today - timedelta(days=today.weekday() + 7)
            end = start + timedelta(days=6)
            return start, end
        elif period == "this_month":
            start = today.replace(day=1)
            return start, today
        elif period == "last_month":
            first_this_month = today.replace(day=1)
            last_day_last_month = first_this_month - timedelta(days=1)
            first_last_month = last_day_last_month.replace(day=1)
            return first_last_month, last_day_last_month
        elif period == "this_quarter":
            quarter = (today.month - 1) // 3
            start = date(today.year, quarter * 3 + 1, 1)
            return start, today
        elif period == "this_year":
            start = date(today.year, 1, 1)
            return start, today
        elif period == "last_year":
            start = date(today.year - 1, 1, 1)
            end = date(today.year - 1, 12, 31)
            return start, end
    
    # Use explicit dates or default to this month
    if not start_date:
        start_date = today.replace(day=1)
    if not end_date:
        end_date = today
    
    return start_date, end_date


@router.get("/income-statement", response_model=IncomeStatementReport)
def get_income_statement_report(
    user_id: int,
    period: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    base_currency: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Generate income statement report"""
    # Get user
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Use user's base currency if not specified
    if not base_currency:
        base_currency = user.base_currency
    
    # Parse date range
    start, end = parse_date_range(period, start_date, end_date)
    
    # Generate report
    report = get_income_statement(db, user_id, start, end, base_currency)
    
    return report


@router.get("/balance-sheet", response_model=BalanceSheetReport)
def get_balance_sheet_report(
    user_id: int,
    base_currency: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Generate balance sheet report"""
    # Get user
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Use user's base currency if not specified
    if not base_currency:
        base_currency = user.base_currency
    
    # Generate report
    report = get_balance_sheet(db, user_id, base_currency)
    
    return report


@router.get("/category-summary")
def get_category_summary_report(
    user_id: int,
    period: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    category_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get category summary report"""
    # Get user
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Parse date range
    start, end = parse_date_range(period, start_date, end_date)
    
    # Generate summary
    summary = get_category_summary(db, user_id, start, end, category_type)
    
    return {
        "user_id": user_id,
        "period": f"{start} to {end}",
        "category_type": category_type,
        "categories": summary
    }


@router.get("/net-worth", response_model=NetWorthReport)
def get_net_worth_report(
    user_id: int,
    period: Optional[str] = "this_year",
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    interval: str = Query(default="month", regex="^(day|week|month|year)$"),
    base_currency: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get net worth over time report"""
    # Get user
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Use user's base currency if not specified
    if not base_currency:
        base_currency = user.base_currency
    
    # Parse date range
    start, end = parse_date_range(period, start_date, end_date)
    
    # Generate report
    data_points = get_net_worth_over_time(db, user_id, start, end, base_currency, interval)
    
    # Calculate changes
    current_net_worth = data_points[-1]["net_worth"] if data_points else 0.0
    previous_net_worth = data_points[0]["net_worth"] if data_points else 0.0
    change_amount = current_net_worth - previous_net_worth
    change_percentage = (change_amount / previous_net_worth * 100) if previous_net_worth != 0 else 0.0
    
    return {
        "data_points": data_points,
        "current_net_worth": current_net_worth,
        "change_amount": change_amount,
        "change_percentage": change_percentage,
        "currency": base_currency
    }


@router.get("/cash-flow")
def get_cash_flow_report(
    user_id: int,
    period: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    base_currency: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get cash flow report"""
    # Get user
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Use user's base currency if not specified
    if not base_currency:
        base_currency = user.base_currency
    
    # Parse date range
    start, end = parse_date_range(period, start_date, end_date)
    
    # Get income statement (contains income and expenses)
    income_statement = get_income_statement(db, user_id, start, end, base_currency)
    
    return {
        "user_id": user_id,
        "period": f"{start} to {end}",
        "currency": base_currency,
        "cash_inflow": income_statement["total_income"],
        "cash_outflow": income_statement["total_expenses"],
        "net_cash_flow": income_statement["net_income"]
    }
