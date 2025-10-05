"""
FastAPI Main Application
Entry point for the backend API
"""
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import logging
from contextlib import asynccontextmanager

from .database import get_db, init_db
from .api import transactions, accounts, fx_rates, reports, chat, users, holdings, account_reports
from utils.constants import AUTHOR_NAME, AUTHOR_EMAIL, GLOBAL_DISCLAIMER

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan events for startup and shutdown"""
    # Startup
    logger.info("🚀 Starting MyFinanceHub API...")
    init_db()
    logger.info("✅ Database initialized")
    yield
    # Shutdown
    logger.info("👋 Shutting down MyFinanceHub API...")


# Create FastAPI app
app = FastAPI(
    title="MyFinanceHub API",
    description=f"""
    Multi-Currency Personal Finance Management API
    
    **Developed by:** {AUTHOR_NAME}  
    **Contact:** {AUTHOR_EMAIL}
    
    {GLOBAL_DISCLAIMER}
    """,
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "app": "MyFinanceHub API",
        "version": "1.0.0",
        "author": AUTHOR_NAME,
        "email": AUTHOR_EMAIL,
        "disclaimer": GLOBAL_DISCLAIMER,
        "endpoints": {
            "docs": "/docs",
            "users": "/api/users",
            "transactions": "/api/transactions",
            "accounts": "/api/accounts",
            "holdings": "/api/holdings",
            "fx_rates": "/api/fx-rates",
            "reports": "/api/reports",
            "account_reports": "/api/account-reports",
            "chat": "/api/chat"
        }
    }


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "MyFinanceHub API"}


# Include routers
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(transactions.router, prefix="/api/transactions", tags=["Transactions"])
app.include_router(accounts.router, prefix="/api/accounts", tags=["Accounts"])
app.include_router(holdings.router, prefix="/api/holdings", tags=["Holdings"])
app.include_router(fx_rates.router, prefix="/api/fx-rates", tags=["FX Rates"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])
app.include_router(account_reports.router, prefix="/api/account-reports", tags=["Account Reports"])
app.include_router(chat.router, prefix="/api/chat", tags=["AI Chat"])


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "An internal error occurred",
            "detail": str(exc)
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
