"""
Foreign Exchange Rate Manager
Handles fetching, caching, and managing FX rates from multiple sources
"""
import os
import httpx
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from .models import FXRate
from utils.currencies import is_cryptocurrency, get_all_currency_codes

load_dotenv()
logger = logging.getLogger(__name__)


class FXRateManager:
    """Manage foreign exchange rates with multiple API sources"""
    
    def __init__(self, db: Session):
        self.db = db
        self.cache_hours = int(os.getenv("FX_CACHE_HOURS", "24"))
        
        # API configurations
        self.exchangerate_api_key = os.getenv("EXCHANGERATE_API_KEY")
        self.exchangerate_base_url = os.getenv("EXCHANGERATE_BASE_URL", "https://v6.exchangerate-api.com/v6")
        
        self.openexchange_app_id = os.getenv("OPENEXCHANGE_APP_ID")
        self.openexchange_base_url = os.getenv("OPENEXCHANGE_BASE_URL", "https://openexchangerates.org/api")
        
        self.coingecko_api_key = os.getenv("COINGECKO_API_KEY")
        self.coingecko_base_url = os.getenv("COINGECKO_BASE_URL", "https://api.coingecko.com/api/v3")
    
    async def get_rate(
        self,
        base_currency: str,
        target_currency: str,
        force_refresh: bool = False
    ) -> Optional[float]:
        """
        Get exchange rate between two currencies
        
        Args:
            base_currency: Base currency code
            target_currency: Target currency code
            force_refresh: Force fetch from API instead of cache
        
        Returns:
            Exchange rate or None if not available
        """
        # Same currency
        if base_currency == target_currency:
            return 1.0
        
        # Try cache first
        if not force_refresh:
            cached_rate = self._get_cached_rate(base_currency, target_currency)
            if cached_rate is not None:
                return cached_rate
        
        # Fetch from API
        try:
            rate = await self._fetch_rate_from_api(base_currency, target_currency)
            if rate is not None:
                # Cache the rate
                self._cache_rate(base_currency, target_currency, rate)
                return rate
        except Exception as e:
            logger.error(f"Error fetching FX rate: {e}")
        
        # Fallback to last known rate
        return self._get_last_known_rate(base_currency, target_currency)
    
    async def get_rates_for_base(
        self,
        base_currency: str,
        target_currencies: List[str],
        force_refresh: bool = False
    ) -> Dict[str, float]:
        """
        Get exchange rates for multiple target currencies
        
        Args:
            base_currency: Base currency code
            target_currencies: List of target currency codes
            force_refresh: Force fetch from API
        
        Returns:
            Dictionary mapping target currency to rate
        """
        rates = {}
        
        for target in target_currencies:
            rate = await self.get_rate(base_currency, target, force_refresh)
            if rate is not None:
                rates[target] = rate
        
        return rates
    
    async def sync_all_rates(self, base_currency: str) -> Tuple[int, int]:
        """
        Sync all available currency rates for a base currency
        
        Args:
            base_currency: Base currency code
        
        Returns:
            Tuple of (success_count, error_count)
        """
        all_currencies = get_all_currency_codes()
        success_count = 0
        error_count = 0
        
        for target_currency in all_currencies:
            if target_currency == base_currency:
                continue
            
            try:
                rate = await self.get_rate(base_currency, target_currency, force_refresh=True)
                if rate is not None:
                    success_count += 1
                else:
                    error_count += 1
            except Exception as e:
                logger.error(f"Error syncing {base_currency}/{target_currency}: {e}")
                error_count += 1
        
        return success_count, error_count
    
    def _get_cached_rate(self, base_currency: str, target_currency: str) -> Optional[float]:
        """Get rate from cache if not expired"""
        cutoff_time = datetime.utcnow() - timedelta(hours=self.cache_hours)
        
        rate_record = (
            self.db.query(FXRate)
            .filter(
                FXRate.base_currency == base_currency,
                FXRate.target_currency == target_currency,
                FXRate.timestamp >= cutoff_time
            )
            .order_by(FXRate.timestamp.desc())
            .first()
        )
        
        if rate_record:
            logger.debug(f"Using cached rate for {base_currency}/{target_currency}: {rate_record.rate}")
            return rate_record.rate
        
        return None
    
    def _get_last_known_rate(self, base_currency: str, target_currency: str) -> Optional[float]:
        """Get last known rate regardless of age"""
        rate_record = (
            self.db.query(FXRate)
            .filter(
                FXRate.base_currency == base_currency,
                FXRate.target_currency == target_currency
            )
            .order_by(FXRate.timestamp.desc())
            .first()
        )
        
        if rate_record:
            logger.warning(f"Using stale rate for {base_currency}/{target_currency}: {rate_record.rate}")
            return rate_record.rate
        
        return None
    
    def _cache_rate(self, base_currency: str, target_currency: str, rate: float, source: str = "api"):
        """Cache exchange rate in database"""
        fx_rate = FXRate(
            base_currency=base_currency,
            target_currency=target_currency,
            rate=rate,
            source=source,
            timestamp=datetime.utcnow()
        )
        
        self.db.add(fx_rate)
        self.db.commit()
        logger.debug(f"Cached rate {base_currency}/{target_currency}: {rate}")
    
    async def _fetch_rate_from_api(self, base_currency: str, target_currency: str) -> Optional[float]:
        """
        Fetch rate from external API
        Tries multiple sources in order of preference
        """
        # Determine if crypto is involved
        base_is_crypto = is_cryptocurrency(base_currency)
        target_is_crypto = is_cryptocurrency(target_currency)
        
        if base_is_crypto or target_is_crypto:
            # Use CoinGecko for crypto
            return await self._fetch_from_coingecko(base_currency, target_currency)
        else:
            # Use fiat currency APIs
            # Try ExchangeRate-API first
            if self.exchangerate_api_key:
                rate = await self._fetch_from_exchangerate_api(base_currency, target_currency)
                if rate is not None:
                    return rate
            
            # Fallback to OpenExchangeRates
            if self.openexchange_app_id:
                return await self._fetch_from_openexchange(base_currency, target_currency)
        
        return None
    
    async def _fetch_from_exchangerate_api(
        self,
        base_currency: str,
        target_currency: str
    ) -> Optional[float]:
        """Fetch rate from ExchangeRate-API"""
        try:
            url = f"{self.exchangerate_base_url}/{self.exchangerate_api_key}/pair/{base_currency}/{target_currency}"
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url)
                response.raise_for_status()
                data = response.json()
                
                if data.get("result") == "success":
                    rate = data.get("conversion_rate")
                    logger.info(f"Fetched rate from ExchangeRate-API: {base_currency}/{target_currency} = {rate}")
                    return rate
        except Exception as e:
            logger.error(f"ExchangeRate-API error: {e}")
        
        return None
    
    async def _fetch_from_openexchange(
        self,
        base_currency: str,
        target_currency: str
    ) -> Optional[float]:
        """Fetch rate from OpenExchangeRates"""
        try:
            url = f"{self.openexchange_base_url}/latest.json"
            params = {
                "app_id": self.openexchange_app_id,
                "base": base_currency,
                "symbols": target_currency
            }
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                rates = data.get("rates", {})
                if target_currency in rates:
                    rate = rates[target_currency]
                    logger.info(f"Fetched rate from OpenExchange: {base_currency}/{target_currency} = {rate}")
                    return rate
        except Exception as e:
            logger.error(f"OpenExchangeRates error: {e}")
        
        return None
    
    async def _fetch_from_coingecko(
        self,
        base_currency: str,
        target_currency: str
    ) -> Optional[float]:
        """Fetch crypto rate from CoinGecko"""
        try:
            # Map currency codes to CoinGecko IDs
            crypto_map = {
                "BTC": "bitcoin",
                "ETH": "ethereum",
                "USDT": "tether",
                "USDC": "usd-coin",
                "BNB": "binancecoin",
                "XRP": "ripple",
                "ADA": "cardano",
                "SOL": "solana",
                "DOT": "polkadot",
                "DOGE": "dogecoin",
                "MATIC": "matic-network",
                "AVAX": "avalanche-2",
                "LINK": "chainlink",
                "UNI": "uniswap",
                "ATOM": "cosmos",
                "LTC": "litecoin",
                "BCH": "bitcoin-cash",
                "XLM": "stellar",
                "ALGO": "algorand",
                "VET": "vechain",
            }
            
            base_id = crypto_map.get(base_currency, base_currency.lower())
            target_lower = target_currency.lower()
            
            url = f"{self.coingecko_base_url}/simple/price"
            params = {
                "ids": base_id,
                "vs_currencies": target_lower
            }
            
            headers = {}
            if self.coingecko_api_key:
                headers["x-cg-pro-api-key"] = self.coingecko_api_key
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params, headers=headers)
                response.raise_for_status()
                data = response.json()
                
                if base_id in data and target_lower in data[base_id]:
                    rate = data[base_id][target_lower]
                    logger.info(f"Fetched rate from CoinGecko: {base_currency}/{target_currency} = {rate}")
                    return rate
        except Exception as e:
            logger.error(f"CoinGecko error: {e}")
        
        return None
    
    def clear_old_rates(self, days: int = 30):
        """
        Clear FX rates older than specified days
        
        Args:
            days: Number of days to keep
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        deleted = (
            self.db.query(FXRate)
            .filter(FXRate.timestamp < cutoff_date)
            .delete()
        )
        
        self.db.commit()
        logger.info(f"Cleared {deleted} old FX rate records")
        return deleted
