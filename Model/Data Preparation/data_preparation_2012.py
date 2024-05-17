#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prepair data for model (Years 2012-2023)


Dieses Skript bereitet Daten für die Modellierung vor. Es extrahiert Verkehrszählungs- und Umweltdaten aus einer SQLite-Datenbank,
führt eine Vorverarbeitung durch, indem es numerische IDs, Zeitattribute und Umweltparameter hinzufügt, und speichert die
aufbereiteten Daten in einer HDF5-Datei für schnellen Zugriff und Analyse.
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
"""
verkehrszählung_df = pd.read_sql_query(query, conn)

# MSID in numerischen Wert umwandeln
verkehrszählung_df['MSIDNumerisch'] = verkehrszählung_df['MSID'].str.extract('(\d{3})M(\d{3})')[0] + verkehrszählung_df['MSID'].str.extract('(\d{3})M(\d{3})')[1]

# Wochentag, Stunde und Kalenderwoche hinzufügen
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


# Konvertiere 'MessungZeit' in einen String
df_merged['MessungZeit'] = df_merged['MessungZeit'].astype(str)

# Speichere df_merged in einer HDF5-Datei
df_merged.to_hdf('data_model.h5', key='df_2012', mode='w', format='table', complevel=9)


