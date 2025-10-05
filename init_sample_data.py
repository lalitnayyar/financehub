"""
Initialize Sample Data for MyFinanceHub
Creates sample user, accounts, categories, and transactions for testing

Developed by: Lalit Nayyar (lalitnayyar@gmail.com)
"""
import sys
from datetime import date, timedelta
from sqlalchemy.orm import Session

from backend.database import SessionLocal, init_db
from backend import models, crud, schemas
from utils.constants import DEFAULT_CATEGORIES


def create_sample_user(db: Session) -> models.User:
    """Create sample user"""
    print("Creating sample user...")
    
    # Check if user exists
    user = crud.get_user_by_email(db, "demo@myfinancehub.com")
    if user:
        print(f"✅ User already exists: {user.name}")
        return user
    
    user_data = schemas.UserCreate(
        name="Demo User",
        email="demo@myfinancehub.com",
        base_currency="USD"
    )
    
    user = crud.create_user(db, user_data)
    print(f"✅ Created user: {user.name} (ID: {user.id})")
    return user


def create_sample_accounts(db: Session, user_id: int) -> list:
    """Create sample accounts"""
    print("\nCreating sample accounts...")
    
    accounts_data = [
        {
            "name": "Main Checking",
            "currency_code": "USD",
            "account_type": "checking",
            "description": "Primary checking account"
        },
        {
            "name": "Emergency Savings",
            "currency_code": "USD",
            "account_type": "savings",
            "description": "Emergency fund"
        },
        {
            "name": "Investment Portfolio",
            "currency_code": "USD",
            "account_type": "investment",
            "description": "Stock and bond investments"
        },
        {
            "name": "Crypto Wallet",
            "currency_code": "BTC",
            "account_type": "crypto",
            "description": "Bitcoin holdings"
        },
        {
            "name": "EUR Account",
            "currency_code": "EUR",
            "account_type": "checking",
            "description": "Euro checking account"
        }
    ]
    
    accounts = []
    for acc_data in accounts_data:
        acc_data["user_id"] = user_id
        account = crud.create_account(db, schemas.AccountCreate(**acc_data))
        accounts.append(account)
        print(f"✅ Created account: {account.name} ({account.currency_code})")
    
    return accounts


def create_sample_transactions(db: Session, accounts: list) -> list:
    """Create sample transactions"""
    print("\nCreating sample transactions...")
    
    # Get categories
    categories = crud.get_categories(db)
    category_map = {cat.name: cat.id for cat in categories}
    
    today = date.today()
    transactions_data = [
        # Income transactions
        {
            "account_id": accounts[0].id,  # Main Checking
            "amount": 5000.0,
            "currency_code": "USD",
            "date": today - timedelta(days=30),
            "transaction_type": "income",
            "description": "Monthly Salary",
            "category_id": category_map.get("Salary"),
            "fx_rate_to_base": 1.0
        },
        {
            "account_id": accounts[0].id,
            "amount": 1500.0,
            "currency_code": "USD",
            "date": today - timedelta(days=25),
            "transaction_type": "income",
            "description": "Freelance Project",
            "category_id": category_map.get("Freelance"),
            "fx_rate_to_base": 1.0
        },
        # Expense transactions
        {
            "account_id": accounts[0].id,
            "amount": 1200.0,
            "currency_code": "USD",
            "date": today - timedelta(days=28),
            "transaction_type": "expense",
            "description": "Rent Payment",
            "category_id": category_map.get("Housing"),
            "fx_rate_to_base": 1.0
        },
        {
            "account_id": accounts[0].id,
            "amount": 450.0,
            "currency_code": "USD",
            "date": today - timedelta(days=20),
            "transaction_type": "expense",
            "description": "Grocery Shopping",
            "category_id": category_map.get("Food & Dining"),
            "fx_rate_to_base": 1.0
        },
        {
            "account_id": accounts[0].id,
            "amount": 150.0,
            "currency_code": "USD",
            "date": today - timedelta(days=18),
            "transaction_type": "expense",
            "description": "Electricity Bill",
            "category_id": category_map.get("Utilities"),
            "fx_rate_to_base": 1.0
        },
        {
            "account_id": accounts[0].id,
            "amount": 80.0,
            "currency_code": "USD",
            "date": today - timedelta(days=15),
            "transaction_type": "expense",
            "description": "Gas Station",
            "category_id": category_map.get("Transportation"),
            "fx_rate_to_base": 1.0
        },
        {
            "account_id": accounts[0].id,
            "amount": 200.0,
            "currency_code": "USD",
            "date": today - timedelta(days=12),
            "transaction_type": "expense",
            "description": "Online Shopping",
            "category_id": category_map.get("Shopping"),
            "fx_rate_to_base": 1.0
        },
        {
            "account_id": accounts[0].id,
            "amount": 60.0,
            "currency_code": "USD",
            "date": today - timedelta(days=10),
            "transaction_type": "expense",
            "description": "Netflix & Spotify",
            "category_id": category_map.get("Subscriptions"),
            "fx_rate_to_base": 1.0
        },
        {
            "account_id": accounts[0].id,
            "amount": 120.0,
            "currency_code": "USD",
            "date": today - timedelta(days=8),
            "transaction_type": "expense",
            "description": "Restaurant Dinner",
            "category_id": category_map.get("Food & Dining"),
            "fx_rate_to_base": 1.0
        },
        {
            "account_id": accounts[0].id,
            "amount": 45.0,
            "currency_code": "USD",
            "date": today - timedelta(days=5),
            "transaction_type": "expense",
            "description": "Movie Tickets",
            "category_id": category_map.get("Entertainment"),
            "fx_rate_to_base": 1.0
        },
        # Savings transfer
        {
            "account_id": accounts[1].id,  # Emergency Savings
            "amount": 1000.0,
            "currency_code": "USD",
            "date": today - timedelta(days=27),
            "transaction_type": "income",
            "description": "Monthly Savings Transfer",
            "fx_rate_to_base": 1.0
        },
        # Investment
        {
            "account_id": accounts[2].id,  # Investment Portfolio
            "amount": 2000.0,
            "currency_code": "USD",
            "date": today - timedelta(days=26),
            "transaction_type": "investment",
            "description": "Stock Purchase - Tech ETF",
            "category_id": category_map.get("Stocks"),
            "fx_rate_to_base": 1.0
        },
        # Crypto
        {
            "account_id": accounts[3].id,  # Crypto Wallet
            "amount": 0.05,
            "currency_code": "BTC",
            "date": today - timedelta(days=22),
            "transaction_type": "investment",
            "description": "Bitcoin Purchase",
            "category_id": category_map.get("Crypto"),
            "fx_rate_to_base": 50000.0  # Assuming 1 BTC = 50k USD
        },
        # EUR transactions
        {
            "account_id": accounts[4].id,  # EUR Account
            "amount": 500.0,
            "currency_code": "EUR",
            "date": today - timedelta(days=15),
            "transaction_type": "income",
            "description": "EUR Transfer",
            "fx_rate_to_base": 1.10  # Assuming 1 EUR = 1.10 USD
        },
        {
            "account_id": accounts[4].id,
            "amount": 120.0,
            "currency_code": "EUR",
            "date": today - timedelta(days=10),
            "transaction_type": "expense",
            "description": "Paris Restaurant",
            "category_id": category_map.get("Food & Dining"),
            "fx_rate_to_base": 1.10
        }
    ]
    
    transactions = []
    for txn_data in transactions_data:
        transaction = crud.create_transaction(db, schemas.TransactionCreate(**txn_data))
        transactions.append(transaction)
        print(f"✅ Created transaction: {transaction.description} ({transaction.amount} {transaction.currency_code})")
    
    return transactions


def main():
    """Main initialization function"""
    print("=" * 60)
    print("MyFinanceHub - Sample Data Initialization")
    print("Developed by: Lalit Nayyar (lalitnayyar@gmail.com)")
    print("=" * 60)
    print()
    
    # Initialize database
    print("Initializing database...")
    init_db()
    print("✅ Database initialized")
    
    # Create session
    db = SessionLocal()
    
    try:
        # Create sample data
        user = create_sample_user(db)
        accounts = create_sample_accounts(db, user.id)
        transactions = create_sample_transactions(db, accounts)
        
        print()
        print("=" * 60)
        print("✅ Sample data initialization completed!")
        print("=" * 60)
        print()
        print("Summary:")
        print(f"  • User: {user.name} ({user.email})")
        print(f"  • Accounts: {len(accounts)}")
        print(f"  • Transactions: {len(transactions)}")
        print()
        print("You can now start the application:")
        print("  Backend:  ./start_backend.sh")
        print("  Frontend: ./start_frontend.sh")
        print("  Or both:  ./start_all.sh")
        print()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
