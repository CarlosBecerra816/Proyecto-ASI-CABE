import numpy as np
import librosa
from scipy.stats import skew
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import classification_report, accuracy_score
from xgboost import XGBClassifier
from sklearn.neighbors import KNeighborsClassifier
from . import utils

file_name='train.py'

# Configuración
N_MFCC = 20
N_FFT = 512
HOP_LENGTH = 128
SR = 22050


def extract_statistics(matrix):
    prom = np.mean(matrix, axis=1)
    std = np.std(matrix, axis=1)
    median = np.median(matrix, axis=1)
    min_val = np.min(matrix, axis=1)
    max_val = np.max(matrix, axis=1)
    range_val = max_val - min_val
    p25 = np.percentile(matrix, 25, axis=1)
    p75 = np.percentile(matrix, 75, axis=1)
    skewness = skew(matrix, axis=1)

    return np.concatenate([prom, std, median,min_val, max_val,range_val,p25, p75,skewness])


def extract_features(audio_path):
    try:
        y, sr = librosa.load(audio_path, sr=None)

        if librosa.get_duration(y=y, sr=sr) < 0.5:
            y = np.tile(y, 10)
        y = librosa.util.normalize(y)
        # MFCC
        mfcc = librosa.feature.mfcc(y=y,sr=sr,n_mfcc=N_MFCC,n_fft=N_FFT,hop_length=HOP_LENGTH)
        
        centroid = librosa.feature.spectral_centroid(y=y, sr=sr, n_fft=N_FFT, hop_length=HOP_LENGTH)

        bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr, n_fft=N_FFT, hop_length=HOP_LENGTH)

        rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr, n_fft=N_FFT, hop_length=HOP_LENGTH)

        zcr = librosa.feature.zero_crossing_rate(y, hop_length=HOP_LENGTH)

        rms = librosa.feature.rms(y=y, frame_length=N_FFT, hop_length=HOP_LENGTH)

        chroma = librosa.feature.chroma_stft(y=y, sr=sr, n_fft=N_FFT, hop_length=HOP_LENGTH)

        # Extraer estadísticas de cada una
        features = np.concatenate([
            extract_statistics(mfcc),
            #extract_statistics(delta),
            #extract_statistics(delta2),
            extract_statistics(centroid),
            extract_statistics(bandwidth),
            extract_statistics(rolloff),
            extract_statistics(zcr),
            extract_statistics(rms),
            #extract_statistics(contrast),
            extract_statistics(chroma)
        ])

        features = np.nan_to_num(
            features,
            nan=0.0,
            posinf=0.0,
            neginf=0.0
        )

        return features

    except Exception as e:
        print("Error procesando:", audio_path)
        utils.prinControlatedError(file_name, 'extract_features', str(e), audio_path)
        return None


def build_dataset(audio_classes):
    X = []
    y = []

    for label, class_audios in enumerate(audio_classes):
        for audio_path in class_audios:
            features = extract_features(audio_path)

            if features is not None:
                X.append(features)
                y.append(label)

    return np.array(X), np.array(y)


def split_dataset(X, y):
    return train_test_split(X,y,test_size=0.2,stratify=y,random_state=27)

def train_random_forest(X_train, X_val, y_train, y_val):
    model = RandomForestClassifier(
        n_estimators=400,
        max_depth=None,
        random_state=27,
        n_jobs=-1
    )

    model.fit(X_train, y_train)
    preds = model.predict(X_val)
    return model,accuracy_score(y_val, preds),classification_report(y_val, preds,zero_division=0,output_dict=True)

def train_xgboost(X_train, X_val, y_train, y_val):

    model = XGBClassifier(
        n_estimators=500,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.9,
        colsample_bytree=0.9,
        objective="multi:softmax",
        eval_metric="mlogloss",
        num_class=len(np.unique(y_train)),
        tree_method="hist",
        random_state=27
    )
    model.fit(X_train, y_train)

    preds = model.predict(X_val)

    return model,accuracy_score(y_val, preds),classification_report(y_val, preds,zero_division=0,output_dict=True)

def train_knn(X_train, X_val, y_train, y_val):
    model = KNeighborsClassifier(
        n_neighbors=3,
        n_jobs=-1
    )

    model.fit(X_train, y_train)
    preds = model.predict(X_val)

    return model,accuracy_score(y_val, preds),classification_report(y_val, preds, zero_division=0,output_dict=True)

def train_svm(X_train, X_val, y_train, y_val):

    model = SVC(
        kernel="rbf",
        C=10,
        gamma="scale",
        probability=True,
        random_state=27
    )

    model.fit(X_train, y_train)

    preds = model.predict(X_val)

    return model,accuracy_score(y_val, preds),classification_report(y_val, preds,zero_division=0,output_dict=True)

def run_experiment(audio_classes)->dict:
    print("Extrayendo features...")
    X, y = build_dataset(audio_classes)
    print("Número de clases:", len(np.unique(y)))

    print("Dividiendo dataset 80/20...")
    X_train, X_val, y_train, y_val = split_dataset(X, y)
    print("Entrenando modelos...")

    rf_model,rf_acurray,rf_report = train_random_forest(X_train, X_val, y_train, y_val)
    #xgb_model,xgb_acurray,xgb_report = train_xgboost(X_train, X_val, y_train, y_val)
    svm_model,svm_acurray,svm_report = train_svm(X_train, X_val, y_train, y_val,)
    knn_model,knn_acurray,knn_report = train_knn(X_train, X_val, y_train, y_val,)

    results={
        "rf":{
            "accurracy":rf_acurray,
            "report":rf_report
        },
        #"xgb":{
        #    "accurracy":xgb_acurray,
        #    "report":xgb_report
        #},
        "svm":{
            "accurracy":svm_acurray,
            "report":svm_report
        },
        "knn":{
            "accurracy":knn_acurray,
            "report":knn_report
        },
    }

    return results