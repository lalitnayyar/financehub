"""
Formatting utilities for frontend display
"""
from datetime import date, datetime
from typing import Optional
from utils.currencies import format_currency as currency_format


def format_currency(amount: float, currency_code: str) -> str:
    """Format currency amount"""
    return currency_format(amount, currency_code)


def format_date(date_obj: date) -> str:
    """Format date for display"""
    if isinstance(date_obj, str):
        date_obj = datetime.fromisoformat(date_obj).date()
    return date_obj.strftime("%Y-%m-%d")


def format_datetime(dt: datetime) -> str:
    """Format datetime for display"""
    if isinstance(dt, str):
        dt = datetime.fromisoformat(dt)
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def format_percentage(value: float, decimals: int = 2) -> str:
    """Format percentage"""
    return f"{value:.{decimals}f}%"


def format_number(value: float, decimals: int = 2) -> str:
    """Format number with thousand separators"""
    return f"{value:,.{decimals}f}"


def format_transaction_type(txn_type: str) -> str:
    """Format transaction type for display"""
    type_map = {
        "income": "💰 Income",
        "expense": "💸 Expense",
        "transfer": "↔️ Transfer",
        "investment": "📈 Investment"
    }
    return type_map.get(txn_type, txn_type.capitalize())


def format_account_type(acc_type: str) -> str:
    """Format account type for display"""
    type_map = {
        "checking": "💳 Checking",
        "savings": "🏦 Savings",
        "investment": "📈 Investment",
        "crypto": "₿ Crypto",
        "credit_card": "💳 Credit Card",
        "loan": "🏦 Loan",
        "cash": "💵 Cash",
        "other": "📊 Other"
    }
    return type_map.get(acc_type, acc_type.replace("_", " ").title())


def truncate_text(text: str, max_length: int = 50) -> str:
    """Truncate text with ellipsis"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def format_large_number(value: float) -> str:
    """Format large numbers with K, M, B suffixes"""
    if abs(value) >= 1_000_000_000:
        return f"{value/1_000_000_000:.2f}B"
    elif abs(value) >= 1_000_000:
        return f"{value/1_000_000:.2f}M"
    elif abs(value) >= 1_000:
        return f"{value/1_000:.2f}K"
    else:
        return f"{value:.2f}"
