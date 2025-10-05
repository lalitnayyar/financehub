"""
Account-specific report endpoints
Comprehensive reports for each account type
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from datetime import date, datetime, timedelta
from sqlalchemy import func, and_, extract

from ..database import get_db
from ..schemas import ResponseModel
from ..crud import (
    get_account, get_accounts, get_transactions,
    get_stock_holdings, get_crypto_holdings, get_portfolio_value,
    get_crypto_portfolio_value, calculate_loan_balance, calculate_credit_utilization
)
from .. import models

router = APIRouter()


@router.get("/checking-savings/{account_id}")
def get_checking_savings_report(
    account_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """
    Comprehensive report for checking/savings accounts
    Includes: balance trends, transaction analysis, monthly summaries
    """
    account = get_account(db, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account.account_type not in ["checking", "savings"]:
        raise HTTPException(status_code=400, detail="Account must be checking or savings type")
    
    # Default date range: last 12 months
    if not end_date:
        end_date = date.today()
    if not start_date:
        start_date = end_date - timedelta(days=365)
    
    # Get all transactions
    transactions = get_transactions(
        db, account_id=account_id, start_date=start_date, end_date=end_date
    )
    
    # Calculate statistics
    total_deposits = sum(t.amount for t in transactions if t.transaction_type == "income")
    total_withdrawals = sum(t.amount for t in transactions if t.transaction_type == "expense")
    net_change = total_deposits - total_withdrawals
    
    # Monthly breakdown
    from sqlalchemy import case
    monthly_data = db.query(
        extract('year', models.Transaction.date).label('year'),
        extract('month', models.Transaction.date).label('month'),
        func.sum(case(
            (models.Transaction.transaction_type == 'income', models.Transaction.amount),
            else_=0
        )).label('deposits'),
        func.sum(case(
            (models.Transaction.transaction_type == 'expense', models.Transaction.amount),
            else_=0
        )).label('withdrawals'),
        func.count(models.Transaction.id).label('transaction_count')
    ).filter(
        models.Transaction.account_id == account_id,
        models.Transaction.date >= start_date,
        models.Transaction.date <= end_date
    ).group_by('year', 'month').order_by('year', 'month').all()
    
    monthly_summary = []
    for row in monthly_data:
        monthly_summary.append({
            "year": int(row.year),
            "month": int(row.month),
            "month_name": datetime(int(row.year), int(row.month), 1).strftime("%B %Y"),
            "deposits": float(row.deposits or 0),
            "withdrawals": float(row.withdrawals or 0),
            "net": float((row.deposits or 0) - (row.withdrawals or 0)),
            "transaction_count": row.transaction_count
        })
    
    # Transaction categories breakdown
    category_breakdown = db.query(
        models.Category.name,
        models.Category.type,
        func.sum(models.Transaction.amount).label('total'),
        func.count(models.Transaction.id).label('count')
    ).join(
        models.Transaction
    ).filter(
        models.Transaction.account_id == account_id,
        models.Transaction.date >= start_date,
        models.Transaction.date <= end_date
    ).group_by(models.Category.id).all()
    
    categories = []
    for row in category_breakdown:
        categories.append({
            "category": row.name,
            "type": row.type,
            "total": float(row.total),
            "count": row.count,
            "average": float(row.total / row.count) if row.count > 0 else 0
        })
    
    # Average daily balance (simplified)
    avg_transaction_amount = sum(t.amount for t in transactions) / len(transactions) if transactions else 0
    
    return {
        "account_info": {
            "id": account.id,
            "name": account.name,
            "type": account.account_type,
            "currency": account.currency_code,
            "bank": account.bank_name,
            "branch": account.branch_name,
            "current_balance": account.balance
        },
        "period": {
            "start_date": str(start_date),
            "end_date": str(end_date),
            "days": (end_date - start_date).days
        },
        "summary": {
            "total_deposits": total_deposits,
            "total_withdrawals": total_withdrawals,
            "net_change": net_change,
            "transaction_count": len(transactions),
            "average_transaction": avg_transaction_amount,
            "opening_balance": account.balance - net_change,
            "closing_balance": account.balance
        },
        "monthly_breakdown": monthly_summary,
        "category_breakdown": categories,
        "top_deposits": [
            {
                "date": str(t.date),
                "amount": t.amount,
                "description": t.description
            }
            for t in sorted(
                [t for t in transactions if t.transaction_type == "income"],
                key=lambda x: x.amount,
                reverse=True
            )[:10]
        ],
        "top_withdrawals": [
            {
                "date": str(t.date),
                "amount": t.amount,
                "description": t.description
            }
            for t in sorted(
                [t for t in transactions if t.transaction_type == "expense"],
                key=lambda x: x.amount,
                reverse=True
            )[:10]
        ]
    }


@router.get("/investment/{account_id}")
def get_investment_report(account_id: int, db: Session = Depends(get_db)):
    """
    Comprehensive investment account report
    Includes: portfolio performance, holdings analysis, sector allocation
    """
    account = get_account(db, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account.account_type != "investment":
        raise HTTPException(status_code=400, detail="Account must be investment type")
    
    # Get portfolio summary
    portfolio = get_portfolio_value(db, account_id)
    
    # Get all holdings
    holdings = get_stock_holdings(db, account_id=account_id)
    
    # Detailed holdings analysis
    holdings_detail = []
    for holding in holdings:
        current_price = holding.current_price or holding.purchase_price
        total_cost = holding.number_of_shares * holding.purchase_price
        current_value = holding.number_of_shares * current_price
        gain_loss = current_value - total_cost
        gain_loss_pct = (gain_loss / total_cost * 100) if total_cost > 0 else 0
        
        # Days held
        days_held = (date.today() - holding.purchase_date).days
        
        holdings_detail.append({
            "id": holding.id,
            "stock_name": holding.stock_name,
            "stock_code": holding.stock_code,
            "shares": holding.number_of_shares,
            "purchase_price": holding.purchase_price,
            "current_price": current_price,
            "purchase_date": str(holding.purchase_date),
            "days_held": days_held,
            "total_cost": total_cost,
            "current_value": current_value,
            "gain_loss": gain_loss,
            "gain_loss_percentage": gain_loss_pct,
            "weight_in_portfolio": (current_value / portfolio['current_value'] * 100) if portfolio['current_value'] > 0 else 0,
            "notes": holding.notes
        })
    
    # Sort by current value
    holdings_detail.sort(key=lambda x: x['current_value'], reverse=True)
    
    # Performance metrics
    total_return_pct = portfolio['gain_loss_percentage']
    
    # Best and worst performers
    best_performer = max(holdings_detail, key=lambda x: x['gain_loss_percentage']) if holdings_detail else None
    worst_performer = min(holdings_detail, key=lambda x: x['gain_loss_percentage']) if holdings_detail else None
    
    return {
        "account_info": {
            "id": account.id,
            "name": account.name,
            "provider": account.provider_name,
            "currency": account.currency_code,
            "account_number": account.account_number
        },
        "portfolio_summary": {
            "total_invested": portfolio['total_invested'],
            "current_value": portfolio['current_value'],
            "total_gain_loss": portfolio['gain_loss'],
            "total_return_percentage": portfolio['gain_loss_percentage'],
            "number_of_holdings": portfolio['holdings_count']
        },
        "holdings": holdings_detail,
        "performance_analysis": {
            "best_performer": best_performer,
            "worst_performer": worst_performer,
            "average_return": sum(h['gain_loss_percentage'] for h in holdings_detail) / len(holdings_detail) if holdings_detail else 0,
            "total_unrealized_gains": sum(h['gain_loss'] for h in holdings_detail if h['gain_loss'] > 0),
            "total_unrealized_losses": sum(h['gain_loss'] for h in holdings_detail if h['gain_loss'] < 0)
        },
        "allocation": {
            "top_5_holdings": holdings_detail[:5],
            "holdings_by_weight": sorted(holdings_detail, key=lambda x: x['weight_in_portfolio'], reverse=True)
        }
    }


@router.get("/crypto/{account_id}")
def get_crypto_report(account_id: int, db: Session = Depends(get_db)):
    """
    Comprehensive crypto account report
    Includes: portfolio performance, holdings analysis, coin allocation
    """
    account = get_account(db, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account.account_type != "crypto":
        raise HTTPException(status_code=400, detail="Account must be crypto type")
    
    # Get portfolio summary
    portfolio = get_crypto_portfolio_value(db, account_id)
    
    # Get all holdings
    holdings = get_crypto_holdings(db, account_id=account_id)
    
    # Detailed holdings analysis
    holdings_detail = []
    for holding in holdings:
        current_price = holding.current_price or holding.purchase_price
        total_cost = holding.number_of_coins * holding.purchase_price
        current_value = holding.number_of_coins * current_price
        gain_loss = current_value - total_cost
        gain_loss_pct = (gain_loss / total_cost * 100) if total_cost > 0 else 0
        
        # Days held
        days_held = (date.today() - holding.purchase_date).days
        
        holdings_detail.append({
            "id": holding.id,
            "crypto_name": holding.crypto_name,
            "crypto_symbol": holding.crypto_symbol,
            "amount": holding.number_of_coins,
            "purchase_price": holding.purchase_price,
            "current_price": current_price,
            "purchase_date": str(holding.purchase_date),
            "days_held": days_held,
            "wallet_address": holding.wallet_address,
            "total_cost": total_cost,
            "current_value": current_value,
            "gain_loss": gain_loss,
            "gain_loss_percentage": gain_loss_pct,
            "weight_in_portfolio": (current_value / portfolio['current_value'] * 100) if portfolio['current_value'] > 0 else 0,
            "notes": holding.notes
        })
    
    # Sort by current value
    holdings_detail.sort(key=lambda x: x['current_value'], reverse=True)
    
    # Best and worst performers
    best_performer = max(holdings_detail, key=lambda x: x['gain_loss_percentage']) if holdings_detail else None
    worst_performer = min(holdings_detail, key=lambda x: x['gain_loss_percentage']) if holdings_detail else None
    
    return {
        "account_info": {
            "id": account.id,
            "name": account.name,
            "wallet_exchange": account.provider_name,
            "currency": account.currency_code
        },
        "portfolio_summary": {
            "total_invested": portfolio['total_invested'],
            "current_value": portfolio['current_value'],
            "total_gain_loss": portfolio['gain_loss'],
            "total_return_percentage": portfolio['gain_loss_percentage'],
            "number_of_coins": portfolio['holdings_count']
        },
        "holdings": holdings_detail,
        "performance_analysis": {
            "best_performer": best_performer,
            "worst_performer": worst_performer,
            "average_return": sum(h['gain_loss_percentage'] for h in holdings_detail) / len(holdings_detail) if holdings_detail else 0,
            "total_unrealized_gains": sum(h['gain_loss'] for h in holdings_detail if h['gain_loss'] > 0),
            "total_unrealized_losses": sum(h['gain_loss'] for h in holdings_detail if h['gain_loss'] < 0)
        },
        "allocation": {
            "top_holdings": holdings_detail[:5],
            "holdings_by_weight": sorted(holdings_detail, key=lambda x: x['weight_in_portfolio'], reverse=True)
        }
    }


@router.get("/credit-card/{account_id}")
def get_credit_card_report(
    account_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    """
    Comprehensive credit card report
    Includes: spending analysis, utilization trends, payment history
    """
    account = get_account(db, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account.account_type != "credit_card":
        raise HTTPException(status_code=400, detail="Account must be credit card type")
    
    # Default date range: last 12 months
    if not end_date:
        end_date = date.today()
    if not start_date:
        start_date = end_date - timedelta(days=365)
    
    # Get credit utilization
    credit_info = calculate_credit_utilization(db, account_id)
    
    # Get transactions
    transactions = get_transactions(
        db, account_id=account_id, start_date=start_date, end_date=end_date
    )
    
    # Spending analysis
    total_charges = sum(t.amount for t in transactions if t.transaction_type == "expense")
    total_payments = sum(t.amount for t in transactions if t.transaction_type == "income")
    
    # Monthly spending
    from sqlalchemy import case
    monthly_data = db.query(
        extract('year', models.Transaction.date).label('year'),
        extract('month', models.Transaction.date).label('month'),
        func.sum(case(
            (models.Transaction.transaction_type == 'expense', models.Transaction.amount),
            else_=0
        )).label('charges'),
        func.sum(case(
            (models.Transaction.transaction_type == 'income', models.Transaction.amount),
            else_=0
        )).label('payments')
    ).filter(
        models.Transaction.account_id == account_id,
        models.Transaction.date >= start_date,
        models.Transaction.date <= end_date
    ).group_by('year', 'month').order_by('year', 'month').all()
    
    monthly_summary = []
    for row in monthly_data:
        charges = float(row.charges or 0)
        payments = float(row.payments or 0)
        monthly_summary.append({
            "year": int(row.year),
            "month": int(row.month),
            "month_name": datetime(int(row.year), int(row.month), 1).strftime("%B %Y"),
            "charges": charges,
            "payments": payments,
            "net": charges - payments
        })
    
    # Category breakdown
    category_breakdown = db.query(
        models.Category.name,
        func.sum(models.Transaction.amount).label('total'),
        func.count(models.Transaction.id).label('count')
    ).join(
        models.Transaction
    ).filter(
        models.Transaction.account_id == account_id,
        models.Transaction.transaction_type == 'expense',
        models.Transaction.date >= start_date,
        models.Transaction.date <= end_date
    ).group_by(models.Category.id).all()
    
    categories = []
    for row in category_breakdown:
        categories.append({
            "category": row.name,
            "total": float(row.total),
            "count": row.count,
            "percentage": (float(row.total) / total_charges * 100) if total_charges > 0 else 0
        })
    
    categories.sort(key=lambda x: x['total'], reverse=True)
    
    return {
        "account_info": {
            "id": account.id,
            "name": account.name,
            "issuer": account.bank_name,
            "card_number": account.account_number,
            "currency": account.currency_code
        },
        "credit_status": {
            "credit_limit": credit_info['credit_limit'],
            "current_balance": credit_info['current_balance'],
            "available_credit": credit_info['available_credit'],
            "utilization_percentage": credit_info['utilization_percentage'],
            "interest_rate": account.interest_rate or 0
        },
        "period": {
            "start_date": str(start_date),
            "end_date": str(end_date),
            "days": (end_date - start_date).days
        },
        "spending_summary": {
            "total_charges": total_charges,
            "total_payments": total_payments,
            "net_change": total_charges - total_payments,
            "average_monthly_spending": total_charges / 12 if (end_date - start_date).days >= 365 else total_charges / ((end_date - start_date).days / 30),
            "transaction_count": len([t for t in transactions if t.transaction_type == "expense"])
        },
        "monthly_breakdown": monthly_summary,
        "category_breakdown": categories,
        "top_transactions": [
            {
                "date": str(t.date),
                "amount": t.amount,
                "description": t.description,
                "category": t.category.name if t.category else "Uncategorized"
            }
            for t in sorted(
                [t for t in transactions if t.transaction_type == "expense"],
                key=lambda x: x.amount,
                reverse=True
            )[:20]
        ],
        "recommendations": generate_credit_card_recommendations(credit_info, total_charges, account.interest_rate or 0)
    }


@router.get("/loan/{account_id}")
def get_loan_report(account_id: int, db: Session = Depends(get_db)):
    """
    Comprehensive loan report
    Includes: payment schedule, amortization, interest analysis
    """
    account = get_account(db, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account.account_type != "loan":
        raise HTTPException(status_code=400, detail="Account must be loan type")
    
    # Get loan balance info
    loan_info = calculate_loan_balance(db, account_id)
    
    # Get payment history
    payments = db.query(models.Transaction).filter(
        models.Transaction.account_id == account_id,
        models.Transaction.transaction_type == "expense"
    ).order_by(models.Transaction.date).all()
    
    payment_history = []
    for payment in payments:
        payment_history.append({
            "date": str(payment.date),
            "amount": payment.amount,
            "description": payment.description
        })
    
    # Calculate projections
    monthly_emi = account.monthly_emi or 0
    interest_rate_monthly = (account.interest_rate or 0) / 12 / 100
    remaining_balance = loan_info['remaining_balance']
    months_remaining = loan_info['months_remaining']
    
    # Amortization schedule (next 12 months)
    amortization_schedule = []
    balance = remaining_balance
    for month in range(1, min(13, months_remaining + 1)):
        interest_payment = balance * interest_rate_monthly
        principal_payment = monthly_emi - interest_payment
        balance -= principal_payment
        
        amortization_schedule.append({
            "month": month,
            "payment": monthly_emi,
            "principal": principal_payment,
            "interest": interest_payment,
            "remaining_balance": max(0, balance)
        })
    
    # Total interest calculations
    total_interest_paid = sum(p.amount for p in payments) - (account.loan_amount - remaining_balance)
    total_interest_remaining = (monthly_emi * months_remaining) - remaining_balance
    total_interest = total_interest_paid + total_interest_remaining
    
    return {
        "account_info": {
            "id": account.id,
            "name": account.name,
            "lender": account.bank_name,
            "currency": account.currency_code
        },
        "loan_details": {
            "original_amount": loan_info['original_amount'],
            "start_date": str(account.loan_start_date),
            "duration_months": account.loan_duration_months,
            "interest_rate": account.interest_rate,
            "monthly_emi": monthly_emi
        },
        "current_status": {
            "remaining_balance": loan_info['remaining_balance'],
            "total_paid": loan_info['total_paid'],
            "months_elapsed": loan_info['months_elapsed'],
            "months_remaining": loan_info['months_remaining'],
            "payments_made": loan_info['payments_count'],
            "completion_percentage": (loan_info['total_paid'] / loan_info['original_amount'] * 100) if loan_info['original_amount'] > 0 else 0
        },
        "interest_analysis": {
            "total_interest_paid": total_interest_paid,
            "total_interest_remaining": total_interest_remaining,
            "total_interest_over_life": total_interest,
            "effective_cost": loan_info['original_amount'] + total_interest
        },
        "payment_history": payment_history,
        "amortization_schedule_next_12_months": amortization_schedule,
        "projections": {
            "estimated_payoff_date": str(date.today() + timedelta(days=months_remaining * 30)),
            "total_remaining_payments": monthly_emi * months_remaining,
            "average_monthly_principal": remaining_balance / months_remaining if months_remaining > 0 else 0
        }
    }


def generate_credit_card_recommendations(credit_info: Dict, total_charges: float, interest_rate: float) -> List[str]:
    """Generate recommendations based on credit card usage"""
    recommendations = []
    
    utilization = credit_info['utilization_percentage']
    if utilization > 70:
        recommendations.append("⚠️ High utilization detected! Try to keep utilization below 30% for better credit score.")
    elif utilization > 30:
        recommendations.append("💡 Consider paying down balance to improve credit utilization ratio.")
    else:
        recommendations.append("✅ Good utilization ratio! Keep it up.")
    
    if total_charges > credit_info['credit_limit'] * 0.8:
        recommendations.append("⚠️ You're spending close to your credit limit. Consider requesting a limit increase or reducing spending.")
    
    if interest_rate > 20:
        recommendations.append("💡 High interest rate detected. Consider balance transfer to a lower rate card.")
    
    return recommendations
