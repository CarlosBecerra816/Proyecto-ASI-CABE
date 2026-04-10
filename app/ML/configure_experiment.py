
import os
import glob
import pandas as pd
from pathlib import Path
from sqlalchemy.orm import Session
from app.database import SessionLocal
from . import train_all_same
from tqdm import tqdm
#Database
from app.database import SessionLocal
from app.models import Specie,SpeciesRecord,SpeciesRecordDetail,Experiment,ExperimentBySpecieDetail
from sqlalchemy import func
import random
from typing import Tuple

def try_audios(normal:bool,frequency:int,quantity:int)->Tuple[dict,list]:
    session = SessionLocal()
    stats = (
        session.query(
            SpeciesRecord.specie_id.label("specie_id"),
            func.avg(SpeciesRecord.length).label("avg_length"),
            func.stddev_pop(SpeciesRecord.length).label("std_length"),
        )
        .group_by(SpeciesRecord.specie_id)
        .subquery()
    )
    if(normal):
        query = (
            session.query(
                Specie.id,
                Specie.file_name,
                func.array_to_string(func.array_agg(SpeciesRecordDetail.path), ",").label("detail_ids"),
            )
            .join(SpeciesRecord, Specie.id == SpeciesRecord.specie_id)
            .join(stats, stats.c.specie_id == Specie.id)
            .join(
                SpeciesRecordDetail,
                SpeciesRecordDetail.species_record_id == SpeciesRecord.id
            )
            .filter(SpeciesRecordDetail.frequency == frequency)
            .filter(SpeciesRecord.length != 0)
            .filter(
                SpeciesRecord.length >= stats.c.avg_length - stats.c.std_length
            )
            .filter(
                SpeciesRecord.length <= stats.c.avg_length + stats.c.std_length
            )
            .group_by(Specie.id, Specie.file_name)
            .having(func.count(SpeciesRecord.specie_id) >= quantity)
        )
    else:
        query = (
            session.query(
                Specie.id,
                Specie.file_name,
                func.array_to_string(func.array_agg(SpeciesRecordDetail.path), ",").label("detail_ids"),
            )
            .join(SpeciesRecord, Specie.id == SpeciesRecord.specie_id)
            .join(stats, stats.c.specie_id == Specie.id)
            .join(
                SpeciesRecordDetail,
                SpeciesRecordDetail.species_record_id == SpeciesRecord.id
            )
            .filter(SpeciesRecordDetail.frequency == frequency)
            .filter(SpeciesRecord.length != 0)
            .group_by(Specie.id, Specie.file_name)
            .having(func.count(SpeciesRecord.specie_id) >= quantity)
        )
    results = query.all()
    session.close()
    data=[]
    data_specie=[]
    for result in results:
        arr = [Path(str(x)) for x in random.sample(result.detail_ids.split(","), quantity)]
        data.append(arr)
        data_specie.append(result.id)
    return train_all_same.run_experiment(data),data_specie

def saveDetail(structure:dict,index:str,foreign_id:int,session: Session,data_specie:list):
    for key,report in structure[index]["report"].items():
        if(str.isnumeric(key)):
            experiment_detail_rf = ExperimentBySpecieDetail(
                experiment_id=foreign_id,
                specie_id=data_specie[int(key)],
                acurracy=float(report['precision']),
                f1_score=report['f1-score'],
                recall=report['recall'],
                support=report['support'],
            )
            session.add(experiment_detail_rf)

def generate_all():
    
    session: Session = SessionLocal()
    try:
        normal=[True,False]
        frequency=[6000,8000,22050,24000,32000,44100,48000]
        quantity=[10,20,50,70,100]
        #normal=[True]
        #frequency=[6000]
        #quantity=[10]
        for q in tqdm(quantity,leave=False):
            for n_bool in normal:
                for fr in frequency:
                    results,data_specie=try_audios(n_bool,fr,q)
                    experiment_rf = Experiment(
                        machine_learning_classifier_id=1,
                        acurracy=results['rf']['accurracy'],
                        frequency=fr,
                        normalize=n_bool,
                        samples=q
                    )
                    session.add(experiment_rf)
                    experiment_svm = Experiment(
                        machine_learning_classifier_id=3,
                        acurracy=results['svm']['accurracy'],
                        frequency=fr,
                        normalize=n_bool,
                        samples=q
                    )
                    session.add(experiment_svm)
                    experiment_knn = Experiment(
                        machine_learning_classifier_id=2,
                        acurracy=results['knn']['accurracy'],
                        frequency=fr,
                        normalize=n_bool,
                        samples=q
                    )
                    session.add(experiment_knn)
                    session.flush()
                    saveDetail(results,"rf",experiment_rf.id,session,data_specie)
                    saveDetail(results,"knn",experiment_knn.id,session,data_specie)
                    saveDetail(results,"svm",experiment_svm.id,session,data_specie)
        session.commit()
    except Exception as e:
        session.rollback()
        print("Error:", e)
generate_all()                
