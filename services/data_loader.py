import pandas as pd


def load_patients(path: str):
    return pd.read_csv(path)


def load_resources(path: str):
    return pd.read_csv(path)
