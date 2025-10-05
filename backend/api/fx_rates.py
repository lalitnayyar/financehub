"""
FX Rates API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..schemas import (
    FXRate, FXRateRequest, ConversionRequest, ConversionResponse, ResponseModel
)
from ..fx_manager import FXRateManager
from datetime import datetime

router = APIRouter()


@router.get("/", response_model=List[FXRate])
def get_cached_rates(
    base_currency: str,
    target_currencies: str = None,  # Comma-separated
    db: Session = Depends(get_db)
):
    """Get cached FX rates"""
    from ..models import FXRate as FXRateModel
    
    query = db.query(FXRateModel).filter(FXRateModel.base_currency == base_currency)
    
    if target_currencies:
        targets = [t.strip() for t in target_currencies.split(",")]
        query = query.filter(FXRateModel.target_currency.in_(targets))
    
    return query.order_by(FXRateModel.timestamp.desc()).limit(100).all()


@router.post("/sync", response_model=ResponseModel)
async def sync_fx_rates(
    request: FXRateRequest,
    db: Session = Depends(get_db)
):
    """Sync FX rates from external APIs"""
    fx_manager = FXRateManager(db)
    
    try:
        rates = await fx_manager.get_rates_for_base(
            request.base_currency,
            request.target_currencies,
            force_refresh=True
        )
        
        return {
            "success": True,
            "message": f"Synced {len(rates)} exchange rates",
            "data": {"rates": rates}
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to sync rates: {str(e)}")


@router.post("/convert", response_model=ConversionResponse)
async def convert_currency(
    request: ConversionRequest,
    db: Session = Depends(get_db)
):
    """Convert amount from one currency to another"""
    fx_manager = FXRateManager(db)
    
    try:
        fx_rate = await fx_manager.get_rate(
            request.from_currency,
            request.to_currency
        )
        
        if fx_rate is None:
            raise HTTPException(
                status_code=404,
                detail=f"Exchange rate not available for {request.from_currency}/{request.to_currency}"
            )
        
        converted_amount = request.amount * fx_rate
        
        return {
            "amount": request.amount,
            "from_currency": request.from_currency,
            "to_currency": request.to_currency,
            "converted_amount": converted_amount,
            "fx_rate": fx_rate,
            "timestamp": datetime.utcnow()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Conversion failed: {str(e)}")


@router.get("/rate/{base_currency}/{target_currency}")
async def get_exchange_rate(
    base_currency: str,
    target_currency: str,
    force_refresh: bool = False,
    db: Session = Depends(get_db)
):
    """Get exchange rate between two currencies"""
    fx_manager = FXRateManager(db)
    
    try:
        rate = await fx_manager.get_rate(
            base_currency,
            target_currency,
            force_refresh=force_refresh
        )
        
        if rate is None:
            raise HTTPException(
                status_code=404,
                detail=f"Exchange rate not available for {base_currency}/{target_currency}"
            )
        
        return {
            "base_currency": base_currency,
            "target_currency": target_currency,
            "rate": rate,
            "timestamp": datetime.utcnow()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get rate: {str(e)}")


@router.delete("/cache/clear", response_model=ResponseModel)
def clear_old_rates(days: int = 30, db: Session = Depends(get_db)):
    """Clear old FX rates from cache"""
    fx_manager = FXRateManager(db)
    
    try:
        deleted = fx_manager.clear_old_rates(days)
        return {
            "success": True,
            "message": f"Cleared {deleted} old rate records",
            "data": {"deleted_count": deleted}
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear cache: {str(e)}")
