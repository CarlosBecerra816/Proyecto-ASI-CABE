import pandas as pd
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Record
import glob
import soundfile as sf
from pathlib import Path

def getAudioData(filepath:str):
    info = sf.info(filepath)
    samplerate = info.samplerate   
    channels = info.channels       
    frames = info.frames           
    duration = frames / samplerate 
    return samplerate,channels,frames,duration

def seed_records(audios_path: str):
    wav_files = [f for f in glob.glob(f"{audios_path}\\*.wav")]

    session: Session = SessionLocal()

    try:
        for wav_file in wav_files:
            samplerate,channels,frames,duration=getAudioData(wav_file)
            record = Record(
                name=Path(wav_file).name,
                frequency=samplerate,
                q_class=0,
                q_channel=channels,
                q_event=0,
                q_positive_events=0,
                length=duration,
            )
            session.add(record)

        session.commit()
        print("Datos insertados correctamente")

    except Exception as e:
        session.rollback()
        print("Error:", e)

    finally:
        session.close()

def main():
    seed_records("./wav")
if __name__ == "__main__":
    seed_records("./wav")