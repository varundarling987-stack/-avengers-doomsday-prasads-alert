import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

import requests

MOVIE = "Avengers: Doomsday"
THEATRE = "Prasads Multiplex, Hyderabad"
DATE = "17 December 2026"
BOOKING_URL = "https://in.bookmyshow.com/cinemas/HYD/prasads-multiplex-hyderabad/buytickets/PRHN/20261217"

def send_telegram(message):
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        print("Telegram not configured; skipping.")
        return False
    response = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": message, "disable_web_page_preview": False},
        timeout=20,
    )
    response.raise_for_status()
    print("Telegram reminder sent.")
    return True

def send_whatsapp(movie, theatre, date):
    token = os.getenv("WA_ACCESS_TOKEN", "").strip()
    phone_number_id = os.getenv("WA_PHONE_NUMBER_ID", "").strip()
    recipient = os.getenv("WA_TO", "").strip()
    template_name = os.getenv("WA_TEMPLATE_NAME", "movie_ticket_alert").strip()
    language = os.getenv("WA_LANGUAGE", "en_US").strip()
    graph_version = os.getenv("WA_GRAPH_VERSION", "v27.0").strip()

    if not all([token, phone_number_id, recipient]):
        print("WhatsApp not configured; skipping.")
        return False

    url = f"https://graph.facebook.com/{graph_version}/{phone_number_id}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "to": recipient,
        "type": "template",
        "template": {
            "name": template_name,
            "language": {"code": language},
            "components": [{
                "type": "body",
                "parameters": [
                    {"type": "text", "text": movie},
                    {"type": "text", "text": theatre},
                    {"type": "text", "text": date},
                    {"type": "text", "text": BOOKING_URL},
                ],
            }],
        },
    }
    response = requests.post(
        url, json=payload,
        headers={"Authorization": f"Bearer {token}"},
        timeout=20,
    )
    response.raise_for_status()
    print("WhatsApp reminder sent.")
    return True

def main():
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    message = (
        "⏰ BOOKING CHECK REMINDER\n"
        f"🎬 {MOVIE}\n"
        f"📍 {THEATRE}\n"
        f"📅 {DATE}\n"
        "💺 Check for any available seats. Availability is not verified by this reminder.\n"
        f"🎟️ Open BookMyShow: {BOOKING_URL}\n"
        f"🕒 Reminder time: {now.strftime('%d-%m-%Y %I:%M %p')} IST\n"
        "Please check the show and seat availability manually before booking."
    )

    sent = 0
    errors = []
    try:
        if send_telegram(message):
            sent += 1
    except Exception as exc:
        errors.append(f"Telegram: {exc}")

    try:
        if send_whatsapp(MOVIE, THEATRE, DATE):
            sent += 1
    except Exception as exc:
        errors.append(f"WhatsApp: {exc}")

    if errors:
        raise RuntimeError("; ".join(errors))
    if sent == 0:
        raise RuntimeError(
            "No notification channel is configured. Add Telegram and/or WhatsApp "
            "credentials in GitHub Actions secrets."
        )
    print(f"Reminder delivered through {sent} channel(s).")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
