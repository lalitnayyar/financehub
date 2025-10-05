"""
Initialize default user for MyFinanceHub
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.database import SessionLocal
from backend import models
from backend.crud import create_user, get_user_by_email, initialize_default_categories
from backend.schemas import UserCreate


def init_default_user():
    """Initialize default user if not exists"""
    db = SessionLocal()
    
    try:
        # Check if default user exists
        existing_user = get_user_by_email(db, "demo@example.com")
        
        if existing_user:
            print(f"✅ Default user already exists (ID: {existing_user.id})")
            return existing_user
        
        # Create default user
        user_data = UserCreate(
            name="Demo User",
            email="demo@example.com",
            base_currency="USD"
        )
        
        user = create_user(db, user_data)
        print(f"✅ Created default user (ID: {user.id})")
        print(f"   Name: {user.name}")
        print(f"   Email: {user.email}")
        print(f"   Base Currency: {user.base_currency}")
        
        # Initialize default categories
        initialize_default_categories(db)
        print("✅ Initialized default categories")
        
        return user
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print("🚀 Initializing default user...")
    init_default_user()
    print("✅ Done!")
