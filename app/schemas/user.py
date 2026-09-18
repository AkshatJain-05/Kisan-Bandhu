from pydantic import BaseModel, field_validator


class RegisterRequest(BaseModel):
    name: str
    phone: str

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        if not value.startswith("+91"):
            raise ValueError("Phone number must start with +91")

        number = value[3:]

        if len(number) != 10:
            raise ValueError(
                "Phone number must contain exactly 10 digits after +91"
            )

        if not number.isdigit():
            raise ValueError("Phone number must contain only digits")

        return value


class LoginRequest(BaseModel):
    phone: str

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        if not value.startswith("+91"):
            raise ValueError("Phone number must start with +91")

        number = value[3:]

        if len(number) != 10:
            raise ValueError(
                "Phone number must contain exactly 10 digits after +91"
            )

        if not number.isdigit():
            raise ValueError("Phone number must contain only digits")

        return value


class VerifyOTPRequest(BaseModel):
    phone: str
    otp: str

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        if not value.startswith("+91"):
            raise ValueError("Phone number must start with +91")

        number = value[3:]

        if len(number) != 10:
            raise ValueError(
                "Phone number must contain exactly 10 digits after +91"
            )

        if not number.isdigit():
            raise ValueError("Phone number must contain only digits")

        return value