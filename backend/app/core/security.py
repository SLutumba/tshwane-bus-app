from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password[:72])  # Limit password length to 72 characters for bcrypt

def verify_password(plain_password: str, hased_password: str):
    return pwd_context.verify(plain_password[:72], hased_password)