#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Mar 19 21:50:25 2024

@author: larsschneckenburger
"""

# TODO
# Standortname ist noch unbekannt
# get_next_standort_id könnte man einfacher machen
# manchmal Problem Reloader
# hoehe in Table nicht aktiv

import requests
import os
import pandas as pd
from pony.orm import db_session, commit
from datetime import datetime
import logging

from database_setup import *

# Basispfad zum Repository
repo_base_path = "/Users/larsschneckenburger/GitHub/Repository/DS-PM4-FS24/"

# Konfiguriere die Pfade für spezifische Dateien basierend auf dem Repositorypfad
temp_csv_dir = os.path.join(repo_base_path, "Datenbank", "temp")
log_file_path = os.path.join(repo_base_path, "Datenbank", "log", "daten_import_log.txt")
db_file_path = os.path.join(repo_base_path, 'Datenbank', 'DB_PM4.db')

# Stelle sicher, dass der temporäre Ordner existiert
os.makedirs(temp_csv_dir, exist_ok=True)

# Datenbank binden und Mapping generieren
bind_and_generate_mapping(db_file_path)

# Konfiguriere das Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', filename=log_file_path, filemode='a')
logger = logging.getLogger()

# Liste der CSV-Datei-URLs
csv_urls = [
    "https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2023.csv",
    #"https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2022.csv",
    #"https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2021.csv",
    #"https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2020.csv",
    #"https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2019.csv",
    #"https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2018.csv",
    #"https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2017.csv",
    #"https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2016.csv",
    #"https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2015.csv",
    #"https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2014.csv",
    #"https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2013.csv",
    #"https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2012.csv",
]



# Funktion, um die CSV-Datei herunterzuladen und in die Datenbank zu laden
def process_csv(url):
    temp_csv_path = os.path.join(temp_csv_dir, os.path.basename(url))
    # CSV herunterladen
    download_csv(url, temp_csv_path)
    # Daten in die DB laden
    load_data_to_db(temp_csv_path)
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
    # CSV-Datei mit pandas lesen
    df = pd.read_csv(csv_file)
    
    # Cleaning
    df['AnzFahrzeuge'] = df['AnzFahrzeuge'].fillna(0).astype(int)

    with db_session:
        for index, row in df.iterrows():
            
            # Generiere eine fortlaufende StandortID
            standort_id = get_next_standort_id()

            # Finde oder erstelle den Standort, der der Zählstelle zugeordnet ist
            standort = Standorte.get(StandortID=standort_id) or Standorte(StandortID=standort_id, StandortName='Unbekannt')


            # Zählstelle finden oder erstellen, wenn sie noch nicht existiert
            zaehlstelle = Zählstellen.get(ZSID=row['ZSID']) or Zählstellen(ZSID=row['ZSID'], ZSName=row['ZSName'], Standort=standort)

            # Messstelle finden oder erstellen
            messstelle = Messstellen.get(MSID=row['MSID']) or Messstellen(
                MSID=row['MSID'],
                MSName=row['MSName'],
                Achse=row['Achse'],
                HNr=str(row['HNr']),
                Hoehe=str(row['Hoehe']),
                EKoord=float(row['EKoord']),
                NKoord=float(row['NKoord']),
                Richtung=row['Richtung'],
                Knummer=row['Knummer'],
                Kname=row['Kname'],
                AnzDetektoren=int(row['AnzDetektoren']),
                D1ID=str(row['D1ID']),
                D2ID=str(row['D2ID']),
                D3ID=str(row['D3ID']),
                D4ID=str(row['D4ID']),
                Zählstelle=zaehlstelle
            )
            
            # Berechne die MessungID aus MSID und MessungDatZeit
            messung_id = "{}_{}".format(row['MSID'], datetime.strptime(row['MessungDatZeit'], '%Y-%m-%dT%H:%M:%S').strftime("%Y%m%d%H%M%S"))

            # Verkehrszählung hinzufügen
            verkehrszählung = Verkehrszählungen.get(MessungID=messung_id) or Verkehrszählungen(
                MessungID=messung_id,
                MessungDatZeit=datetime.strptime(row['MessungDatZeit'], '%Y-%m-%dT%H:%M:%S'), 
                LieferDat=datetime.strptime(row['LieferDat'], '%Y-%m-%d'),
                AnzFahrzeuge=int(row['AnzFahrzeuge']), 
                AnzFahrzeugeStatus=row['AnzFahrzeugeStatus'], 
                Messstelle=messstelle
            )

# Hauptprozess
def main():
    for csv_url in csv_urls:
        logger.info(f"Verarbeite Datei: {csv_url}")
        process_csv(csv_url)

if __name__ == "__main__":
    main()

