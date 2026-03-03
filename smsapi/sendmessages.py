import os
from dotenv import load_dotenv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

# импорт заглушки в случае отладки
if eval(os.getenv("DEBUG")):
    from smsapi.smsdebug import SmsAero, SmsAeroException
else:
    from smsaero import SmsAero, SmsAeroException


SMSAERO_MAIL = os.getenv("SMSAERO_MAIL")
SMSAERO_TOKEN = os.getenv("SMSAERO_TOKEN")

api = SmsAero(SMSAERO_MAIL, SMSAERO_TOKEN)


def send_sms(phone: int, message: str) -> dict:
    """Отправка смс"""
    try:
        return api.send_sms(phone, message)
    except SmsAeroException as e:
        return {"Error": e}
