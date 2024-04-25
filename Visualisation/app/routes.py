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

from flask import render_template
from app import app
from .models import get_traffic_sites

# Basispfad zum Repository
repo_base_path = "/Users/larsschneckenburger/GitHub/Repository/DS-PM4-FS24"
db_file = os.path.join(repo_base_path, "Datenbank", "DB_PM4.db")


@app.route('/')
def index():
    """Render the main page of the application."""
    return render_template('index.html')

@app.route('/map')
def make_map():
    """Render the map page that displays the charging stations."""
    # Lade die Standortdaten aus der Datenbank
    standorte_df = get_traffic_sites(db_file)

    # Karte erstellen
    m = folium.Map(location=[47.3769, 8.5417], zoom_start=12)

    # Füge Marker hinzu
    for idx, row in standorte_df.iterrows():
        folium.Marker(
            [row['NKoord'], row['EKoord']],
            popup=row['StandortID']
        ).add_to(m)

    # Karte in HTML umwandeln
    m = m._repr_html_()
    return render_template('map.html', m=m)


@app.route('/statistics')
def statistics():
    """Render the statistics page with charts and data analysis."""
    return render_template('statistics.html')

