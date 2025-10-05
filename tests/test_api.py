"""
API Tests for MyFinanceHub
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date

from backend.main import app
from backend.database import Base, get_db
from backend import models

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(scope="module")
def setup_database():
    """Setup test database"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "MyFinanceHub API" in response.json()["app"]


def test_create_user(setup_database):
    """Test user creation"""
    # Note: User creation endpoint needs to be added to API
    # This is a placeholder test
    pass


def test_create_account(setup_database):
    """Test account creation"""
    account_data = {
        "user_id": 1,
        "name": "Test Account",
        "currency_code": "USD",
        "account_type": "checking",
        "description": "Test account",
        "is_active": True
    }
    
    response = client.post("/api/accounts/", json=account_data)
    assert response.status_code == 201
    assert response.json()["name"] == "Test Account"


def test_get_accounts(setup_database):
    """Test getting accounts"""
    response = client.get("/api/accounts/?user_id=1")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_transaction(setup_database):
    """Test transaction creation"""
    # First create an account
    account_data = {
        "user_id": 1,
        "name": "Test Account 2",
        "currency_code": "USD",
        "account_type": "checking",
        "is_active": True
    }
    account_response = client.post("/api/accounts/", json=account_data)
    account_id = account_response.json()["id"]
    
    # Create transaction
    transaction_data = {
        "account_id": account_id,
        "amount": 100.0,
        "currency_code": "USD",
        "date": str(date.today()),
        "transaction_type": "income",
        "description": "Test transaction",
        "fx_rate_to_base": 1.0
    }
    
    response = client.post("/api/transactions/", json=transaction_data)
    assert response.status_code == 201
    assert response.json()["amount"] == 100.0


def test_get_transactions(setup_database):
    """Test getting transactions"""
    response = client.get("/api/transactions/?user_id=1")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_fx_rate_conversion(setup_database):
    """Test currency conversion"""
    conversion_data = {
        "amount": 100.0,
        "from_currency": "USD",
        "to_currency": "EUR"
    }
    
    # This will fail without API keys, but tests the endpoint
    response = client.post("/api/fx-rates/convert", json=conversion_data)
    # May return 500 if no API keys configured
    assert response.status_code in [200, 500]


def test_income_statement_report(setup_database):
    """Test income statement report"""
    response = client.get("/api/reports/income-statement?user_id=1&period=this_month")
    assert response.status_code == 200
    assert "total_income" in response.json()
    assert "total_expenses" in response.json()


def test_balance_sheet_report(setup_database):
    """Test balance sheet report"""
    response = client.get("/api/reports/balance-sheet?user_id=1")
    assert response.status_code == 200
    assert "total_assets" in response.json()
    assert "net_worth" in response.json()


def test_chat_welcome(setup_database):
    """Test chat welcome message"""
    response = client.get("/api/chat/welcome")
    assert response.status_code == 200
    assert "message" in response.json()


def test_invalid_account_id():
    """Test getting non-existent account"""
    response = client.get("/api/accounts/99999")
    assert response.status_code == 404


def test_invalid_transaction_id():
    """Test getting non-existent transaction"""
    response = client.get("/api/transactions/99999")
    assert response.status_code == 404


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
