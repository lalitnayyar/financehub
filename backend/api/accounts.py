"""
Account API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from ..database import get_db
from ..schemas import Account, AccountCreate, AccountUpdate, ResponseModel
from ..crud import (
    create_account, get_account, get_accounts,
    update_account, delete_account, calculate_loan_balance,
    calculate_credit_utilization
)

router = APIRouter()


@router.post("/", response_model=Account, status_code=201)
def create_new_account(account: AccountCreate, db: Session = Depends(get_db)):
    """Create a new account"""
    return create_account(db, account)


@router.get("/{account_id}", response_model=Account)
def read_account(account_id: int, db: Session = Depends(get_db)):
    """Get a specific account by ID"""
    db_account = get_account(db, account_id)
    if not db_account:
        raise HTTPException(status_code=404, detail="Account not found")
    return db_account


@router.get("/", response_model=List[Account])
def read_accounts(
    user_id: Optional[int] = None,
    currency_code: Optional[str] = None,
    account_type: Optional[str] = None,
    is_active: Optional[bool] = True,
    skip: int = 0,
    limit: int = Query(default=100, le=1000),
    db: Session = Depends(get_db)
):
    """Get list of accounts with filters"""
    return get_accounts(
        db,
        user_id=user_id,
        currency_code=currency_code,
        account_type=account_type,
        is_active=is_active,
        skip=skip,
        limit=limit
    )


@router.put("/{account_id}", response_model=Account)
def update_existing_account(
    account_id: int,
    account_update: AccountUpdate,
    db: Session = Depends(get_db)
):
    """Update an account"""
    db_account = update_account(db, account_id, account_update)
    if not db_account:
        raise HTTPException(status_code=404, detail="Account not found")
    return db_account


@router.delete("/{account_id}", response_model=ResponseModel)
def delete_existing_account(account_id: int, db: Session = Depends(get_db)):
    """Delete an account"""
    success = delete_account(db, account_id)
    if not success:
        raise HTTPException(status_code=404, detail="Account not found")
    
    return {
        "success": True,
        "message": "Account deleted successfully"
    }


@router.get("/{account_id}/balance")
def get_account_balance(account_id: int, db: Session = Depends(get_db)):
    """Get account balance with currency info"""
    account = get_account(db, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    return {
        "account_id": account.id,
        "account_name": account.name,
        "balance": account.balance,
        "currency_code": account.currency_code,
        "account_type": account.account_type
    }


@router.get("/{account_id}/loan-status")
def get_loan_status(account_id: int, db: Session = Depends(get_db)):
    """Get loan status and remaining balance"""
    account = get_account(db, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account.account_type != "loan":
        raise HTTPException(status_code=400, detail="Account is not a loan account")
    
    loan_info = calculate_loan_balance(db, account_id)
    if not loan_info:
        raise HTTPException(status_code=500, detail="Unable to calculate loan balance")
    
    return loan_info


@router.get("/{account_id}/credit-status")
def get_credit_status(account_id: int, db: Session = Depends(get_db)):
    """Get credit card utilization status"""
    account = get_account(db, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account.account_type != "credit_card":
        raise HTTPException(status_code=400, detail="Account is not a credit card")
    
    credit_info = calculate_credit_utilization(db, account_id)
    if not credit_info:
        raise HTTPException(status_code=500, detail="Unable to calculate credit utilization")
    
    return credit_info
