import pandas as pd
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import MachineLearningClassifier

def seed_ml_classifiers():

    session: Session = SessionLocal()
    machine_learning_methods={
        "1":{
            "code":"01","description":"RandomForests"
        },
        "2":{
            "code":"02","description":"KNN"
        },
        "3":{
            "code":"03","description":"Support Vector Machine"
        }
    }
    try:
        for machine_learning_method in enumerate(machine_learning_methods):
            new_machine_learning_method = MachineLearningClassifier(
                code=machine_learning_method[0],
                description=machine_learning_method[1]
            )
            session.add(new_machine_learning_method)

        session.commit()
        print("Datos insertados correctamente")

    except Exception as e:
        session.rollback()
        print("Error:", e)

    finally:
        session.close()

def main():
    seed_ml_classifiers()
if __name__ == "__main__":
    seed_ml_classifiers()