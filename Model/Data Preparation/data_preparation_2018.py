#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prepair data for model (Years 2018-2023, da Ferientage nur bis 2018)


Dieses Skript bereitet Daten für die Modellierung vor. Es extrahiert und verarbeitet Verkehrszählungsdaten,
Umweltdaten und Informationen zu Ferientagen für die Jahre 2018 bis 2023 aus einer SQLite-Datenbank.
Die aufbereiteten Daten werden für spätere Analysezwecke in einer HDF5-Datei gespeichert.
"""

import sqlite3
import os
import pandas as pd
import numpy as np

# Basispfad zum Repository
repo_base_path = "/Users/larsschneckenburger/GitHub/Repository/DS-PM4-FS24"

# Konfiguriere den Pfad zur SQLite-Datenbank
db_file = os.path.join(repo_base_path, "Datenbank", "DB_PM4.db")

# Stelle eine Verbindung zur SQLite-Datenbank her
conn = sqlite3.connect(db_file)


# SQL-Abfrage, um Verkehrszählungsdaten zusammen mit ZSID zu erhalten
query = """
SELECT MSID, AnzFahrzeuge, MessungDatum, MessungZeit
FROM Verkehrszählungen
WHERE MessungDatum BETWEEN '2018-01-01' AND '2023-12-31'
"""
verkehrszählung_df = pd.read_sql_query(query, conn)

# MSID in numerischen Wert umwandeln
verkehrszählung_df['MSIDNumerisch'] = verkehrszählung_df['MSID'].str.extract('(\d{3})M(\d{3})')[0] + verkehrszählung_df['MSID'].str.extract('(\d{3})M(\d{3})')[1]

# Wochentag, Stunde und Kalenderwoche hinzufügen
# Stelle sicher, dass 'MessungDatum' und 'MessungZeit' korrekt als datetime und time Objekte konvertiert sind
verkehrszählung_df['MessungDatum'] = pd.to_datetime(verkehrszählung_df['MessungDatum'])
verkehrszählung_df['MessungZeit'] = pd.to_datetime(verkehrszählung_df['MessungZeit'], format='%H:%M:%S').dt.time

# Extrahiere zusätzliche Zeitinformationen
verkehrszählung_df['Stunde'] = pd.to_datetime(verkehrszählung_df['MessungZeit'], format='%H:%M:%S').dt.hour
verkehrszählung_df['Wochentag'] = verkehrszählung_df['MessungDatum'].dt.day_name()
verkehrszählung_df['WochentagNumerisch'] = verkehrszählung_df['MessungDatum'].dt.weekday
verkehrszählung_df['Kalenderwoche'] = verkehrszählung_df['MessungDatum'].dt.isocalendar().week
verkehrszählung_df['Kalenderwoche'] = verkehrszählung_df['Kalenderwoche'].astype(int)
verkehrszählung_df['Monat'] = verkehrszählung_df['MessungDatum'].dt.strftime('%B')
verkehrszählung_df['MonatNumerisch'] = verkehrszählung_df['MessungDatum'].dt.month
verkehrszählung_df['Jahr'] = verkehrszählung_df['MessungDatum'].dt.year


# Umweltdaten laden
query_umwelt = """
SELECT MessungDatum, MessungZeit, Parameter, Wert, Einheit
FROM Umweltdaten
WHERE MessungDatum BETWEEN '2018-01-01' AND '2023-12-31'
"""
df_umwelt = pd.read_sql_query(query_umwelt, conn)

# Umweltdaten: Mittelwert für jede Messzeit bilden
df_umwelt['MessungDatum'] = pd.to_datetime(df_umwelt['MessungDatum'])
df_umwelt['MessungZeit'] = pd.to_datetime(df_umwelt['MessungZeit'], format='%H:%M:%S').dt.time
df_umwelt_avg = df_umwelt.groupby(['MessungDatum', 'MessungZeit', 'Parameter']).agg({'Wert': 'mean'}).reset_index()

# Daten pivotieren
df_umwelt_pivot = df_umwelt_avg.pivot_table(index=['MessungDatum', 'MessungZeit'], columns='Parameter', values='Wert').reset_index()

# Daten zusammenführen
df_merged = pd.merge(verkehrszählung_df, df_umwelt_pivot, on=['MessungDatum', 'MessungZeit'], how='left')

# SQL-Abfrage, um Daten über Ferientage zu erhalten
query_ferien = """
SELECT StartDatum, EndDatum
FROM Ereignisse
"""

df_ferien = pd.read_sql_query(query_ferien, conn)

# Datumsspalten in datetime konvertieren
df_ferien['StartDatum'] = pd.to_datetime(df_ferien['StartDatum'])
df_ferien['EndDatum'] = pd.to_datetime(df_ferien['EndDatum'])

# Generiere eine Liste aller Ferientage
ferientage_liste = []
for _, row in df_ferien.iterrows():
    ferientage_liste.extend(pd.date_range(start=row['StartDatum'], end=row['EndDatum']).tolist())

# Erstelle einen DataFrame aus der Liste der Ferientage
df_ferientage = pd.DataFrame(ferientage_liste, columns=['Ferientag'])
df_ferientage['Ferientag'] = pd.to_datetime(df_ferientage['Ferientag'])

# Entfernen von Duplikaten
df_ferientage = df_ferientage.drop_duplicates()

# Füge eine Kennzeichnung hinzu, um Ferientage zu identifizieren
df_ferientage['IstFerientag'] = 1

# Merge df_merged mit df_ferientage, um Ferientage zu kennzeichnen
df_merged = pd.merge(df_merged, df_ferientage, left_on='MessungDatum', right_on='Ferientag', how='left')

# Ersetze NaNs durch 0, um Nicht-Ferientage zu kennzeichnen
df_merged['IstFerientag'].fillna(0, inplace=True)

# Entferne die Spalte 'Ferientag', falls sie nicht benötigt wird
df_merged.drop(columns=['Ferientag'], inplace=True)

# Konvertiere 'MessungZeit' in einen String
df_merged['MessungZeit'] = df_merged['MessungZeit'].astype(str)

# Speichere df_merged in einer HDF5-Datei
df_merged.to_hdf('data_model.h5', key='df_2018', mode='a', format='table', complevel=9)


