"""
SQLAlchemy database models for multi-currency finance tracking
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Date, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

from .database import Base


class User(Base):
    """User model for multi-user support"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    base_currency = Column(String(3), nullable=False, default="USD")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    accounts = relationship("Account", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User(id={self.id}, name='{self.name}', email='{self.email}')>"


class Account(Base):
    """Account model for multi-currency accounts"""
    __tablename__ = "accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(100), nullable=False)
    currency_code = Column(String(10), nullable=False, index=True)
    account_type = Column(String(50), nullable=False)  # checking, savings, investment, crypto, etc.
    balance = Column(Float, default=0.0)
    description = Column(Text, nullable=True)
    is_active = Column(Integer, default=1)  # SQLite doesn't have boolean
    
    # Bank/Institution details
    bank_name = Column(String(200), nullable=True)
    branch_name = Column(String(200), nullable=True)
    account_number = Column(String(100), nullable=True)
    
    # Investment provider details
    provider_name = Column(String(200), nullable=True)  # For investment accounts
    
    # Credit/Loan details
    credit_limit = Column(Float, nullable=True)  # For credit cards
    loan_amount = Column(Float, nullable=True)  # For loans
    loan_start_date = Column(Date, nullable=True)
    loan_duration_months = Column(Integer, nullable=True)
    monthly_emi = Column(Float, nullable=True)
    interest_rate = Column(Float, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="accounts")
    transactions = relationship("Transaction", back_populates="account", cascade="all, delete-orphan")
    stock_holdings = relationship("StockHolding", back_populates="account", cascade="all, delete-orphan")
    crypto_holdings = relationship("CryptoHolding", back_populates="account", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_account_user_currency', 'user_id', 'currency_code'),
    )
    
    def __repr__(self):
        return f"<Account(id={self.id}, name='{self.name}', currency='{self.currency_code}', balance={self.balance})>"


class Transaction(Base):
    """Transaction model with multi-currency support"""
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    currency_code = Column(String(10), nullable=False, index=True)
    fx_rate_to_base = Column(Float, nullable=False)  # Exchange rate at transaction time
    date = Column(Date, nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True, index=True)
    description = Column(Text, nullable=True)
    transaction_type = Column(String(50), nullable=False, index=True)  # income, expense, transfer, investment
    reference = Column(String(100), nullable=True)  # External reference number
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    account = relationship("Account", back_populates="transactions")
    category = relationship("Category", back_populates="transactions")
    
    # Indexes for common queries
    __table_args__ = (
        Index('idx_transaction_date_type', 'date', 'transaction_type'),
        Index('idx_transaction_account_date', 'account_id', 'date'),
        Index('idx_transaction_category_date', 'category_id', 'date'),
    )
    
    def __repr__(self):
        return f"<Transaction(id={self.id}, amount={self.amount} {self.currency_code}, type='{self.transaction_type}')>"


class Category(Base):
    """Category model for transaction categorization"""
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    type = Column(String(50), nullable=False, index=True)  # income, expense, investment
    icon = Column(String(10), nullable=True)  # Emoji icon
    color = Column(String(7), nullable=True)  # Hex color code
    description = Column(Text, nullable=True)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    transactions = relationship("Transaction", back_populates="category")
    
    def __repr__(self):
        return f"<Category(id={self.id}, name='{self.name}', type='{self.type}')>"


class FXRate(Base):
    """Foreign exchange rate model with caching"""
    __tablename__ = "fx_rates"
    
    id = Column(Integer, primary_key=True, index=True)
    base_currency = Column(String(10), nullable=False, index=True)
    target_currency = Column(String(10), nullable=False, index=True)
    rate = Column(Float, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    source = Column(String(50), nullable=True)  # API source: exchangerate-api, coingecko, etc.
    
    # Indexes for efficient lookups
    __table_args__ = (
        Index('idx_fx_pair', 'base_currency', 'target_currency'),
        Index('idx_fx_pair_timestamp', 'base_currency', 'target_currency', 'timestamp'),
    )
    
    def __repr__(self):
        return f"<FXRate({self.base_currency}/{self.target_currency}={self.rate}, source='{self.source}')>"


class Budget(Base):
    """Budget model for spending limits"""
    __tablename__ = "budgets"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True, index=True)
    amount = Column(Float, nullable=False)
    currency_code = Column(String(10), nullable=False)
    period = Column(String(20), nullable=False)  # monthly, quarterly, yearly
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User")
    category = relationship("Category")
    
    def __repr__(self):
        return f"<Budget(id={self.id}, amount={self.amount} {self.currency_code}, period='{self.period}')>"


class Goal(Base):
    """Financial goal model"""
    __tablename__ = "goals"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    target_amount = Column(Float, nullable=False)
    current_amount = Column(Float, default=0.0)
    currency_code = Column(String(10), nullable=False)
    target_date = Column(Date, nullable=True)
    description = Column(Text, nullable=True)
    is_completed = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User")
    
    def __repr__(self):
        return f"<Goal(id={self.id}, name='{self.name}', target={self.target_amount} {self.currency_code})>"


class RecurringTransaction(Base):
    """Recurring transaction template"""
    __tablename__ = "recurring_transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    currency_code = Column(String(10), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    description = Column(Text, nullable=True)
    transaction_type = Column(String(50), nullable=False)
    frequency = Column(String(20), nullable=False)  # daily, weekly, monthly, yearly
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)
    last_executed = Column(Date, nullable=True)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    account = relationship("Account")
    category = relationship("Category")
    
    def __repr__(self):
        return f"<RecurringTransaction(id={self.id}, amount={self.amount}, frequency='{self.frequency}')>"


class StockHolding(Base):
    """Stock holdings for investment accounts"""
    __tablename__ = "stock_holdings"
    
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False, index=True)
    stock_name = Column(String(200), nullable=False)
    stock_code = Column(String(20), nullable=False, index=True)  # Ticker symbol
    number_of_shares = Column(Float, nullable=False)
    purchase_price = Column(Float, nullable=False)
    purchase_date = Column(Date, nullable=False)
    current_price = Column(Float, nullable=True)  # Updated periodically
    currency_code = Column(String(10), nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    account = relationship("Account", back_populates="stock_holdings")
    
    # Indexes
    __table_args__ = (
        Index('idx_stock_account_code', 'account_id', 'stock_code'),
    )
    
    def __repr__(self):
        return f"<StockHolding(id={self.id}, stock='{self.stock_code}', shares={self.number_of_shares})>"


class CryptoHolding(Base):
    """Cryptocurrency holdings"""
    __tablename__ = "crypto_holdings"
    
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False, index=True)
    crypto_name = Column(String(100), nullable=False)
    crypto_symbol = Column(String(20), nullable=False, index=True)  # BTC, ETH, etc.
    wallet_address = Column(String(200), nullable=True)
    number_of_coins = Column(Float, nullable=False)
    purchase_price = Column(Float, nullable=False)
    purchase_date = Column(Date, nullable=False)
    current_price = Column(Float, nullable=True)  # Updated periodically
    currency_code = Column(String(10), nullable=False)  # Currency for prices
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    account = relationship("Account", back_populates="crypto_holdings")
    
    # Indexes
    __table_args__ = (
        Index('idx_crypto_account_symbol', 'account_id', 'crypto_symbol'),
    )
    
    def __repr__(self):
        return f"<CryptoHolding(id={self.id}, crypto='{self.crypto_symbol}', amount={self.number_of_coins})>"
