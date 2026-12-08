
from sqlalchemy.orm import Session
from backend.services.password_service import hash_password

from database.repositories.user_repository import (
    create_user as repo_create_user,
    get_user_by_id as repo_get_user_by_id,
    get_user_by_email as repo_get_user_by_email,
    get_all_users as repo_get_all_users,
    update_user as repo_update_user,
    delete_user as repo_delete_user
)


def create_user(
    db: Session,
    name: str,
    email: str,
    password_hash: str,
    role: str = "photographer"
):
    # Normalize email
    email = email.strip().lower()

    # Check whether email already exists
    existing_user = repo_get_user_by_email(db, email)

    if existing_user:
        raise ValueError("Email is already registered.")

    # Create user through repository
    return repo_create_user(
        db=db,
        name=name,
        email=email,
        password_hash=password_hash,
        role=role
    )

def register_user(
    db: Session,
    name: str,
    email: str,
    password: str
):
    password_hash = hash_password(password)

    return create_user(
        db=db,
        name=name,
        email=email,
        password_hash=password_hash,
        role="photographer"
    )

def get_user(db: Session, user_id: int):
    return repo_get_user_by_id(db, user_id)


def get_user_by_email(db: Session, email: str):
    email = email.strip().lower()
    return repo_get_user_by_email(db, email)


def get_all_users(db: Session):
    return repo_get_all_users(db)


def update_user(db: Session, user_id: int, **updates):
    user = repo_get_user_by_id(db, user_id)

    if not user:
        return None

    if "email" in updates:
        new_email = updates["email"].strip().lower()

        existing_user = repo_get_user_by_email(db, new_email)

        if existing_user and existing_user.id != user_id:
            raise ValueError("Email is already registered.")

        updates["email"] = new_email

    return repo_update_user(db, user_id, **updates)


def delete_user(db: Session, user_id: int):
    return repo_delete_user(db, user_id)
