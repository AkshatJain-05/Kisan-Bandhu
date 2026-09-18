import logging

logger = logging.getLogger(__name__)


def send_otp_sms(phone: str, otp: str, purpose: str):
    print(f"[DEV SMS] OTP for {phone} ({purpose}): {otp}")
    return True