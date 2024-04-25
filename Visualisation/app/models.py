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

def get_number_vehicles(db_path, datum, zeit):
    """
    Lade Verkehrsstandorte und Anzahl Fahrzeuge aus der SQLite-Datenbank.
    """
    # Verbindung zur SQLite-Datenbank herstellen
    conn = sqlite3.connect(db_path)
    try:
        # Koordinaten der Standorte laden
        standorte_query = """
        SELECT Standorte.StandortID, Standorte.EKoord, Standorte.NKoord, Messstellen.MSID, Verkehrszählungen.AnzFahrzeuge
        FROM Verkehrszählungen
        JOIN Messstellen ON Verkehrszählungen.MSID = Messstellen.MSID
        JOIN Standorte ON Messstellen.StandortID = Standorte.StandortID
        WHERE Standorte.Messobjekt = 'Verkehr'
        AND Verkehrszählungen.MessungDatum = ?
        AND Verkehrszählungen.MessungZeit = ?
        GROUP BY Standorte.StandortID
        """
        
        # Ausführen der Abfrage mit den Parametern 'datum' und 'zeit'
        cursor = conn.cursor()
        cursor.execute(standorte_query, (datum, zeit))
        results = cursor.fetchall()

        # Spaltennamen abrufen für das DataFrame
        columns = [col[0] for col in cursor.description]

        standorte_df = pd.DataFrame(results, columns=columns)

        # Erstellen eines Transformers, um von CH1903+/LV95 nach WGS84 zu konvertieren
        transformer = Transformer.from_crs("epsg:2056", "epsg:4326", always_xy=True)

        # Füge transformierte Koordinaten als neue Spalten hinzu
        for i in range(len(standorte_df)):
            lat, lng = transformer.transform(standorte_df.iloc[i]['EKoord'], standorte_df.iloc[i]['NKoord'])
            standorte_df.at[i, 'WGS84_Lat'] = lat
            standorte_df.at[i, 'WGS84_Lng'] = lng

    finally:
        cursor.close()
        conn.close()
    return standorte_df