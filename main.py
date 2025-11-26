import yfinance as yf
import smtplib
from email.message import EmailMessage
from datetime import date, datetime
import os

def get_market_data():
    tickers = {
        "S&P 500": "^GSPC",
        "DAX": "^GDAXI",
        "Dow Jones": "^DJI",
        "NASDAQ": "^IXIC",
        "Russell 2000": "^RUT",
        "FTSE 100": "^FTSE",
        "Nikkei 225": "^N225",
        "Hang Seng": "^HSI",
        "Karachi 100": "^KSE100",  # Changed from ^KSE (trying common alternative)
        "Gold (ETF)": "GLD",       # Changed from GC=F (using SPDR Gold Shares ETF)
        "Silver (ETF)": "SLV",     # Changed from SI=F (using iShares Silver Trust ETF)
        "Brent Oil (ETF)": "BNO",  # Changed from BZ=F (using US Brent Oil Fund)
        "Crude Oil WTI": "CL=F",   # WTI futures tend to be more reliable than Brent futures on Yahoo
        "Natural Gas": "NG=F",
        "BTC/USD": "BTC-USD",
        "USD/INR": "USDINR=X",
        "GBP/INR": "GBPINR=X",
        "CNY/INR": "CNYINR=X",
        "US Dollar Index": "DX-Y.NYB",
        "US 10Y": "^TNX",
        "India 10Y": "^IN10Y",     # Ticker left as is, as reliable alternatives are scarce
        "Japan 10Y": "^JP10Y",     # Ticker left as is
        "India VIX": "^INDIAVIX",
        "S&P VIX": "^VIX"
    }

    lines = []
    for name, symbol in tickers.items():
        try:
            data = yf.Ticker(symbol).history(period="2d")
            if len(data) < 2:
                raise ValueError("Insufficient data")
            price = data['Close'].iloc[-1]
            prev = data['Close'].iloc[-2]
            pct = ((price - prev) / prev) * 100
            lines.append(f"{name}: {price:.2f} ({pct:+.2f}%)")
        except Exception:
            lines.append(f"{name}: ⚠️ Data not available")

    return "\n".join(lines)

def send_email(subject, body, sender, recipients, app_password):
    msg = EmailMessage()
    msg.set_content(body)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = ", ".join(recipients)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender, app_password)
        smtp.send_message(msg)

def main():
    if datetime.today().weekday() in [6, 0]:  # Sunday or Monday
        print("Skipping email — it's Sunday or Monday.")
        return

    today = date.today().strftime("%B %d, %Y")
    market_data = get_market_data()

    final_message = f"""📈 Market Wrap – {today} 📉

{market_data}

📰 Overnight News:
• [Add headlines manually or integrate later]

– Your AI Bot
"""

    sender_email = os.environ["SENDER_EMAIL"]
    recipient_emails = os.environ["RECIPIENT_EMAIL"].split(",")
    app_password = os.environ["APP_PASSWORD"]

    send_email(f"Daily Market Update – {today}", final_message, sender_email, recipient_emails, app_password)

if __name__ == "__main__":
    main()
