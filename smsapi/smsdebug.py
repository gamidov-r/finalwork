from smsaero import SmsAero


class SmsAero(SmsAero):
    def __init__(self):
        super(SmsAero, self).__init__()

    def send_sms(self, number, message):
        return ""

class SmsAeroException(SmsAero):
    def __init__(self, message, error_code="SMS_ERROR"):
        super().__init__(message, error_code)

