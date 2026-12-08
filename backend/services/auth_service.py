
from sqlalchemy.orm import Session

from database.repositories.user_repository import get_user_by_email
from backend.services.password_service import verify_password
from backend.services.token_service import create_access_token


def authenticate_user(
    db: Session,
    email: str,
    password: str
):
    # Normalize email
    email = email.strip().lower()

    # Find user
    user = get_user_by_email(db, email)

    # Verify credentials
    if not user or not verify_password(
        password,
        user.password_hash
    ):
        return None

    # Generate JWT token
    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
