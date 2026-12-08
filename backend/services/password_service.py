
from pwdlib import PasswordHash


# Create a recommended password hasher using Argon2
password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Convert a plain password into a secure password hash."""
    return password_hasher.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Verify a plain password against its stored hash."""
    return password_hasher.verify(password, hashed_password)
