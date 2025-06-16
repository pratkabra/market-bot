import yfinance as yf
import smtplib
from email.message import EmailMessage
from datetime import date, datetime
import os

def get_market_data():
    tickers = {
        "S&P 500": "^GSPC",
        "DAX": "^GDAXI",
        "Gold": "GC=F",
        "BTC/USD": "BTC-USD",
        "Dow Jones": "^DJI",
        "Russell 2000": "^RUT",
        "NASDAQ": "^IXIC",
        "FTSE": "^FTSE",
        "Nikkei": "^N225",
        "Hang Seng": "^HSI",
        "GBP/INR": "GBPINR=X",
        "USD/INR": "USDINR=X",
        "CNY/INR": "CNYINR=X",
        "US Dollar Index": "DX-Y.NYB",
        "US 10Y": "^TNX",
        "India 10Y": "IN10YT=RR",
        "Japan 10Y": "JP10Y=RR",
        "Karachi 100": "^KSE",
        "India VIX": "^INDIAVIX",
        "S&P VIX": "^VIX",
        "Brent Oil": "BZ=F",
        "Crude Oil WTI": "CL=F",
        "Silver": "SI=F",
        "Natural Gas": "NG=F"
    }

    lines = []
    for name, symbol in tickers.items():
        try:
            data = yf.Ticker(symbol).history(period="2d")
            if len(data) >= 2:
                latest = data['Close'].iloc[-1]
                previous = data['Close'].iloc[-2]
                change_pct = ((latest - previous) / previous) * 100
                lines.append(f"{name}: {latest:.2f} ({change_pct:+.2f}%)")
            else:
                lines.append(f"{name}: Data not available")
        except Exception as e:
            lines.append(f"{name}: Error fetching data")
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
    # Skip email on Sunday (6) and Monday (0)
    if datetime.today().weekday() in [6, 0]:
        print("Skipping email — it's Sunday or Monday.")
        return

    today = date.today().strftime("%B %d, %Y")
    market_data = get_market_data()

    final_message = f"""📈 Market Wrap – {today} 📉

{market_data}

📰 Overnight News:
• [You can add headlines or summaries here later]

– Your AI Bot
"""

    sender_email = os.environ["SENDER_EMAIL"]
    recipient_emails = os.environ["RECIPIENT_EMAIL"].split(",")
    app_password = os.environ["APP_PASSWORD"]

    send_email(f"Daily Market Update – {today}", final_message, sender_email, recipient_emails, app_password)

if __name__ == "__main__":
    main()
