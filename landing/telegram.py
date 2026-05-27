import logging
import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def notify_new_lead(lead) -> None:
    """
    Send a Telegram message to TELEGRAM_LEADS_CHAT_ID when a new lead is created.
    Silently logs and returns on any error so it never breaks the user-facing response.
    """
    token = getattr(settings, 'TELEGRAM_BOT_TOKEN', '')
    chat_id = getattr(settings, 'TELEGRAM_LEADS_CHAT_ID', '')

    if not token or not chat_id:
        logger.warning("Telegram lead notification skipped: BOT_TOKEN or LEADS_CHAT_ID not configured.")
        return

    category_name = lead.category_interest.title if lead.category_interest else "—"
    phone = str(lead.phone_number)

    text = (
        "📥 <b>Yangi so'rov!</b>\n\n"
        f"👤 <b>Ism:</b> {lead.name}\n"
        f"📞 <b>Telefon:</b> <a href='tel:{phone}'>{phone}</a>\n"
        f"🏗 <b>Mahsulot:</b> {category_name}\n"
        f"🕐 <b>Vaqt:</b> {lead.created_at.strftime('%d.%m.%Y %H:%M')}"
    )

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }

    try:
        response = requests.post(url, json=payload, timeout=5)
        response.raise_for_status()
    except requests.RequestException as e:
        logger.error("Failed to send Telegram lead notification: %s", e)
