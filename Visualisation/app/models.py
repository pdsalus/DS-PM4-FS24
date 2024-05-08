#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Charging Station Database Operations

Created on Fri Nov 24 15:48:56 2023

@author: larsschneckenburger
"""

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
    Lade Verkehrsstandorte aus der SQLite-Datenbank.
    """
    # Verbindung zur SQLite-Datenbank herstellen
    conn = sqlite3.connect(db_path)
    try:
        # Koordinaten der Standorte laden
        standorte_query = """
        SELECT Standorte.StandortID, Standorte.EKoord, Standorte.NKoord, Messstellen.MSID
        FROM Messstellen
        JOIN Standorte ON Messstellen.StandortID = Standorte.StandortID
        WHERE Standorte.Messobjekt = 'Verkehr'
        """
        standorte_df = pd.read_sql_query(standorte_query, conn)

        # Erstellen eines Transformers, um von CH1903+/LV95 nach WGS84 zu konvertieren
        transformer = Transformer.from_crs("epsg:2056", "epsg:4326", always_xy=True)

        # Füge transformierte Koordinaten als neue Spalten hinzu
        for i in range(len(standorte_df)):
            lat, lng = transformer.transform(standorte_df.iloc[i]['EKoord'], standorte_df.iloc[i]['NKoord'])
            standorte_df.at[i, 'WGS84_Lat'] = lat
            standorte_df.at[i, 'WGS84_Lng'] = lng

    finally:
        conn.close()
    return standorte_df

def get_number_vehicles(db_path, datum, zeit, model_path, preprocessor_path):
    mse_loss = MeanSquaredError()

    # Verbindung zur SQLite-Datenbank herstellen
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # Lade alle Standorte, die für Verkehr relevant sind
        standorte_query = """
        SELECT Standorte.StandortID, Standorte.EKoord, Standorte.NKoord, Messstellen.MSID
        FROM Messstellen
        JOIN Standorte ON Messstellen.StandortID = Standorte.StandortID
        WHERE Standorte.Messobjekt = 'Verkehr'
        """
        standorte_df = pd.read_sql_query(standorte_query, conn)

        # Überprüfen des neuesten Datums in der Datenbank
        cursor.execute("SELECT MAX(MessungDatum) FROM Verkehrszählungen")
        max_date = cursor.fetchone()[0]

        # Wenn das Datum neuer ist, nutze das Modell zur Vorhersage
        if datum > max_date:
            model = load_model(model_path, custom_objects={'mse': mse_loss})
            preprocessor = load(preprocessor_path)

            input_data = prepare_model_input(datum, zeit, standorte_df, preprocessor)
            predictions = model.predict(input_data)
            
            unknown_categories = ['Z103M002', 'Z098M002', 'Z106M002', 'Z107M004', 'Z108M005', 'Z100M001', 'Z104M001', 'Z100M002', 'Z101M006', 'Z099M001', 'Z107M003', 'Z098M001', 'Z101M005', 'Z106M001', 'Z103M001', 'Z099M002', 'Z102M002', 'Z104M002', 'Z102M001']
    
            # Filtere das DataFrame, um nur bekannte Kategorien zu behalten
            filtered_df = standorte_df[standorte_df['MSID'].isin(unknown_categories)]
            filtered_df['AnzFahrzeuge'] = 0
            standorte_df = standorte_df[~standorte_df['MSID'].isin(unknown_categories)]

            standorte_df['AnzFahrzeuge'] = predictions.flatten()
            standorte_df = pd.concat([standorte_df, filtered_df], ignore_index=True)

        else:
            # Führe reguläre Datenabfrage durch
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
                print(f"Keine Daten gefunden für das Datum {datum} und Zeit {zeit}.")
                return None
            columns = [col[0] for col in cursor.description]

            standorte_df = pd.DataFrame(results, columns=columns)

    finally:
        cursor.close()
        conn.close()

    # Transformiere die Koordinaten
    transformer = Transformer.from_crs("epsg:2056", "epsg:4326", always_xy=True)
    for i in range(len(standorte_df)):
        lat, lng = transformer.transform(standorte_df.iloc[i]['EKoord'], standorte_df.iloc[i]['NKoord'])
        standorte_df.at[i, 'WGS84_Lat'] = lat
        standorte_df.at[i, 'WGS84_Lng'] = lng

    return standorte_df


def prepare_model_input(datum, zeit, standorte_df, preprocessor):
    # Konvertiere String Datum und Zeit in datetime Objekte
    date_time_obj = datetime.strptime(f"{datum} {zeit}", '%Y-%m-%d %H:%M:%S')
    
    # Erstelle Features aus dem Datum/Zeit Objekt direkt in standorte_df
    standorte_df['Jahr'] = date_time_obj.year
    standorte_df['Kalenderwoche'] = date_time_obj.isocalendar()[1]
    standorte_df['WochentagNumerisch'] = date_time_obj.weekday()  # Montag ist 0 und Sonntag ist 6
    standorte_df['Stunde'] = date_time_obj.hour

    # Extraktion der Datums-/Zeitmerkmale für die Integration in das Daten-Dictionary
    datetime_features = {
        'Jahr': date_time_obj.year,
        'Kalenderwoche': date_time_obj.isocalendar()[1],
        'WochentagNumerisch': date_time_obj.weekday(),
        'Stunde': date_time_obj.hour
    }

    # Erstelle einen neuen DataFrame, basierend auf den MSID Transformationen
    all_data_frames = []

    for _, row in standorte_df.iterrows():
        msid = row['MSID']
        # Verarbeitung der MSID, um numerische ID zu extrahieren
        msid_numerisch = msid[1:4] + msid[5:8]

        # Daten-Dictionary, das 'MSIDNumerisch' und Datums-/Zeitfeatures enthält
        data_dict = {'MSIDNumerisch': [msid_numerisch]}
        data_dict.update({k: [v] for k, v in datetime_features.items()})
        new_data = pd.DataFrame(data_dict)

        all_data_frames.append(new_data)

    # Kombiniere alle einzelnen DataFrames zu einem finalen DataFrame
    final_df = pd.concat(all_data_frames, ignore_index=False)
    # Unbekannte MSID ausschliessen
    unknown_categories = ['103002', '098002', '106002', '107004', '108005', '100001', '104001', '100002', '101006', '099001', '107003', '098001', '101005', '106001', '103001', '099002', '102002', '104002', '102001']
    
    # Filtere das DataFrame, um nur bekannte Kategorien zu behalten
    filtered_df = final_df[final_df['MSIDNumerisch'].isin(unknown_categories)]
    filtered_df['AnzFahrzeuge'] = 0
    final_df = final_df[~final_df['MSIDNumerisch'].isin(unknown_categories)]
    
    # Wende das Preprocessing an
    prepared_data = preprocessor.transform(final_df)
    
    return prepared_data



