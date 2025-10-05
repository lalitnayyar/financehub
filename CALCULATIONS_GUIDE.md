# 📊 MyFinanceHub - Calculations & Reports Guide

**Enhanced by:** Lalit Nayyar  
**Date:** October 5, 2025  
**Version:** 1.1.0

---

## 🎯 Overview

MyFinanceHub now includes comprehensive calculations for all account types including stocks, crypto, loans, and credit cards. These calculations are integrated into reports and AI chat responses.

---

## 💼 Investment Portfolio Calculations

### Stock Holdings

**Tracked Metrics:**
- Total Invested Amount
- Current Portfolio Value
- Gain/Loss (Amount)
- Gain/Loss (Percentage)
- Number of Holdings

**Formula:**
```python
Total Invested = Σ(shares × purchase_price)
Current Value = Σ(shares × current_price)
Gain/Loss = Current Value - Total Invested
Gain/Loss % = (Gain/Loss / Total Invested) × 100
```

**Example:**
```
Stock: AAPL
Shares: 100
Purchase Price: $150
Current Price: $180

Invested: 100 × $150 = $15,000
Current: 100 × $180 = $18,000
Gain: $18,000 - $15,000 = $3,000
Gain %: ($3,000 / $15,000) × 100 = 20%
```

**API Endpoint:**
```http
GET /api/portfolio-value/{account_id}
```

**Response:**
```json
{
  "total_invested": 15000.00,
  "current_value": 18000.00,
  "gain_loss": 3000.00,
  "gain_loss_percentage": 20.0,
  "holdings_count": 1
}
```

---

## ₿ Crypto Portfolio Calculations

### Cryptocurrency Holdings

**Tracked Metrics:**
- Total Invested Amount (in fiat)
- Current Portfolio Value (in fiat)
- Gain/Loss (Amount)
- Gain/Loss (Percentage)
- Number of Holdings

**Formula:**
```python
Total Invested = Σ(coins × purchase_price_usd)
Current Value = Σ(coins × current_price_usd)
Gain/Loss = Current Value - Total Invested
Gain/Loss % = (Gain/Loss / Total Invested) × 100
```

**Example:**
```
Crypto: Bitcoin (BTC)
Coins: 0.5
Purchase Price: $40,000
Current Price: $50,000

Invested: 0.5 × $40,000 = $20,000
Current: 0.5 × $50,000 = $25,000
Gain: $25,000 - $20,000 = $5,000
Gain %: ($5,000 / $20,000) × 100 = 25%
```

**API Endpoint:**
```http
GET /api/crypto-portfolio-value/{account_id}
```

---

## 🏠 Loan Balance Calculations

### Loan Tracking

**Tracked Metrics:**
- Original Loan Amount
- Total Paid (from transactions)
- Remaining Balance
- Monthly EMI
- Interest Rate
- Months Elapsed
- Months Remaining
- Payment Count

**Formula:**
```python
Total Paid = Σ(all payment transactions)
Remaining Balance = Original Amount - Total Paid
Months Elapsed = (Current Date - Start Date) in months
Months Remaining = Total Duration - Months Elapsed
```

**Example:**
```
Loan: Home Mortgage
Original Amount: $300,000
Start Date: Jan 1, 2024
Duration: 360 months (30 years)
Monthly EMI: $1,500
Interest Rate: 3.5%

After 12 months:
Total Paid: 12 × $1,500 = $18,000
Remaining: $300,000 - $18,000 = $282,000
Months Elapsed: 12
Months Remaining: 360 - 12 = 348
```

**API Endpoint:**
```http
GET /api/loan-balance/{account_id}
```

**Response:**
```json
{
  "original_amount": 300000.00,
  "total_paid": 18000.00,
  "remaining_balance": 282000.00,
  "monthly_emi": 1500.00,
  "interest_rate": 3.5,
  "months_elapsed": 12,
  "months_remaining": 348,
  "payments_count": 12
}
```

---

## 💳 Credit Card Utilization

### Credit Card Tracking

**Tracked Metrics:**
- Credit Limit
- Current Balance
- Available Credit
- Utilization Percentage
- Bank Name

**Formula:**
```python
Current Balance = |account.balance|
Available Credit = Credit Limit - Current Balance
Utilization % = (Current Balance / Credit Limit) × 100
```

**Example:**
```
Card: Chase Sapphire
Credit Limit: $10,000
Current Balance: $2,500

Available: $10,000 - $2,500 = $7,500
Utilization: ($2,500 / $10,000) × 100 = 25%
```

**Utilization Guidelines:**
- **Excellent:** < 10%
- **Good:** 10-30%
- **Fair:** 30-50%
- **Poor:** > 50%

**API Endpoint:**
```http
GET /api/credit-utilization/{account_id}
```

---

## 📈 Enhanced Balance Sheet Report

### New Report Sections

The balance sheet now includes detailed breakdowns:

#### 1. Investment Portfolios
```json
"investment_portfolios": [
  {
    "account_name": "Fidelity Brokerage",
    "provider": "Fidelity Investments",
    "invested": 50000.00,
    "current_value": 62000.00,
    "gain_loss": 12000.00,
    "gain_loss_pct": 24.0,
    "holdings_count": 5
  }
]
```

#### 2. Crypto Portfolios
```json
"crypto_portfolios": [
  {
    "account_name": "Crypto Wallet",
    "invested": 20000.00,
    "current_value": 25000.00,
    "gain_loss": 5000.00,
    "gain_loss_pct": 25.0,
    "holdings_count": 3
  }
]
```

#### 3. Loans
```json
"loans": [
  {
    "account_name": "Home Mortgage",
    "bank": "Wells Fargo",
    "original_amount": 300000.00,
    "total_paid": 18000.00,
    "remaining_balance": 282000.00,
    "monthly_emi": 1500.00,
    "interest_rate": 3.5,
    "months_remaining": 348
  }
]
```

#### 4. Credit Cards
```json
"credit_cards": [
  {
    "account_name": "Chase Sapphire",
    "bank": "Chase Bank",
    "credit_limit": 10000.00,
    "current_balance": 2500.00,
    "available_credit": 7500.00,
    "utilization_pct": 25.0
  }
]
```

---

## 🤖 AI Chat Integration

### Enhanced Agent Prompts

The AI agents now understand:

1. **Investment Queries:**
   - "What's my portfolio performance?"
   - "Show me my stock gains"
   - "How much have I invested?"

2. **Crypto Queries:**
   - "What's my crypto portfolio worth?"
   - "Show my Bitcoin holdings"
   - "Crypto gains and losses?"

3. **Loan Queries:**
   - "How much do I owe on my mortgage?"
   - "When will my loan be paid off?"
   - "Show my loan payment history"

4. **Credit Card Queries:**
   - "What's my credit utilization?"
   - "How much credit do I have available?"
   - "Am I using too much credit?"

### Context Provided to AI

The AI receives:
```python
{
  "accounts": [...],  # All accounts with details
  "recent_transactions": [...],
  "net_worth": {...},
  "investment_portfolios": [...],  # NEW
  "crypto_portfolios": [...],      # NEW
  "loans": [...],                  # NEW
  "credit_cards": [...]            # NEW
}
```

---

## 📊 Report Calculations

### Net Worth Calculation

**Enhanced Formula:**
```python
Assets = 
  + Bank Accounts (checking, savings, cash)
  + Investment Portfolio Current Value
  + Crypto Portfolio Current Value

Liabilities = 
  + Loan Remaining Balances
  + Credit Card Current Balances

Net Worth = Assets - Liabilities
```

**Example:**
```
Assets:
  Checking: $10,000
  Savings: $5,000
  Investments: $62,000 (current value)
  Crypto: $25,000 (current value)
  Total Assets: $102,000

Liabilities:
  Mortgage: $282,000
  Credit Card: $2,500
  Total Liabilities: $284,500

Net Worth: $102,000 - $284,500 = -$182,500
```

---

## 🔄 Real-Time Updates

### Price Updates

**Stock Prices:**
- Update via `PUT /api/stock-holdings/{id}`
- Set `current_price` field
- Automatically recalculates portfolio value

**Crypto Prices:**
- Update via `PUT /api/crypto-holdings/{id}`
- Set `current_price` field
- Automatically recalculates portfolio value

**Example Update:**
```http
PUT /api/stock-holdings/1
Content-Type: application/json

{
  "current_price": 185.50
}
```

---

## 📱 Dashboard Metrics

### Key Performance Indicators

**Investment Performance:**
- Total Portfolio Value
- Total Gain/Loss
- Best Performing Stock
- Worst Performing Stock

**Debt Management:**
- Total Debt
- Monthly Debt Payments
- Debt-to-Income Ratio
- Average Interest Rate

**Credit Health:**
- Total Credit Available
- Total Credit Used
- Average Utilization
- Number of Cards

---

## 🎯 Use Cases

### 1. Portfolio Rebalancing
```
Query: "Show my asset allocation"
Response: 
- Stocks: 60% ($62,000)
- Crypto: 25% ($25,000)
- Cash: 15% ($15,000)
```

### 2. Loan Payoff Planning
```
Query: "When will my mortgage be paid off?"
Response:
- Remaining Balance: $282,000
- Monthly Payment: $1,500
- Months Remaining: 348 (29 years)
- Payoff Date: January 2054
```

### 3. Credit Optimization
```
Query: "Should I pay down my credit card?"
Response:
- Current Utilization: 25%
- Recommendation: Good range (under 30%)
- Available Credit: $7,500
```

### 4. Investment Analysis
```
Query: "What's my best investment?"
Response:
- AAPL: +20% ($3,000 gain)
- GOOGL: +15% ($2,000 gain)
- TSLA: -5% ($500 loss)
Best: AAPL with 20% return
```

---

## 🔢 Advanced Calculations

### ROI (Return on Investment)
```python
ROI = (Current Value - Invested) / Invested × 100
```

### Debt-to-Income Ratio
```python
DTI = (Total Monthly Debt Payments / Monthly Income) × 100
```

### Credit Utilization Ratio
```python
CUR = (Total Credit Used / Total Credit Available) × 100
```

### Portfolio Diversification
```python
Asset % = (Asset Value / Total Portfolio) × 100
```

---

## 📈 Future Enhancements

### Planned Features:

1. **Automated Price Updates**
   - Real-time stock prices via API
   - Live crypto prices
   - Automatic portfolio revaluation

2. **Advanced Analytics**
   - Historical performance charts
   - Compound annual growth rate (CAGR)
   - Sharpe ratio
   - Beta calculations

3. **Loan Amortization**
   - Payment schedules
   - Principal vs interest breakdown
   - Early payoff scenarios
   - Refinancing analysis

4. **Tax Calculations**
   - Capital gains/losses
   - Dividend income
   - Interest deductions
   - Tax-loss harvesting

5. **Alerts & Notifications**
   - High credit utilization alerts
   - Loan payment reminders
   - Portfolio rebalancing suggestions
   - Price target notifications

---

## 🛠️ API Reference

### Stock Holdings
```http
POST   /api/stock-holdings/          # Create
GET    /api/stock-holdings/          # List
GET    /api/stock-holdings/{id}      # Get
PUT    /api/stock-holdings/{id}      # Update
DELETE /api/stock-holdings/{id}      # Delete
GET    /api/portfolio-value/{acct}   # Calculate
```

### Crypto Holdings
```http
POST   /api/crypto-holdings/         # Create
GET    /api/crypto-holdings/         # List
GET    /api/crypto-holdings/{id}     # Get
PUT    /api/crypto-holdings/{id}     # Update
DELETE /api/crypto-holdings/{id}     # Delete
GET    /api/crypto-value/{acct}      # Calculate
```

### Calculations
```http
GET    /api/loan-balance/{acct}      # Loan calculations
GET    /api/credit-util/{acct}       # Credit utilization
GET    /api/portfolio-summary/{user} # All portfolios
```

---

## 💡 Tips & Best Practices

### Investment Tracking
1. Update stock prices weekly
2. Record all buy/sell transactions
3. Track dividends separately
4. Review portfolio quarterly

### Loan Management
1. Record every payment as transaction
2. Track extra payments separately
3. Monitor interest rate changes
4. Review payoff progress monthly

### Credit Card Usage
1. Keep utilization under 30%
2. Pay full balance monthly
3. Track rewards/cashback
4. Monitor credit limit changes

### Crypto Holdings
1. Record wallet addresses
2. Track all transactions
3. Update prices regularly
4. Consider tax implications

---

## 📞 Support

For questions about calculations:
- **Email:** lalitnayyar@gmail.com
- **Documentation:** See ENHANCED_FEATURES.md
- **API Docs:** http://localhost:8000/docs

---

**Developed by:** Lalit Nayyar  
**Email:** lalitnayyar@gmail.com  
**Version:** 1.1.0

**All calculations are now integrated into reports and AI chat!** 📊💰📈
