# Account-Specific Reports - Comprehensive Documentation

## Overview

MyFinanceHub now includes **extensive, detailed reports for each account type**. Each report is tailored to the specific needs and metrics relevant to that account type.

---

## 📊 Report Types

### 1. Checking/Savings Account Report

**Endpoint:** `GET /api/account-reports/checking-savings/{account_id}`

**Parameters:**
- `start_date` (optional): Start date for report period
- `end_date` (optional): End date for report period

**Report Sections:**

#### Account Information
- Account name, type, currency
- Bank name and branch
- Current balance

#### Summary Metrics
- **Total Deposits**: Sum of all income transactions
- **Total Withdrawals**: Sum of all expense transactions
- **Net Change**: Deposits minus withdrawals
- **Transaction Count**: Total number of transactions
- **Average Transaction**: Average transaction amount
- **Opening Balance**: Balance at start of period
- **Closing Balance**: Current balance

#### Monthly Breakdown
- Month-by-month analysis showing:
  - Deposits per month
  - Withdrawals per month
  - Net change per month
  - Transaction count per month
- Visual chart comparing deposits vs withdrawals

#### Category Breakdown
- Spending/income by category
- Total amount per category
- Transaction count per category
- Average transaction per category
- Percentage distribution pie chart

#### Top Transactions
- **Top 10 Deposits**: Largest incoming transactions
- **Top 10 Withdrawals**: Largest outgoing transactions
- Includes date, amount, and description

**Use Cases:**
- Monthly spending analysis
- Budget tracking
- Identify spending patterns
- Cash flow monitoring

---

### 2. Investment Account Report

**Endpoint:** `GET /api/account-reports/investment/{account_id}`

**Report Sections:**

#### Account Information
- Account name and provider
- Account number
- Currency

#### Portfolio Summary
- **Total Invested**: Sum of all purchase costs
- **Current Value**: Current market value of portfolio
- **Total Gain/Loss**: Unrealized profit/loss
- **Total Return %**: Overall portfolio return percentage
- **Number of Holdings**: Count of different stocks

#### Holdings Details (Per Stock)
- Stock name and ticker symbol
- Number of shares
- Purchase price per share
- Current price per share
- Purchase date
- Days held
- Total cost (shares × purchase price)
- Current value (shares × current price)
- Gain/Loss amount
- Gain/Loss percentage
- Weight in portfolio (% of total value)
- Notes

#### Performance Analysis
- **Best Performer**: Stock with highest return %
- **Worst Performer**: Stock with lowest return %
- **Average Return**: Mean return across all holdings
- **Total Unrealized Gains**: Sum of all positive gains
- **Total Unrealized Losses**: Sum of all negative losses

#### Portfolio Allocation
- **Top 5 Holdings**: Largest positions by value
- **Holdings by Weight**: Sorted by portfolio percentage
- Pie chart showing value distribution

**Use Cases:**
- Portfolio performance tracking
- Asset allocation analysis
- Identify winners and losers
- Rebalancing decisions
- Tax loss harvesting opportunities

---

### 3. Crypto Account Report

**Endpoint:** `GET /api/account-reports/crypto/{account_id}`

**Report Sections:**

#### Account Information
- Account name
- Wallet/Exchange name
- Currency for pricing

#### Portfolio Summary
- **Total Invested**: Sum of all purchase costs
- **Current Value**: Current market value
- **Total Gain/Loss**: Unrealized profit/loss
- **Total Return %**: Overall return percentage
- **Number of Coins**: Count of different cryptocurrencies

#### Holdings Details (Per Crypto)
- Crypto name and symbol
- Amount held (8 decimal precision)
- Purchase price per coin
- Current price per coin
- Purchase date
- Days held
- Wallet address
- Total cost
- Current value
- Gain/Loss amount
- Gain/Loss percentage
- Weight in portfolio
- Notes

#### Performance Analysis
- **Best Performer**: Crypto with highest return %
- **Worst Performer**: Crypto with lowest return %
- **Average Return**: Mean return across all holdings
- **Total Unrealized Gains**: Sum of positive gains
- **Total Unrealized Losses**: Sum of negative losses

#### Portfolio Allocation
- **Top Holdings**: Largest positions
- **Holdings by Weight**: Sorted by percentage
- Pie chart showing distribution

**Use Cases:**
- Crypto portfolio tracking
- Performance monitoring
- Diversification analysis
- Tax planning
- Wallet management

---

### 4. Credit Card Report

**Endpoint:** `GET /api/account-reports/credit-card/{account_id}`

**Parameters:**
- `start_date` (optional): Start date for analysis
- `end_date` (optional): End date for analysis

**Report Sections:**

#### Account Information
- Card name and issuer
- Card number (masked)
- Currency

#### Credit Status
- **Credit Limit**: Maximum credit available
- **Current Balance**: Amount owed
- **Available Credit**: Remaining credit
- **Utilization %**: Balance/Limit ratio
- **Interest Rate (APR)**: Annual percentage rate
- Visual progress bar for utilization

#### Spending Summary
- **Total Charges**: All purchases in period
- **Total Payments**: All payments made
- **Net Change**: Charges minus payments
- **Average Monthly Spending**: Monthly average
- **Transaction Count**: Number of charges

#### Monthly Breakdown
- Month-by-month showing:
  - Charges per month
  - Payments per month
  - Net change per month
- Visual chart comparing charges vs payments

#### Category Breakdown
- Spending by category
- Total per category
- Transaction count
- Percentage of total spending
- Pie chart distribution

#### Top Transactions
- **Top 20 Charges**: Largest purchases
- Includes date, amount, description, category

#### Recommendations
- Utilization warnings (if >30% or >70%)
- Payment suggestions
- Interest rate optimization tips
- Spending alerts

**Use Cases:**
- Credit utilization monitoring
- Spending category analysis
- Payment planning
- Credit score optimization
- Fraud detection

---

### 5. Loan Account Report

**Endpoint:** `GET /api/account-reports/loan/{account_id}`

**Report Sections:**

#### Account Information
- Loan name and lender
- Currency

#### Loan Details
- **Original Amount**: Initial loan amount
- **Start Date**: Loan origination date
- **Duration**: Total months
- **Interest Rate**: Annual percentage rate
- **Monthly EMI**: Fixed monthly payment

#### Current Status
- **Remaining Balance**: Amount still owed
- **Total Paid**: Sum of all payments made
- **Months Elapsed**: Time since start
- **Months Remaining**: Time until payoff
- **Payments Made**: Count of payments
- **Completion %**: Percentage paid off
- Visual progress bar

#### Interest Analysis
- **Interest Paid**: Interest paid so far
- **Interest Remaining**: Future interest to be paid
- **Total Interest**: Lifetime interest cost
- **Effective Cost**: Principal + Total Interest

#### Payment History
- Complete list of all payments
- Date and amount for each payment
- Description/notes

#### Amortization Schedule (Next 12 Months)
- Month-by-month breakdown showing:
  - Total payment amount
  - Principal portion
  - Interest portion
  - Remaining balance after payment

#### Projections
- **Estimated Payoff Date**: When loan will be paid off
- **Total Remaining Payments**: Sum of future payments
- **Average Monthly Principal**: Average principal per payment

**Use Cases:**
- Loan payoff tracking
- Interest cost analysis
- Payment planning
- Refinancing decisions
- Early payoff calculations

---

## 🎨 Frontend Features

### Report Visualization

All reports include:
- **Interactive Charts**: Plotly-based visualizations
- **Data Tables**: Sortable, filterable tables
- **Metrics Cards**: Key performance indicators
- **Progress Bars**: Visual progress indicators
- **Color Coding**: Green for positive, red for negative
- **Export Options**: Download as PDF/CSV (coming soon)

### Navigation

Access reports via:
1. **Reports Page** → Select "Account-Specific Reports"
2. **Account Details** → View detailed report for that account
3. **Dashboard** → Quick links to account reports

### Customization

- **Date Range Selection**: Choose custom periods
- **Currency Display**: Automatic formatting
- **Sorting Options**: Sort by various metrics
- **Filtering**: Filter by categories, dates, amounts

---

## 📈 Report Metrics Explained

### Investment/Crypto Metrics

**Total Return %**
```
(Current Value - Total Invested) / Total Invested × 100
```

**Weight in Portfolio**
```
(Holding Value / Total Portfolio Value) × 100
```

**Days Held**
```
Today's Date - Purchase Date
```

### Credit Card Metrics

**Utilization %**
```
(Current Balance / Credit Limit) × 100
```

**Average Monthly Spending**
```
Total Charges / Number of Months in Period
```

### Loan Metrics

**Completion %**
```
(Total Paid / Original Amount) × 100
```

**Monthly Interest**
```
Remaining Balance × (Interest Rate / 12 / 100)
```

**Monthly Principal**
```
Monthly EMI - Monthly Interest
```

---

## 🔧 API Usage Examples

### Get Checking Account Report
```bash
curl -X GET "http://localhost:8000/api/account-reports/checking-savings/1?start_date=2024-01-01&end_date=2024-12-31"
```

### Get Investment Report
```bash
curl -X GET "http://localhost:8000/api/account-reports/investment/2"
```

### Get Crypto Report
```bash
curl -X GET "http://localhost:8000/api/account-reports/crypto/3"
```

### Get Credit Card Report
```bash
curl -X GET "http://localhost:8000/api/account-reports/credit-card/4?start_date=2024-01-01&end_date=2024-12-31"
```

### Get Loan Report
```bash
curl -X GET "http://localhost:8000/api/account-reports/loan/5"
```

---

## 💡 Best Practices

### For Investment Reports
1. **Regular Review**: Check portfolio performance monthly
2. **Rebalancing**: Use weight percentages to maintain target allocation
3. **Tax Planning**: Identify losses for tax-loss harvesting
4. **Performance Tracking**: Monitor best/worst performers

### For Credit Card Reports
1. **Utilization Monitoring**: Keep below 30% for credit score
2. **Category Analysis**: Identify areas to reduce spending
3. **Payment Timing**: Plan payments to minimize interest
4. **Fraud Detection**: Review top transactions regularly

### For Loan Reports
1. **Amortization Review**: Understand principal vs interest breakdown
2. **Extra Payments**: Calculate impact of additional payments
3. **Refinancing Analysis**: Compare current rate with market rates
4. **Payoff Planning**: Track progress toward debt freedom

---

## 🚀 Future Enhancements

### Planned Features
- [ ] Export reports to PDF
- [ ] Email scheduled reports
- [ ] Comparative analysis (month-over-month, year-over-year)
- [ ] Custom report builder
- [ ] Benchmark comparisons
- [ ] Predictive analytics
- [ ] Goal tracking integration
- [ ] Multi-account consolidation reports

### Integration Opportunities
- [ ] Real-time price updates for stocks/crypto
- [ ] Credit score tracking
- [ ] Loan refinancing calculators
- [ ] Investment recommendations
- [ ] Spending alerts and notifications

---

## 📚 Related Documentation

- [Account Types Fixed](./ACCOUNT_TYPES_FIXED.md)
- [Fixes Summary](./FIXES_SUMMARY.md)
- [API Documentation](http://localhost:8000/docs)
- [Quick Reference](./QUICK_REFERENCE.md)

---

## ✅ Status

All account-specific reports are **fully implemented and functional**:
- ✅ Checking/Savings Reports
- ✅ Investment Reports with Portfolio Analysis
- ✅ Crypto Reports with Holdings Tracking
- ✅ Credit Card Reports with Utilization Monitoring
- ✅ Loan Reports with Amortization Schedules

**Ready for production use!**
