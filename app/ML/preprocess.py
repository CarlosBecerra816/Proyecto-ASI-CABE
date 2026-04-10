
import os
import glob
import pandas as pd
from pathlib import Path
from . import utils,audio_utils
from tqdm import tqdm
#Database
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Record,Specie,SpeciesRecord,SpeciesRecordDetail
from sqlalchemy import select, distinct

file_name="preprocesamiento_v2.py"
record_files="wav"
save_files_direction="Generaciones\\Preprocesamiento"
save_samples_direction="Generaciones\\Cortes"

def resample_audio():
        session: Session = SessionLocal()
        distinct_frecuencies = session.execute(select(distinct(Record.frequency))).all()
        session.close()
        frequencies_list = [row[0] for row in distinct_frecuencies]
        for frequency in frequencies_list:
            print(f'Trabajando en frecuencia {frequency}')
            frequency_folder=os.path.join(save_files_direction,str(frequency)+"Hz")
            os.makedirs(frequency_folder, exist_ok=True)
            wav_files = [f for f in glob.glob(f"{record_files}\\*.wav")]
            for wav_file in wav_files:
                #file_name=Path(file).name+"\n"
                utils.copiar_archivo(wav_file,frequency_folder)
            copied_wav_files = [f for f in glob.glob(f"{frequency_folder}\\*.wav")]
            #Ajustamos
            print('Ajustamos los audios a nuevas frecuencias...')
            for wav_copied_file in tqdm(copied_wav_files, desc="Procesando"):
                audio_utils.resamplear_y_guardar(wav_copied_file,frequency)
                audio_utils.convert_channels_if_needed(wav_copied_file,1)
        #Cortamos

def cut_audios():
    session = SessionLocal()
    distinct_frecuencies = session.execute(select(distinct(Record.frequency))).all()
    stmt = (
        select(SpeciesRecord.id,Record.name,SpeciesRecord.start,SpeciesRecord.end,Specie.file_name)
        .join(SpeciesRecord, SpeciesRecord.record_id == Record.id)
        .join(Specie, Specie.id == SpeciesRecord.specie_id)
        .order_by(Record.name)
    )
    results = session.execute(stmt)
    session.close()

    frequencies_list = [row[0] for row in distinct_frecuencies]
    start_end_arr=[]
    filename=""
    session = SessionLocal()
    try:
        for result in results:
            if(filename!=result.name):
                if(len(start_end_arr)!=0):
                    for frequency in frequencies_list:
                        file_place=os.path.join(save_files_direction,str(frequency)+"Hz",filename)
                        save_place=os.path.join(save_samples_direction,str(frequency)+"Hz")
                        os.makedirs(save_place, exist_ok=True)
                        audio_list=audio_utils.cutAudios(file_place,start_end_arr,save_place)
                        for audio in audio_list:
                            species_record_detail = SpeciesRecordDetail(
                                frequency=frequency,
                                path=audio[0],
                                name=Path(audio[0]).name,
                                species_record_id=audio[1],
                            )
                            session.add(species_record_detail)
                filename=result.name
                print(filename)
                start_end_arr=[]
                start_end_arr.append([result.start,result.end,result.id,result.file_name])
            else:
                start_end_arr.append([result.start,result.end,result.id,result.file_name])
        if(len(start_end_arr)!=0):
            for frequency in frequencies_list:
                file_place=os.path.join(save_files_direction,str(frequency)+"Hz",filename)
                save_place=os.path.join(save_samples_direction,str(frequency)+"Hz")
                os.makedirs(save_place, exist_ok=True)
                audio_list=audio_utils.cutAudios(file_place,start_end_arr,save_place)
                for audio in audio_list:
                    species_record_detail = SpeciesRecordDetail(
                        frequency=frequency,
                        path=audio[0],
                        name=Path(audio[0]).name,
                        species_record_id=audio[1],
                    )
                    session.add(species_record_detail)
        filename=result.name
        start_end_arr=[]
        session.commit()
    except Exception as e:
        session.rollback()
        print("Error:", e)
    finally:
        session.close()


resample_audio()
cut_audios()