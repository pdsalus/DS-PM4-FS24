#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Mar 19 21:50:25 2024

@author: larsschneckenburger
"""

import requests
import os
import json
import pandas as pd
from pony.orm import db_session, commit
from datetime import date, datetime, time
import logging

from database_setup import *

# Konfiguration
repo_base_path = "/Users/larsschneckenburger/GitHub/Repository/DS-PM4-FS24/"
temp_dir = os.path.join(repo_base_path, "Datenbank", "temp")
log_file_path = os.path.join(repo_base_path, "Datenbank", "log", "daten_import_log.txt")
db_file_path = os.path.join(repo_base_path, 'Datenbank', 'DB_PM4.db')

# Stelle sicher, dass der temporäre Ordner existiert
os.makedirs(temp_dir, exist_ok=True)

# Logging konfigurieren
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', filename=log_file_path, filemode='a')
logger = logging.getLogger()

# Datenbank binden und Mapping generieren
bind_and_generate_mapping(db_file_path)

# Liste der CSV-Datei-URLs
csv_urls = [
    "https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2024.csv",
    "https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2023.csv",
    "https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2022.csv",
    "https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2021.csv",
    "https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2020.csv",
    "https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2019.csv",
    "https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2018.csv",
    "https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2017.csv",
    "https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2016.csv",
    "https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2015.csv",
    "https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2014.csv",
    "https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2013.csv",
    "https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/ugz_ogd_meteo_h1_2012.csv",

]

# Json Datei mit Metadaten zu Standorten
json_url = "https://data.stadt-zuerich.ch/dataset/ugz_meteodaten_stundenmittelwerte/download/uzg_ogd_metadaten.json"

def download_file(url, path):
    response = requests.get(url)
    if response.status_code == 200:
        with open(path, 'wb') as f:
            f.write(response.content)
        logger.info(f"Datei erfolgreich heruntergeladen: {path}")
    else:
        logger.error(f"Fehler beim Herunterladen der Datei. URL: {url}, Statuscode: {response.status_code}")


def split_adresse(adresse):
    # Teile die Adresse am Komma
    vorderer_teil = adresse.split(',')[0]
    # Versuche, die Straße und die Hausnummer zu trennen
    teile = vorderer_teil.rsplit(' ', 1)
    if len(teile) == 2:
        strasse, hnr = teile
    else:
        strasse = vorderer_teil
        hnr = ''  # Keine Hausnummer vorhanden
    return strasse, hnr

def load_standorte_from_json(json_file_path):
    with open(json_file_path, 'r') as file:
        data = json.load(file)
    
    standorte_dict = {}
    
    # Zugriff auf das Array "Standorte" in der JSON-Daten
    for standort in data['Standorte']:
        standort_id = standort['ID']
        name = standort['Name']
        strasse, hnr = split_adresse(standort['Adresse'])
        ekoord = standort['Koordinaten_LV95_X']
        nkoord = standort['Koordinaten_LV95_Y']

        standorte_dict[standort_id] = {
            'StandortName': name,
            'Strasse': strasse,
            'HNr': hnr,
            'EKoord': ekoord,
            'NKoord': nkoord,
            'Messobjekt': 'Umwelt'
        }
    return standorte_dict


def process_csv(url, standorte_dict):
    temp_csv_path = os.path.join(temp_dir, os.path.basename(url))
    download_file(url, temp_csv_path)

    df = pd.read_csv(temp_csv_path)
    
    with db_session:
        for index, row in df.iterrows():
            standort_text = row['Standort']

            # Extrahiere Standortdaten aus dem Dictionary
            standort_info = standorte_dict[standort_text]
            name = standort_info['StandortName']
            strasse, hnr = standort_info['Strasse'], standort_info['HNr']
            ekoord, nkoord = standort_info['EKoord'], standort_info['NKoord']

            # Generiere StandortID aus Koordinaten
            standort_id = "{}_{}".format(ekoord, nkoord)

            # Finde oder erstelle den Standort
            standort = Standorte.get(StandortID=standort_id) or Standorte(
                StandortID=standort_id,
                StandortName=name,
                Strasse=strasse,
                HNr=hnr,
                EKoord=ekoord,
                NKoord=nkoord,
                Messobjekt='Umwelt'  # Standardwert für Umweltdaten
            )

            # Trenne das Datum und die Uhrzeit
            datum_zeit_objekt = datetime.strptime(row['Datum'], '%Y-%m-%dT%H:%M%z')
            messung_datum = datum_zeit_objekt.date()
            messung_zeit = datum_zeit_objekt.time()
            messung_id = "{}_{}_{}_{}".format(strasse.replace(" ", ""), row['Parameter'], messung_datum.strftime("%Y%m%d"), messung_zeit.strftime("%H%M%S"))


            # Füge neue Messung hinzu
            umweltdaten = Umweltdaten.get(MessungID=messung_id) or Umweltdaten(
                MessungID=messung_id,
                MessungDatum=messung_datum,
                MessungZeit=messung_zeit,
                Parameter=row['Parameter'],
                Intervall=row['Intervall'],
                Einheit=row['Einheit'],
                Wert=float(row['Wert']),
                Status=row['Status'],
                StandortID=standort
            )
    os.remove(temp_csv_path)

def load_and_process_csv_files():
    temp_json_path = os.path.join(temp_dir, "metadaten.json")
    download_file(json_url, temp_json_path)

    standorte_dict = load_standorte_from_json(temp_json_path)

    for csv_url in csv_urls:
        logger.info(f"Verarbeite Datei: {csv_url}")
        process_csv(csv_url, standorte_dict)
        logger.info("Datei in DB geladen")

    os.remove(temp_json_path)
    logger.info("Metadaten und temporäre CSV-Dateien wurden verarbeitet und gelöscht.")

if __name__ == "__main__":
    load_and_process_csv_files()

