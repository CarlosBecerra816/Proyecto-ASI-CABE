import pandas as pd
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Specie

def seed_users(csv_path: str):
    df = pd.read_csv(csv_path)

    session: Session = SessionLocal()

    try:
        for _, row in df.iterrows():
            user = Specie(
                name=row['class_name'],
                code=row['class_code'],
                dataset=row['dataset'],
                file_name=row['class_name'].lower().replace(" ", "_").replace("-", "_")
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
    seed_users("csv/DCASE2022_task5_Training_set_classes.csv")
    
if __name__ == "__main__":
    seed_users("csv/DCASE2022_task5_Training_set_classes.csv")