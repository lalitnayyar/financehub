"""
API Client for communicating with FastAPI backend
"""
import httpx
import logging
from typing import Dict, List, Optional, Any
from datetime import date

logger = logging.getLogger(__name__)


class APIClient:
    """Client for FastAPI backend"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")
        self.timeout = 30.0
    
    async def _request(self, method: str, endpoint: str, **kwargs) -> Dict:
        """Make HTTP request to API"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
                response = await client.request(method, url, **kwargs)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError as e:
            logger.error(f"API request failed: {e}")
            raise
    
    # ========================================================================
    # Transactions
    # ========================================================================
    
    async def get_transactions(
        self,
        user_id: Optional[int] = None,
        account_id: Optional[int] = None,
        category_id: Optional[int] = None,
        transaction_type: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Dict]:
        """Get transactions"""
        params = {
            "skip": skip,
            "limit": limit
        }
        if user_id:
            params["user_id"] = user_id
        if account_id:
            params["account_id"] = account_id
        if category_id:
            params["category_id"] = category_id
        if transaction_type:
            params["transaction_type"] = transaction_type
        if start_date:
            params["start_date"] = str(start_date)
        if end_date:
            params["end_date"] = str(end_date)
        
        return await self._request("GET", "/api/transactions", params=params)
    
    async def create_transaction(self, transaction_data: Dict) -> Dict:
        """Create transaction"""
        return await self._request("POST", "/api/transactions", json=transaction_data)
    
    async def update_transaction(self, transaction_id: int, update_data: Dict) -> Dict:
        """Update transaction"""
        return await self._request("PUT", f"/api/transactions/{transaction_id}", json=update_data)
    
    async def delete_transaction(self, transaction_id: int) -> Dict:
        """Delete transaction"""
        return await self._request("DELETE", f"/api/transactions/{transaction_id}")
    
    # ========================================================================
    # Accounts
    # ========================================================================
    
    async def get_accounts(
        self,
        user_id: Optional[int] = None,
        currency_code: Optional[str] = None,
        account_type: Optional[str] = None,
        is_active: bool = True
    ) -> List[Dict]:
        """Get accounts"""
        params = {}
        if user_id:
            params["user_id"] = user_id
        if currency_code:
            params["currency_code"] = currency_code
        if account_type:
            params["account_type"] = account_type
        if is_active is not None:
            params["is_active"] = is_active
        
        return await self._request("GET", "/api/accounts", params=params)
    
    async def create_account(self, account_data: Dict) -> Dict:
        """Create account"""
        return await self._request("POST", "/api/accounts", json=account_data)
    
    async def update_account(self, account_id: int, update_data: Dict) -> Dict:
        """Update account"""
        return await self._request("PUT", f"/api/accounts/{account_id}", json=update_data)
    
    async def delete_account(self, account_id: int) -> Dict:
        """Delete account"""
        return await self._request("DELETE", f"/api/accounts/{account_id}")
    
    # ========================================================================
    # FX Rates
    # ========================================================================
    
    async def get_fx_rate(self, base_currency: str, target_currency: str) -> Dict:
        """Get exchange rate"""
        return await self._request("GET", f"/api/fx-rates/rate/{base_currency}/{target_currency}")
    
    async def convert_currency(self, amount: float, from_currency: str, to_currency: str) -> Dict:
        """Convert currency"""
        data = {
            "amount": amount,
            "from_currency": from_currency,
            "to_currency": to_currency
        }
        return await self._request("POST", "/api/fx-rates/convert", json=data)
    
    async def sync_fx_rates(self, base_currency: str, target_currencies: List[str]) -> Dict:
        """Sync FX rates"""
        data = {
            "base_currency": base_currency,
            "target_currencies": target_currencies
        }
        return await self._request("POST", "/api/fx-rates/sync", json=data)
    
    # ========================================================================
    # Reports
    # ========================================================================
    
    async def get_income_statement(
        self,
        user_id: int,
        period: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        base_currency: Optional[str] = None
    ) -> Dict:
        """Get income statement report"""
        params = {"user_id": user_id}
        if period:
            params["period"] = period
        if start_date:
            params["start_date"] = str(start_date)
        if end_date:
            params["end_date"] = str(end_date)
        if base_currency:
            params["base_currency"] = base_currency
        
        return await self._request("GET", "/api/reports/income-statement", params=params)
    
    async def get_balance_sheet(self, user_id: int, base_currency: Optional[str] = None) -> Dict:
        """Get balance sheet report"""
        params = {"user_id": user_id}
        if base_currency:
            params["base_currency"] = base_currency
        
        return await self._request("GET", "/api/reports/balance-sheet", params=params)
    
    async def get_category_summary(
        self,
        user_id: int,
        period: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        category_type: Optional[str] = None
    ) -> Dict:
        """Get category summary report"""
        params = {"user_id": user_id}
        if period:
            params["period"] = period
        if start_date:
            params["start_date"] = str(start_date)
        if end_date:
            params["end_date"] = str(end_date)
        if category_type:
            params["category_type"] = category_type
        
        return await self._request("GET", "/api/reports/category-summary", params=params)
    
    # ========================================================================
    # Chat
    # ========================================================================
    
    async def send_chat_message(
        self,
        user_id: int,
        message: str,
        conversation_history: Optional[List[Dict]] = None
    ) -> Dict:
        """Send message to AI assistant"""
        data = {
            "user_id": user_id,
            "message": message,
            "conversation_history": conversation_history or []
        }
        return await self._request("POST", "/api/chat", json=data)
    
    async def get_chat_welcome(self) -> Dict:
        """Get chat welcome message"""
        return await self._request("GET", "/api/chat/welcome")
