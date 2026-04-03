"""JWT encode/decode using project secret."""

import datetime as dt

import jwt
from django.conf import settings


def encode_access_token(user_id: int, role: str) -> str:
    now = dt.datetime.utcnow()
    exp = now + dt.timedelta(minutes=settings.JWT_ACCESS_MINUTES)
    payload = {
        "user_id": user_id,
        "role": role,
        "iat": now,
        "exp": exp,
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
