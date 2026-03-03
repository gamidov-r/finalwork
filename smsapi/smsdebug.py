from time import time
from string import digits
from random import choices, randrange
from time import sleep

email = ""
token = ""


class SmsAero:
    """экземпляр имитации отправки смс сообщений"""

    email: str
    token: str

    def __init__(self, email: str, token: str):
        self.email = email
        self.token = token

    def __str__(self):
        return "Заглушка для сервиса SmsAero, используется для отладки"

    @staticmethod
    def send_sms(number, message):
        """Имитация отправки смс, id генерируется случайно, из 9и цифр"""
        id = int("".join(choices(digits, k=9)))
        # имитация задержки отправки смс на 1-2 сек (с точностью до 0.01 сек)
        sleep(randrange(10, 21) / 100)
        send_time = int(time())
        print(f"Номер: {number}, текст: {message}")
        return {
            "channel": "FREE SIGN",
            "cost": 14.19,
            "dateCreate": send_time,
            "dateSend": send_time,
            "extendStatus": "moderation",
            "from": "SMS Aero",
            "id": id,
            "message": message,
            "number": number,
            "status": 8,
            "text": message,
        }


class SmsAeroException(Exception):
    """Имитация исключения для SmsAero"""

    def __init__(self, message, error_code="SMS_ERROR"):
        self.error_code = error_code
        self.message = message
        super().__init__(f"{error_code}: {message}")

    def __str__(self):
        return "Заглушка для исключения SmsAero"
