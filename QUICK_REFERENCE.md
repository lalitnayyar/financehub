# 🚀 MyFinanceHub - Quick Reference Card

**Version 1.1.0** | **Developer:** Lalit Nayyar | **Email:** lalitnayyar@gmail.com

---

## 🌐 **Access URLs**

| Service | URL | Purpose |
|---------|-----|---------|
| **Frontend** | http://localhost:8501 | Main application UI |
| **Backend** | http://localhost:8000 | API server |
| **API Docs** | http://localhost:8000/docs | Interactive API documentation |
| **Health Check** | http://localhost:8000/health | Service status |

---

## 🏦 **Account Types & Fields**

### Checking/Savings
- Name, Currency, Type
- **Bank Name** ✨
- **Branch Name** ✨
- **Account Number** ✨

### Credit Card
- Name, Currency
- **Bank Name** ✨
- **Account Number** ✨
- **Credit Limit** ✨
- **Utilization %** (calculated)

### Investment
- Name, Currency
- **Provider Name** ✨
- **Account Number** ✨
- **Portfolio Value** (calculated)
- **Gain/Loss** (calculated)

### Crypto
- Name, Currency
- **Wallet Address** ✨
- **Portfolio Value** (calculated)
- **Gain/Loss** (calculated)

### Loan
- Name, Currency
- **Bank/Lender** ✨
- **Loan Amount** ✨
- **Start Date** ✨
- **Duration (months)** ✨
- **Monthly EMI** ✨
- **Interest Rate** ✨
- **Remaining Balance** (calculated)

✨ = New in v1.1

---

## 📊 **Calculations**

### Investment Portfolio
```
Total Invested = Σ(shares × purchase_price)
Current Value = Σ(shares × current_price)
Gain/Loss = Current - Invested
Gain % = (Gain / Invested) × 100
```

### Crypto Portfolio
```
Total Invested = Σ(coins × purchase_price)
Current Value = Σ(coins × current_price)
Gain/Loss = Current - Invested
Gain % = (Gain / Invested) × 100
```

### Loan Balance
```
Total Paid = Σ(all payments)
Remaining = Original Amount - Total Paid
Months Remaining = Duration - Months Elapsed
```

### Credit Utilization
```
Utilization % = (Balance / Limit) × 100
Available = Limit - Balance
```

---

## 🎯 **Common Tasks**

### Create Bank Account
1. Accounts → Add Account
2. Type: checking/savings
3. Fill: Bank name, Branch, Account #
4. Create Account

### Create Investment Account
1. Accounts → Add Account
2. Type: investment
3. Fill: Provider name, Account #
4. Create Account

### Create Loan
1. Accounts → Add Account
2. Type: loan
3. Fill: Lender, Amount, EMI, Rate, Duration
4. Create Account

### Create Credit Card
1. Accounts → Add Account
2. Type: credit_card
3. Fill: Bank, Credit Limit
4. Create Account

### Add Transaction
1. Transactions → Add Transaction
2. Select Account
3. Enter Amount, Date, Type
4. Add Transaction

### Generate Report
1. Reports → Select Type
2. Choose Period
3. View Results

---

## 🤖 **AI Chat Queries**

### Investment
- "What's my portfolio performance?"
- "Show my stock gains"
- "How much have I invested?"

### Crypto
- "What's my crypto worth?"
- "Show Bitcoin holdings"
- "Crypto gains and losses?"

### Loans
- "How much do I owe?"
- "When will loan be paid off?"
- "Show payment history"

### Credit Cards
- "What's my credit utilization?"
- "How much credit available?"
- "Should I pay down my card?"

### General
- "What's my net worth?"
- "Show spending this month"
- "Convert 100 USD to EUR"

---

## 📈 **Reports Available**

| Report | Shows |
|--------|-------|
| **Income Statement** | Income, Expenses, Net Income |
| **Balance Sheet** | Assets, Liabilities, Net Worth |
| **Category Summary** | Spending by category |
| **Cash Flow** | Inflows, Outflows, Net |
| **Net Worth** | Wealth over time |

**New in Balance Sheet:**
- Investment portfolio details
- Crypto portfolio details
- Loan balances & schedules
- Credit card utilization

---

## 🛠️ **Management Commands**

```bash
# Check status
./check_status.sh

# Start all services
./start_all.sh

# Start backend only
./start_backend.sh

# Start frontend only
./start_frontend.sh

# Initialize sample data
python3 init_sample_data.py

# View logs
tail -f logs/backend.log
```

---

## 📊 **Database Tables**

| Table | Purpose |
|-------|---------|
| users | User accounts |
| accounts | Financial accounts |
| transactions | All transactions |
| categories | Transaction categories |
| fx_rates | Exchange rates cache |
| **stock_holdings** | Stock positions ✨ |
| **crypto_holdings** | Crypto positions ✨ |
| budgets | Budget tracking |
| goals | Financial goals |
| recurring_transactions | Recurring templates |

✨ = New in v1.1

---

## 🔑 **API Keys Required**

### For FX Rates:
- **EXCHANGERATE_API_KEY**
- Get from: https://www.exchangerate-api.com/

### For AI Assistant:
- **DEEPSEEK_API_KEY**
- Get from: https://platform.deepseek.com/

### Optional:
- OPENEXCHANGE_APP_ID
- COINGECKO_API_KEY

**Configure in:** `.env` file

---

## 📱 **Supported Currencies**

### Fiat (50+)
USD, EUR, GBP, JPY, CNY, AED, INR, CHF, CAD, AUD, and more...

### Crypto (20+)
BTC, ETH, USDT, USDC, BNB, XRP, ADA, SOL, DOT, DOGE, and more...

---

## 🎨 **UI Pages**

| Page | Features |
|------|----------|
| **Dashboard** | Net worth, charts, recent transactions |
| **Transactions** | View, add, edit, filter transactions |
| **Accounts** | Manage all account types |
| **Reports** | Generate financial reports |
| **Admin** | Settings, FX sync, currency converter |

---

## 💡 **Tips**

### Best Practices:
1. Update stock/crypto prices weekly
2. Record all transactions promptly
3. Review reports monthly
4. Keep credit utilization < 30%
5. Track loan payments regularly

### Security:
1. Use masked account numbers (****1234)
2. Keep .env file private
3. Regular database backups
4. Don't share API keys

---

## 🆘 **Troubleshooting**

### Services Not Running
```bash
pkill -f "uvicorn|streamlit"
./start_all.sh
```

### Database Issues
```bash
rm data/finance.db
python3 init_sample_data.py
```

### Port Already in Use
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9
# Kill process on port 8501
lsof -ti:8501 | xargs kill -9
```

---

## 📚 **Documentation**

| File | Content |
|------|---------|
| README.md | Project overview |
| QUICKSTART.md | Setup guide |
| ARCHITECTURE.md | System design |
| ENHANCED_FEATURES.md | New features |
| CALCULATIONS_GUIDE.md | All calculations |
| FINAL_STATUS.md | Implementation status |
| QUICK_REFERENCE.md | This file |

---

## 📞 **Get Help**

**Developer:** Lalit Nayyar  
**Email:** lalitnayyar@gmail.com

**Resources:**
- API Docs: http://localhost:8000/docs
- Documentation files in project root
- Error logs in `logs/backend.log`

---

## ⚠️ **Disclaimer**

This tool is for informational and personal finance tracking purposes only. It does not constitute financial advice. Please consult a licensed financial advisor for personalized guidance.

---

**MyFinanceHub v1.1.0** | **Enhanced Edition** | **October 2025**

**Quick. Powerful. Multi-Currency. AI-Powered.** 💰📊📈
