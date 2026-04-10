import pandas as pd
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import SpeciesRecord,Record,Specie
from pathlib import Path
from app import constants
def seed_species_record(csv_path: str):
    session: Session = SessionLocal()

    try:
        df = pd.read_csv(csv_path)
        class_columns = df.columns[3:]
        file_name=df.head(1)["Audiofilename"][0]
        record = session.query(Record).filter(Record.name == file_name).first()
        folder_from_class:str =Path(csv_path).name.split("_", 1)[0]
        for id_row, row in df.iterrows():
            for class_name in class_columns:
                if str(row[class_name]).strip().upper() == "POS":
                    specie = session.query(Specie).filter(Specie.dataset == folder_from_class,Specie.code==class_name).first()
                    species_record = SpeciesRecord(
                        start=float(row["Starttime"]),
                        end=float(row["Endtime"]),
                        length=float(row["Endtime"])-float(row["Starttime"]),
                        record_id=record.id,
                        specie_id=specie.id,
                    )
                    session.add(species_record)
        session.commit()
        print("Datos insertados correctamente")

    except Exception as e:
        session.rollback()
        print("Error:", e)

    finally:
        session.close()

def main():
    for record_file in constants.RECORD_FILES:
        print(record_file+"\n")
        seed_species_record(f"csv/{record_file}")

if __name__ == "__main__":
    for record_file in constants.RECORD_FILES:
        print(record_file+"\n")
        seed_species_record(f"csv/{record_file}")