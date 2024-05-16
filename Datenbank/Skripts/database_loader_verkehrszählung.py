#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Loader Verkehrszählung


Dieses Skript ist für die Automatisierung des Downloads und der Verarbeitung einer Serie von Verkehrsdaten-CSVs,
die von der Stadt Zürich bereitgestellt werden, verantwortlich. Es speichert die Daten in einer SQLite-Datenbank
für spätere Analysen. Der Prozess beinhaltet das Herunterladen, die Datenbereinigung und das Laden der Daten
in strukturierte Tabellen unter Verwendung von ORM (Object-Relational Mapping).

"""

# Import der benötigten Bibliotheken
import requests
import os
import pandas as pd
from pony.orm import db_session, commit
from datetime import date, datetime, time
import logging

from database_setup import *  # Importiere Datenbankkonfiguration und Hilfsfunktionen

# Konfiguration der Datei- und Datenbankpfade
repo_base_path = "/Users/larsschneckenburger/GitHub/Repository/DS-PM4-FS24/"
temp_csv_dir = os.path.join(repo_base_path, "Datenbank", "temp")
log_file_path = os.path.join(repo_base_path, "Datenbank", "log", "daten_import_log.txt")
db_file_path = os.path.join(repo_base_path, 'Datenbank', 'DB_PM4.db')

# Stelle sicher, dass der temporäre Ordner für heruntergeladene CSVs existiert
os.makedirs(temp_csv_dir, exist_ok=True)

# Logging-Konfiguration für Überwachung und Debugging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', filename=log_file_path, filemode='a')
logger = logging.getLogger()

# Initialisiere die Datenbankverbindung und das ORM-Mapping
bind_and_generate_mapping(db_file_path)

# Liste der CSV-Datei-URLs
csv_urls = [
    "https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2024.csv",
    "https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2023.csv",
    "https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2022.csv",
    "https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2021.csv",
    "https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2020.csv",
    "https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2019.csv",
    "https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2018.csv",
    "https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2017.csv",
    "https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2016.csv",
    "https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2015.csv",
    "https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2014.csv",
    "https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2013.csv",
    "https://data.stadt-zuerich.ch/dataset/sid_dav_verkehrszaehlung_miv_od2031/download/sid_dav_verkehrszaehlung_miv_od2031_2012.csv",
]



def process_csv(url):
    """
    Prozessiert eine einzelne CSV-Datei: Download, Laden in die DB und Löschen der temporären Datei.

    Parameter:
    url (str): Die URL der CSV-Datei.
    """
    temp_csv_path = os.path.join(temp_csv_dir, os.path.basename(url))
    print(f"\nDownload {temp_csv_path}")
    download_csv(url, temp_csv_path)  # Herunterladen der CSV
    print("Download completed")
    print("Load Data to DB")
    load_data_to_db(temp_csv_path)  # Daten in die Datenbank laden
    print("Data in DB")
    os.remove(temp_csv_path)  # Temporäre Datei löschen

def download_csv(url, path):
    """
    Lädt eine CSV-Datei von einer URL herunter und speichert sie an einem lokalen Pfad.

    Parameter:
    url (str): Die URL der Datei.
    path (str): Der lokale Speicherpfad.
    """
    response = requests.get(url)
    if response.status_code == 200:
        with open(path, 'wb') as f:
            f.write(response.content)
        logger.info("CSV-Datei erfolgreich heruntergeladen.")
    else:
        logger.error("Fehler beim Herunterladen der CSV-Datei. Statuscode: {}".format(response.status_code))



# Funktion, um Daten aus der CSV-Datei in die Datenbank zu laden
def load_data_to_db(csv_file):
    """
    Lädt Daten aus einer CSV-Datei in die Datenbank.

    Parameter:
    csv_file (str): Der Pfad zur CSV-Datei.
    """
    # CSV-Datei mit pandas lesen
    df = pd.read_csv(csv_file)
    
    # Cleaning
    df['AnzFahrzeuge'] = df['AnzFahrzeuge'].fillna(0).astype(int)

    with db_session:
        for index, row in df.iterrows():
            
            # Generiere StandortID aus Koordinaten
            standort_id = "{}_{}".format(row['EKoord'], row['NKoord'])
            
            # Finde oder erstelle den Standort
            standort = Standorte.get(StandortID=standort_id) or Standorte(
                StandortID=standort_id,
                StandortName=row['MSName'],
                Strasse=row['Achse'],
                HNr=str(row['HNr']),
                EKoord=row['EKoord'],
                NKoord=row['NKoord'],
                Messobjekt='Verkehr'  # Standardwert für Verkehrsdaten
            )

            # Finde oder erstelle die Messgruppe
            messgruppe = Messgruppe.get(Knummer=row['Knummer']) or Messgruppe(
                Knummer=row['Knummer'],
                Kname=row['Kname'],
            )

            # Finde oder erstelle die Zählstelle
            zaehlstelle = Zählstellen.get(ZSID=row['ZSID']) or Zählstellen(
                ZSID=row['ZSID'],
                ZSName=row['ZSName']
            )

            # Messstelle finden oder erstellen
            messstelle = Messstellen.get(MSID=row['MSID']) or Messstellen(
                MSID=row['MSID'],
                Hoehe=str(row['Hoehe']),
                Richtung=row['Richtung'],
                AnzDetektoren=int(row['AnzDetektoren']),
                D1ID=str(row['D1ID']),
                D2ID=str(row['D2ID']),
                D3ID=str(row['D3ID']),
                D4ID=str(row['D4ID']),
                StandortID=standort,
                Knummer=messgruppe,
                ZSID=zaehlstelle
            )

            # Generiere die MessungID aus MSID, MessungDatum und MessungZeit
            messung_datum = datetime.strptime(row['MessungDatZeit'], '%Y-%m-%dT%H:%M:%S').date()
            messung_zeit = datetime.strptime(row['MessungDatZeit'], '%Y-%m-%dT%H:%M:%S').time()
            messung_id = "{}_{}_{}".format(row['MSID'], messung_datum.strftime("%Y%m%d"), messung_zeit.strftime("%H%M%S"))

            # Verkehrszählung hinzufügen
            verkehrszählung = Verkehrszählungen.get(MessungID=messung_id) or Verkehrszählungen(
                MessungID=messung_id,
                MessungDatum=messung_datum,
                MessungZeit=messung_zeit,
                LieferDat=datetime.strptime(row['LieferDat'], '%Y-%m-%d'),
                AnzFahrzeuge=int(row['AnzFahrzeuge']), 
                AnzFahrzeugeStatus=row['AnzFahrzeugeStatus'], 
                MSID=messstelle
            )

# Hauptprozess
def main():
    for csv_url in csv_urls:
        logger.info(f"Verarbeite Datei: {csv_url}")
        process_csv(csv_url)
        logger.info("Datei in DB geladen")

if __name__ == "__main__":
    main()

