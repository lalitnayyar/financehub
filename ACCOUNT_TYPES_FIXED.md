# Account Types - Fixed and Enhanced

## Summary of Changes

All account-related functionality has been fixed to properly handle different account types with their specific fields and requirements.

## Account Types Supported

### 1. **Checking Account** ✅
- **Fields**: Bank Name, Branch Name, Account Number
- **Purpose**: Day-to-day banking transactions
- **Features**: Track balance, transactions

### 2. **Savings Account** ✅
- **Fields**: Bank Name, Branch Name, Account Number
- **Purpose**: Savings and interest-bearing accounts
- **Features**: Track balance, transactions

### 3. **Investment Account** ✅
- **Fields**: Investment Provider (required), Account Number
- **Purpose**: Stock portfolio management
- **Features**:
  - Add/manage stock holdings
  - Track: Stock name, symbol, quantity, buy price, current price, purchase date
  - Portfolio summary: Total invested, current value, gain/loss, gain/loss %
  - View detailed holdings table
- **API Endpoints**:
  - `POST /api/holdings/stocks` - Add stock holding
  - `GET /api/holdings/stocks?account_id={id}` - Get all stocks
  - `GET /api/holdings/stocks/account/{id}/portfolio` - Get portfolio summary
  - `PUT /api/holdings/stocks/{id}` - Update stock holding
  - `DELETE /api/holdings/stocks/{id}` - Delete stock holding

### 4. **Crypto Account** ✅
- **Fields**: Wallet/Exchange Name, Wallet Address
- **Purpose**: Cryptocurrency portfolio management
- **Features**:
  - Add/manage crypto holdings
  - Track: Crypto name, symbol, amount, buy price, current price, purchase date, wallet address
  - Portfolio summary: Total invested, current value, gain/loss, gain/loss %
  - View detailed holdings table
  - Support for up to 8 decimal places for crypto amounts
- **API Endpoints**:
  - `POST /api/holdings/crypto` - Add crypto holding
  - `GET /api/holdings/crypto?account_id={id}` - Get all crypto
  - `GET /api/holdings/crypto/account/{id}/portfolio` - Get portfolio summary
  - `PUT /api/holdings/crypto/{id}` - Update crypto holding
  - `DELETE /api/holdings/crypto/{id}` - Delete crypto holding

### 5. **Credit Card** ✅
- **Fields**: 
  - Card Issuer/Bank (required)
  - Credit Limit (required)
  - Card Number (last 4 digits)
  - Interest Rate (APR %)
- **Purpose**: Credit card tracking and utilization monitoring
- **Features**:
  - Track current balance
  - Calculate available credit
  - Show utilization percentage
  - Visual progress bar for utilization
- **API Endpoints**:
  - `GET /api/accounts/{id}/credit-status` - Get credit utilization details

### 6. **Loan Account** ✅
- **Fields**:
  - Lender/Bank Name (required)
  - Loan Amount (required)
  - Loan Start Date (required)
  - Duration in months (required)
  - Interest Rate % (required)
  - Monthly EMI (required)
- **Purpose**: Track loans (home, car, personal, etc.)
- **Features**:
  - Track original loan amount
  - Calculate remaining balance based on payments
  - Show months elapsed and remaining
  - Display total paid amount
  - Monthly EMI tracking
- **API Endpoints**:
  - `GET /api/accounts/{id}/loan-status` - Get loan balance and payment details

### 7. **Cash Wallet** ✅
- **Fields**: None (basic account)
- **Purpose**: Track physical cash or petty cash
- **Features**: Simple balance tracking

### 8. **Other** ✅
- **Fields**: Customizable
- **Purpose**: Any other account type
- **Features**: Basic account functionality

## New API Endpoints Added

### Users API
- `POST /api/users` - Create user
- `GET /api/users/{id}` - Get user
- `GET /api/users` - List users
- `PUT /api/users/{id}` - Update user
- `DELETE /api/users/{id}` - Delete user

### Holdings API
- **Stock Holdings**:
  - `POST /api/holdings/stocks` - Create stock holding
  - `GET /api/holdings/stocks` - List stock holdings
  - `GET /api/holdings/stocks/{id}` - Get specific holding
  - `PUT /api/holdings/stocks/{id}` - Update holding
  - `DELETE /api/holdings/stocks/{id}` - Delete holding
  - `GET /api/holdings/stocks/account/{id}/portfolio` - Portfolio summary

- **Crypto Holdings**:
  - `POST /api/holdings/crypto` - Create crypto holding
  - `GET /api/holdings/crypto` - List crypto holdings
  - `GET /api/holdings/crypto/{id}` - Get specific holding
  - `PUT /api/holdings/crypto/{id}` - Update holding
  - `DELETE /api/holdings/crypto/{id}` - Delete holding
  - `GET /api/holdings/crypto/account/{id}/portfolio` - Portfolio summary

### Account Status APIs
- `GET /api/accounts/{id}/loan-status` - Get loan balance calculation
- `GET /api/accounts/{id}/credit-status` - Get credit card utilization

## Frontend Enhancements

### Account Creation Form
- **Dynamic fields** based on account type selection
- **Validation** for required fields per account type
- **Helpful hints** for each account type
- **Clear labeling** with asterisks (*) for required fields

### Account Details View
- **Type-specific views** for each account type
- **Investment accounts**: Stock holdings table with buy/sell tracking
- **Crypto accounts**: Crypto holdings table with wallet info
- **Credit cards**: Utilization dashboard with progress bar
- **Loans**: Payment tracking and remaining balance calculator
- **Portfolio summaries**: Gain/loss calculations and percentages

### Holdings Management
- **Add stock holdings**: Form with stock name, symbol, quantity, prices, dates
- **Add crypto holdings**: Form with crypto name, symbol, amount, prices, wallet
- **View holdings**: Detailed tables with all information
- **Portfolio metrics**: Real-time calculations of gains/losses

## Database Schema

All account types use the same `accounts` table with optional fields:

```sql
CREATE TABLE accounts (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    name VARCHAR(100) NOT NULL,
    currency_code VARCHAR(10) NOT NULL,
    account_type VARCHAR(50) NOT NULL,
    balance FLOAT DEFAULT 0.0,
    description TEXT,
    is_active INTEGER DEFAULT 1,
    
    -- Bank fields (checking, savings, credit_card)
    bank_name VARCHAR(200),
    branch_name VARCHAR(200),
    account_number VARCHAR(100),
    
    -- Investment provider
    provider_name VARCHAR(200),
    
    -- Credit card
    credit_limit FLOAT,
    
    -- Loan fields
    loan_amount FLOAT,
    loan_start_date DATE,
    loan_duration_months INTEGER,
    monthly_emi FLOAT,
    interest_rate FLOAT,
    
    created_at DATETIME,
    updated_at DATETIME
);
```

Stock and crypto holdings are stored in separate tables:

```sql
CREATE TABLE stock_holdings (
    id INTEGER PRIMARY KEY,
    account_id INTEGER NOT NULL,
    stock_name VARCHAR(200) NOT NULL,
    stock_code VARCHAR(20) NOT NULL,
    number_of_shares FLOAT NOT NULL,
    purchase_price FLOAT NOT NULL,
    purchase_date DATE NOT NULL,
    current_price FLOAT,
    currency_code VARCHAR(10) NOT NULL,
    notes TEXT,
    created_at DATETIME,
    updated_at DATETIME
);

CREATE TABLE crypto_holdings (
    id INTEGER PRIMARY KEY,
    account_id INTEGER NOT NULL,
    crypto_name VARCHAR(100) NOT NULL,
    crypto_symbol VARCHAR(20) NOT NULL,
    wallet_address VARCHAR(200),
    number_of_coins FLOAT NOT NULL,
    purchase_price FLOAT NOT NULL,
    purchase_date DATE NOT NULL,
    current_price FLOAT,
    currency_code VARCHAR(10) NOT NULL,
    notes TEXT,
    created_at DATETIME,
    updated_at DATETIME
);
```

## Files Modified/Created

### Backend
1. **Created**: `backend/api/users.py` - User management endpoints
2. **Created**: `backend/api/holdings.py` - Stock and crypto holdings endpoints
3. **Modified**: `backend/main.py` - Added users and holdings routers
4. **Modified**: `backend/api/accounts.py` - Added loan-status and credit-status endpoints

### Frontend
1. **Modified**: `frontend/pages/accounts.py` - Enhanced account creation form with type-specific fields
2. **Created**: `frontend/pages/account_details.py` - Detailed account view with holdings management

### Scripts
1. **Created**: `init_default_user.py` - Initialize default user and categories
2. **Created**: `test_account_types.py` - Test script for all account types

## Usage Examples

### Creating Different Account Types

**Investment Account:**
```bash
curl -X POST http://localhost:8000/api/accounts/ \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "name": "Fidelity Portfolio",
    "currency_code": "USD",
    "account_type": "investment",
    "provider_name": "Fidelity",
    "is_active": true
  }'
```

**Crypto Account:**
```bash
curl -X POST http://localhost:8000/api/accounts/ \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "name": "Coinbase Wallet",
    "currency_code": "BTC",
    "account_type": "crypto",
    "provider_name": "Coinbase",
    "is_active": true
  }'
```

**Credit Card:**
```bash
curl -X POST http://localhost:8000/api/accounts/ \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "name": "Amex Gold",
    "currency_code": "USD",
    "account_type": "credit_card",
    "bank_name": "American Express",
    "credit_limit": 10000.0,
    "interest_rate": 18.5,
    "is_active": true
  }'
```

**Loan:**
```bash
curl -X POST http://localhost:8000/api/accounts/ \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "name": "Home Loan",
    "currency_code": "USD",
    "account_type": "loan",
    "bank_name": "Wells Fargo",
    "loan_amount": 250000.0,
    "loan_start_date": "2024-01-01",
    "loan_duration_months": 360,
    "monthly_emi": 1500.0,
    "interest_rate": 3.5,
    "is_active": true
  }'
```

### Adding Holdings

**Add Stock:**
```bash
curl -X POST http://localhost:8000/api/holdings/stocks \
  -H "Content-Type: application/json" \
  -d '{
    "account_id": 1,
    "stock_name": "Apple Inc.",
    "stock_code": "AAPL",
    "number_of_shares": 10,
    "purchase_price": 150.00,
    "current_price": 175.00,
    "purchase_date": "2024-01-15",
    "currency_code": "USD"
  }'
```

**Add Crypto:**
```bash
curl -X POST http://localhost:8000/api/holdings/crypto \
  -H "Content-Type: application/json" \
  -d '{
    "account_id": 2,
    "crypto_name": "Bitcoin",
    "crypto_symbol": "BTC",
    "number_of_coins": 0.5,
    "purchase_price": 45000.00,
    "current_price": 50000.00,
    "purchase_date": "2024-01-15",
    "currency_code": "USD",
    "wallet_address": "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"
  }'
```

## Testing

Run the test script to verify all account types:
```bash
./venv/bin/python3 test_account_types.py
```

## Next Steps

1. ✅ All account types properly configured
2. ✅ Holdings management for investments and crypto
3. ✅ Loan and credit card calculations
4. 🔄 Transaction handling for buy/sell operations (can be enhanced)
5. 🔄 Price updates for stocks and crypto (can integrate with external APIs)
6. 🔄 Reports to include holdings data

## Notes

- Default user (ID: 1) created with email: demo@example.com
- All account types validated and tested
- Holdings are properly linked to accounts
- Portfolio calculations include gain/loss percentages
- Credit card utilization and loan balance calculations are automatic
