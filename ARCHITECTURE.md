# 🏗️ MyFinanceHub Architecture Documentation

**Developed by:** Lalit Nayyar  
**Contact:** lalitnayyar@gmail.com

---

## System Overview

MyFinanceHub is a production-grade, multi-currency personal finance management application with AI assistance. The system follows a modern three-tier architecture with clear separation of concerns.

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                           │
│                    (Streamlit Web Application)                   │
│  ┌──────────┬──────────┬──────────┬──────────┬──────────┐      │
│  │Dashboard │Transactions│Accounts │ Reports  │  Admin   │      │
│  └──────────┴──────────┴──────────┴──────────┴──────────┘      │
│              🤖 Floating AI Assistant (DeepSeek)                 │
└─────────────────────────────────────────────────────────────────┘
                              ↕ HTTP/REST
┌─────────────────────────────────────────────────────────────────┐
│                      APPLICATION LAYER                           │
│                    (FastAPI Backend Server)                      │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ API Endpoints                                             │  │
│  │ • /api/transactions  • /api/accounts  • /api/reports     │  │
│  │ • /api/fx-rates      • /api/chat                         │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Business Logic                                            │  │
│  │ • CRUD Operations    • FX Rate Manager                   │  │
│  │ • Report Generator   • Multi-Agent Router                │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              ↕ SQLAlchemy ORM
┌─────────────────────────────────────────────────────────────────┐
│                        DATA LAYER                                │
│                    (SQLite Database)                             │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Tables: users, accounts, transactions, categories,       │  │
│  │         fx_rates, budgets, goals, recurring_transactions │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              ↕ HTTP/API
┌─────────────────────────────────────────────────────────────────┐
│                      EXTERNAL SERVICES                           │
│  ┌──────────────┬──────────────┬──────────────┬─────────────┐  │
│  │ExchangeRate  │OpenExchange  │  CoinGecko   │  DeepSeek   │  │
│  │    API       │    Rates     │  (Crypto)    │    LLM      │  │
│  └──────────────┴──────────────┴──────────────┴─────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Component Details

### 1. Frontend Layer (Streamlit)

**Technology:** Streamlit 1.31.0  
**Port:** 8501  
**Purpose:** User interface and interaction

#### Pages

1. **Dashboard** (`frontend/pages/dashboard.py`)
   - Net worth overview
   - Asset allocation pie chart
   - Income vs expenses bar chart
   - Recent transactions table
   - Quick action buttons

2. **Transactions** (`frontend/pages/transactions.py`)
   - Transaction list with filters
   - Add/edit/delete transactions
   - Multi-currency support
   - CSV import capability

3. **Accounts** (`frontend/pages/accounts.py`)
   - Account management
   - Balance display in native and base currency
   - Account type categorization
   - Multi-currency account creation

4. **Reports** (`frontend/pages/reports.py`)
   - Income statement
   - Balance sheet
   - Category summary
   - Cash flow analysis
   - Interactive Plotly charts

5. **Admin** (`frontend/pages/admin.py`)
   - Settings management
   - FX rate synchronization
   - Currency converter
   - Data backup/restore
   - Database management

#### Components

- **AI Chat** (`frontend/components/ai_chat.py`)
  - Floating chat widget
  - Conversation history
  - Multi-agent routing
  - Context-aware responses

- **Disclaimer** (`frontend/components/disclaimer.py`)
  - Legal disclaimer display
  - Compliance messaging

---

### 2. Backend Layer (FastAPI)

**Technology:** FastAPI 0.109.0  
**Port:** 8000  
**Purpose:** Business logic and data management

#### API Endpoints

##### Transactions API (`backend/api/transactions.py`)
```
POST   /api/transactions          - Create transaction
GET    /api/transactions          - List transactions (with filters)
GET    /api/transactions/{id}     - Get transaction details
PUT    /api/transactions/{id}     - Update transaction
DELETE /api/transactions/{id}     - Delete transaction
POST   /api/transactions/bulk     - Bulk create transactions
```

##### Accounts API (`backend/api/accounts.py`)
```
POST   /api/accounts              - Create account
GET    /api/accounts              - List accounts (with filters)
GET    /api/accounts/{id}         - Get account details
PUT    /api/accounts/{id}         - Update account
DELETE /api/accounts/{id}         - Delete account
GET    /api/accounts/{id}/balance - Get account balance
```

##### FX Rates API (`backend/api/fx_rates.py`)
```
GET    /api/fx-rates                           - Get cached rates
POST   /api/fx-rates/sync                      - Sync rates from APIs
POST   /api/fx-rates/convert                   - Convert currency
GET    /api/fx-rates/rate/{base}/{target}     - Get specific rate
DELETE /api/fx-rates/cache/clear               - Clear old rates
```

##### Reports API (`backend/api/reports.py`)
```
GET    /api/reports/income-statement  - Income statement
GET    /api/reports/balance-sheet     - Balance sheet
GET    /api/reports/category-summary  - Category analysis
GET    /api/reports/net-worth         - Net worth over time
GET    /api/reports/cash-flow         - Cash flow report
```

##### Chat API (`backend/api/chat.py`)
```
POST   /api/chat          - Send message to AI assistant
GET    /api/chat/welcome  - Get welcome message
GET    /api/chat/agents   - List available agents
```

#### Core Modules

##### FX Rate Manager (`backend/fx_manager.py`)
- Fetches live exchange rates from multiple APIs
- Caches rates in database (24-hour default)
- Supports fiat currencies (ExchangeRate-API, OpenExchangeRates)
- Supports cryptocurrencies (CoinGecko)
- Fallback to last known rate if API unavailable
- Automatic rate expiration and refresh

##### CRUD Operations (`backend/crud.py`)
- Database operations for all models
- Transaction management with balance updates
- Report generation functions
- Category management
- User management

##### Database Models (`backend/models.py`)
- SQLAlchemy ORM models
- Multi-currency support in all financial models
- Indexed for performance
- Relationships and cascading deletes

---

### 3. Data Layer (SQLite)

**Technology:** SQLite 3  
**Location:** `./data/finance.db`  
**Purpose:** Persistent data storage

#### Database Schema

##### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    base_currency TEXT NOT NULL DEFAULT 'USD',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP
);
```

##### Accounts Table
```sql
CREATE TABLE accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    currency_code TEXT NOT NULL,
    account_type TEXT NOT NULL,
    balance REAL DEFAULT 0.0,
    description TEXT,
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
CREATE INDEX idx_account_user_currency ON accounts(user_id, currency_code);
```

##### Transactions Table
```sql
CREATE TABLE transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    currency_code TEXT NOT NULL,
    fx_rate_to_base REAL NOT NULL,
    date DATE NOT NULL,
    category_id INTEGER,
    description TEXT,
    transaction_type TEXT NOT NULL,
    reference TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    FOREIGN KEY (account_id) REFERENCES accounts(id),
    FOREIGN KEY (category_id) REFERENCES categories(id)
);
CREATE INDEX idx_transaction_date_type ON transactions(date, transaction_type);
CREATE INDEX idx_transaction_account_date ON transactions(account_id, date);
```

##### Categories Table
```sql
CREATE TABLE categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    type TEXT NOT NULL,
    icon TEXT,
    color TEXT,
    description TEXT,
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

##### FX Rates Table
```sql
CREATE TABLE fx_rates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    base_currency TEXT NOT NULL,
    target_currency TEXT NOT NULL,
    rate REAL NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    source TEXT
);
CREATE INDEX idx_fx_pair ON fx_rates(base_currency, target_currency);
CREATE INDEX idx_fx_pair_timestamp ON fx_rates(base_currency, target_currency, timestamp);
```

---

### 4. AI Agent System (DeepSeek)

**Technology:** DeepSeek LLM via OpenAI-compatible API  
**Purpose:** Intelligent financial assistance

#### Multi-Agent Architecture

##### Agent Router (`agents/agent_router.py`)
- Routes user queries to appropriate specialist agent
- Keyword-based classification
- Context gathering from database
- Conversation history management

#### Specialized Agents

1. **💱 Currency & Markets Agent**
   - Currency conversions
   - FX rate trends
   - Crypto price tracking
   - Market insights

2. **💳 Spending Advisor Agent**
   - Expense analysis
   - Budget recommendations
   - Spending pattern insights
   - Category breakdowns

3. **📊 Investment Analyst Agent**
   - Portfolio analysis
   - ROI calculations
   - Asset allocation suggestions
   - Investment insights

4. **📈 Wealth Tracker Agent**
   - Net worth evolution
   - Asset tracking
   - Multi-currency wealth summaries
   - Growth analysis

5. **🧾 Report Generator Agent**
   - Custom report generation
   - PDF/CSV exports
   - Period comparisons
   - Data summaries

#### Agent Routing Logic

```python
User Query: "How much did I spend on food last month?"
    ↓
Keyword Analysis: ["spend", "food", "month"]
    ↓
Route to: Spending Advisor Agent
    ↓
Tools: query_transactions(), get_category_summary()
    ↓
Response: "You spent $450 USD on food last month, 
          which is 15% of your total expenses..."
```

---

## Multi-Currency System

### Currency Support

- **Fiat Currencies:** 50+ ISO 4217 currencies
- **Cryptocurrencies:** 20+ major cryptocurrencies
- **Base Currency:** User-configurable
- **Display:** Native and base currency conversion

### FX Rate Management

1. **Live Rate Fetching**
   - Primary: ExchangeRate-API
   - Fallback: OpenExchangeRates
   - Crypto: CoinGecko

2. **Caching Strategy**
   - Cache duration: 24 hours (configurable)
   - Database storage for historical accuracy
   - Automatic refresh on expiration
   - Fallback to last known rate

3. **Transaction Recording**
   - Store FX rate at transaction time
   - Enables accurate historical reporting
   - Prevents retroactive rate changes

### Currency Conversion Flow

```
Transaction Created
    ↓
Get Current FX Rate (base_currency → transaction_currency)
    ↓
Store: amount, currency_code, fx_rate_to_base
    ↓
Reports: Convert all to base_currency using stored rates
    ↓
Display: Show native + base currency amounts
```

---

## Security & Compliance

### Data Protection

- Local SQLite database (no cloud storage)
- Environment variables for API keys
- No hardcoded credentials
- CORS middleware for API security

### Disclaimer System

- Global disclaimer in all interfaces
- Displayed in:
  - Sidebar
  - Dashboard
  - Reports
  - AI chat welcome message
  - PDF exports

### Author Attribution

- Visible in all interfaces
- Included in exports
- API documentation
- About section

---

## Deployment Options

### 1. Docker Deployment

```bash
cd deployment
docker-compose up -d
```

**Services:**
- Backend: http://localhost:8000
- Frontend: http://localhost:8501

### 2. Local Development

```bash
# Terminal 1: Backend
uvicorn backend.main:app --reload --port 8000

# Terminal 2: Frontend
streamlit run frontend/app.py --server.port 8501
```

### 3. Standalone Executable

```bash
pyinstaller deployment/pyinstaller.spec
./dist/MyFinanceHub/myfinancehub-backend &
./dist/MyFinanceHub/myfinancehub-frontend
```

---

## Performance Considerations

### Database Optimization

- Indexed columns for common queries
- Efficient JOIN operations
- Pagination for large datasets
- Connection pooling

### API Performance

- Async operations for external APIs
- Rate caching to reduce API calls
- Efficient query filters
- Response pagination

### Frontend Performance

- Lazy loading of data
- Caching in session state
- Efficient chart rendering
- Minimal re-renders

---

## Extensibility

### Adding New Currency

1. Add to `utils/currencies.py`
2. Update FX manager API mappings
3. Test conversion logic

### Adding New Report

1. Create CRUD function in `backend/crud.py`
2. Add API endpoint in `backend/api/reports.py`
3. Create frontend page in `frontend/pages/reports.py`

### Adding New AI Agent

1. Define agent in `agents/agent_router.py`
2. Add system prompt in `utils/constants.py`
3. Implement specialized tools
4. Update routing keywords

---

## Monitoring & Logging

### Logging Levels

- INFO: Normal operations
- WARNING: Fallback scenarios
- ERROR: Failures and exceptions
- DEBUG: Detailed debugging (development)

### Health Checks

- Backend: `GET /health`
- Database: Connection verification
- External APIs: Rate fetch success

---

## Future Enhancements

1. **Authentication & Authorization**
   - User login system
   - Role-based access control
   - Session management

2. **Advanced Features**
   - Recurring transactions
   - Budget tracking
   - Financial goals
   - Investment portfolio tracking

3. **Integrations**
   - Bank account sync (Plaid)
   - Receipt scanning (OCR)
   - Email notifications
   - Mobile app

4. **Analytics**
   - Predictive spending
   - Anomaly detection
   - Trend forecasting
   - Custom dashboards

---

**Developed by:** Lalit Nayyar  
**Email:** lalitnayyar@gmail.com  
**Version:** 1.0.0
