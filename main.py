import requests
import yfinance as yf
import smtplib
from email.message import EmailMessage
from datetime import date, datetime
import os

# ===================== CONFIG =====================

BIG_MOVE_THRESHOLD = 2.0  # %

# ===================== ASSETS =====================

ASSETS = {
    "US Markets": [
        ("S&P 500", "^GSPC"),
        ("Dow Jones", "^DJI"),
        ("NASDAQ", "^IXIC"),
        ("Russell 2000", "^RUT"),
        ("US Dollar Index", "DX-Y.NYB"),
        ("US 10Y", "^TNX"),
        ("S&P VIX", "^VIX"),
    ],
    "Europe": [
        ("DAX", "^GDAXI"),
        ("FTSE 100", "^FTSE"),
    ],
    "Asia": [
        ("Nikkei 225", "^N225"),
        ("Hang Seng", "^HSI"),
        ("Karachi 100", "^KSE"),
    ],
    "India": [
        ("USD/INR", "USDINR=X"),
        ("GBP/INR", "GBPINR=X"),
        ("CNY/INR", "CNYINR=X"),
        ("India VIX", "^INDIAVIX"),
    ],
    "Commodities & Crypto": [
        ("Gold", "GC=F"),
        ("Silver", "SI=F"),
        ("Brent Oil", "BZ=F"),
        ("Crude Oil WTI", "CL=F"),
        ("Natural Gas", "NG=F"),
        ("BTC/USD", "BTC-USD"),
    ],
}

# ===================== DATA FETCHERS =====================

def fetch_twelvedata(symbol):
    try:
        url = f"https://api.twelvedata.com/quote?symbol={symbol}&apikey={os.environ['TD_API_KEY']}"
        r = requests.get(url, timeout=10).json()
        if "close" in r and "previous_close" in r:
            price = float(r["close"])
            prev = float(r["previous_close"])
            return price, ((price - prev) / prev) * 100
    except:
        pass
    return None

def fetch_finnhub(symbol):
    try:
        if symbol == "BTC-USD":
            symbol = "BINANCE:BTCUSDT"
        url = f"https://finnhub.io/api/v1/quote?symbol={symbol}&token={os.environ['FINNHUB_API_KEY']}"
        r = requests.get(url, timeout=10).json()
        if "c" in r and "pc" in r:
            price = float(r["c"])
            prev = float(r["pc"])
            return price, ((price - prev) / prev) * 100
    except:
        pass
    return None

def fetch_yfinance(symbol):
    try:
        data = yf.Ticker(symbol).history(period="2d")
        if len(data) >= 2:
            price = data["Close"].iloc[-1]
            prev = data["Close"].iloc[-2]
            return price, ((price - prev) / prev) * 100
    except:
        pass
    return None

def get_price(symbol):
    return (
        fetch_twelvedata(symbol)
        or fetch_finnhub(symbol)
        or fetch_yfinance(symbol)
    )

# ===================== NEWS =====================

def get_news():
    try:
        url = (
            "https://newsapi.org/v2/top-headlines?"
            f"category=business&language=en&apiKey={os.environ['NEWS_API_KEY']}"
        )
        articles = requests.get(url, timeout=10).json().get("articles", [])[:3]
        return "\n".join(f"• {a['title']}" for a in articles)
    except:
        return "• No major headlines available"

# ===================== EMAIL =====================

def send_email(subject, body):
    msg = EmailMessage()
    msg.set_content(body)
    msg["Subject"] = subject
    msg["From"] = os.environ["SENDER_EMAIL"]
    msg["To"] = os.environ["RECIPIENT_EMAIL"]

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(os.environ["SENDER_EMAIL"], os.environ["APP_PASSWORD"])
        smtp.send_message(msg)

# ===================== MAIN =====================

def main():
    # Skip Sunday & Monday
    if datetime.today().weekday() in [6, 0]:
        return

    today = date.today().strftime("%B %d, %Y")
    lines = []
    alerts = []

    for section, items in ASSETS.items():
        lines.append(f"\n📌 {section}")
        for name, symbol in items:
            data = get_price(symbol)
            if data:
                price, pct = data
                emoji = "▲" if pct > 0 else "▼"
                lines.append(f"{name}: {price:.2f} ({pct:+.2f}%) {emoji}")
                if abs(pct) >= BIG_MOVE_THRESHOLD:
                    alerts.append(f"⚠️ {name}: {pct:+.2f}%")
            else:
                lines.append(f"{name}: ⚠️ Data unavailable")

    message = f"""📈 Market Wrap – {today}

{' '.join(alerts) if alerts else ''}

{chr(10).join(lines)}

📰 Overnight News
{get_news()}

– Your AI Market Bot
"""

    send_email(f"Daily Market Update – {today}", message)

if __name__ == "__main__":
    main()
