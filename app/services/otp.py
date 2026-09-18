import secrets
import hmac
import hashlib
import os

from dotenv import load_dotenv
from app.services.redis_client import redis_client

load_dotenv()

OTP_EXPIRY_SECONDS = 5 * 60
MAX_OTP_ATTEMPTS = 5

OTP_RESEND_COOLDOWN_SECONDS = 60
MAX_OTP_REQUESTS_PER_HOUR = 5
OTP_REQUEST_WINDOW_SECONDS = 60 * 60

def can_request_otp(phone: str):
    cooldown_key = f"otp:cooldown:{phone}"
    request_key = f"otp:requests:{phone}"

    # Check resend cooldown
    if redis_client.exists(cooldown_key):
        return "cooldown"

    # Check hourly request limit
    request_count = redis_client.get(request_key)

    if request_count is not None:
        if int(request_count) >= MAX_OTP_REQUESTS_PER_HOUR:
            return "rate_limited"

    return "allowed"


def record_otp_request(phone: str):
    cooldown_key = f"otp:cooldown:{phone}"
    request_key = f"otp:requests:{phone}"

    # Start/update 60-second resend cooldown
    redis_client.set(
        cooldown_key,
        "1",
        ex=OTP_RESEND_COOLDOWN_SECONDS
    )

    # Count OTP requests
    request_count = redis_client.incr(request_key)

    # Give the request counter a 1-hour lifetime
    if request_count == 1:
        redis_client.expire(
            request_key,
            OTP_REQUEST_WINDOW_SECONDS
        )


def generate_otp():
    return str(secrets.randbelow(900000) + 100000)


def hash_otp(otp: str):
    secret = os.getenv("SECRET_KEY")

    return hmac.new(
        secret.encode(),
        otp.encode(),
        hashlib.sha256
    ).hexdigest()

def create_otp(phone: str, purpose: str, name: str | None = None):
    status = can_request_otp(phone)

    if status != "allowed":
        return status, None

    otp = generate_otp()

    store_otp(
        phone=phone,
        otp=otp,
        purpose=purpose,
        name=name
    )

    record_otp_request(phone)

    return "created", otp

def store_otp(phone: str, otp: str, purpose: str, name: str | None = None):
    key = f"otp:{phone}"

    data = {
        "otp": hash_otp(otp),
        "purpose": purpose,
        "attempts": "0"
    }

    if name is not None:
        data["name"] = name

    redis_client.hset(key, mapping=data)
    redis_client.expire(key, OTP_EXPIRY_SECONDS)


def get_otp_data(phone: str):
    key = f"otp:{phone}"

    data = redis_client.hgetall(key)

    if not data:
        return None

    return data


def delete_otp(phone: str):
    redis_client.delete(f"otp:{phone}")


def verify_otp(phone: str, submitted_otp: str):
    data = get_otp_data(phone)

    if not data:
        return "not_found"

    attempts = int(data.get("attempts", 0))

    if attempts >= MAX_OTP_ATTEMPTS:
        delete_otp(phone)
        return "too_many_attempts"

    submitted_hash = hash_otp(submitted_otp)

    if not hmac.compare_digest(
        submitted_hash,
        data["otp"]
    ):
        attempts += 1

        if attempts >= MAX_OTP_ATTEMPTS:
            delete_otp(phone)
            return "too_many_attempts"

        redis_client.hincrby(
            f"otp:{phone}",
            "attempts",
            1
        )

        return "invalid"

    return "valid"