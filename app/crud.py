from sqlalchemy.orm import Session
from .database import SessionLocal
from .models import User


def get_users():
    session: Session = SessionLocal()

    users = session.query(User).all()

    session.close()

    return users


def get_user_by_email(email: str):
    session: Session = SessionLocal()

    user = session.query(User).filter(User.email == email).first()

    session.close()

    return user


if __name__ == "__main__":
    users = get_users()

    for u in users:
        print(u.id, u.name, u.email)