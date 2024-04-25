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


from folium.plugins import HeatMap
from flask import render_template, request
from app import app
from .models import get_traffic_sites, get_number_vehicles

# Basispfad zum Repository
repo_base_path = "/Users/larsschneckenburger/GitHub/Repository/DS-PM4-FS24"
db_file = os.path.join(repo_base_path, "Datenbank", "DB_PM4.db")


@app.route('/')
def index():
    """Render the main page of the application."""
    return render_template('index.html')

@app.route('/map')
def map():
    """Render the map page that displays the charging stations."""
    # Lade die Standortdaten aus der Datenbank
    standorte_df = get_traffic_sites(db_file)

    # Karte erstellen
    m = folium.Map(location=[47.3769, 8.5417], zoom_start=12)

    # Füge Marker hinzu
    for i in range(len(standorte_df)):
        folium.Marker(
            location=[standorte_df.iloc[i]['WGS84_Lng'], standorte_df.iloc[i]['WGS84_Lat']],
            popup=f"MSID: {standorte_df.iloc[i]['MSID']}",
        ).add_to(m)

    # Karte in HTML umwandeln
    m = m._repr_html_()
    return render_template('map.html', m=m)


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
        verkehrsdichte_df = get_number_vehicles(db_file, datum, zeit)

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


@app.route('/statistics')
def statistics():
    """Render the statistics page with charts and data analysis."""
    return render_template('statistics.html')

