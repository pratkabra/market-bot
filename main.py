import investpyLite as investpy
import smtplib
from email.message import EmailMessage
from datetime import date, datetime
import os

def get_market_data():
    assets = [
        ("S&P 500", "s&p 500", "index", "united states"),
        ("DAX", "dax", "index", "germany"),
        ("Dow Jones", "dow jones", "index", "united states"),
        ("NASDAQ", "nasdaq", "index", "united states"),
        ("Russell 2000", "russell 2000", "index", "united states"),
        ("FTSE 100", "ftse 100", "index", "united kingdom"),
        ("Nikkei 225", "nikkei 225", "index", "japan"),
        ("Hang Seng", "hang seng", "index", "hong kong"),
        ("Karachi 100", "kse 100", "index", "pakistan"),
        ("Gold", "gold", "commodity", None),
        ("Silver", "silver", "commodity", None),
        ("Brent Oil", "brent oil", "commodity", None),
        ("Crude Oil WTI", "crude oil wti", "commodity", None),
        ("Natural Gas", "natural gas", "commodity", None),
        ("BTC/USD", "btc/usd", "currency", None),
        ("USD/INR", "usd/inr", "currency", None),
        ("GBP/INR", "gbp/inr", "currency", None),
        ("CNY/INR", "cny/inr", "currency", None),
        ("US Dollar Index", "us dollar index", "index", "united states"),
        ("US 10Y", "us 10y", "bond", "united states"),
        ("India 10Y", "india 10y", "bond", "india"),
        ("Japan 10Y", "japan 10y", "bond", "japan"),
        ("India VIX", "india vix", "index", "india"),
        ("S&P VIX", "volatility s&p 500", "index", "united states")
    ]

    lines = []
    for label, name, type_, country in assets:
        try:
            if type_ == "index":
                data = investpy.indices.get_index_information(name, country)
            elif type_ == "commodity":
                data = investpy.commodities.get_commodity_information(name)
            elif type_ == "currency":
                data = investpy.currency_crosses.get_currency_cross_information(name)
            elif type_ == "bond":
                data = investpy.bonds.get_bond_information(name, country)
            else:
                continue

            last = float(data["last"])
            prev_close = float(data["previous_close"])
            change_pct = ((last - prev_close) / prev_close) * 100
            lines.append(f"{label}: {last:.2f} ({change_pct:+.2f}%)")

        except Exception:
            lines.append(f"{label}: ⚠️ Data not available")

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
• [Add your own sources or API integration later]

– Your AI Bot
"""

    sender_email = os.environ["SENDER_EMAIL"]
    recipient_emails = os.environ["RECIPIENT_EMAIL"].split(",")
    app_password = os.environ["APP_PASSWORD"]

    send_email(f"Daily Market Update – {today}", final_message, sender_email, recipient_emails, app_password)

if __name__ == "__main__":
    main()
