# 🚀 MyFinanceHub - Quick Start Guide

**Developed by:** Lalit Nayyar  
**Contact:** lalitnayyar@gmail.com

---

## Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Git (optional, for cloning)

---

## Installation Steps

### 1. Navigate to Project Directory

```bash
cd /home/lnayyar/projects/myfinancehub
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

**Linux/Mac:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` file with your API keys:

```env
# Required for FX rates
EXCHANGERATE_API_KEY=your_key_here

# Required for AI assistant
DEEPSEEK_API_KEY=your_key_here

# Optional
OPENEXCHANGE_APP_ID=your_app_id_here
COINGECKO_API_KEY=your_key_here
```

**Get API Keys:**
- ExchangeRate-API: https://www.exchangerate-api.com/ (Free tier available)
- DeepSeek: https://platform.deepseek.com/ (Sign up for API access)
- OpenExchangeRates: https://openexchangerates.org/ (Optional, free tier)
- CoinGecko: https://www.coingecko.com/en/api (Optional, free tier)

---

## Running the Application

### Option 1: Development Mode (Recommended for First Run)

**Terminal 1 - Start Backend:**
```bash
uvicorn backend.main:app --reload --port 8000
```

**Terminal 2 - Start Frontend:**
```bash
streamlit run frontend/app.py --server.port 8501
```

**Access the Application:**
- Frontend: http://localhost:8501
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Option 2: Docker Deployment

```bash
cd deployment
docker-compose up -d
```

**Access:**
- Frontend: http://localhost:8501
- Backend: http://localhost:8000

**Stop:**
```bash
docker-compose down
```

---

## First-Time Setup

### 1. Database Initialization

The database will be automatically created on first run at `./data/finance.db`

### 2. Create Your First Account

1. Navigate to **🏦 Accounts** tab
2. Click **➕ Add Account**
3. Fill in:
   - Account Name (e.g., "Main Checking")
   - Account Type (e.g., "checking")
   - Currency (e.g., "USD")
   - Initial Balance (optional)
4. Click **💾 Create Account**

### 3. Add Your First Transaction

1. Navigate to **💳 Transactions** tab
2. Click **➕ Add Transaction**
3. Fill in:
   - Select Account
   - Amount
   - Type (income/expense)
   - Currency
   - Date
   - Description
4. Click **💾 Add Transaction**

### 4. Sync Exchange Rates

1. Navigate to **⚙️ Admin** tab
2. Click **💱 FX Rates**
3. Select base currency and target currencies
4. Click **🔄 Sync Rates**

### 5. Try the AI Assistant

1. Click **🤖 AI Assistant** button (top right)
2. Ask questions like:
   - "What's my current net worth?"
   - "How much did I spend this month?"
   - "Convert 1000 EUR to USD"
   - "Show me my spending by category"

---

## Common Tasks

### View Dashboard

Navigate to **📊 Dashboard** to see:
- Net worth overview
- Asset allocation
- Income vs expenses
- Recent transactions

### Generate Reports

Navigate to **📈 Reports** and select:
- **Income Statement**: Income and expenses for a period
- **Balance Sheet**: Assets, liabilities, and net worth
- **Category Summary**: Spending breakdown by category
- **Cash Flow**: Cash inflows and outflows

### Manage Categories

Navigate to **⚙️ Admin** → **Settings** to:
- View default categories
- Add custom categories
- Edit category icons and colors

### Currency Conversion

Navigate to **⚙️ Admin** → **💱 FX Rates** → **Currency Converter**:
1. Enter amount
2. Select from/to currencies
3. Click **💱 Convert**

---

## Troubleshooting

### Backend Won't Start

**Error:** `ModuleNotFoundError`
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

**Error:** `Address already in use`
```bash
# Port 8000 is in use, use different port
uvicorn backend.main:app --reload --port 8001
```

### Frontend Won't Start

**Error:** `Streamlit not found`
```bash
pip install streamlit==1.31.0
```

**Error:** `Cannot connect to backend`
- Ensure backend is running on port 8000
- Check `.env` file has correct `API_BASE_URL`

### Database Issues

**Error:** `Permission denied` on database file
```bash
# Fix permissions
chmod 666 data/finance.db
chmod 777 data/
```

**Reset Database:**
```bash
# Delete database file
rm data/finance.db

# Restart backend (will recreate database)
uvicorn backend.main:app --reload --port 8000
```

### API Key Issues

**Error:** `FX rates not syncing`
- Check `EXCHANGERATE_API_KEY` in `.env`
- Verify API key is valid at https://www.exchangerate-api.com/

**Error:** `AI assistant not responding`
- Check `DEEPSEEK_API_KEY` in `.env`
- Verify API key is valid at https://platform.deepseek.com/

### Import Errors

**Error:** `No module named 'utils'`
```bash
# Ensure you're in the project root directory
cd /home/lnayyar/projects/myfinancehub

# Run from project root
uvicorn backend.main:app --reload
```

---

## Sample Data

### Create Sample Accounts

```python
# Run in Python shell or create script
import asyncio
from frontend.utils.api_client import APIClient

client = APIClient("http://localhost:8000")

# Create checking account
asyncio.run(client.create_account({
    "user_id": 1,
    "name": "Main Checking",
    "currency_code": "USD",
    "account_type": "checking",
    "description": "Primary checking account"
}))

# Create savings account
asyncio.run(client.create_account({
    "user_id": 1,
    "name": "Emergency Fund",
    "currency_code": "USD",
    "account_type": "savings",
    "description": "Emergency savings"
}))

# Create investment account
asyncio.run(client.create_account({
    "user_id": 1,
    "name": "Stock Portfolio",
    "currency_code": "USD",
    "account_type": "investment",
    "description": "Investment portfolio"
}))
```

### Create Sample Transactions

Use the UI to add transactions or use the API:

```bash
curl -X POST "http://localhost:8000/api/transactions" \
  -H "Content-Type: application/json" \
  -d '{
    "account_id": 1,
    "amount": 5000,
    "currency_code": "USD",
    "date": "2025-10-01",
    "transaction_type": "income",
    "description": "Salary"
  }'
```

---

## Testing the Application

### Test Backend API

```bash
# Health check
curl http://localhost:8000/health

# Get accounts
curl http://localhost:8000/api/accounts?user_id=1

# Get transactions
curl http://localhost:8000/api/transactions?user_id=1
```

### Test Frontend

1. Open http://localhost:8501
2. Navigate through all tabs
3. Create test account
4. Add test transaction
5. View dashboard
6. Generate reports
7. Test AI assistant

---

## Performance Tips

### Speed Up Loading

1. **Limit Transaction History:**
   - Use date filters in transactions view
   - Default to last 30 days

2. **Cache FX Rates:**
   - Sync rates once daily
   - Rates cached for 24 hours

3. **Optimize Database:**
   ```bash
   sqlite3 data/finance.db "VACUUM;"
   ```

### Reduce Memory Usage

1. **Limit Conversation History:**
   - AI assistant keeps last 10 messages
   - Clear chat periodically

2. **Paginate Results:**
   - Use skip/limit parameters in API calls
   - Default page size: 50 items

---

## Next Steps

### Customize Your Setup

1. **Change Base Currency:**
   - Go to **⚙️ Admin** → **Settings**
   - Select your preferred base currency

2. **Add Custom Categories:**
   - Categories are auto-created on first run
   - Add more via database or API

3. **Configure Display:**
   - Adjust chart animations
   - Toggle disclaimer display
   - Change theme (coming soon)

### Explore Features

1. **Multi-Currency Transactions:**
   - Create accounts in different currencies
   - Add transactions in any currency
   - View reports in base currency

2. **AI Assistant:**
   - Ask financial questions
   - Get spending insights
   - Generate custom reports

3. **Reports & Analytics:**
   - Income statements
   - Balance sheets
   - Category analysis
   - Cash flow tracking

### Advanced Usage

1. **Bulk Import:**
   - Prepare CSV file with transactions
   - Use bulk import API endpoint
   - Format: date, amount, currency, description, type

2. **API Integration:**
   - Use FastAPI docs: http://localhost:8000/docs
   - Build custom integrations
   - Automate data entry

3. **Backup & Export:**
   - Regular database backups
   - Export reports to CSV/PDF
   - Archive old transactions

---

## Getting Help

### Documentation

- **README.md**: Project overview
- **ARCHITECTURE.md**: System architecture
- **API Docs**: http://localhost:8000/docs

### Common Questions

**Q: Can I use multiple currencies?**  
A: Yes! Create accounts in any currency and add transactions in any currency.

**Q: How accurate are the exchange rates?**  
A: Rates are fetched from reliable APIs (ExchangeRate-API, CoinGecko) and cached for consistency.

**Q: Is my data secure?**  
A: Yes, all data is stored locally in SQLite. No cloud storage.

**Q: Can I export my data?**  
A: Yes, use the export features in Admin panel (CSV, Excel, PDF).

**Q: Does it work offline?**  
A: Partially. Core features work offline, but FX sync and AI assistant require internet.

### Support

For issues or questions:
- **Email:** lalitnayyar@gmail.com
- **Check logs:** Look for error messages in terminal
- **Review docs:** ARCHITECTURE.md for technical details

---

## Maintenance

### Regular Tasks

**Daily:**
- Backup database: `cp data/finance.db data/finance.db.backup`

**Weekly:**
- Sync FX rates for accuracy
- Review and categorize transactions

**Monthly:**
- Generate reports
- Archive old data (optional)
- Update dependencies: `pip install --upgrade -r requirements.txt`

### Updates

```bash
# Update dependencies
pip install --upgrade -r requirements.txt

# Restart services
# Backend: Ctrl+C and restart
# Frontend: Ctrl+C and restart
```

---

## ⚠️ Important Disclaimer

**This tool is for informational and personal finance tracking purposes only. It does not constitute financial advice. Please consult a licensed financial advisor for personalized guidance.**

---

**Developed by:** Lalit Nayyar  
**Email:** lalitnayyar@gmail.com  
**Version:** 1.0.0

**Enjoy using MyFinanceHub! 💰📊📈**
