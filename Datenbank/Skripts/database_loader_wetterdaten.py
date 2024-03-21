#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Mar 19 21:50:25 2024

@author: larsschneckenburger
"""

# TODO
# Standortname ist noch unbekannt
# get_next_standort_id noch fehlerhaft

import requests
import os
import pandas as pd
from pony.orm import db_session, commit
from datetime import datetime
import logging

from database_setup import *

# Konfiguration
repo_base_path = "/Users/larsschneckenburger/GitHub/Repository/DS-PM4-FS24/"
temp_csv_dir = os.path.join(repo_base_path, "Datenbank", "temp")
log_file_path = os.path.join(repo_base_path, "Datenbank", "log", "daten_import_log.txt")
db_file_path = os.path.join(repo_base_path, 'Datenbank', 'DB_PM4.db')

# Stelle sicher, dass der temporäre Ordner existiert
os.makedirs(temp_csv_dir, exist_ok=True)

# Logging konfigurieren
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', filename=log_file_path, filemode='a')
logger = logging.getLogger()

# Datenbank binden und Mapping generieren
bind_and_generate_mapping(db_file_path)

# Liste der CSV-Datei-URLs
csv_urls = [
    "https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2023.csv",
    #"https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2022.csv",
    #"https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2021.csv",
    #"https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2020.csv",
    #"https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2019.csv",
    #"https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2018.csv",
    #"https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2017.csv",
    #"https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2016.csv",
    #"https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2015.csv",
    #"https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2014.csv",
    #"https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2013.csv",
    #"https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2012.csv",

]



# Funktion, um die CSV-Datei herunterzuladen und in die Datenbank zu laden
def process_csv(url):
    temp_csv_path = os.path.join(temp_csv_dir, os.path.basename(url))
    # CSV herunterladen
    print(f"\nDownload {temp_csv_path}")
    download_csv(url, temp_csv_path)
    print("Download completed")
    # Daten in die DB laden
    print("Load Data to DB")
    load_data_to_db(temp_csv_path)
    print("Data in DB")
    # Temporäre Datei löschen
    os.remove(temp_csv_path)

# Funktion, um die CSV-Datei herunterzuladen
def download_csv(url, path):
    response = requests.get(url)
    if response.status_code == 200:
        with open(path, 'wb') as f:
            f.write(response.content)
        logger.info("CSV-Datei erfolgreich heruntergeladen.")
    else:
        logger.error("Fehler beim Herunterladen der CSV-Datei. Statuscode: {}".format(response.status_code))


def get_next_standort_id():
    with db_session:
        # Finde die höchste aktuelle StandortID in der Datenbank
        max_id = select(s.StandortID for s in Standorte).max()
        
        if max_id is not None:
            # Extrahiere die Zahl aus der StandortID und inkrementiere sie
            next_id_num = int(max_id.split('_')[1]) + 1
        else:
            # Wenn keine StandortID vorhanden ist, beginne mit 1
            next_id_num = 1
            
        # Erstelle die neue StandortID
        new_id = f"Standort_{next_id_num}"
        return new_id

# Funktion, um Daten aus der CSV-Datei in die Datenbank zu laden
def load_data_to_db(csv_file):
    df = pd.read_csv(csv_file)

    with db_session:
        for index, row in df.iterrows():
            standort = Standorte.get(StandortName=row['Standort']) or Standorte(StandortName=row['Standort'])
            
            # Erstelle einen eindeutigen MessungID
            messung_id = "{}_{}_{}".format(row['Standort'], row['Parameter'], datetime.strptime(row['Datum'], '%Y-%m-%dT%H:%M%z').strftime("%Y%m%d%H%M"))

            Messungen(
                MessungID=messung_id,
                Datum=datetime.strptime(row['Datum'], '%Y-%m-%dT%H:%M%z'),
                Parameter=row['Parameter'],
                Intervall=row['Intervall'],
                Einheit=row['Einheit'],
                Wert=float(row['Wert']),
                Status=row['Status'],
                Standort=standort
            )

# Hauptprozess
def main():
    for csv_url in csv_urls:
        logger.info(f"Verarbeite Datei: {csv_url}")
        process_csv(csv_url)
        logger.info("Daten in DB geladen")

if __name__ == "__main__":
    main()

