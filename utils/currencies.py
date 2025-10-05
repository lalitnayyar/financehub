"""
ISO 4217 Currency Codes and Cryptocurrency Definitions
"""

# Major Fiat Currencies (ISO 4217)
FIAT_CURRENCIES = {
    # Americas
    "USD": {"name": "US Dollar", "symbol": "$", "decimals": 2, "region": "Americas"},
    "CAD": {"name": "Canadian Dollar", "symbol": "C$", "decimals": 2, "region": "Americas"},
    "MXN": {"name": "Mexican Peso", "symbol": "Mex$", "decimals": 2, "region": "Americas"},
    "BRL": {"name": "Brazilian Real", "symbol": "R$", "decimals": 2, "region": "Americas"},
    "ARS": {"name": "Argentine Peso", "symbol": "$", "decimals": 2, "region": "Americas"},
    "CLP": {"name": "Chilean Peso", "symbol": "$", "decimals": 0, "region": "Americas"},
    "COP": {"name": "Colombian Peso", "symbol": "$", "decimals": 2, "region": "Americas"},
    
    # Europe
    "EUR": {"name": "Euro", "symbol": "€", "decimals": 2, "region": "Europe"},
    "GBP": {"name": "British Pound", "symbol": "£", "decimals": 2, "region": "Europe"},
    "CHF": {"name": "Swiss Franc", "symbol": "CHF", "decimals": 2, "region": "Europe"},
    "SEK": {"name": "Swedish Krona", "symbol": "kr", "decimals": 2, "region": "Europe"},
    "NOK": {"name": "Norwegian Krone", "symbol": "kr", "decimals": 2, "region": "Europe"},
    "DKK": {"name": "Danish Krone", "symbol": "kr", "decimals": 2, "region": "Europe"},
    "PLN": {"name": "Polish Zloty", "symbol": "zł", "decimals": 2, "region": "Europe"},
    "CZK": {"name": "Czech Koruna", "symbol": "Kč", "decimals": 2, "region": "Europe"},
    "HUF": {"name": "Hungarian Forint", "symbol": "Ft", "decimals": 2, "region": "Europe"},
    "RON": {"name": "Romanian Leu", "symbol": "lei", "decimals": 2, "region": "Europe"},
    "BGN": {"name": "Bulgarian Lev", "symbol": "лв", "decimals": 2, "region": "Europe"},
    "HRK": {"name": "Croatian Kuna", "symbol": "kn", "decimals": 2, "region": "Europe"},
    "RUB": {"name": "Russian Ruble", "symbol": "₽", "decimals": 2, "region": "Europe"},
    "TRY": {"name": "Turkish Lira", "symbol": "₺", "decimals": 2, "region": "Europe"},
    "ISK": {"name": "Icelandic Krona", "symbol": "kr", "decimals": 0, "region": "Europe"},
    
    # Asia-Pacific
    "JPY": {"name": "Japanese Yen", "symbol": "¥", "decimals": 0, "region": "Asia-Pacific"},
    "CNY": {"name": "Chinese Yuan", "symbol": "¥", "decimals": 2, "region": "Asia-Pacific"},
    "HKD": {"name": "Hong Kong Dollar", "symbol": "HK$", "decimals": 2, "region": "Asia-Pacific"},
    "SGD": {"name": "Singapore Dollar", "symbol": "S$", "decimals": 2, "region": "Asia-Pacific"},
    "KRW": {"name": "South Korean Won", "symbol": "₩", "decimals": 0, "region": "Asia-Pacific"},
    "INR": {"name": "Indian Rupee", "symbol": "₹", "decimals": 2, "region": "Asia-Pacific"},
    "AUD": {"name": "Australian Dollar", "symbol": "A$", "decimals": 2, "region": "Asia-Pacific"},
    "NZD": {"name": "New Zealand Dollar", "symbol": "NZ$", "decimals": 2, "region": "Asia-Pacific"},
    "THB": {"name": "Thai Baht", "symbol": "฿", "decimals": 2, "region": "Asia-Pacific"},
    "MYR": {"name": "Malaysian Ringgit", "symbol": "RM", "decimals": 2, "region": "Asia-Pacific"},
    "IDR": {"name": "Indonesian Rupiah", "symbol": "Rp", "decimals": 2, "region": "Asia-Pacific"},
    "PHP": {"name": "Philippine Peso", "symbol": "₱", "decimals": 2, "region": "Asia-Pacific"},
    "VND": {"name": "Vietnamese Dong", "symbol": "₫", "decimals": 0, "region": "Asia-Pacific"},
    "PKR": {"name": "Pakistani Rupee", "symbol": "₨", "decimals": 2, "region": "Asia-Pacific"},
    "BDT": {"name": "Bangladeshi Taka", "symbol": "৳", "decimals": 2, "region": "Asia-Pacific"},
    "LKR": {"name": "Sri Lankan Rupee", "symbol": "Rs", "decimals": 2, "region": "Asia-Pacific"},
    "NPR": {"name": "Nepalese Rupee", "symbol": "Rs", "decimals": 2, "region": "Asia-Pacific"},
    "MMK": {"name": "Myanmar Kyat", "symbol": "K", "decimals": 2, "region": "Asia-Pacific"},
    "TWD": {"name": "Taiwan Dollar", "symbol": "NT$", "decimals": 2, "region": "Asia-Pacific"},
    
    # Middle East
    "AED": {"name": "UAE Dirham", "symbol": "د.إ", "decimals": 2, "region": "Middle East"},
    "SAR": {"name": "Saudi Riyal", "symbol": "﷼", "decimals": 2, "region": "Middle East"},
    "QAR": {"name": "Qatari Riyal", "symbol": "﷼", "decimals": 2, "region": "Middle East"},
    "KWD": {"name": "Kuwaiti Dinar", "symbol": "د.ك", "decimals": 3, "region": "Middle East"},
    "BHD": {"name": "Bahraini Dinar", "symbol": "د.ب", "decimals": 3, "region": "Middle East"},
    "OMR": {"name": "Omani Rial", "symbol": "﷼", "decimals": 3, "region": "Middle East"},
    "JOD": {"name": "Jordanian Dinar", "symbol": "د.ا", "decimals": 3, "region": "Middle East"},
    "ILS": {"name": "Israeli Shekel", "symbol": "₪", "decimals": 2, "region": "Middle East"},
    "EGP": {"name": "Egyptian Pound", "symbol": "£", "decimals": 2, "region": "Middle East"},
    "LBP": {"name": "Lebanese Pound", "symbol": "ل.ل", "decimals": 2, "region": "Middle East"},
    "IQD": {"name": "Iraqi Dinar", "symbol": "ع.د", "decimals": 3, "region": "Middle East"},
    
    # Africa
    "ZAR": {"name": "South African Rand", "symbol": "R", "decimals": 2, "region": "Africa"},
    "NGN": {"name": "Nigerian Naira", "symbol": "₦", "decimals": 2, "region": "Africa"},
    "KES": {"name": "Kenyan Shilling", "symbol": "KSh", "decimals": 2, "region": "Africa"},
    "GHS": {"name": "Ghanaian Cedi", "symbol": "₵", "decimals": 2, "region": "Africa"},
    "TZS": {"name": "Tanzanian Shilling", "symbol": "TSh", "decimals": 2, "region": "Africa"},
    "UGX": {"name": "Ugandan Shilling", "symbol": "USh", "decimals": 0, "region": "Africa"},
    "MAD": {"name": "Moroccan Dirham", "symbol": "د.م.", "decimals": 2, "region": "Africa"},
    "TND": {"name": "Tunisian Dinar", "symbol": "د.ت", "decimals": 3, "region": "Africa"},
    "ETB": {"name": "Ethiopian Birr", "symbol": "Br", "decimals": 2, "region": "Africa"},
}

# Cryptocurrencies
CRYPTOCURRENCIES = {
    "BTC": {"name": "Bitcoin", "symbol": "₿", "decimals": 8, "type": "crypto"},
    "ETH": {"name": "Ethereum", "symbol": "Ξ", "decimals": 8, "type": "crypto"},
    "USDT": {"name": "Tether", "symbol": "₮", "decimals": 6, "type": "stablecoin"},
    "USDC": {"name": "USD Coin", "symbol": "USDC", "decimals": 6, "type": "stablecoin"},
    "BNB": {"name": "Binance Coin", "symbol": "BNB", "decimals": 8, "type": "crypto"},
    "XRP": {"name": "Ripple", "symbol": "XRP", "decimals": 6, "type": "crypto"},
    "ADA": {"name": "Cardano", "symbol": "₳", "decimals": 6, "type": "crypto"},
    "SOL": {"name": "Solana", "symbol": "SOL", "decimals": 9, "type": "crypto"},
    "DOT": {"name": "Polkadot", "symbol": "DOT", "decimals": 10, "type": "crypto"},
    "DOGE": {"name": "Dogecoin", "symbol": "Ð", "decimals": 8, "type": "crypto"},
    "MATIC": {"name": "Polygon", "symbol": "MATIC", "decimals": 18, "type": "crypto"},
    "AVAX": {"name": "Avalanche", "symbol": "AVAX", "decimals": 18, "type": "crypto"},
    "LINK": {"name": "Chainlink", "symbol": "LINK", "decimals": 18, "type": "crypto"},
    "UNI": {"name": "Uniswap", "symbol": "UNI", "decimals": 18, "type": "crypto"},
    "ATOM": {"name": "Cosmos", "symbol": "ATOM", "decimals": 6, "type": "crypto"},
    "LTC": {"name": "Litecoin", "symbol": "Ł", "decimals": 8, "type": "crypto"},
    "BCH": {"name": "Bitcoin Cash", "symbol": "BCH", "decimals": 8, "type": "crypto"},
    "XLM": {"name": "Stellar", "symbol": "XLM", "decimals": 7, "type": "crypto"},
    "ALGO": {"name": "Algorand", "symbol": "ALGO", "decimals": 6, "type": "crypto"},
    "VET": {"name": "VeChain", "symbol": "VET", "decimals": 18, "type": "crypto"},
}

# Combined currency dictionary
ALL_CURRENCIES = {**FIAT_CURRENCIES, **CRYPTOCURRENCIES}

# Popular base currencies
POPULAR_BASE_CURRENCIES = ["USD", "EUR", "GBP", "AED", "INR", "JPY", "CNY", "AUD", "CAD", "CHF"]

# Currency groups for UI
CURRENCY_GROUPS = {
    "Popular": ["USD", "EUR", "GBP", "JPY", "CNY", "AED", "INR", "CHF", "CAD", "AUD"],
    "Americas": ["USD", "CAD", "MXN", "BRL", "ARS", "CLP", "COP"],
    "Europe": ["EUR", "GBP", "CHF", "SEK", "NOK", "DKK", "PLN", "CZK", "RUB", "TRY"],
    "Asia-Pacific": ["JPY", "CNY", "HKD", "SGD", "KRW", "INR", "AUD", "NZD", "THB", "MYR", "IDR", "PHP", "VND"],
    "Middle East": ["AED", "SAR", "QAR", "KWD", "BHD", "OMR", "JOD", "ILS", "EGP"],
    "Africa": ["ZAR", "NGN", "KES", "GHS", "TZS", "UGX", "MAD", "TND", "ETB"],
    "Cryptocurrencies": ["BTC", "ETH", "USDT", "USDC", "BNB", "XRP", "ADA", "SOL", "DOT", "DOGE"],
}


def get_currency_info(currency_code: str) -> dict:
    """Get currency information by code"""
    return ALL_CURRENCIES.get(currency_code.upper(), {
        "name": currency_code,
        "symbol": currency_code,
        "decimals": 2
    })


def get_currency_symbol(currency_code: str) -> str:
    """Get currency symbol"""
    info = get_currency_info(currency_code)
    return info.get("symbol", currency_code)


def get_currency_decimals(currency_code: str) -> int:
    """Get number of decimal places for currency"""
    info = get_currency_info(currency_code)
    return info.get("decimals", 2)


def is_cryptocurrency(currency_code: str) -> bool:
    """Check if currency is a cryptocurrency"""
    return currency_code.upper() in CRYPTOCURRENCIES


def is_fiat_currency(currency_code: str) -> bool:
    """Check if currency is a fiat currency"""
    return currency_code.upper() in FIAT_CURRENCIES


def format_currency(amount: float, currency_code: str) -> str:
    """Format amount with currency symbol"""
    symbol = get_currency_symbol(currency_code)
    decimals = get_currency_decimals(currency_code)
    
    if is_cryptocurrency(currency_code):
        # More decimals for crypto
        return f"{symbol} {amount:,.{decimals}f}"
    else:
        # Standard format for fiat
        return f"{symbol} {amount:,.{decimals}f}"


def get_all_currency_codes() -> list:
    """Get list of all currency codes"""
    return sorted(ALL_CURRENCIES.keys())


def get_fiat_currency_codes() -> list:
    """Get list of fiat currency codes"""
    return sorted(FIAT_CURRENCIES.keys())


def get_crypto_currency_codes() -> list:
    """Get list of cryptocurrency codes"""
    return sorted(CRYPTOCURRENCIES.keys())


def search_currencies(query: str) -> list:
    """Search currencies by code or name"""
    query = query.lower()
    results = []
    
    for code, info in ALL_CURRENCIES.items():
        if query in code.lower() or query in info["name"].lower():
            results.append({
                "code": code,
                "name": info["name"],
                "symbol": info["symbol"]
            })
    
    return results
