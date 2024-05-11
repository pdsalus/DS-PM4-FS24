#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Routes

Created on Mon Oct 16 15:56:28 2023

Defines the routing logic for the E-Drive Flask application, handling rendering of pages,
fetching of data for maps and charts, user authentication, and session management.

@author: larsschneckenburger
"""

import folium
import os
import pandas as pd
from folium.plugins import HeatMap
from flask import render_template, request
from markupsafe import Markup
from flask import jsonify
from app import app
from .models import get_traffic_sites, get_number_vehicles
import sqlite3
from flask import send_from_directory
from flask import abort
from joblib import load
from tensorflow.keras.models import load_model
from datetime import datetime
from tensorflow.keras.losses import MeanSquaredError


# Basispfad zum Repository
repo_base_path = "C:/Users/Colly/OneDrive - ZHAW/Desktop/zhaw/2406_Semester 6.0/pm4 big data/DS-PM4-FS24-main"
db_file = os.path.join(repo_base_path, "Datenbank", "DB_PM4.db")
model_path = os.path.join(repo_base_path, "Model","Model 2", "modell_verkehrsprognose_zh.h5")
preprocessor_path = os.path.join(repo_base_path, "Model", "Model 2", "preprocessor.joblib")

mse_loss = MeanSquaredError()

@app.route('/')
def index():
    now = datetime.now()
    datum = now.strftime('%Y-%m-%d')
    zeit = now.strftime('%H:00:00')  # Stunde mit Null Minuten und Sekunden

    verkehrsdichte_df = get_number_vehicles(db_file, datum, zeit, model_path, preprocessor_path)
    
    # Erstelle die Heatmap (ähnlich wie in der simulator.html Route)
    m = folium.Map(location=[47.3769, 8.5417], zoom_start=12)
    for i in range(len(verkehrsdichte_df)):
        folium.Marker(
            location=[verkehrsdichte_df.iloc[i]['WGS84_Lng'], verkehrsdichte_df.iloc[i]['WGS84_Lat']],
            popup=f"MSID: {verkehrsdichte_df.iloc[i]['MSID']}, AnzFahrzeuge: {verkehrsdichte_df.iloc[i]['AnzFahrzeuge']}",
        ).add_to(m)
    HeatMap(verkehrsdichte_df[['WGS84_Lng', 'WGS84_Lat', 'AnzFahrzeuge']].values).add_to(m)

    m = m._repr_html_()  # Konvertiere die Karte in eine HTML-Darstellung

    return render_template('index.html', m=m)


@app.route('/simulator', methods=['GET', 'POST'])
def simulator():
    """Render the map page that displays the charging stations."""
    # Standardantwort für GET-Anfragen
    if request.method == 'GET':
        return render_template('simulator.html')

    if request.method == 'POST':
        # Hier Daten aus dem Formular extrahieren
        jahr = request.form.get('year')
        monat = request.form.get('month')
        tag = request.form.get('day')
        stunde = request.form.get('hour')

        monat = monat.zfill(2)
        tag = tag.zfill(2)
        stunde = stunde.zfill(2)
        
        # Formatieren Sie die Strings zu einem Datum- und Zeitformat
        datum = f"{jahr}-{monat}-{tag}"
        zeit = f"{stunde}:00:00"

        # Lade die Standortdaten aus der Datenbank
        verkehrsdichte_df = get_number_vehicles(db_file, datum, zeit, model_path, preprocessor_path)

        # Karte erstellen
        m = folium.Map(location=[47.3769, 8.5417], zoom_start=12)
    
        # Füge Marker hinzu
        for i in range(len(verkehrsdichte_df)):
            folium.Marker(
                location=[verkehrsdichte_df.iloc[i]['WGS84_Lng'], verkehrsdichte_df.iloc[i]['WGS84_Lat']],
                popup=f"MSID: {verkehrsdichte_df.iloc[i]['MSID']}, AnzFahrzeuge: {verkehrsdichte_df.iloc[i]['AnzFahrzeuge']}",
            ).add_to(m)
        
        heat_data = [[row['WGS84_Lng'], row['WGS84_Lat'], row['AnzFahrzeuge']] for index, row in verkehrsdichte_df.iterrows()]
        HeatMap(heat_data).add_to(m)

        # Karte in HTML umwandeln
        m = m._repr_html_()
        return render_template('simulator.html', m=m)

# Funktion, die eine Karte mit Markern erstellt
def create_map_with_markers():
    """Generates a map with markers from database locations."""
    standorte_df = get_traffic_sites(db_file)
    m = folium.Map(location=[47.3769, 8.5417], zoom_start=12)
    for i in range(len(standorte_df)):
        folium.Marker(
            location=[standorte_df.iloc[i]['WGS84_Lng'], standorte_df.iloc[i]['WGS84_Lat']],
            popup=f"MSID: {standorte_df.iloc[i]['MSID']}"
        ).add_to(m)
    return m._repr_html_()

# Route für die Map-Seite
@app.route('/map')
def map():
    map_html = create_map_with_markers()
    return render_template('map.html', m=map_html)

# Route für die Statistics-Seite
@app.route('/statistics')
def statistics():
    map_html = create_map_with_markers()
    return render_template('statistics.html', m=map_html)


@app.route('/get_messstellen')
def get_messstellen():
    # Verbindung zur Datenbank herstellen
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    # SQL-Abfrage ausführen
    cursor.execute("SELECT DISTINCT MSID FROM Verkehrszählungen")
    messstellen = cursor.fetchall()  # Ergebnisse holen

    # Ergebnisliste vorbereiten
    messstellen_list = [msid[0] for msid in messstellen]  # List comprehension, um Tupel in Liste umzuwandeln

    # Ressourcen freigeben
    cursor.close()
    conn.close()

    # Messstellen als JSON zurückgeben
    return jsonify(messstellen=messstellen_list)

@app.route('/get_plot/<msid>')
def get_plot(msid):
    plot_folder = os.path.join(repo_base_path, "plots")
    filepath = os.path.join(plot_folder, f'{msid}.png')
    if os.path.exists(filepath):
        return send_from_directory(plot_folder, f'{msid}.png')
    else:
        return "Plot nicht gefunden", 404

@app.route('/get_combined_plot/combined')
def get_combined_plot():
    plot_folder = os.path.join(repo_base_path, "plots")
    filepath = os.path.join(plot_folder, 'combined.png')
    if os.path.exists(filepath):
        return send_from_directory(plot_folder, 'combined.png')
    else:
        return "Plot nicht gefunden", 404

@app.route('/get_compared_plot/<msid1>_<msid2>')
def get_compared_plot(msid1, msid2):
    plot_folder = os.path.join(repo_base_path, "plots")
    # Assuming the plot filename follows the format "MSID1_MSID2.png"
    filename = f'{msid1}_{msid2}.png'
    filepath = os.path.join(plot_folder, filename)
    if os.path.exists(filepath):
        return send_from_directory(plot_folder, filename)
    else:
        return jsonify({"error": "Plot not found"}), 404
