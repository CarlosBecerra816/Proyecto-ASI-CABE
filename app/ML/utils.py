from datetime import datetime
file_name='utils.py'
from pathlib import Path
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
import shutil


def prinControlatedError(file:str,function:str,error:str,params:list)->None:
    guardar_en_log(file+'@'+function+':'+error)
    guardar_en_log(str(params))

def guardar_en_log(cadena:str)->None:
    date_time=datetime.now()
    nombre_archivo = "archivo.log"
    with open(nombre_archivo, "a", encoding="utf-8") as f:
        if f.tell() != 0:
            f.write("\n")
        f.write('['+str(date_time)+']'+cadena)

def folderExistsIfNotCreated(folder_place:str,folder_name:str)->bool:
    class_folder = os.path.join(folder_place, folder_name)
    os.makedirs(class_folder, exist_ok=True)


def verifyWorkingFolderExist(file_path:str,folders:list[str])->bool:
    print(f"Iniciando comprobación")
    for folder in folders:
            place=os.path.join(file_path, folder)
            if os.path.exists(place):
                print(f"Existe: {folder}👍")
            else:
                print(f"No existe: {folder}👎")
                folders.remove(folder)
    return True

def copiar_archivo(ruta_origen:str, ruta_destino:str):
    if not os.path.exists(ruta_origen):
        print(f"Error: El archivo '{ruta_origen}' no existe.")
        return False
    if not os.path.isfile(ruta_origen):
        print(f"Error: La ruta '{ruta_origen}' no es un archivo válido.")
        return False
    try:
        archivo_copiado = shutil.copy2(ruta_origen, ruta_destino)
        print(f"Archivo copiado en: {archivo_copiado}")
        return archivo_copiado
    except PermissionError:
        print(f"Error de permisos: No tienes autorización para escribir en '{ruta_destino}'.")
        return False
    except Exception as e:
        print(f"Ocurrió un error inesperado al copiar: {e}")
        return False
    