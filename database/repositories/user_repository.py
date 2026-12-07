
from sqlalchemy.orm import Session
from database.models import User


def create_user(
    db: Session,
    name: str,
    email: str,
    password_hash: str,
    role: str = "photographer"
):
    user = User(
        name=name,
        email=email,
        password_hash=password_hash,
        role=role
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()


def get_all_users(db: Session):
    return db.query(User).all()


def update_user(db: Session, user_id: int, **updates):
    user = get_user_by_id(db, user_id)

    if not user:
        return None

    allowed_fields = {"name", "email", "password_hash", "role"}

    for field, value in updates.items():
        if field in allowed_fields:
            setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return user


def delete_user(db: Session, user_id: int):
    user = get_user_by_id(db, user_id)

    if not user:
        return False

    db.delete(user)
    db.commit()

    return True
