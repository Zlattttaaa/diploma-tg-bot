# ==============================
#  Утиліти
# ==============================

RATES = {
    "UAH": 1,
    "USD": 1 / 40.0,
    "EUR": 1 / 44.0,
}

CURRENCY_SYMBOLS = {
    "UAH": "₴",
    "USD": "$",
    "EUR": "€",
}

STATUS_LABELS = {
    "pending":  "⏳ Очікує обробки",
    "sent":     "🚚 Відправлено",
    "rejected": "❌ Відхилено",
}


def convert(price: float, to: str) -> float:
    return round(price * RATES.get(to, 1), 2)


def format_price(price: float, currency: str) -> str:
    symbol = CURRENCY_SYMBOLS.get(currency, currency)
    return f"{price:,.2f} {symbol}"


def order_status_label(status: str) -> str:
    return STATUS_LABELS.get(status, status)