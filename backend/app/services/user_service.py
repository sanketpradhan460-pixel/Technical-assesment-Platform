
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models import User
from app.schemas.user import UserCreate
from app.core.security import hash_password,verify_password


def register_user(
    db: Session,
    user_data: UserCreate
) -> User:

    normalized_email = str(user_data.email).strip().lower()


    existing_user = db.scalar(
        select(User).where(
            User.email == normalized_email
        )
    )

    if existing_user:
        raise ValueError("Email already registered")


    hashed_password = hash_password(user_data.password)

    new_user = User(
        full_name=user_data.full_name.strip(),
        email=normalized_email,
        hashed_password=hashed_password,
        role="student",
        is_active=True,
        is_verified=False
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()
        raise ValueError("Email already registered")

    except Exception:
        db.rollback()
        raise

    return new_user



def authenticate_user(
    db: Session,
    email: str,
    password: str
) -> User | None:

    normalized_email = email.strip().lower()

    user = db.scalar(
        select(User).where(
            User.email == normalized_email
        )
    )

    if user is None:
        return None

    if not verify_password(
        password,
        user.hashed_password
    ):
        return None

    return user
