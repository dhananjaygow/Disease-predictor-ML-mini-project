from itsdangerous import URLSafeTimedSerializer
from flask import current_app


def _serializer():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'])


def generate_reset_token(email: str) -> str:
    return _serializer().dumps(email, salt='password-reset')


def verify_reset_token(token: str, max_age: int = 3600):
    try:
        email = _serializer().loads(token, salt='password-reset', max_age=max_age)
        return email
    except Exception:
        return None
