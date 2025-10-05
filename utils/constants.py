"""
Application constants and configurations
"""

# Author Information
AUTHOR_NAME = "Lalit Nayyar"
AUTHOR_EMAIL = "lalitnayyar@gmail.com"

# Disclaimer
GLOBAL_DISCLAIMER = """
⚠️ **DISCLAIMER**: This tool is for informational and personal finance tracking purposes only. 
It does not constitute financial advice. Please consult a licensed financial advisor for 
personalized guidance.
"""

# Account Types
ACCOUNT_TYPES = [
    "checking",
    "savings",
    "investment",
    "crypto",
    "credit_card",
    "loan",
    "cash",
    "other"
]

# Transaction Types
TRANSACTION_TYPES = [
    "income",
    "expense",
    "transfer",
    "investment"
]

# Category Types
CATEGORY_TYPES = [
    "income",
    "expense",
    "investment"
]

# Default Categories
DEFAULT_CATEGORIES = {
    "income": [
        {"name": "Salary", "icon": "💼", "color": "#4CAF50"},
        {"name": "Freelance", "icon": "💻", "color": "#8BC34A"},
        {"name": "Investment Returns", "icon": "📈", "color": "#CDDC39"},
        {"name": "Gifts", "icon": "🎁", "color": "#FFC107"},
        {"name": "Other Income", "icon": "💰", "color": "#FF9800"},
    ],
    "expense": [
        {"name": "Food & Dining", "icon": "🍔", "color": "#F44336"},
        {"name": "Transportation", "icon": "🚗", "color": "#E91E63"},
        {"name": "Housing", "icon": "🏠", "color": "#9C27B0"},
        {"name": "Utilities", "icon": "💡", "color": "#673AB7"},
        {"name": "Healthcare", "icon": "🏥", "color": "#3F51B5"},
        {"name": "Entertainment", "icon": "🎬", "color": "#2196F3"},
        {"name": "Shopping", "icon": "🛍️", "color": "#03A9F4"},
        {"name": "Education", "icon": "📚", "color": "#00BCD4"},
        {"name": "Travel", "icon": "✈️", "color": "#009688"},
        {"name": "Insurance", "icon": "🛡️", "color": "#4CAF50"},
        {"name": "Subscriptions", "icon": "📱", "color": "#8BC34A"},
        {"name": "Other Expenses", "icon": "💸", "color": "#CDDC39"},
    ],
    "investment": [
        {"name": "Stocks", "icon": "📊", "color": "#2196F3"},
        {"name": "Bonds", "icon": "📜", "color": "#3F51B5"},
        {"name": "Crypto", "icon": "₿", "color": "#FF9800"},
        {"name": "Real Estate", "icon": "🏢", "color": "#795548"},
        {"name": "Mutual Funds", "icon": "📈", "color": "#4CAF50"},
        {"name": "ETFs", "icon": "📉", "color": "#00BCD4"},
    ]
}

# Report Types
REPORT_TYPES = [
    "income_statement",
    "balance_sheet",
    "category_summary",
    "net_worth",
    "cash_flow"
]

# Date Ranges
DATE_RANGES = {
    "today": "Today",
    "yesterday": "Yesterday",
    "this_week": "This Week",
    "last_week": "Last Week",
    "this_month": "This Month",
    "last_month": "Last Month",
    "this_quarter": "This Quarter",
    "last_quarter": "Last Quarter",
    "this_year": "This Year",
    "last_year": "Last Year",
    "all_time": "All Time",
    "custom": "Custom Range"
}

# Chart Colors
CHART_COLORS = {
    "income": "#4CAF50",
    "expense": "#F44336",
    "investment": "#2196F3",
    "transfer": "#FF9800",
    "primary": "#1976D2",
    "secondary": "#424242",
    "success": "#4CAF50",
    "warning": "#FF9800",
    "danger": "#F44336",
    "info": "#2196F3"
}

# Currency Display Settings
CURRENCY_DISPLAY_DECIMALS = 2
CRYPTO_DISPLAY_DECIMALS = 8

# Pagination
DEFAULT_PAGE_SIZE = 50
MAX_PAGE_SIZE = 1000

# File Upload Limits
MAX_CSV_FILE_SIZE_MB = 10
ALLOWED_FILE_TYPES = ["csv", "xlsx", "xls"]

# Export Settings
EXPORT_FORMATS = ["csv", "xlsx", "pdf"]
PDF_PAGE_SIZE = "A4"
PDF_ORIENTATION = "portrait"

# AI Assistant Settings
AI_WELCOME_MESSAGE = f"""
👋 Hello! I'm your AI Financial Assistant powered by DeepSeek.

{GLOBAL_DISCLAIMER}

I can help you with:
💱 Currency conversions and market trends
💳 Spending analysis and budgeting
📊 Investment insights and portfolio analysis
📈 Wealth tracking and net worth calculations
🧾 Custom report generation

How can I assist you today?
"""

# Agent Prompts
AGENT_SYSTEM_PROMPTS = {
    "currency": """You are a Currency & Markets Agent specializing in foreign exchange, 
    cryptocurrency prices, and market trends. Provide accurate currency conversions and 
    market insights.""",
    
    "spending": """You are a Spending Advisor Agent helping users understand their expenses, 
    identify spending patterns, and provide budgeting recommendations.""",
    
    "investment": """You are an Investment Analyst Agent providing portfolio analysis, 
    ROI calculations, and investment strategy suggestions. Always include disclaimers 
    that you don't provide financial advice.""",
    
    "wealth": """You are a Wealth Tracker Agent helping users monitor their net worth, 
    asset allocation, and financial progress over time.""",
    
    "report": """You are a Report Generator Agent creating custom financial reports, 
    summaries, and exports based on user data."""
}

# UI Messages
UI_MESSAGES = {
    "loading": "⏳ Loading...",
    "success": "✅ Success!",
    "error": "❌ Error occurred",
    "warning": "⚠️ Warning",
    "info": "ℹ️ Information",
    "no_data": "📭 No data available",
    "processing": "⚙️ Processing...",
    "saved": "💾 Saved successfully",
    "deleted": "🗑️ Deleted successfully",
    "updated": "✏️ Updated successfully"
}

# API Response Messages
API_MESSAGES = {
    "transaction_created": "Transaction created successfully",
    "transaction_updated": "Transaction updated successfully",
    "transaction_deleted": "Transaction deleted successfully",
    "account_created": "Account created successfully",
    "account_updated": "Account updated successfully",
    "account_deleted": "Account deleted successfully",
    "fx_sync_success": "Exchange rates synced successfully",
    "fx_sync_failed": "Failed to sync exchange rates",
    "invalid_currency": "Invalid currency code",
    "invalid_amount": "Invalid amount",
    "insufficient_balance": "Insufficient balance"
}
