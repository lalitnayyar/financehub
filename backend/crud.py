"""
CRUD operations for database models
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, extract
from typing import List, Optional, Dict
from datetime import datetime, date, timedelta
import logging

from . import models, schemas
from utils.constants import DEFAULT_CATEGORIES

logger = logging.getLogger(__name__)


# ============================================================================
# User CRUD
# ============================================================================

def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    """Create a new user"""
    db_user = models.User(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Initialize default categories for user
    initialize_default_categories(db)
    
    return db_user


def get_user(db: Session, user_id: int) -> Optional[models.User]:
    """Get user by ID"""
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    """Get user by email"""
    return db.query(models.User).filter(models.User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[models.User]:
    """Get list of users"""
    return db.query(models.User).offset(skip).limit(limit).all()


def update_user(db: Session, user_id: int, user_update: schemas.UserUpdate) -> Optional[models.User]:
    """Update user"""
    db_user = get_user(db, user_id)
    if not db_user:
        return None
    
    update_data = user_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_user, field, value)
    
    db.commit()
    db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: int) -> bool:
    """Delete user"""
    db_user = get_user(db, user_id)
    if not db_user:
        return False
    
    db.delete(db_user)
    db.commit()
    return True


# ============================================================================
# Account CRUD
# ============================================================================

def create_account(db: Session, account: schemas.AccountCreate) -> models.Account:
    """Create a new account"""
    db_account = models.Account(**account.dict())
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    return db_account


def get_account(db: Session, account_id: int) -> Optional[models.Account]:
    """Get account by ID"""
    return db.query(models.Account).filter(models.Account.id == account_id).first()


def get_accounts(
    db: Session,
    user_id: Optional[int] = None,
    currency_code: Optional[str] = None,
    account_type: Optional[str] = None,
    is_active: bool = True,
    skip: int = 0,
    limit: int = 100
) -> List[models.Account]:
    """Get list of accounts with filters"""
    query = db.query(models.Account)
    
    if user_id is not None:
        query = query.filter(models.Account.user_id == user_id)
    if currency_code:
        query = query.filter(models.Account.currency_code == currency_code)
    if account_type:
        query = query.filter(models.Account.account_type == account_type)
    if is_active is not None:
        query = query.filter(models.Account.is_active == (1 if is_active else 0))
    
    return query.offset(skip).limit(limit).all()


def update_account(db: Session, account_id: int, account_update: schemas.AccountUpdate) -> Optional[models.Account]:
    """Update account"""
    db_account = get_account(db, account_id)
    if not db_account:
        return None
    
    update_data = account_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        if field == "is_active":
            value = 1 if value else 0
        setattr(db_account, field, value)
    
    db.commit()
    db.refresh(db_account)
    return db_account


def delete_account(db: Session, account_id: int) -> bool:
    """Delete account"""
    db_account = get_account(db, account_id)
    if not db_account:
        return False
    
    db.delete(db_account)
    db.commit()
    return True


def update_account_balance(db: Session, account_id: int, amount: float, operation: str = "add") -> Optional[models.Account]:
    """Update account balance"""
    db_account = get_account(db, account_id)
    if not db_account:
        return None
    
    if operation == "add":
        db_account.balance += amount
    elif operation == "subtract":
        db_account.balance -= amount
    elif operation == "set":
        db_account.balance = amount
    
    db.commit()
    db.refresh(db_account)
    return db_account


# ============================================================================
# Transaction CRUD
# ============================================================================

def create_transaction(db: Session, transaction: schemas.TransactionCreate) -> models.Transaction:
    """Create a new transaction"""
    db_transaction = models.Transaction(**transaction.dict())
    db.add(db_transaction)
    
    # Update account balance
    account = get_account(db, transaction.account_id)
    if account:
        if transaction.transaction_type == "income":
            account.balance += transaction.amount
        elif transaction.transaction_type == "expense":
            account.balance -= transaction.amount
    
    db.commit()
    db.refresh(db_transaction)
    return db_transaction


def get_transaction(db: Session, transaction_id: int) -> Optional[models.Transaction]:
    """Get transaction by ID"""
    return db.query(models.Transaction).filter(models.Transaction.id == transaction_id).first()


def get_transactions(
    db: Session,
    account_id: Optional[int] = None,
    user_id: Optional[int] = None,
    category_id: Optional[int] = None,
    transaction_type: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    skip: int = 0,
    limit: int = 100
) -> List[models.Transaction]:
    """Get list of transactions with filters"""
    query = db.query(models.Transaction)
    
    if account_id is not None:
        query = query.filter(models.Transaction.account_id == account_id)
    
    if user_id is not None:
        query = query.join(models.Account).filter(models.Account.user_id == user_id)
    
    if category_id is not None:
        query = query.filter(models.Transaction.category_id == category_id)
    
    if transaction_type:
        query = query.filter(models.Transaction.transaction_type == transaction_type)
    
    if start_date:
        query = query.filter(models.Transaction.date >= start_date)
    
    if end_date:
        query = query.filter(models.Transaction.date <= end_date)
    
    return query.order_by(models.Transaction.date.desc()).offset(skip).limit(limit).all()


def update_transaction(db: Session, transaction_id: int, transaction_update: schemas.TransactionUpdate) -> Optional[models.Transaction]:
    """Update transaction"""
    db_transaction = get_transaction(db, transaction_id)
    if not db_transaction:
        return None
    
    # Store old values for balance adjustment
    old_amount = db_transaction.amount
    old_type = db_transaction.transaction_type
    
    update_data = transaction_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_transaction, field, value)
    
    # Adjust account balance
    account = get_account(db, db_transaction.account_id)
    if account:
        # Reverse old transaction
        if old_type == "income":
            account.balance -= old_amount
        elif old_type == "expense":
            account.balance += old_amount
        
        # Apply new transaction
        new_amount = db_transaction.amount
        new_type = db_transaction.transaction_type
        if new_type == "income":
            account.balance += new_amount
        elif new_type == "expense":
            account.balance -= new_amount
    
    db.commit()
    db.refresh(db_transaction)
    return db_transaction


def delete_transaction(db: Session, transaction_id: int) -> bool:
    """Delete transaction"""
    db_transaction = get_transaction(db, transaction_id)
    if not db_transaction:
        return False
    
    # Adjust account balance
    account = get_account(db, db_transaction.account_id)
    if account:
        if db_transaction.transaction_type == "income":
            account.balance -= db_transaction.amount
        elif db_transaction.transaction_type == "expense":
            account.balance += db_transaction.amount
    
    db.delete(db_transaction)
    db.commit()
    return True


# ============================================================================
# Category CRUD
# ============================================================================

def create_category(db: Session, category: schemas.CategoryCreate) -> models.Category:
    """Create a new category"""
    db_category = models.Category(**category.dict())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category


def get_category(db: Session, category_id: int) -> Optional[models.Category]:
    """Get category by ID"""
    return db.query(models.Category).filter(models.Category.id == category_id).first()


def get_categories(
    db: Session,
    category_type: Optional[str] = None,
    is_active: bool = True,
    skip: int = 0,
    limit: int = 100
) -> List[models.Category]:
    """Get list of categories with filters"""
    query = db.query(models.Category)
    
    if category_type:
        query = query.filter(models.Category.type == category_type)
    if is_active is not None:
        query = query.filter(models.Category.is_active == (1 if is_active else 0))
    
    return query.offset(skip).limit(limit).all()


def update_category(db: Session, category_id: int, category_update: schemas.CategoryUpdate) -> Optional[models.Category]:
    """Update category"""
    db_category = get_category(db, category_id)
    if not db_category:
        return None
    
    update_data = category_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        if field == "is_active":
            value = 1 if value else 0
        setattr(db_category, field, value)
    
    db.commit()
    db.refresh(db_category)
    return db_category


def delete_category(db: Session, category_id: int) -> bool:
    """Delete category"""
    db_category = get_category(db, category_id)
    if not db_category:
        return False
    
    db.delete(db_category)
    db.commit()
    return True


def initialize_default_categories(db: Session):
    """Initialize default categories if they don't exist"""
    existing_count = db.query(models.Category).count()
    if existing_count > 0:
        return
    
    for cat_type, categories in DEFAULT_CATEGORIES.items():
        for cat_data in categories:
            category = models.Category(
                name=cat_data["name"],
                type=cat_type,
                icon=cat_data["icon"],
                color=cat_data["color"],
                is_active=1
            )
            db.add(category)
    
    db.commit()
    logger.info("Initialized default categories")


# ============================================================================
# Report Functions
# ============================================================================

def get_income_statement(
    db: Session,
    user_id: int,
    start_date: date,
    end_date: date,
    base_currency: str
) -> Dict:
    """Generate income statement report"""
    transactions = get_transactions(
        db,
        user_id=user_id,
        start_date=start_date,
        end_date=end_date
    )
    
    total_income = 0.0
    total_expenses = 0.0
    category_summary = {}
    
    for txn in transactions:
        # Convert to base currency
        amount_base = txn.amount * txn.fx_rate_to_base
        
        if txn.transaction_type == "income":
            total_income += amount_base
        elif txn.transaction_type == "expense":
            total_expenses += amount_base
        
        # Category aggregation
        if txn.category_id:
            if txn.category_id not in category_summary:
                category = get_category(db, txn.category_id)
                category_summary[txn.category_id] = {
                    "name": category.name if category else "Unknown",
                    "type": txn.transaction_type,
                    "total": 0.0,
                    "count": 0
                }
            category_summary[txn.category_id]["total"] += amount_base
            category_summary[txn.category_id]["count"] += 1
    
    net_income = total_income - total_expenses
    
    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "net_income": net_income,
        "currency": base_currency,
        "period": f"{start_date} to {end_date}",
        "categories": list(category_summary.values())
    }


def get_balance_sheet(db: Session, user_id: int, base_currency: str) -> Dict:
    """Generate balance sheet report with enhanced calculations"""
    accounts = get_accounts(db, user_id=user_id)
    
    total_assets = 0.0
    total_liabilities = 0.0
    by_type = {}
    investment_details = []
    crypto_details = []
    loan_details = []
    credit_card_details = []
    
    for account in accounts:
        balance = account.balance
        
        # Investment accounts - include portfolio value
        if account.account_type == "investment":
            portfolio = get_portfolio_value(db, account.id)
            total_value = portfolio["current_value"]
            total_assets += total_value
            
            investment_details.append({
                "account_name": account.name,
                "provider": account.provider_name,
                "invested": portfolio["total_invested"],
                "current_value": portfolio["current_value"],
                "gain_loss": portfolio["gain_loss"],
                "gain_loss_pct": portfolio["gain_loss_percentage"],
                "holdings_count": portfolio["holdings_count"]
            })
            
            if "investment" not in by_type:
                by_type["investment"] = 0.0
            by_type["investment"] += total_value
        
        # Crypto accounts - include portfolio value
        elif account.account_type == "crypto":
            crypto_portfolio = get_crypto_portfolio_value(db, account.id)
            total_value = crypto_portfolio["current_value"]
            total_assets += total_value
            
            crypto_details.append({
                "account_name": account.name,
                "invested": crypto_portfolio["total_invested"],
                "current_value": crypto_portfolio["current_value"],
                "gain_loss": crypto_portfolio["gain_loss"],
                "gain_loss_pct": crypto_portfolio["gain_loss_percentage"],
                "holdings_count": crypto_portfolio["holdings_count"]
            })
            
            if "crypto" not in by_type:
                by_type["crypto"] = 0.0
            by_type["crypto"] += total_value
        
        # Loan accounts - calculate remaining balance
        elif account.account_type == "loan":
            loan_info = calculate_loan_balance(db, account.id)
            if loan_info:
                remaining = loan_info["remaining_balance"]
                total_liabilities += remaining
                
                loan_details.append({
                    "account_name": account.name,
                    "bank": account.bank_name,
                    "original_amount": loan_info["original_amount"],
                    "total_paid": loan_info["total_paid"],
                    "remaining_balance": remaining,
                    "monthly_emi": loan_info["monthly_emi"],
                    "interest_rate": loan_info["interest_rate"],
                    "months_remaining": loan_info["months_remaining"]
                })
                
                if "loan" not in by_type:
                    by_type["loan"] = 0.0
                by_type["loan"] += remaining
        
        # Credit card accounts - calculate utilization
        elif account.account_type == "credit_card":
            credit_info = calculate_credit_utilization(db, account.id)
            if credit_info:
                current_balance = credit_info["current_balance"]
                total_liabilities += current_balance
                
                credit_card_details.append({
                    "account_name": account.name,
                    "bank": credit_info["bank_name"],
                    "credit_limit": credit_info["credit_limit"],
                    "current_balance": current_balance,
                    "available_credit": credit_info["available_credit"],
                    "utilization_pct": credit_info["utilization_percentage"]
                })
                
                if "credit_card" not in by_type:
                    by_type["credit_card"] = 0.0
                by_type["credit_card"] += current_balance
        
        # Regular accounts (checking, savings, cash)
        elif account.account_type in ["checking", "savings", "cash"]:
            total_assets += balance
            
            if account.account_type not in by_type:
                by_type[account.account_type] = 0.0
            by_type[account.account_type] += balance
    
    net_worth = total_assets - total_liabilities
    
    return {
        "total_assets": total_assets,
        "total_liabilities": total_liabilities,
        "net_worth": net_worth,
        "currency": base_currency,
        "accounts_by_type": by_type,
        "investment_portfolios": investment_details,
        "crypto_portfolios": crypto_details,
        "loans": loan_details,
        "credit_cards": credit_card_details
    }


def get_category_summary(
    db: Session,
    user_id: int,
    start_date: date,
    end_date: date,
    category_type: Optional[str] = None
) -> List[Dict]:
    """Get spending/income summary by category"""
    query = db.query(
        models.Category.id,
        models.Category.name,
        models.Category.type,
        func.sum(models.Transaction.amount * models.Transaction.fx_rate_to_base).label("total"),
        func.count(models.Transaction.id).label("count")
    ).join(
        models.Transaction
    ).join(
        models.Account
    ).filter(
        models.Account.user_id == user_id,
        models.Transaction.date >= start_date,
        models.Transaction.date <= end_date
    )
    
    if category_type:
        query = query.filter(models.Category.type == category_type)
    
    results = query.group_by(models.Category.id).all()
    
    summary = []
    total_amount = sum(r.total for r in results)
    
    for r in results:
        percentage = (r.total / total_amount * 100) if total_amount > 0 else 0
        summary.append({
            "category_id": r.id,
            "category_name": r.name,
            "total_amount": r.total,
            "transaction_count": r.count,
            "percentage": percentage
        })
    
    return sorted(summary, key=lambda x: x["total_amount"], reverse=True)


def get_net_worth_over_time(
    db: Session,
    user_id: int,
    start_date: date,
    end_date: date,
    base_currency: str,
    interval: str = "month"
) -> List[Dict]:
    """Get net worth evolution over time"""
    # This is a simplified version
    # In production, you'd want to calculate net worth at each interval
    
    data_points = []
    current_date = start_date
    
    while current_date <= end_date:
        # Get all transactions up to this date
        balance_sheet = get_balance_sheet(db, user_id, base_currency)
        
        data_points.append({
            "date": current_date,
            "net_worth": balance_sheet["net_worth"],
            "currency": base_currency
        })
        
        # Increment by interval
        if interval == "day":
            current_date += timedelta(days=1)
        elif interval == "week":
            current_date += timedelta(weeks=1)
        elif interval == "month":
            current_date += timedelta(days=30)
        elif interval == "year":
            current_date += timedelta(days=365)
    
    return data_points


# ============================================================================
# Stock Holdings CRUD
# ============================================================================

def create_stock_holding(db: Session, holding: schemas.StockHoldingCreate) -> models.StockHolding:
    """Create a new stock holding"""
    db_holding = models.StockHolding(**holding.dict())
    db.add(db_holding)
    db.commit()
    db.refresh(db_holding)
    return db_holding


def get_stock_holding(db: Session, holding_id: int) -> Optional[models.StockHolding]:
    """Get stock holding by ID"""
    return db.query(models.StockHolding).filter(models.StockHolding.id == holding_id).first()


def get_stock_holdings(db: Session, account_id: Optional[int] = None, skip: int = 0, limit: int = 100) -> List[models.StockHolding]:
    """Get stock holdings with optional filters"""
    query = db.query(models.StockHolding)
    
    if account_id:
        query = query.filter(models.StockHolding.account_id == account_id)
    
    return query.offset(skip).limit(limit).all()


def update_stock_holding(db: Session, holding_id: int, holding_update: schemas.StockHoldingUpdate) -> Optional[models.StockHolding]:
    """Update stock holding"""
    db_holding = get_stock_holding(db, holding_id)
    if not db_holding:
        return None
    
    update_data = holding_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_holding, field, value)
    
    db.commit()
    db.refresh(db_holding)
    return db_holding


def delete_stock_holding(db: Session, holding_id: int) -> bool:
    """Delete stock holding"""
    db_holding = get_stock_holding(db, holding_id)
    if not db_holding:
        return False
    
    db.delete(db_holding)
    db.commit()
    return True


def get_portfolio_value(db: Session, account_id: int) -> Dict:
    """Calculate total portfolio value for an investment account"""
    holdings = get_stock_holdings(db, account_id=account_id)
    
    total_invested = 0.0
    current_value = 0.0
    
    for holding in holdings:
        invested = holding.number_of_shares * holding.purchase_price
        current = holding.number_of_shares * (holding.current_price or holding.purchase_price)
        total_invested += invested
        current_value += current
    
    gain_loss = current_value - total_invested
    gain_loss_pct = (gain_loss / total_invested * 100) if total_invested > 0 else 0
    
    return {
        "total_invested": total_invested,
        "current_value": current_value,
        "gain_loss": gain_loss,
        "gain_loss_percentage": gain_loss_pct,
        "holdings_count": len(holdings)
    }


# ============================================================================
# Crypto Holdings CRUD
# ============================================================================

def create_crypto_holding(db: Session, holding: schemas.CryptoHoldingCreate) -> models.CryptoHolding:
    """Create a new crypto holding"""
    db_holding = models.CryptoHolding(**holding.dict())
    db.add(db_holding)
    db.commit()
    db.refresh(db_holding)
    return db_holding


def get_crypto_holding(db: Session, holding_id: int) -> Optional[models.CryptoHolding]:
    """Get crypto holding by ID"""
    return db.query(models.CryptoHolding).filter(models.CryptoHolding.id == holding_id).first()


def get_crypto_holdings(db: Session, account_id: Optional[int] = None, skip: int = 0, limit: int = 100) -> List[models.CryptoHolding]:
    """Get crypto holdings with optional filters"""
    query = db.query(models.CryptoHolding)
    
    if account_id:
        query = query.filter(models.CryptoHolding.account_id == account_id)
    
    return query.offset(skip).limit(limit).all()


def update_crypto_holding(db: Session, holding_id: int, holding_update: schemas.CryptoHoldingUpdate) -> Optional[models.CryptoHolding]:
    """Update crypto holding"""
    db_holding = get_crypto_holding(db, holding_id)
    if not db_holding:
        return None
    
    update_data = holding_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_holding, field, value)
    
    db.commit()
    db.refresh(db_holding)
    return db_holding


def delete_crypto_holding(db: Session, holding_id: int) -> bool:
    """Delete crypto holding"""
    db_holding = get_crypto_holding(db, holding_id)
    if not db_holding:
        return False
    
    db.delete(db_holding)
    db.commit()
    return True


def get_crypto_portfolio_value(db: Session, account_id: int) -> Dict:
    """Calculate total crypto portfolio value"""
    holdings = get_crypto_holdings(db, account_id=account_id)
    
    total_invested = 0.0
    current_value = 0.0
    
    for holding in holdings:
        invested = holding.number_of_coins * holding.purchase_price
        current = holding.number_of_coins * (holding.current_price or holding.purchase_price)
        total_invested += invested
        current_value += current
    
    gain_loss = current_value - total_invested
    gain_loss_pct = (gain_loss / total_invested * 100) if total_invested > 0 else 0
    
    return {
        "total_invested": total_invested,
        "current_value": current_value,
        "gain_loss": gain_loss,
        "gain_loss_percentage": gain_loss_pct,
        "holdings_count": len(holdings)
    }


# ============================================================================
# Loan & Credit Card Calculations
# ============================================================================

def calculate_loan_balance(db: Session, account_id: int) -> Dict:
    """Calculate remaining loan balance based on payments"""
    account = get_account(db, account_id)
    if not account or account.account_type != "loan":
        return None
    
    # Get all payments (expenses from this account)
    payments = db.query(models.Transaction).filter(
        models.Transaction.account_id == account_id,
        models.Transaction.transaction_type == "expense"
    ).all()
    
    total_paid = sum(t.amount * t.fx_rate_to_base for t in payments)
    remaining_balance = (account.loan_amount or 0) - total_paid
    
    # Calculate months elapsed
    if account.loan_start_date:
        months_elapsed = (date.today().year - account.loan_start_date.year) * 12 + \
                        (date.today().month - account.loan_start_date.month)
    else:
        months_elapsed = 0
    
    months_remaining = (account.loan_duration_months or 0) - months_elapsed
    
    return {
        "original_amount": account.loan_amount or 0,
        "total_paid": total_paid,
        "remaining_balance": max(0, remaining_balance),
        "monthly_emi": account.monthly_emi or 0,
        "interest_rate": account.interest_rate or 0,
        "months_elapsed": months_elapsed,
        "months_remaining": max(0, months_remaining),
        "payments_count": len(payments)
    }


def calculate_credit_utilization(db: Session, account_id: int) -> Dict:
    """Calculate credit card utilization"""
    account = get_account(db, account_id)
    if not account or account.account_type != "credit_card":
        return None
    
    credit_limit = account.credit_limit or 0
    current_balance = abs(account.balance)  # Credit card balance is typically negative
    
    utilization_pct = (current_balance / credit_limit * 100) if credit_limit > 0 else 0
    available_credit = max(0, credit_limit - current_balance)
    
    return {
        "credit_limit": credit_limit,
        "current_balance": current_balance,
        "available_credit": available_credit,
        "utilization_percentage": utilization_pct,
        "bank_name": account.bank_name
    }
