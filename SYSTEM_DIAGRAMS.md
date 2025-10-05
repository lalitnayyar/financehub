# 📐 MyFinanceHub - System Diagrams

**Developed by:** Lalit Nayyar  
**Contact:** lalitnayyar@gmail.com

---

## 1. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER BROWSER                             │
│                     http://localhost:8501                        │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    STREAMLIT FRONTEND                            │
│                         Port: 8501                               │
│  ┌──────────┬──────────┬──────────┬──────────┬──────────┐      │
│  │Dashboard │Transactions│Accounts │ Reports  │  Admin   │      │
│  └──────────┴──────────┴──────────┴──────────┴──────────┘      │
│              🤖 AI Chat Component (Floating)                     │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP REST API
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                     FASTAPI BACKEND                              │
│                         Port: 8000                               │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ API Endpoints: /api/transactions, /accounts, /reports    │  │
│  │                /fx-rates, /chat                          │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Business Logic: CRUD, FX Manager, Agent Router           │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │ SQLAlchemy ORM
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    SQLITE DATABASE                               │
│                    ./data/finance.db                             │
│  users | accounts | transactions | categories | fx_rates        │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    EXTERNAL SERVICES                             │
│  ExchangeRate-API | OpenExchangeRates | CoinGecko | DeepSeek   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Request Flow Diagram

### User Creates Transaction

```
User (Browser)
    │
    │ 1. Fill transaction form
    │
    ▼
Streamlit Frontend
    │
    │ 2. POST /api/transactions
    │    {amount, currency, date, ...}
    │
    ▼
FastAPI Backend
    │
    ├─► 3. Validate input (Pydantic)
    │
    ├─► 4. Get FX rate (if needed)
    │   │
    │   └─► FX Manager
    │       │
    │       ├─► Check cache (fx_rates table)
    │       │
    │       └─► If expired: Fetch from API
    │           │
    │           └─► ExchangeRate-API / CoinGecko
    │
    ├─► 5. Create transaction (CRUD)
    │   │
    │   └─► SQLite Database
    │       │
    │       ├─► Insert into transactions
    │       │
    │       └─► Update account balance
    │
    └─► 6. Return response
        │
        ▼
Streamlit Frontend
    │
    │ 7. Show success message
    │ 8. Refresh transaction list
    │
    ▼
User (Browser)
```

---

## 3. AI Assistant Flow

### User Asks Question

```
User: "How much did I spend on food last month?"
    │
    ▼
Streamlit AI Chat Component
    │
    │ POST /api/chat
    │ {user_id, message, history}
    │
    ▼
FastAPI Chat Endpoint
    │
    ├─► 1. Gather context from database
    │   │
    │   └─► Get accounts, recent transactions, net worth
    │
    └─► 2. Send to Agent Router
        │
        ▼
Agent Router
    │
    ├─► 3. Analyze keywords
    │   │   ["spend", "food", "month"]
    │   │
    │   └─► Route to: Spending Advisor Agent
    │
    ├─► 4. Build prompt with context
    │   │
    │   └─► System prompt + user data + question
    │
    └─► 5. Call DeepSeek API
        │
        ▼
DeepSeek LLM
    │
    │ Process query with context
    │
    └─► Generate response
        │
        ▼
Agent Router
    │
    │ Add disclaimer
    │
    └─► Return response
        │
        ▼
FastAPI Chat Endpoint
    │
    └─► Return to frontend
        │
        ▼
Streamlit AI Chat Component
    │
    │ Display response
    │
    ▼
User: "You spent $450 on food last month..."
```

---

## 4. Multi-Currency Transaction Flow

```
User creates transaction: 100 EUR
    │
    ▼
Transaction API
    │
    ├─► Check if FX rate provided
    │   │
    │   └─► No? Get from FX Manager
    │
    ▼
FX Manager
    │
    ├─► 1. Check cache (fx_rates table)
    │   │   WHERE base='EUR' AND target='USD'
    │   │   AND timestamp > (now - 24 hours)
    │   │
    │   ├─► Found? Return cached rate (1.10)
    │   │
    │   └─► Not found? Fetch from API
    │       │
    │       └─► ExchangeRate-API
    │           │
    │           └─► GET /v6/{key}/pair/EUR/USD
    │               │
    │               └─► Returns: 1.10
    │                   │
    │                   └─► Cache in database
    │
    └─► Return rate: 1.10
        │
        ▼
Transaction API
    │
    └─► Store transaction:
        │   amount: 100
        │   currency_code: EUR
        │   fx_rate_to_base: 1.10
        │   amount_base: 110 USD (calculated)
        │
        ▼
Database
    │
    └─► Transaction stored with FX rate
        │
        ▼
Reports
    │
    └─► Use stored fx_rate_to_base for historical accuracy
```

---

## 5. Database Schema Relationships

```
┌─────────────┐
│   users     │
│─────────────│
│ id (PK)     │◄───┐
│ name        │    │
│ email       │    │
│ base_curr   │    │
└─────────────┘    │
                   │ user_id (FK)
                   │
┌─────────────┐    │
│  accounts   │    │
│─────────────│    │
│ id (PK)     │◄───┤
│ user_id (FK)├────┘
│ name        │
│ currency    │
│ type        │
│ balance     │
└─────────────┘
       │
       │ account_id (FK)
       │
       ▼
┌─────────────┐         ┌─────────────┐
│transactions │         │ categories  │
│─────────────│         │─────────────│
│ id (PK)     │         │ id (PK)     │
│ account_id  ├────┐    │ name        │
│ amount      │    │    │ type        │
│ currency    │    │    │ icon        │
│ fx_rate     │    └───►│ color       │
│ date        │         └─────────────┘
│ category_id ├─────────────┘
│ type        │
│ description │
└─────────────┘

┌─────────────┐
│  fx_rates   │
│─────────────│
│ id (PK)     │
│ base_curr   │
│ target_curr │
│ rate        │
│ timestamp   │
│ source      │
└─────────────┘
```

---

## 6. Component Interaction Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    STREAMLIT FRONTEND                        │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Dashboard   │  │ Transactions │  │   Accounts   │     │
│  │   Page       │  │     Page     │  │     Page     │     │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘     │
│         │                  │                  │             │
│         └──────────────────┼──────────────────┘             │
│                            │                                │
│                    ┌───────▼────────┐                       │
│                    │   API Client   │                       │
│                    │  (httpx async) │                       │
│                    └───────┬────────┘                       │
│                            │                                │
│                    ┌───────▼────────┐                       │
│                    │  AI Chat       │                       │
│                    │  Component     │                       │
│                    └───────┬────────┘                       │
└────────────────────────────┼────────────────────────────────┘
                             │ HTTP/REST
                             │
┌────────────────────────────▼────────────────────────────────┐
│                    FASTAPI BACKEND                           │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │Transactions  │  │   Accounts   │  │   Reports    │     │
│  │   Router     │  │    Router    │  │    Router    │     │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘     │
│         │                  │                  │             │
│         └──────────────────┼──────────────────┘             │
│                            │                                │
│                    ┌───────▼────────┐                       │
│                    │   CRUD Layer   │                       │
│                    └───────┬────────┘                       │
│                            │                                │
│         ┌──────────────────┼──────────────────┐            │
│         │                  │                  │            │
│  ┌──────▼───────┐  ┌──────▼────────┐  ┌──────▼────────┐  │
│  │ FX Manager   │  │ Agent Router  │  │  Database     │  │
│  └──────┬───────┘  └──────┬────────┘  └──────┬────────┘  │
│         │                  │                  │            │
└─────────┼──────────────────┼──────────────────┼────────────┘
          │                  │                  │
          │                  │                  │
┌─────────▼──────┐  ┌────────▼────────┐  ┌─────▼──────────┐
│  External FX   │  │  DeepSeek LLM   │  │ SQLite DB      │
│     APIs       │  │      API        │  │ finance.db     │
└────────────────┘  └─────────────────┘  └────────────────┘
```

---

## 7. Data Flow for Reports

```
User requests Income Statement
    │
    ▼
Reports Page (Streamlit)
    │
    │ Select period: "this_month"
    │
    ▼
API Client
    │
    │ GET /api/reports/income-statement
    │     ?user_id=1&period=this_month
    │
    ▼
Reports API (FastAPI)
    │
    ├─► Parse date range
    │   │ "this_month" → start_date, end_date
    │
    └─► Call CRUD function
        │
        ▼
CRUD Layer
    │
    ├─► Query transactions
    │   │ WHERE user_id=1
    │   │   AND date BETWEEN start_date AND end_date
    │   │
    │   └─► SQLite Database
    │       │
    │       └─► Returns: List of transactions
    │
    ├─► Calculate totals
    │   │
    │   ├─► Total Income = SUM(amount * fx_rate_to_base)
    │   │                  WHERE type='income'
    │   │
    │   ├─► Total Expenses = SUM(amount * fx_rate_to_base)
    │   │                    WHERE type='expense'
    │   │
    │   └─► Net Income = Total Income - Total Expenses
    │
    ├─► Group by category
    │   │
    │   └─► For each category:
    │       │ - Total amount
    │       │ - Transaction count
    │       │ - Percentage of total
    │
    └─► Return report data
        │
        ▼
Reports API
    │
    └─► Format response
        │ {
        │   total_income: 5000,
        │   total_expenses: 2500,
        │   net_income: 2500,
        │   categories: [...]
        │ }
        │
        ▼
API Client
    │
    └─► Parse response
        │
        ▼
Reports Page
    │
    ├─► Display metrics
    │   │ - Total Income card
    │   │ - Total Expenses card
    │   │ - Net Income card
    │
    ├─► Render pie chart
    │   │ - Category breakdown
    │   │ - Plotly visualization
    │
    └─► Show data table
        │ - Category details
        │ - Sortable columns
        │
        ▼
User sees complete report
```

---

## 8. Deployment Architecture

### Docker Deployment

```
┌─────────────────────────────────────────────────────────────┐
│                      Docker Host                             │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │              Docker Network                         │    │
│  │          (myfinancehub-network)                     │    │
│  │                                                      │    │
│  │  ┌──────────────────┐    ┌──────────────────┐     │    │
│  │  │   Backend        │    │   Frontend       │     │    │
│  │  │   Container      │    │   Container      │     │    │
│  │  │                  │    │                  │     │    │
│  │  │ FastAPI:8000     │◄───┤ Streamlit:8501   │     │    │
│  │  │                  │    │                  │     │    │
│  │  └────────┬─────────┘    └──────────────────┘     │    │
│  │           │                                        │    │
│  └───────────┼────────────────────────────────────────┘    │
│              │                                              │
│  ┌───────────▼────────────┐                                │
│  │   Volume: data/        │                                │
│  │   finance.db           │                                │
│  └────────────────────────┘                                │
│                                                              │
└─────────────────────────────────────────────────────────────┘
         │                          │
         │ Port 8000                │ Port 8501
         │                          │
         ▼                          ▼
    Backend API              Frontend UI
    localhost:8000          localhost:8501
```

### Local Development

```
┌─────────────────────────────────────────────────────────────┐
│                    Development Machine                       │
│                                                              │
│  ┌──────────────────┐         ┌──────────────────┐         │
│  │  Terminal 1      │         │  Terminal 2      │         │
│  │                  │         │                  │         │
│  │  ./start_backend │         │ ./start_frontend │         │
│  │                  │         │                  │         │
│  │  uvicorn         │         │  streamlit run   │         │
│  │  Port: 8000      │◄────────┤  Port: 8501      │         │
│  │                  │  HTTP   │                  │         │
│  └────────┬─────────┘         └──────────────────┘         │
│           │                                                  │
│           ▼                                                  │
│  ┌────────────────────┐                                     │
│  │  data/finance.db   │                                     │
│  └────────────────────┘                                     │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 9. Security Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Security Layers                           │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │  Layer 1: Environment Variables                    │    │
│  │  - API keys in .env file                           │    │
│  │  - Not committed to git                            │    │
│  │  - Loaded at runtime                               │    │
│  └────────────────────────────────────────────────────┘    │
│                           │                                  │
│  ┌────────────────────────▼───────────────────────────┐    │
│  │  Layer 2: Input Validation                         │    │
│  │  - Pydantic schemas                                │    │
│  │  - Type checking                                   │    │
│  │  - Data sanitization                               │    │
│  └────────────────────────────────────────────────────┘    │
│                           │                                  │
│  ┌────────────────────────▼───────────────────────────┐    │
│  │  Layer 3: CORS Middleware                          │    │
│  │  - Allowed origins                                 │    │
│  │  - Credential handling                             │    │
│  │  - Method restrictions                             │    │
│  └────────────────────────────────────────────────────┘    │
│                           │                                  │
│  ┌────────────────────────▼───────────────────────────┐    │
│  │  Layer 4: Local Storage                            │    │
│  │  - SQLite file-based                               │    │
│  │  - No cloud transmission                           │    │
│  │  - User-controlled backups                         │    │
│  └────────────────────────────────────────────────────┘    │
│                           │                                  │
│  ┌────────────────────────▼───────────────────────────┐    │
│  │  Layer 5: Disclaimer & Attribution                 │    │
│  │  - Global disclaimer                               │    │
│  │  - Author attribution                              │    │
│  │  - License compliance                              │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

**Developed by:** Lalit Nayyar  
**Email:** lalitnayyar@gmail.com  
**Version:** 1.0.0
