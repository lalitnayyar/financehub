"""
Currency conversion utilities
"""
from datetime import datetime, timedelta
from typing import Optional, Dict
import logging

logger = logging.getLogger(__name__)


class CurrencyConverter:
    """Handle currency conversions with caching"""
    
    def __init__(self, fx_rates_cache: Dict[str, float] = None):
        """
        Initialize converter with optional FX rates cache
        
        Args:
            fx_rates_cache: Dictionary of currency pairs to rates
                           Format: {"USD_EUR": 0.85, "EUR_USD": 1.18, ...}
        """
        self.fx_rates_cache = fx_rates_cache or {}
    
    def convert(
        self,
        amount: float,
        from_currency: str,
        to_currency: str,
        fx_rate: Optional[float] = None
    ) -> float:
        """
        Convert amount from one currency to another
        
        Args:
            amount: Amount to convert
            from_currency: Source currency code
            to_currency: Target currency code
            fx_rate: Optional explicit FX rate (from_currency per to_currency)
        
        Returns:
            Converted amount
        """
        # Same currency, no conversion needed
        if from_currency == to_currency:
            return amount
        
        # Use provided rate if available
        if fx_rate is not None:
            return amount * fx_rate
        
        # Look up rate in cache
        cache_key = f"{from_currency}_{to_currency}"
        if cache_key in self.fx_rates_cache:
            rate = self.fx_rates_cache[cache_key]
            return amount * rate
        
        # Try inverse rate
        inverse_key = f"{to_currency}_{from_currency}"
        if inverse_key in self.fx_rates_cache:
            inverse_rate = self.fx_rates_cache[inverse_key]
            if inverse_rate != 0:
                rate = 1 / inverse_rate
                return amount * rate
        
        # No rate available
        logger.warning(f"No FX rate available for {from_currency} to {to_currency}")
        return amount  # Return original amount as fallback
    
    def convert_to_base(
        self,
        amount: float,
        currency: str,
        base_currency: str,
        fx_rate_to_base: Optional[float] = None
    ) -> float:
        """
        Convert amount to base currency
        
        Args:
            amount: Amount to convert
            currency: Source currency code
            base_currency: Base currency code
            fx_rate_to_base: Optional stored FX rate to base
        
        Returns:
            Amount in base currency
        """
        return self.convert(amount, currency, base_currency, fx_rate_to_base)
    
    def get_rate(self, from_currency: str, to_currency: str) -> Optional[float]:
        """
        Get exchange rate between two currencies
        
        Args:
            from_currency: Source currency code
            to_currency: Target currency code
        
        Returns:
            Exchange rate or None if not available
        """
        if from_currency == to_currency:
            return 1.0
        
        cache_key = f"{from_currency}_{to_currency}"
        if cache_key in self.fx_rates_cache:
            return self.fx_rates_cache[cache_key]
        
        # Try inverse
        inverse_key = f"{to_currency}_{from_currency}"
        if inverse_key in self.fx_rates_cache:
            inverse_rate = self.fx_rates_cache[inverse_key]
            if inverse_rate != 0:
                return 1 / inverse_rate
        
        return None
    
    def update_cache(self, rates: Dict[str, float]):
        """
        Update FX rates cache
        
        Args:
            rates: Dictionary of currency pairs to rates
        """
        self.fx_rates_cache.update(rates)
    
    def clear_cache(self):
        """Clear FX rates cache"""
        self.fx_rates_cache.clear()


def normalize_transactions_to_base(
    transactions: list,
    base_currency: str,
    converter: CurrencyConverter
) -> list:
    """
    Normalize transaction amounts to base currency
    
    Args:
        transactions: List of transaction dictionaries
        base_currency: Base currency code
        converter: CurrencyConverter instance
    
    Returns:
        List of transactions with added 'amount_base' field
    """
    normalized = []
    
    for txn in transactions:
        txn_copy = txn.copy()
        
        # Get stored FX rate or use converter
        fx_rate = txn.get('fx_rate_to_base')
        amount_base = converter.convert_to_base(
            txn['amount'],
            txn['currency_code'],
            base_currency,
            fx_rate
        )
        
        txn_copy['amount_base'] = amount_base
        txn_copy['base_currency'] = base_currency
        normalized.append(txn_copy)
    
    return normalized


def calculate_portfolio_value(
    accounts: list,
    base_currency: str,
    converter: CurrencyConverter
) -> Dict[str, float]:
    """
    Calculate total portfolio value in base currency
    
    Args:
        accounts: List of account dictionaries with balance and currency_code
        base_currency: Base currency code
        converter: CurrencyConverter instance
    
    Returns:
        Dictionary with total value and breakdown by account type
    """
    total = 0.0
    by_type = {}
    
    for account in accounts:
        balance = account.get('balance', 0.0)
        currency = account.get('currency_code')
        account_type = account.get('account_type', 'other')
        
        # Convert to base currency
        balance_base = converter.convert(balance, currency, base_currency)
        total += balance_base
        
        # Aggregate by type
        if account_type not in by_type:
            by_type[account_type] = 0.0
        by_type[account_type] += balance_base
    
    return {
        'total': total,
        'by_type': by_type,
        'base_currency': base_currency
    }


def format_amount_with_conversion(
    amount: float,
    currency: str,
    base_currency: str,
    converter: CurrencyConverter,
    show_both: bool = True
) -> str:
    """
    Format amount with optional base currency conversion
    
    Args:
        amount: Amount to format
        currency: Currency code
        base_currency: Base currency code
        converter: CurrencyConverter instance
        show_both: Whether to show both native and base currency
    
    Returns:
        Formatted string
    """
    from .currencies import format_currency
    
    native_str = format_currency(amount, currency)
    
    if not show_both or currency == base_currency:
        return native_str
    
    # Convert and show base currency equivalent
    amount_base = converter.convert(amount, currency, base_currency)
    base_str = format_currency(amount_base, base_currency)
    
    return f"{native_str} ({base_str})"


def get_fx_rate_change(
    current_rate: float,
    previous_rate: float
) -> Dict[str, float]:
    """
    Calculate FX rate change percentage
    
    Args:
        current_rate: Current exchange rate
        previous_rate: Previous exchange rate
    
    Returns:
        Dictionary with absolute and percentage change
    """
    if previous_rate == 0:
        return {'absolute': 0.0, 'percentage': 0.0}
    
    absolute_change = current_rate - previous_rate
    percentage_change = (absolute_change / previous_rate) * 100
    
    return {
        'absolute': absolute_change,
        'percentage': percentage_change
    }


def calculate_weighted_average_rate(
    transactions: list,
    from_currency: str,
    to_currency: str
) -> Optional[float]:
    """
    Calculate weighted average exchange rate from transactions
    
    Args:
        transactions: List of transactions with amounts and fx_rate_to_base
        from_currency: Source currency
        to_currency: Target currency (usually base currency)
    
    Returns:
        Weighted average rate or None
    """
    total_amount = 0.0
    weighted_sum = 0.0
    
    for txn in transactions:
        if txn.get('currency_code') == from_currency:
            amount = abs(txn.get('amount', 0))
            fx_rate = txn.get('fx_rate_to_base')
            
            if fx_rate is not None:
                total_amount += amount
                weighted_sum += amount * fx_rate
    
    if total_amount == 0:
        return None
    
    return weighted_sum / total_amount
