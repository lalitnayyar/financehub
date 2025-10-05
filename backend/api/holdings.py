"""
Stock and Crypto Holdings API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from ..database import get_db
from ..schemas import (
    StockHolding, StockHoldingCreate, StockHoldingUpdate,
    CryptoHolding, CryptoHoldingCreate, CryptoHoldingUpdate,
    ResponseModel
)
from ..crud import (
    create_stock_holding, get_stock_holding, get_stock_holdings,
    update_stock_holding, delete_stock_holding, get_portfolio_value,
    create_crypto_holding, get_crypto_holding, get_crypto_holdings,
    update_crypto_holding, delete_crypto_holding, get_crypto_portfolio_value,
    get_account
)

router = APIRouter()


# ============================================================================
# Stock Holdings
# ============================================================================

@router.post("/stocks", response_model=StockHolding, status_code=201)
def create_new_stock_holding(holding: StockHoldingCreate, db: Session = Depends(get_db)):
    """Create a new stock holding"""
    # Verify account exists and is investment type
    account = get_account(db, holding.account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account.account_type != "investment":
        raise HTTPException(status_code=400, detail="Account must be of type 'investment'")
    
    return create_stock_holding(db, holding)


@router.get("/stocks/{holding_id}", response_model=StockHolding)
def read_stock_holding(holding_id: int, db: Session = Depends(get_db)):
    """Get a specific stock holding by ID"""
    db_holding = get_stock_holding(db, holding_id)
    if not db_holding:
        raise HTTPException(status_code=404, detail="Stock holding not found")
    return db_holding


@router.get("/stocks", response_model=List[StockHolding])
def read_stock_holdings(
    account_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get list of stock holdings"""
    return get_stock_holdings(db, account_id=account_id, skip=skip, limit=limit)


@router.put("/stocks/{holding_id}", response_model=StockHolding)
def update_existing_stock_holding(
    holding_id: int,
    holding_update: StockHoldingUpdate,
    db: Session = Depends(get_db)
):
    """Update a stock holding"""
    db_holding = update_stock_holding(db, holding_id, holding_update)
    if not db_holding:
        raise HTTPException(status_code=404, detail="Stock holding not found")
    return db_holding


@router.delete("/stocks/{holding_id}", response_model=ResponseModel)
def delete_existing_stock_holding(holding_id: int, db: Session = Depends(get_db)):
    """Delete a stock holding"""
    success = delete_stock_holding(db, holding_id)
    if not success:
        raise HTTPException(status_code=404, detail="Stock holding not found")
    
    return {
        "success": True,
        "message": "Stock holding deleted successfully"
    }


@router.get("/stocks/account/{account_id}/portfolio")
def get_account_portfolio(account_id: int, db: Session = Depends(get_db)):
    """Get portfolio value for an investment account"""
    account = get_account(db, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account.account_type != "investment":
        raise HTTPException(status_code=400, detail="Account must be of type 'investment'")
    
    return get_portfolio_value(db, account_id)


# ============================================================================
# Crypto Holdings
# ============================================================================

@router.post("/crypto", response_model=CryptoHolding, status_code=201)
def create_new_crypto_holding(holding: CryptoHoldingCreate, db: Session = Depends(get_db)):
    """Create a new crypto holding"""
    # Verify account exists and is crypto type
    account = get_account(db, holding.account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account.account_type != "crypto":
        raise HTTPException(status_code=400, detail="Account must be of type 'crypto'")
    
    return create_crypto_holding(db, holding)


@router.get("/crypto/{holding_id}", response_model=CryptoHolding)
def read_crypto_holding(holding_id: int, db: Session = Depends(get_db)):
    """Get a specific crypto holding by ID"""
    db_holding = get_crypto_holding(db, holding_id)
    if not db_holding:
        raise HTTPException(status_code=404, detail="Crypto holding not found")
    return db_holding


@router.get("/crypto", response_model=List[CryptoHolding])
def read_crypto_holdings(
    account_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get list of crypto holdings"""
    return get_crypto_holdings(db, account_id=account_id, skip=skip, limit=limit)


@router.put("/crypto/{holding_id}", response_model=CryptoHolding)
def update_existing_crypto_holding(
    holding_id: int,
    holding_update: CryptoHoldingUpdate,
    db: Session = Depends(get_db)
):
    """Update a crypto holding"""
    db_holding = update_crypto_holding(db, holding_id, holding_update)
    if not db_holding:
        raise HTTPException(status_code=404, detail="Crypto holding not found")
    return db_holding


@router.delete("/crypto/{holding_id}", response_model=ResponseModel)
def delete_existing_crypto_holding(holding_id: int, db: Session = Depends(get_db)):
    """Delete a crypto holding"""
    success = delete_crypto_holding(db, holding_id)
    if not success:
        raise HTTPException(status_code=404, detail="Crypto holding not found")
    
    return {
        "success": True,
        "message": "Crypto holding deleted successfully"
    }


@router.get("/crypto/account/{account_id}/portfolio")
def get_crypto_account_portfolio(account_id: int, db: Session = Depends(get_db)):
    """Get portfolio value for a crypto account"""
    account = get_account(db, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account.account_type != "crypto":
        raise HTTPException(status_code=400, detail="Account must be of type 'crypto'")
    
    return get_crypto_portfolio_value(db, account_id)
