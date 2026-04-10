import pandas as pd
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import User

def seed_users(csv_path: str):
    df = pd.read_csv(csv_path)

    session: Session = SessionLocal()

    try:
        for _, row in df.iterrows():
            user = User(
                name=row["name"],
                email=row["email"]
            )
            session.add(user)

        session.commit()
        print("Datos insertados correctamente")

    except Exception as e:
        session.rollback()
        print("Error:", e)

    finally:
        session.close()

def main():
    seed_users("csv/users.csv")
if __name__ == "__main__":
    seed_users("csv/users.csv")