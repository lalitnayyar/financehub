"""
Transaction API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date

from ..database import get_db
from ..schemas import Transaction, TransactionCreate, TransactionUpdate, TransactionWithDetails, ResponseModel
from ..crud import (
    create_transaction, get_transaction, get_transactions,
    update_transaction, delete_transaction, get_account, get_category
)
from ..fx_manager import FXRateManager

router = APIRouter()


@router.post("/", response_model=Transaction, status_code=201)
async def create_new_transaction(
    transaction: TransactionCreate,
    db: Session = Depends(get_db)
):
    """Create a new transaction"""
    # Verify account exists
    account = get_account(db, transaction.account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    # Get FX rate if not provided
    if transaction.fx_rate_to_base is None:
        fx_manager = FXRateManager(db)
        user = account.user
        fx_rate = await fx_manager.get_rate(
            transaction.currency_code,
            user.base_currency
        )
        if fx_rate is None:
            raise HTTPException(
                status_code=400,
                detail=f"Could not fetch FX rate for {transaction.currency_code} to {user.base_currency}"
            )
        transaction.fx_rate_to_base = fx_rate
    
    return create_transaction(db, transaction)


@router.get("/{transaction_id}", response_model=TransactionWithDetails)
def read_transaction(transaction_id: int, db: Session = Depends(get_db)):
    """Get a specific transaction by ID"""
    db_transaction = get_transaction(db, transaction_id)
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    # Add additional details
    account = get_account(db, db_transaction.account_id)
    category = get_category(db, db_transaction.category_id) if db_transaction.category_id else None
    
    transaction_dict = {
        **db_transaction.__dict__,
        "account_name": account.name if account else None,
        "category_name": category.name if category else None,
        "amount_base": db_transaction.amount * db_transaction.fx_rate_to_base
    }
    
    return transaction_dict


@router.get("/", response_model=List[TransactionWithDetails])
def read_transactions(
    account_id: Optional[int] = None,
    user_id: Optional[int] = None,
    category_id: Optional[int] = None,
    transaction_type: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    skip: int = 0,
    limit: int = Query(default=100, le=1000),
    db: Session = Depends(get_db)
):
    """Get list of transactions with filters"""
    transactions = get_transactions(
        db,
        account_id=account_id,
        user_id=user_id,
        category_id=category_id,
        transaction_type=transaction_type,
        start_date=start_date,
        end_date=end_date,
        skip=skip,
        limit=limit
    )
    
    # Enrich with details
    result = []
    for txn in transactions:
        account = get_account(db, txn.account_id)
        category = get_category(db, txn.category_id) if txn.category_id else None
        
        result.append({
            **txn.__dict__,
            "account_name": account.name if account else None,
            "category_name": category.name if category else None,
            "amount_base": txn.amount * txn.fx_rate_to_base
        })
    
    return result


@router.put("/{transaction_id}", response_model=Transaction)
def update_existing_transaction(
    transaction_id: int,
    transaction_update: TransactionUpdate,
    db: Session = Depends(get_db)
):
    """Update a transaction"""
    db_transaction = update_transaction(db, transaction_id, transaction_update)
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return db_transaction


@router.delete("/{transaction_id}", response_model=ResponseModel)
def delete_existing_transaction(transaction_id: int, db: Session = Depends(get_db)):
    """Delete a transaction"""
    success = delete_transaction(db, transaction_id)
    if not success:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    return {
        "success": True,
        "message": "Transaction deleted successfully"
    }


@router.post("/bulk", response_model=ResponseModel)
async def bulk_create_transactions(
    transactions: List[TransactionCreate],
    db: Session = Depends(get_db)
):
    """Bulk create transactions"""
    created = []
    errors = []
    
    for idx, txn in enumerate(transactions):
        try:
            # Get FX rate if not provided
            if txn.fx_rate_to_base is None:
                account = get_account(db, txn.account_id)
                if account:
                    fx_manager = FXRateManager(db)
                    fx_rate = await fx_manager.get_rate(
                        txn.currency_code,
                        account.user.base_currency
                    )
                    if fx_rate:
                        txn.fx_rate_to_base = fx_rate
            
            db_txn = create_transaction(db, txn)
            created.append(db_txn.id)
        except Exception as e:
            errors.append({"index": idx, "error": str(e)})
    
    return {
        "success": len(errors) == 0,
        "message": f"Created {len(created)} transactions, {len(errors)} errors",
        "data": {
            "created_ids": created,
            "errors": errors
        }
    }
