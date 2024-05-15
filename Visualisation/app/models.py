#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Database Operations


Dieses Skript bietet Funktionen zur Interaktion mit einer SQLite-Datenbank, um Verkehrsdaten abzurufen,
Verkehrsvorhersagen zu treffen und die Daten zu transformieren, um sie in der Webanwendung darzustellen.
"""

# Import der benötigten Bibliotheken
import sqlite3
import pandas as pd
from pyproj import Transformer
from tensorflow import keras
import os
import pandas as pd
from joblib import load
from tensorflow.keras.models import load_model
from datetime import datetime
from tensorflow.keras.losses import MeanSquaredError


def get_traffic_sites(db_path):
    """
    Lädt Verkehrsstandortdaten aus einer SQLite-Datenbank und konvertiert ihre Koordinaten von CH1903+/LV95 zu WGS84.

    Funktion:
    - Verbindet sich mit der SQLite-Datenbank, die über den Pfad `db_path` zugänglich ist.
    - Führt eine SQL-Abfrage aus, um die Standortdaten zu extrahieren, die für Verkehrsmessungen relevant sind.
    - Verwendet das Pyproj-Modul, um die lokalen Koordinaten (CH1903+/LV95) in das globale Koordinatensystem WGS84 zu transformieren.

    Rückgabe:
    - Ein Pandas DataFrame, das die Standortdaten mit den transformierten geographischen Koordinaten enthält.

    Verwendung:
    - Diese Funktion wird in der Webanwendung aufgerufen, um Verkehrsstandortdaten auf interaktiven Karten anzuzeigen oder für weitergehende Verkehrsanalysen zu nutzen.
    """
    # Verbindung zur SQLite-Datenbank herstellen
    conn = sqlite3.connect(db_path)
    try:
        # SQL-Abfrage, um die Standortdaten zu laden
        standorte_query = """
        SELECT Standorte.StandortID, Standorte.EKoord, Standorte.NKoord, Messstellen.MSID
        FROM Messstellen
        JOIN Standorte ON Messstellen.StandortID = Standorte.StandortID
        WHERE Standorte.Messobjekt = 'Verkehr'
        """
        standorte_df = pd.read_sql_query(standorte_query, conn)

        # Erstellen eines Transformers zur Koordinatenkonversion von CH1903+/LV95 nach WGS84
        transformer = Transformer.from_crs("epsg:2056", "epsg:4326", always_xy=True)

        # Hinzufügen der transformierten Koordinaten als neue Spalten im DataFrame
        for i in range(len(standorte_df)):
            lat, lng = transformer.transform(standorte_df.iloc[i]['EKoord'], standorte_df.iloc[i]['NKoord'])
            standorte_df.at[i, 'WGS84_Lat'] = lat
            standorte_df.at[i, 'WGS84_Lng'] = lng

    finally:
        # Sicherstellen, dass die Datenbankverbindung immer geschlossen wird
        conn.close()

    return standorte_df


def get_number_vehicles(db_path, datum, zeit, model_path, preprocessor_path):
    """
    Ermittelt die Anzahl von Fahrzeugen an verschiedenen Verkehrsstandorten basierend auf vorgegebenen Parametern.
    
    Parameter:
    - db_path (str): Der Pfad zur SQLite-Datenbankdatei.
    - datum (str): Das spezifische Datum, für das Verkehrsdaten abgerufen oder vorhergesagt werden sollen.
    - zeit (str): Die spezifische Uhrzeit, für die Verkehrsdaten abgerufen oder vorhergesagt werden sollen.
    - model_path (str): Der Pfad zum gespeicherten Vorhersagemodell.
    - preprocessor_path (str): Der Pfad zur Vorverarbeitungskonfiguration, die vom Vorhersagemodell verwendet wird.

    Rückgabe:
    - standorte_df (DataFrame): Ein DataFrame, der die Standortdaten, Koordinaten und die Anzahl der Fahrzeuge enthält,
      entweder basierend auf tatsächlichen Daten oder Modellvorhersagen.

    Beschreibung:
    Diese Funktion verbindet sich mit einer SQLite-Datenbank, um Standortdaten abzurufen. Sie prüft das neueste verfügbare Datum in der Datenbank.
    Wenn das angeforderte Datum neuer als das verfügbare Datum ist, verwendet die Funktion ein maschinelles Lernmodell zur Vorhersage der Verkehrsdaten.
    Andernfalls werden die historischen Daten direkt aus der Datenbank abgefragt. Es findet auch eine Konversion der Koordinaten von CH1903+/LV95 zu WGS84 statt.
    """
    mse_loss = MeanSquaredError()

    # Verbindung zur Datenbank herstellen
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # Lade relevante Standorte, die im Verkehrskontext verwendet werden
        standorte_query = """
        SELECT Standorte.StandortID, Standorte.EKoord, Standorte.NKoord, Messstellen.MSID
        FROM Messstellen
        JOIN Standorte ON Messstellen.StandortID = Standorte.StandortID
        WHERE Standorte.Messobjekt = 'Verkehr'
        """
        standorte_df = pd.read_sql_query(standorte_query, conn)

        # Prüfe das neueste verfügbare Datum für Daten
        cursor.execute("SELECT MAX(MessungDatum) FROM Verkehrszählungen")
        max_date = cursor.fetchone()[0]

        if datum > max_date:
            # Nutze das Modell zur Vorhersage, falls erforderlich
            model = load_model(model_path, custom_objects={'mse': mse_loss})
            preprocessor = load(preprocessor_path)

            input_data = prepare_model_input(datum, zeit, standorte_df, preprocessor)
            predictions = model.predict(input_data)

            unknown_categories = ['Z103M002', 'Z098M002', 'Z106M002', 'Z107M004', 'Z108M005', 'Z100M001', 'Z104M001', 'Z100M002', 'Z101M006', 'Z099M001', 'Z107M003', 'Z098M001', 'Z101M005', 'Z106M001', 'Z103M001', 'Z099M002', 'Z102M002', 'Z104M002', 'Z102M001']

            # Filtere das DataFrame, um nur bekannte Kategorien zu behalten
            filtered_df = standorte_df[standorte_df['MSID'].isin(unknown_categories)]
            filtered_df['AnzFahrzeuge'] = 0
            standorte_df = standorte_df[~standorte_df['MSID'].isin(unknown_categories)]

            # Bearbeite die Daten, um Prognosen hinzuzufügen
            standorte_df['AnzFahrzeuge'] = predictions.flatten()
            standorte_df = pd.concat([standorte_df, filtered_df], ignore_index=True)

        else:
            # Führe eine Standardabfrage durch, falls die Daten verfügbar sind
            query = """
            SELECT Standorte.StandortID, Standorte.EKoord, Standorte.NKoord, Messstellen.MSID, Verkehrszählungen.AnzFahrzeuge
            FROM Verkehrszählungen
            JOIN Messstellen ON Verkehrszählungen.MSID = Messstellen.MSID
            JOIN Standorte ON Messstellen.StandortID = Standorte.StandortID
            WHERE Standorte.Messobjekt = 'Verkehr'
            AND Verkehrszählungen.MessungDatum = ?
            AND Verkehrszählungen.MessungZeit = ?
            GROUP BY Standorte.StandortID
            """
            cursor.execute(query, (datum, zeit))
            results = cursor.fetchall()
            if not results:
                return None
            columns = [col[0] for col in cursor.description]
            standorte_df = pd.DataFrame(results, columns=columns)

    finally:
        # Stelle sicher, dass Ressourcen freigegeben werden
        cursor.close()
        conn.close()

    # Transformiere Koordinaten für die geographische Darstellung
    transformer = Transformer.from_crs("epsg:2056", "epsg:4326", always_xy=True)
    for i in range(len(standorte_df)):
        lat, lng = transformer.transform(standorte_df.iloc[i]['EKoord'], standorte_df.iloc[i]['NKoord'])
        standorte_df.at[i, 'WGS84_Lat'] = lat
        standorte_df.at[i, 'WGS84_Lng'] = lng

    return standorte_df


def prepare_model_input(datum, zeit, standorte_df, preprocessor):
    """
    Bereitet die Eingabedaten für das Vorhersagemodell vor, indem sie Datums- und Zeitangaben in nutzbare Features konvertiert
    und die Standortdaten entsprechend anpasst.

    Parameter:
    - datum (str): Das Datum im Format 'YYYY-MM-DD', das für die Vorhersage verwendet wird.
    - zeit (str): Die Zeit im Format 'HH:MM:SS', die für die Vorhersage verwendet wird.
    - standorte_df (DataFrame): Ein DataFrame, der die Standortinformationen enthält.
    - preprocessor (Preprocessor): Ein Vorverarbeitungsobjekt, das zum Skalieren oder Transformieren der Daten vor der Modellanwendung dient.

    Rückgabe:
    - prepared_data (numpy array): Ein Datenarray, das für die Eingabe in das Modell vorbereitet ist.

    Beschreibung:
    Diese Funktion transformiert das bereitgestellte Datum und die Zeit in ein datetime-Objekt und extrahiert daraus relevante Features wie Jahr,
    Kalenderwoche, Wochentag und Stunde. Diese Features werden zusammen mit der numerischen ID des Messstandorts (MSID) in ein neues DataFrame integriert.
    Das endgültige DataFrame wird durch Anwendung eines Vorverarbeitungsschritts vorbereitet, der es für die Eingabe in ein maschinelles Lernmodell optimiert.
    """
    # Konvertierung des Datums und der Zeit in ein datetime-Objekt
    date_time_obj = datetime.strptime(f"{datum} {zeit}", '%Y-%m-%d %H:%M:%S')
    
    # Hinzufügen der Datums- und Zeitfeatures zum DataFrame
    standorte_df['Jahr'] = date_time_obj.year
    standorte_df['Kalenderwoche'] = date_time_obj.isocalendar()[1]
    standorte_df['WochentagNumerisch'] = date_time_obj.weekday()  # Montag ist 0 und Sonntag ist 6
    standorte_df['Stunde'] = date_time_obj.hour

    # Aufbau des Daten-Dictionarys aus Datum-/Zeit-Features
    datetime_features = {
        'Jahr': date_time_obj.year,
        'Kalenderwoche': date_time_obj.isocalendar()[1],
        'WochentagNumerisch': date_time_obj.weekday(),
        'Stunde': date_time_obj.hour
    }

    # Erstellung eines neuen DataFrame basierend auf MSID-Transformationen
    all_data_frames = []
    for _, row in standorte_df.iterrows():
        msid = row['MSID']
        msid_numerisch = msid[1:4] + msid[5:8]  # Extraktion der numerischen ID aus MSID

        # Zusammenstellung des Daten-Dictionarys für jedes MSID
        data_dict = {'MSIDNumerisch': [msid_numerisch]}
        data_dict.update({k: [v] for k, v in datetime_features.items()})
        new_data = pd.DataFrame(data_dict)

        all_data_frames.append(new_data)

    # Zusammenführung aller DataFrames in einen finalen DataFrame
    final_df = pd.concat(all_data_frames, ignore_index=True)

    # Unbekannte MSID ausschliessen
    unknown_categories = ['103002', '098002', '106002', '107004', '108005', '100001', '104001', '100002', '101006', '099001', '107003', '098001', '101005', '106001', '103001', '099002', '102002', '104002', '102001']

    # Filtern des DataFrames, um nur bekannte MSID-Kategorien zu behalten
    filtered_df = final_df[final_df['MSIDNumerisch'].isin(unknown_categories)]
    filtered_df['AnzFahrzeuge'] = 0  # Setzen der Anzahl der Fahrzeuge auf 0 für unbekannte Kategorien
    final_df = final_df[~final_df['MSIDNumerisch'].isin(unknown_categories)]
    
    # Anwendung des Vorverarbeitungsschritts auf das finalisierte DataFrame
    prepared_data = preprocessor.transform(final_df)
    
    return prepared_data




