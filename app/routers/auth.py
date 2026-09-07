from fastapi import APIRouter, HTTPException, Depends
from app.schemas.user import SendOTPRequest, VerifyOTPRequest
from app.core.dependencies import get_current_user
from datetime import datetime, timedelta, timezone
from app.core.security import create_access_token
import random

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

# Temporary OTP storage for prototype
otp_store = {}


@router.post("/send-otp")
def send_otp(request: SendOTPRequest):

    phone = request.phone

    # Generate 6-digit OTP
    otp = str(random.randint(100000, 999999))

    # OTP expires after 5 minutes
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=5)

    # Store OTP and expiry time
    otp_store[phone] = {
    "otp": otp,
    "expires_at": expires_at
    }
    # Prototype: print OTP in terminal
    print(f"OTP for {phone}: {otp}")

    return {
        "message": "OTP sent successfully"
    }


@router.post("/verify-otp")
def verify_otp(request: VerifyOTPRequest):

    phone = request.phone
    otp = request.otp

    # Check whether OTP exists
    if phone not in otp_store:
        raise HTTPException(
            status_code=400,
            detail="OTP not requested"
        )

    stored_otp_data = otp_store[phone]

    # Check if OTP has expired
    if datetime.now(timezone.utc) > stored_otp_data["expires_at"]:
        del otp_store[phone]

        raise HTTPException(
            status_code=400,
            detail="OTP has expired"
        )

    # Check OTP
    if stored_otp_data["otp"] != otp:
        raise HTTPException(
            status_code=400,
            detail="Invalid OTP"
        )

    # OTP is correct, remove it
    del otp_store[phone]

    access_token=create_access_token(phone)

    return {
    "message": "Login successful",
    "phone": phone,
    "access_token": access_token
}


@router.get("/me")
def get_me(current_user: str = Depends(get_current_user)):

    return {
        "message": "Authenticated user",
        "phone": current_user
    }