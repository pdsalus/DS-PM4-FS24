#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Mar 19 21:50:25 2024

@author: larsschneckenburger
"""

import requests
import os
import pandas as pd
from pony.orm import db_session, commit
from datetime import datetime
import logging

from database_setup import *

# Pfad-Konfiguration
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

# URL für die Schulferien CSV-Datei
ferien_csv_url = "https://data.stadt-zuerich.ch/dataset/ssd_schulferien/download/schulferien.csv"

def download_file(url, path):
    response = requests.get(url)
    if response.status_code == 200:
        with open(path, 'wb') as f:
            f.write(response.content)
        logger.info(f"Datei erfolgreich heruntergeladen: {path}")
    else:
        logger.error(f"Fehler beim Herunterladen der Datei. URL: {url}, Statuscode: {response.status_code}")

def process_ferien_csv(url):
    temp_csv_path = os.path.join(temp_dir, os.path.basename(url))
    print(f"\nDownload {temp_csv_path}")
    download_file(url, temp_csv_path)
    print("Download completed")

    df = pd.read_csv(temp_csv_path)
    
    with db_session:
        print("Load Data to DB")
        logger.info(f"Verarbeite Datei: {temp_csv_path}")
        for index, row in df.iterrows():
            
            start_date = datetime.strptime(row['start_date'], '%Y-%m-%dT%H:%M:%SZ')
            end_date = datetime.strptime(row['end_date'], '%Y-%m-%dT%H:%M:%SZ')
            
            # Erstelle einen eindeutigen EreignisID
            ereignis_id = "{}_{}".format(
                start_date.strftime('%Y-%m-%d'),
                end_date.strftime('%Y-%m-%d')
            )

            # Füge neues Ereignis hinzu
            ereignis = Ereignisse.get(EreignisID=ereignis_id) or Ereignisse(
                EreignisID=ereignis_id,
                StartDatum=start_date,
                EndDatum=end_date,
                Zusammenfassung=row['summary']
            )
    print("Data in DB")
    logger.info("Datei in DB geladen")
    os.remove(temp_csv_path)

if __name__ == "__main__":
    process_ferien_csv(ferien_csv_url)
