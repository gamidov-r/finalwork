import os
from dotenv import load_dotenv
from pathlib import Path
from random import randrange

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

if eval(os.getenv("DEBUG")):
    from smsdebug import SmsAero, SmsAeroException
else:
    from smsaero import SmsAero, SmsAeroException

from smsaero import SmsAero, SmsAeroException


SMSAERO_MAIL = os.getenv("SMSAERO_MAIL")
SMSAERO_TOKEN = os.getenv("SMSAERO_TOKEN")

api = SmsAero(SMSAERO_MAIL, SMSAERO_TOKEN)


def send_sms(phone: int, message: str) -> dict:
    """Отправка смс"""
    try:
        # api = SmsAero(SMSAERO_MAIL, SMSAERO_TOKEN)
        return api.send_sms(phone, message)
    except SmsAeroException as e:
        return "Error: {e}".format(e)


def auth_code(phone):
    """ Функция генерации и отправки кода """
    code = randrange(1000,9999)
    try:
        # api = SmsAero(SMSAERO_MAIL, SMSAERO_TOKEN)
        return api.send_sms(phone, code)
    except SmsAeroException as e:
        return "Error: {e}".format(e)


def invite_code():
    """ Отправка инвайта с получением инвайт-кода из бд """
    pass


