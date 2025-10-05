"""
Test script to verify all account types work correctly
"""
import requests
import json
from datetime import date

BASE_URL = "http://localhost:8000"

def test_account_creation():
    """Test creating different account types"""
    
    test_accounts = [
        {
            "name": "Savings Account",
            "account_type": "savings",
            "currency_code": "USD",
            "bank_name": "Chase Bank",
            "branch_name": "Downtown",
            "user_id": 1,
            "is_active": True
        },
        {
            "name": "Stock Portfolio",
            "account_type": "investment",
            "currency_code": "USD",
            "provider_name": "Vanguard",
            "user_id": 1,
            "is_active": True
        },
        {
            "name": "Bitcoin Wallet",
            "account_type": "crypto",
            "currency_code": "BTC",
            "user_id": 1,
            "is_active": True
        },
        {
            "name": "Ethereum Wallet",
            "account_type": "crypto",
            "currency_code": "ETH",
            "user_id": 1,
            "is_active": True
        },
        {
            "name": "Credit Card",
            "account_type": "credit_card",
            "currency_code": "USD",
            "bank_name": "American Express",
            "credit_limit": 10000.0,
            "user_id": 1,
            "is_active": True
        },
        {
            "name": "Home Loan",
            "account_type": "loan",
            "currency_code": "USD",
            "bank_name": "Wells Fargo",
            "loan_amount": 250000.0,
            "loan_start_date": str(date(2024, 1, 1)),
            "loan_duration_months": 360,
            "monthly_emi": 1500.0,
            "interest_rate": 3.5,
            "user_id": 1,
            "is_active": True
        },
        {
            "name": "Cash Wallet",
            "account_type": "cash",
            "currency_code": "USD",
            "user_id": 1,
            "is_active": True
        }
    ]
    
    print("🧪 Testing Account Creation for All Types\n")
    print("=" * 60)
    
    for acc_data in test_accounts:
        print(f"\n📝 Creating: {acc_data['name']} ({acc_data['account_type']})")
        
        try:
            response = requests.post(
                f"{BASE_URL}/api/accounts/",
                json=acc_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 201:
                account = response.json()
                print(f"   ✅ Success! Account ID: {account['id']}")
                print(f"   📊 Type: {account['account_type']}")
                print(f"   💰 Currency: {account['currency_code']}")
                print(f"   🏦 Balance: {account['balance']}")
                
                # Print type-specific fields
                if account['account_type'] == 'investment' and account.get('provider_name'):
                    print(f"   🏢 Provider: {account['provider_name']}")
                elif account['account_type'] == 'credit_card' and account.get('credit_limit'):
                    print(f"   💳 Credit Limit: {account['credit_limit']}")
                elif account['account_type'] == 'loan':
                    print(f"   💵 Loan Amount: {account['loan_amount']}")
                    print(f"   📅 Duration: {account['loan_duration_months']} months")
                    print(f"   💸 Monthly EMI: {account['monthly_emi']}")
                    print(f"   📈 Interest Rate: {account['interest_rate']}%")
            else:
                print(f"   ❌ Failed: {response.status_code}")
                print(f"   Error: {response.text}")
                
        except Exception as e:
            print(f"   ❌ Exception: {str(e)}")
    
    print("\n" + "=" * 60)
    print("\n📊 Fetching All Accounts\n")
    
    try:
        response = requests.get(f"{BASE_URL}/api/accounts/")
        if response.status_code == 200:
            accounts = response.json()
            print(f"✅ Total Accounts: {len(accounts)}\n")
            
            # Group by type
            by_type = {}
            for acc in accounts:
                acc_type = acc['account_type']
                if acc_type not in by_type:
                    by_type[acc_type] = []
                by_type[acc_type].append(acc)
            
            for acc_type, accs in by_type.items():
                print(f"\n{acc_type.upper().replace('_', ' ')}: {len(accs)} account(s)")
                for acc in accs:
                    print(f"  - {acc['name']} ({acc['currency_code']}) - Balance: {acc['balance']}")
        else:
            print(f"❌ Failed to fetch accounts: {response.status_code}")
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
    
    print("\n" + "=" * 60)
    print("✅ Test Complete!\n")


if __name__ == "__main__":
    test_account_creation()
