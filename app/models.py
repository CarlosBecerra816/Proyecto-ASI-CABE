from sqlalchemy import Column, Integer, String,Float,ForeignKey,Boolean
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)

class Specie(Base):
    __tablename__ = "species"
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    code = Column(String, nullable=False)
    dataset = Column(String, nullable=False)
    file_name = Column(String, nullable=False)

    species_records = relationship("SpeciesRecord", back_populates="specie")
    experiment_by_specie_detail = relationship("ExperimentBySpecieDetail",back_populates="specie")


class Record(Base):
    __tablename__ = "records"
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    frequency = Column(Integer, nullable=False)
    q_class = Column(Integer, nullable=False)
    q_channel = Column(Integer, nullable=False)
    q_event = Column(Integer, nullable=False)
    q_positive_events = Column(Integer, nullable=False)
    length = Column(Float, nullable=False)

    species_records = relationship("SpeciesRecord", back_populates="record")


class SpeciesRecord(Base):
    __tablename__ = "species_records"
    
    id = Column(Integer, primary_key=True)
    start = Column(Float, nullable=False)
    end = Column(Float, nullable=False)
    length = Column(Float, nullable=False)
    record_id = Column(Integer, ForeignKey("records.id"), nullable=False)
    specie_id = Column(Integer, ForeignKey("species.id"), nullable=False)

    record = relationship("Record", back_populates="species_records")
    specie = relationship("Specie", back_populates="species_records")
    species_record_details = relationship("SpeciesRecordDetail",back_populates="species_record")


class SpeciesRecordDetail(Base):
    __tablename__ = "species_record_details"
    
    id = Column(Integer, primary_key=True)
    frequency = Column(Integer, nullable=False)
    path = Column(String, nullable=False)
    name = Column(String, nullable=False)
    species_record_id = Column(Integer, ForeignKey("species_records.id"), nullable=False)

    species_record = relationship("SpeciesRecord",back_populates="species_record_details")

class MachineLearningClassifier(Base):
    __tablename__ = "machine_learning_classifiers"
    
    id = Column(Integer, primary_key=True)
    code = Column(String, nullable=False,default=0)
    description = Column(String, nullable=False,default=False)
    experiment = relationship("Experiment",back_populates="machine_learning_classifier")

class Experiment(Base):
    __tablename__ = "experiments"

    id = Column(Integer, primary_key=True)
    machine_learning_classifier_id = Column(Integer, ForeignKey("machine_learning_classifiers.id"), nullable=False)
    frequency = Column(Integer, nullable=False,default=0)
    normalize = Column(Boolean, nullable=False,default=False)
    samples = Column(Integer, nullable=False,default=0)
    acurracy = Column(Float, nullable=False,default=0)
    machine_learning_classifier = relationship("MachineLearningClassifier",back_populates="experiment")
    experiment_by_specie_detail = relationship("ExperimentBySpecieDetail",back_populates="experiment")

class ExperimentBySpecieDetail(Base):
    __tablename__ = "experiment_by_specie_details"
    
    id = Column(Integer, primary_key=True)
    experiment_id = Column(Integer, ForeignKey("experiments.id"), nullable=False)
    specie_id = Column(Integer, ForeignKey("species.id"), nullable=False)
    acurracy = Column(Float, nullable=False)
    recall = Column(Float, nullable=False)
    f1_score = Column(Float, nullable=False)
    support = Column(Integer, nullable=False)

    specie = relationship("Specie", back_populates="experiment_by_specie_detail")
    experiment = relationship("Experiment",back_populates="experiment_by_specie_detail")