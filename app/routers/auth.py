from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.services.otp import create_otp, verify_otp, get_otp_data, delete_otp
from app.services.sms import send_otp_sms
from app.database import get_db
from app.models.user import User

from app.schemas.user import (
    RegisterRequest,
    LoginRequest,
    VerifyOTPRequest
)
from app.core.dependencies import (
    get_current_user
)

from app.core.security import create_access_token

from datetime import datetime, timedelta, timezone
import random


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)



@router.post("/register")
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):
    name = request.name
    phone = request.phone

    existing_user = db.query(User).filter(
        User.phone == phone
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Phone number already registered. Please login."
        )

    status, otp = create_otp(
        phone=phone,
        purpose="register",
        name=name
    )

    if status == "cooldown":
        raise HTTPException(
            status_code=429,
            detail="Please wait before requesting another OTP."
        )

    if status == "rate_limited":
        raise HTTPException(
            status_code=429,
            detail="Too many OTP requests. Please try again later."
        )

    send_otp_sms(
        phone=phone,
        otp=otp,
        purpose="register"
    )
    return {
        "message": "OTP sent successfully"
    }

@router.post("/register/verify")
def verify_registration_otp(
    request: VerifyOTPRequest,
    db: Session = Depends(get_db)
):
    phone = request.phone
    otp = request.otp

    data = get_otp_data(phone)

    if not data:
        raise HTTPException(
            status_code=400,
            detail="OTP not requested or OTP has expired."
        )

    if data.get("purpose") != "register":
        raise HTTPException(
            status_code=400,
            detail="Invalid OTP purpose."
        )

    result = verify_otp(phone, otp)

    if result == "not_found":
        raise HTTPException(
            status_code=400,
            detail="OTP not requested or OTP has expired."
        )

    if result == "invalid":
        raise HTTPException(
            status_code=400,
            detail="Invalid OTP."
        )

    if result == "too_many_attempts":
        raise HTTPException(
            status_code=429,
            detail="Too many incorrect attempts. Please request a new OTP."
        )

    # OTP is valid
    name = data.get("name")

    if not name:
        raise HTTPException(
            status_code=400,
            detail="Registration data not found."
        )

    existing_user = db.query(User).filter(
        User.phone == phone
    ).first()

    if existing_user:
        delete_otp(phone)

        raise HTTPException(
            status_code=400,
            detail="Phone number already registered."
        )

    new_user = User(
        name=name,
        phone=phone,
        role="FARMER"

    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    delete_otp(phone)

    access_token = create_access_token(
    phone,
    new_user.role
)

    return {
        "message": "Registration successful",
        "phone": phone,
        "access_token": access_token
    }

@router.post("/login")
def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):
    phone = request.phone

    user = db.query(User).filter(
        User.phone == phone
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Phone number not registered. Please register first."
        )

    status, otp = create_otp(
        phone=phone,
        purpose="login"
    )

    if status == "cooldown":
        raise HTTPException(
            status_code=429,
            detail="Please wait before requesting another OTP."
        )

    if status == "rate_limited":
        raise HTTPException(
            status_code=429,
            detail="Too many OTP requests. Please try again later."
        )

    send_otp_sms(
    phone=phone,
    otp=otp,
    purpose="login"
    )

    return {
        "message": "OTP sent successfully"
    }

@router.post("/login/verify")
def verify_login_otp(
    request: VerifyOTPRequest,
    db: Session = Depends(get_db)
):
    phone = request.phone
    otp = request.otp

    user = db.query(User).filter(
    User.phone == phone
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
        detail="User not found."
    )
    data = get_otp_data(phone)

    if not data:
        raise HTTPException(
            status_code=400,
            detail="OTP not requested or OTP has expired."
        )

    if data.get("purpose") != "login":
        raise HTTPException(
            status_code=400,
            detail="Invalid OTP purpose."
        )

    result = verify_otp(phone, otp)

    if result == "not_found":
        raise HTTPException(
            status_code=400,
            detail="OTP not requested or OTP has expired."
        )

    if result == "invalid":
        raise HTTPException(
            status_code=400,
            detail="Invalid OTP."
        )

    if result == "too_many_attempts":
        raise HTTPException(
            status_code=429,
            detail="Too many incorrect attempts. Please request a new OTP."
        )

    # OTP is valid
    delete_otp(phone)

    access_token = create_access_token(
    phone,
    user.role
)

    return {
        "message": "Login successful",
        "phone": phone,
        "access_token": access_token
    }


@router.get("/me")
def get_me(
    current_user: User = Depends(get_current_user)
):
    return {
        "message": "Authenticated user",
        "id": current_user.id,
        "name": current_user.name,
        "phone": current_user.phone,
        "role": current_user.role
    }

