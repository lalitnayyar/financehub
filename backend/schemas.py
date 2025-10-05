"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal


# ============================================================================
# User Schemas
# ============================================================================

class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    base_currency: str = Field(default="USD", min_length=3, max_length=3)


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    base_currency: Optional[str] = Field(None, min_length=3, max_length=3)


class User(UserBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# ============================================================================
# Account Schemas
# ============================================================================

class AccountBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    currency_code: str = Field(..., min_length=3, max_length=10)
    account_type: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = None
    is_active: bool = True
    
    # Bank/Institution details
    bank_name: Optional[str] = Field(None, max_length=200)
    branch_name: Optional[str] = Field(None, max_length=200)
    account_number: Optional[str] = Field(None, max_length=100)
    
    # Investment provider
    provider_name: Optional[str] = Field(None, max_length=200)
    
    # Credit/Loan details
    credit_limit: Optional[float] = Field(None, ge=0)
    loan_amount: Optional[float] = Field(None, ge=0)
    loan_start_date: Optional[date] = None
    loan_duration_months: Optional[int] = Field(None, ge=1)
    monthly_emi: Optional[float] = Field(None, ge=0)
    interest_rate: Optional[float] = Field(None, ge=0)


class AccountCreate(AccountBase):
    user_id: int


class AccountUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    is_active: Optional[bool] = None
    bank_name: Optional[str] = None
    branch_name: Optional[str] = None
    account_number: Optional[str] = None
    provider_name: Optional[str] = None
    credit_limit: Optional[float] = None
    loan_amount: Optional[float] = None
    loan_start_date: Optional[date] = None
    loan_duration_months: Optional[int] = None
    monthly_emi: Optional[float] = None
    interest_rate: Optional[float] = None


class Account(AccountBase):
    id: int
    user_id: int
    balance: float
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# ============================================================================
# Transaction Schemas
# ============================================================================

class TransactionBase(BaseModel):
    amount: float = Field(..., gt=0)
    currency_code: str = Field(..., min_length=3, max_length=10)
    date: date
    category_id: Optional[int] = None
    description: Optional[str] = None
    transaction_type: str = Field(..., min_length=1, max_length=50)
    reference: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None


class TransactionCreate(TransactionBase):
    account_id: int
    fx_rate_to_base: Optional[float] = None  # Will be auto-fetched if not provided


class TransactionUpdate(BaseModel):
    amount: Optional[float] = Field(None, gt=0)
    date: Optional[date] = None
    category_id: Optional[int] = None
    description: Optional[str] = None
    transaction_type: Optional[str] = None
    reference: Optional[str] = None
    notes: Optional[str] = None


class Transaction(TransactionBase):
    id: int
    account_id: int
    fx_rate_to_base: float
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class TransactionWithDetails(Transaction):
    """Transaction with account and category details"""
    account_name: Optional[str] = None
    category_name: Optional[str] = None
    amount_base: Optional[float] = None  # Amount in base currency


# ============================================================================
# Category Schemas
# ============================================================================

class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    type: str = Field(..., min_length=1, max_length=50)
    icon: Optional[str] = Field(None, max_length=10)
    color: Optional[str] = Field(None, max_length=7)
    description: Optional[str] = None
    is_active: bool = True


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    icon: Optional[str] = None
    color: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class Category(CategoryBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# FX Rate Schemas
# ============================================================================

class FXRateBase(BaseModel):
    base_currency: str = Field(..., min_length=3, max_length=10)
    target_currency: str = Field(..., min_length=3, max_length=10)
    rate: float = Field(..., gt=0)
    source: Optional[str] = Field(None, max_length=50)


class FXRateCreate(FXRateBase):
    pass


class FXRate(FXRateBase):
    id: int
    timestamp: datetime
    
    class Config:
        from_attributes = True


class FXRateRequest(BaseModel):
    """Request to get or sync FX rates"""
    base_currency: str = Field(..., min_length=3, max_length=10)
    target_currencies: List[str] = Field(..., min_items=1)


class ConversionRequest(BaseModel):
    """Request to convert currency"""
    amount: float = Field(..., gt=0)
    from_currency: str = Field(..., min_length=3, max_length=10)
    to_currency: str = Field(..., min_length=3, max_length=10)


class ConversionResponse(BaseModel):
    """Response for currency conversion"""
    amount: float
    from_currency: str
    to_currency: str
    converted_amount: float
    fx_rate: float
    timestamp: datetime


# ============================================================================
# Budget Schemas
# ============================================================================

class BudgetBase(BaseModel):
    category_id: Optional[int] = None
    amount: float = Field(..., gt=0)
    currency_code: str = Field(..., min_length=3, max_length=10)
    period: str = Field(..., min_length=1, max_length=20)
    start_date: date
    end_date: Optional[date] = None
    is_active: bool = True


class BudgetCreate(BudgetBase):
    user_id: int


class BudgetUpdate(BaseModel):
    amount: Optional[float] = Field(None, gt=0)
    end_date: Optional[date] = None
    is_active: Optional[bool] = None


class Budget(BudgetBase):
    id: int
    user_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# Goal Schemas
# ============================================================================

class GoalBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    target_amount: float = Field(..., gt=0)
    current_amount: float = Field(default=0.0, ge=0)
    currency_code: str = Field(..., min_length=3, max_length=10)
    target_date: Optional[date] = None
    description: Optional[str] = None


class GoalCreate(GoalBase):
    user_id: int


class GoalUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    current_amount: Optional[float] = Field(None, ge=0)
    target_date: Optional[date] = None
    description: Optional[str] = None
    is_completed: Optional[bool] = None


class Goal(GoalBase):
    id: int
    user_id: int
    is_completed: bool
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# ============================================================================
# Report Schemas
# ============================================================================

class DateRangeFilter(BaseModel):
    """Date range filter for reports"""
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    period: Optional[str] = None  # today, this_week, this_month, etc.


class ReportRequest(BaseModel):
    """Generic report request"""
    user_id: int
    date_range: Optional[DateRangeFilter] = None
    base_currency: Optional[str] = None
    category_ids: Optional[List[int]] = None
    account_ids: Optional[List[int]] = None


class CategorySummary(BaseModel):
    """Category summary for reports"""
    category_id: Optional[int]
    category_name: str
    total_amount: float
    transaction_count: int
    percentage: float


class IncomeStatementReport(BaseModel):
    """Income statement report"""
    total_income: float
    total_expenses: float
    net_income: float
    currency: str
    period: str
    categories: List[CategorySummary]


class BalanceSheetReport(BaseModel):
    """Balance sheet report"""
    total_assets: float
    total_liabilities: float
    net_worth: float
    currency: str
    accounts_by_type: dict


class NetWorthPoint(BaseModel):
    """Net worth data point"""
    date: date
    net_worth: float
    currency: str


class NetWorthReport(BaseModel):
    """Net worth over time report"""
    data_points: List[NetWorthPoint]
    current_net_worth: float
    change_amount: float
    change_percentage: float
    currency: str


# ============================================================================
# Chat/AI Schemas
# ============================================================================

class ChatMessage(BaseModel):
    """Chat message"""
    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str = Field(..., min_length=1)
    timestamp: Optional[datetime] = None


class ChatRequest(BaseModel):
    """Chat request to AI assistant"""
    user_id: int
    message: str = Field(..., min_length=1)
    conversation_history: Optional[List[ChatMessage]] = []


class ChatResponse(BaseModel):
    """Chat response from AI assistant"""
    message: str
    agent_used: Optional[str] = None
    timestamp: datetime
    metadata: Optional[dict] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


# ============================================================================
# Bulk Import Schemas
# ============================================================================

class BulkTransactionImport(BaseModel):
    """Bulk transaction import"""
    account_id: int
    transactions: List[TransactionCreate]


class ImportResult(BaseModel):
    """Import result"""
    success_count: int
    error_count: int
    errors: List[dict]


# ============================================================================
# Response Wrappers
# ============================================================================

class ResponseModel(BaseModel):
    """Generic API response wrapper"""
    success: bool
    message: str
    data: Optional[dict] = None


class PaginatedResponse(BaseModel):
    """Paginated response"""
    items: List[dict]
    total: int
    page: int
    page_size: int
    total_pages: int


# ============================================================================
# Stock Holding Schemas
# ============================================================================

class StockHoldingBase(BaseModel):
    stock_name: str = Field(..., min_length=1, max_length=200)
    stock_code: str = Field(..., min_length=1, max_length=20)
    number_of_shares: float = Field(..., gt=0)
    purchase_price: float = Field(..., gt=0)
    purchase_date: date
    current_price: Optional[float] = Field(None, gt=0)
    currency_code: str = Field(..., min_length=3, max_length=10)
    notes: Optional[str] = None


class StockHoldingCreate(StockHoldingBase):
    account_id: int


class StockHoldingUpdate(BaseModel):
    stock_name: Optional[str] = None
    number_of_shares: Optional[float] = Field(None, gt=0)
    current_price: Optional[float] = Field(None, gt=0)
    notes: Optional[str] = None


class StockHolding(StockHoldingBase):
    id: int
    account_id: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# ============================================================================
# Crypto Holding Schemas
# ============================================================================

class CryptoHoldingBase(BaseModel):
    crypto_name: str = Field(..., min_length=1, max_length=100)
    crypto_symbol: str = Field(..., min_length=1, max_length=20)
    wallet_address: Optional[str] = Field(None, max_length=200)
    number_of_coins: float = Field(..., gt=0)
    purchase_price: float = Field(..., gt=0)
    purchase_date: date
    current_price: Optional[float] = Field(None, gt=0)
    currency_code: str = Field(..., min_length=3, max_length=10)
    notes: Optional[str] = None


class CryptoHoldingCreate(CryptoHoldingBase):
    account_id: int


class CryptoHoldingUpdate(BaseModel):
    crypto_name: Optional[str] = None
    wallet_address: Optional[str] = None
    number_of_coins: Optional[float] = Field(None, gt=0)
    current_price: Optional[float] = Field(None, gt=0)
    notes: Optional[str] = None


class CryptoHolding(CryptoHoldingBase):
    id: int
    account_id: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True
