import soundfile as sf
from . import utils
import os
import wave
import numpy as np
import librosa
import shutil
file_name='audio_utils.py'

def cutAudios(audio_name:str, cut_times:list[list[any]],save_place:str)->list:
    function_name="cutAudio"
    params=[audio_name,cut_times,file_name]
    origi=file_name
    result=[]
    try:
        if not os.path.exists(audio_name):
            print(f"No se encontró: {audio_name}")
            utils.guardar_en_log("Audio no procesado "+audio_name)
        signal, fs = sf.read(audio_name)
        for i,sublista in enumerate(cut_times):
            start_sample = int(sublista[0] * fs)
            end_sample = int(sublista[1] * fs)
            id = int(sublista[2])
            name = str(sublista[3])
            clip = signal[start_sample:end_sample]
            origi = os.path.join(save_place,(f"{name}_{id}.wav"))
            result.append([origi,id])
            sf.write(origi, clip, fs)
        return result
    except Exception as e:
        utils.prinControlatedError(file_name,function_name,e,params)
        return []

def addPadding(filepath:str, target_duration:float, output_path=None):
    with wave.open(filepath, 'rb') as wf:
        params = wf.getparams()
        framerate = wf.getframerate()
        nframes = wf.getnframes()
        sampwidth = wf.getsampwidth()
        nchannels = wf.getnchannels()
        audio_data = wf.readframes(nframes)
    # Convertir a numpy
    dtype = {1: np.int8, 2: np.int16, 4: np.int32}[sampwidth]
    audio_array = np.frombuffer(audio_data, dtype=dtype)
    current_duration = nframes / framerate
    if current_duration >= target_duration:
        print("El audio ya cumple o excede la duración objetivo.")
        return filepath
    # Calcular muestras faltantes
    missing_time = target_duration - current_duration
    missing_frames = int(missing_time * framerate)
    silence = np.zeros(missing_frames * nchannels, dtype=dtype)
    padded_audio = np.concatenate((audio_array, silence))
    if output_path is None:
        name, ext = os.path.splitext(filepath)
        output_path = f"{name}_padded{ext}"
    # Guardar nuevo archivo
    with wave.open(output_path, 'wb') as wf:
        wf.setparams(params)
        wf.writeframes(padded_audio.tobytes())
    return output_path

def resamplear_y_guardar(audio_path, target_sr, archivo_destino=None):
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"No se encontró el archivo: {audio_path}")
    y, orig_sr = librosa.load(audio_path, sr=None)
    ruta_guardado = archivo_destino if archivo_destino else audio_path
    if orig_sr != target_sr:
        print(f"Frecuencia original ({orig_sr} Hz) distinta a la solicitada ({target_sr} Hz). Haciendo resampling...")
        y_resampled = librosa.resample(y=y, orig_sr=orig_sr, target_sr=target_sr)
        sf.write(ruta_guardado, y_resampled, target_sr)
        print(f"Audio guardado exitosamente en: {ruta_guardado}")
    else:
        print(f"El audio ya tiene la frecuencia de {target_sr} Hz. No requiere resampling.")
        
        # Si las frecuencias son iguales pero se especificó una ruta nueva, copiamos el archivo
        if ruta_guardado != audio_path:
            shutil.copy2(audio_path, ruta_guardado)
            print(f"Archivo copiado sin alteraciones a: {ruta_guardado}")

    return ruta_guardado

def convert_channels_if_needed(filepath:str, target_channels:int, output_path:str=None):
    data, samplerate = sf.read(filepath)
    if data.ndim == 1:
        current_channels = 1
    else:
        current_channels = data.shape[1]
    print(f"Canales actuales: {current_channels}")
    if current_channels == target_channels:
        print("No se requiere conversión.")
        return

    print(f"Convirtiendo a {target_channels} canal(es)...")

    # 🔹 Estéreo → Mono
    if target_channels == 1:
        if current_channels > 1:
            data = np.mean(data, axis=1)
    
    # 🔹 Mono → Multicanal
    elif target_channels > 1:
        if current_channels == 1:
            data = np.tile(data[:, np.newaxis], (1, target_channels))
        else:
            # Si tiene más canales y quieres otro número,
            # tomamos los primeros canales disponibles
            data = data[:, :target_channels]
    else:
        raise ValueError("target_channels debe ser >= 1")
    # Si no se especifica salida, sobrescribe
    if output_path is None:
        output_path = filepath
    # Guardar archivo
    sf.write(output_path, data, samplerate)

    print(f"Archivo guardado en: {output_path}")

def getAudioData(filepath:str):
    info = sf.info(filepath)
    samplerate = info.samplerate   
    channels = info.channels       
    frames = info.frames           
    duration = frames / samplerate 
    return samplerate,channels,frames,duration