import yfinance as yf
import smtplib
from email.message import EmailMessage
from datetime import date


def get_market_data():
    tickers = {
        "S&P 500": "^GSPC",
        "DAX": "^GDAXI",
        "Gold": "GC=F"
    }
    lines = []
    for name, symbol in tickers.items():
        data = yf.Ticker(symbol).history(period="1d")
        price = data['Close'].iloc[-1]
        lines.append(f"{name}: {price:.2f}")
    return "\n".join(lines)


def send_email(subject, body, sender, recipient, app_password):
    msg = EmailMessage()
    msg.set_content(body)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender, app_password)
        smtp.send_message(msg)


def main(request):
    today = date.today().strftime("%B %d, %Y")
    market_data = get_market_data()

    final_message = f"""📈 Market Wrap – {today} 📉

{market_data}

📰 Overnight News:
• [You can add headlines or summaries here later]

– Your AI Bot
"""

    # Replace below with your real details
    sender_email = "prateekk056@gmail.com"
    recipient_email = "prateekk056@gmail.com"
    app_password = "imhxqlhjitgdjrnm"  # Use App Password from Google

    send_email(f"Daily Market Update – {today}", final_message,
               sender_email, recipient_email, app_password)
    return "Email sent"
