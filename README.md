# 💰 MyFinanceHub - Global Multi-Currency Personal Finance Manager

**Developed by:** Lalit Nayyar  
**Contact:** lalitnayyar@gmail.com

---

## ⚠️ Global Disclaimer

**This tool is for informational and personal finance tracking purposes only. It does not constitute financial advice. Please consult a licensed financial advisor for personalized guidance.**

---

## 🌟 Features

- **🌍 Full Multi-Currency Support**: All ISO 4217 currencies + cryptocurrencies (BTC, ETH, USDT, etc.)
- **💱 Live FX Rates**: Real-time exchange rates with intelligent caching
- **📊 Rich Dashboard**: Net worth tracking, asset allocation, expense trends
- **🤖 AI Assistant**: DeepSeek-powered multi-agent chat assistant
- **📈 Advanced Reports**: Income statements, balance sheets, category analysis
- **🎨 Modern GUI**: Streamlit-based animated interface with Plotly visualizations
- **🔒 Multi-User Support**: SQLite-based with user isolation
- **📦 Portable**: Desktop deployment via Docker or PyInstaller

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit Frontend (GUI)                  │
│  ┌──────────┬──────────┬──────────┬──────────┬──────────┐  │
│  │Dashboard │Transactions│Accounts │ Reports  │  Admin   │  │
│  └──────────┴──────────┴──────────┴──────────┴──────────┘  │
│              🤖 Floating DeepSeek AI Assistant               │
└─────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────┐
│                      FastAPI Backend                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ /transactions │ /accounts │ /reports │ /fx-rates     │  │
│  │ /chat (AI)    │ /categories │ /users                 │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────┐
│                    SQLite Database                           │
│  users │ accounts │ transactions │ categories │ fx_rates    │
└─────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────┐
│                    External APIs                             │
│  ExchangeRate-API │ OpenExchangeRates │ CoinGecko          │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
myfinancehub/
├── backend/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app entry point
│   ├── database.py             # SQLAlchemy setup
│   ├── models.py               # Database models
│   ├── schemas.py              # Pydantic schemas
│   ├── crud.py                 # CRUD operations
│   ├── fx_manager.py           # FX rate management
│   └── api/
│       ├── __init__.py
│       ├── transactions.py     # Transaction endpoints
│       ├── accounts.py         # Account endpoints
│       ├── reports.py          # Report endpoints
│       ├── fx_rates.py         # FX rate endpoints
│       └── chat.py             # AI chat endpoints
├── frontend/
│   ├── __init__.py
│   ├── app.py                  # Streamlit main app
│   ├── pages/
│   │   ├── dashboard.py
│   │   ├── transactions.py
│   │   ├── accounts.py
│   │   ├── reports.py
│   │   └── admin.py
│   ├── components/
│   │   ├── ai_chat.py          # Floating AI assistant
│   │   ├── currency_selector.py
│   │   ├── charts.py
│   │   └── disclaimer.py
│   └── utils/
│       ├── formatting.py
│       └── api_client.py       # FastAPI client
├── agents/
│   ├── __init__.py
│   ├── agent_router.py         # Multi-agent routing
│   ├── currency_agent.py       # Currency & Markets Agent
│   ├── spending_agent.py       # Spending Advisor Agent
│   ├── investment_agent.py     # Investment Analyst Agent
│   ├── wealth_agent.py         # Wealth Tracker Agent
│   └── report_agent.py         # Report Generator Agent
├── utils/
│   ├── __init__.py
│   ├── currencies.py           # ISO 4217 + crypto definitions
│   ├── converters.py           # Currency conversion logic
│   └── constants.py            # App constants
├── data/
│   └── finance.db              # SQLite database (auto-created)
├── tests/
│   ├── test_api.py
│   ├── test_fx.py
│   └── test_agents.py
├── deployment/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── pyinstaller.spec
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or navigate to project
cd myfinancehub

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
# Edit .env with your API keys
```

### 2. Configure Environment

Edit `.env`:
```env
# FX Rate APIs
EXCHANGERATE_API_KEY=your_key_here
OPENEXCHANGE_APP_ID=your_app_id_here

# DeepSeek API
DEEPSEEK_API_KEY=your_deepseek_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com

# Database
DATABASE_URL=sqlite:///./data/finance.db

# App Settings
DEFAULT_BASE_CURRENCY=USD
FX_CACHE_HOURS=24
```

### 3. Run the Application

```bash
# Terminal 1: Start FastAPI backend
uvicorn backend.main:app --reload --port 8000

# Terminal 2: Start Streamlit frontend
streamlit run frontend/app.py --server.port 8501
```

Access the app at: **http://localhost:8501**

---

## 🗄️ Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    base_currency TEXT NOT NULL DEFAULT 'USD',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Accounts Table
```sql
CREATE TABLE accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    currency_code TEXT NOT NULL,
    account_type TEXT NOT NULL,  -- checking, savings, investment, crypto
    balance REAL DEFAULT 0.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### Transactions Table
```sql
CREATE TABLE transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    currency_code TEXT NOT NULL,
    fx_rate_to_base REAL NOT NULL,  -- Rate at transaction time
    date DATE NOT NULL,
    category_id INTEGER,
    description TEXT,
    transaction_type TEXT NOT NULL,  -- income, expense, transfer
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (account_id) REFERENCES accounts(id),
    FOREIGN KEY (category_id) REFERENCES categories(id)
);
```

### Categories Table
```sql
CREATE TABLE categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT NOT NULL,  -- income, expense, investment
    icon TEXT,
    color TEXT
);
```

### FX Rates Table
```sql
CREATE TABLE fx_rates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    base_currency TEXT NOT NULL,
    target_currency TEXT NOT NULL,
    rate REAL NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    source TEXT,  -- exchangerate-api, coingecko, etc.
    UNIQUE(base_currency, target_currency, timestamp)
);
```

---

## 🤖 DeepSeek Multi-Agent System

### Agent Roles

1. **💱 Currency & Markets Agent**
   - Live currency conversions
   - FX trend analysis
   - Crypto price tracking

2. **💳 Spending Advisor Agent**
   - Expense analysis by category
   - Budget recommendations
   - Spending pattern insights

3. **📊 Investment Analyst Agent**
   - ROI calculations
   - Portfolio analysis
   - Rebalancing suggestions

4. **📈 Wealth Tracker Agent**
   - Net worth evolution
   - Asset allocation tracking
   - Multi-currency wealth summaries

5. **🧾 Report Generator Agent**
   - Custom report generation
   - PDF/CSV exports
   - Period comparisons

### Agent Routing Logic

```python
# Agents classify user intent and route to appropriate specialist
user_query = "How much did I spend on food last month?"
→ Routes to: Spending Advisor Agent
→ Tools: query_transactions, get_category_summary
→ Response: "You spent $450 USD on food last month..."
```

---

## 📊 API Endpoints

### Transactions
- `POST /api/transactions` - Create transaction
- `GET /api/transactions` - List transactions (with filters)
- `GET /api/transactions/{id}` - Get transaction
- `PUT /api/transactions/{id}` - Update transaction
- `DELETE /api/transactions/{id}` - Delete transaction

### Accounts
- `POST /api/accounts` - Create account
- `GET /api/accounts` - List accounts
- `GET /api/accounts/{id}` - Get account
- `PUT /api/accounts/{id}` - Update account
- `DELETE /api/accounts/{id}` - Delete account

### FX Rates
- `GET /api/fx-rates` - Get cached rates
- `POST /api/fx-rates/sync` - Sync live rates
- `GET /api/fx-rates/convert` - Convert amount

### Reports
- `GET /api/reports/income-statement` - Income statement
- `GET /api/reports/balance-sheet` - Balance sheet
- `GET /api/reports/category-summary` - Category analysis
- `GET /api/reports/net-worth` - Net worth over time

### Chat
- `POST /api/chat` - Send message to AI assistant
- `GET /api/chat/history` - Get chat history

---

## 🎨 Streamlit UI Features

### Dashboard
- Net worth card with trend indicator
- Asset allocation pie chart
- Monthly income vs expenses bar chart
- Recent transactions table
- Currency breakdown

### Transactions
- Multi-currency transaction form
- CSV import functionality
- Filter by date, category, currency
- Inline edit/delete
- Bulk operations

### Accounts
- Create accounts in any currency
- View balance in native and base currency
- Account type icons and colors
- Transfer between accounts

### Reports
- Date range selector
- Currency normalization toggle
- Interactive Plotly charts
- Export to PDF/CSV
- Category drill-down

### Admin Panel
- Category manager (CRUD)
- Base currency selector
- FX rate cache management
- Database backup/restore
- User settings

---

## 🌍 Currency Support

### Supported Currencies

**Fiat (ISO 4217):** USD, EUR, GBP, JPY, CNY, AED, INR, CHF, CAD, AUD, NZD, SGD, HKD, KRW, MXN, BRL, ZAR, RUB, TRY, SEK, NOK, DKK, PLN, THB, IDR, MYR, PHP, VND, EGP, SAR, QAR, KWD, BHD, OMR, JOD, ILS, CZK, HUF, RON, BGN, HRK, ISK, and 100+ more...

**Cryptocurrencies:** BTC, ETH, USDT, USDC, BNB, XRP, ADA, SOL, DOT, DOGE, MATIC, AVAX, LINK, UNI, ATOM, etc.

### FX Rate Management

- **Live APIs**: ExchangeRate-API, OpenExchangeRates, CoinGecko
- **Caching**: Rates cached for 24 hours (configurable)
- **Fallback**: Uses last known rate if API unavailable
- **Historical**: Stores historical rates for accurate reporting

---

## 🚢 Deployment

### Docker Deployment

```bash
# Build and run
docker-compose up -d

# Access at http://localhost:8501
```

### Desktop App (PyInstaller)

```bash
# Build standalone executable
pyinstaller deployment/pyinstaller.spec

# Executable in dist/MyFinanceHub/
```

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_api.py -v

# With coverage
pytest --cov=backend --cov=frontend tests/
```

---

## 📝 License

MIT License - See LICENSE file for details

---

## 🤝 Contributing

Contributions welcome! Please open an issue or submit a pull request.

---

## 📧 Contact

**Lalit Nayyar**  
Email: lalitnayyar@gmail.com

---

## ⚠️ Disclaimer

**This tool is for informational and personal finance tracking purposes only. It does not constitute financial advice. Please consult a licensed financial advisor for personalized guidance.**
