# Proyecto ASI
Clasificacion de datos de audio de animales por
medio de algoritmos de aprendizaje automatico
## Requisitos

* Python 3.10+
* Docker

## Instalación

```bash
git clone https://github.com/CarlosBecerra816/Proyecto-ASI-CABE.git
cd proyecto
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

## Base de datos

```bash
docker compose up -d
alembic upgrade head
```

## Ejecución

```bash
python -m app.Seeders.InitiateSeeders
python -m app.ML.preprocess
python -m app.ML.configure_experiment
```