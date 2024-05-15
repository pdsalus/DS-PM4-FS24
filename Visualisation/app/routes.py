#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Routes

Erstellt: 16. Oktober 2023
Autor: Lars Schneckenburger

Beschreibung:
Definiert die Routing-Logik für die E-Drive Flask-Webanwendung. Das Routing umfasst die Darstellung von Seiten,
das Abrufen von Daten für Karten und Diagramme, die Benutzerauthentifizierung und die Sitzungsverwaltung.
"""

# Importieren der benötigten Bibliotheken und Module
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


# Definition von Pfaden für die Datenbank und Modelldateien
repo_base_path = "/Users/larsschneckenburger/GitHub/Repository/DS-PM4-FS24"
db_file = os.path.join(repo_base_path, "Datenbank", "DB_PM4.db")
model_path = os.path.join(repo_base_path, "Model", "Model 2", "modell_verkehrsprognose_zh.h5")
preprocessor_path = os.path.join(repo_base_path, "Model", "Model 2", "preprocessor.joblib")

# Definition eines Loss-Objekts für Modellbewertungen
mse_loss = MeanSquaredError()


@app.route('/')
def index():
    """
    Diese Route dient als Startseite der Webanwendung und zeigt eine interaktive Heatmap der aktuellen Verkehrsdichte.
    
    Funktion:
    - Ermittelt das aktuelle Datum und die genaue Stunde, um die relevanten Verkehrsdaten abzufragen.
    - Ruft die Verkehrsdichte-Daten von der Datenbank über die Funktion `get_number_vehicles()` ab.
    - Erstellt eine interaktive Karte mit Markern und einer Heatmap, die die Verkehrsdichten anzeigt.

    Rückgabe:
    - Rendert die `index.html` mit der eingebetteten Karte als HTML-String.
    """
    # Ermitteln des aktuellen Datums und der aktuellen Stunde
    now = datetime.now()
    datum = now.strftime('%Y-%m-%d')
    zeit = now.strftime('%H:00:00')  # Setzt die Minute und Sekunde auf Null für konsistente Datenabfragen

    # Abfragen der Verkehrsdichten von der Datenbank unter Verwendung des aktuellen Datums und der Zeit
    verkehrsdichte_df = get_number_vehicles(db_file, datum, zeit, model_path, preprocessor_path)
    
    # Initialisierung der Karte mit Zürich als Zentrum
    m = folium.Map(location=[47.3769, 8.5417], zoom_start=12)
    
    # Hinzufügen von Markern zur Karte für jede Verkehrsstelle in den Daten
    for i in range(len(verkehrsdichte_df)):
        folium.Marker(
            location=[verkehrsdichte_df.iloc[i]['WGS84_Lng'], verkehrsdichte_df.iloc[i]['WGS84_Lat']],
            popup=f"MSID: {verkehrsdichte_df.iloc[i]['MSID']}, AnzFahrzeuge: {verkehrsdichte_df.iloc[i]['AnzFahrzeuge']}",
        ).add_to(m)
    
    # Hinzufügen der Heatmap-Darstellung zur Karte basierend auf den Längen-, Breitengraden und der Anzahl der Fahrzeuge
    HeatMap(verkehrsdichte_df[['WGS84_Lng', 'WGS84_Lat', 'AnzFahrzeuge']].values).add_to(m)

    # Konvertierung der Karte in eine HTML-String Darstellung für das Einbetten in die Webseite
    m = m._repr_html_()

    # Rückgabe der gerenderten HTML-Seite mit der interaktiven Karte
    return render_template('index.html', m=m)


@app.route('/simulator', methods=['GET', 'POST'])
def simulator():
    """
    Behandelt die 'simulator' Seite, die eine interaktive Karte zur Visualisierung von Verkehrsinformationen zeigt.
    
    Funktionen:
    - GET: Zeigt die Standardansicht der Karte ohne spezifische Daten.
    - POST: Verarbeitet Benutzereingaben, um spezifische Verkehrsdaten anzuzeigen, basierend auf Datum und Uhrzeit.

    Rückgabe:
    - Rendert die 'simulator.html' mit oder ohne eingebettete Karte, abhängig von der Anfrage.
    """
    # Standardantwort für GET-Anfragen, lädt die Basisseite
    if request.method == 'GET':
        return render_template('simulator.html')

    if request.method == 'POST':
        # Extraktion und Formatierung der Datum- und Zeitdaten aus dem Formular
        jahr = request.form.get('year')
        monat = request.form.get('month').zfill(2)  # Fügt führende Nullen hinzu, falls nötig
        tag = request.form.get('day').zfill(2)
        stunde = request.form.get('hour').zfill(2)
        
        # Zusammenstellung der Datum- und Zeitstrings für die Datenabfrage
        datum = f"{jahr}-{monat}-{tag}"
        zeit = f"{stunde}:00:00"

        # Abrufen der Verkehrsdichte-Daten aus der Datenbank basierend auf den eingegebenen Datum- und Zeitwerten
        verkehrsdichte_df = get_number_vehicles(db_file, datum, zeit, model_path, preprocessor_path)

        # Erstellung der Folium-Karte mit initialer Positionierung auf Zürich
        m = folium.Map(location=[47.3769, 8.5417], zoom_start=12)
    
        # Hinzufügen von Markern für jede Verkehrsstelle in den Daten
        for i in range(len(verkehrsdichte_df)):
            folium.Marker(
                location=[verkehrsdichte_df.iloc[i]['WGS84_Lng'], verkehrsdichte_df.iloc[i]['WGS84_Lat']],
                popup=f"MSID: {verkehrsdichte_df.iloc[i]['MSID']}, AnzFahrzeuge: {verkehrsdichte_df.iloc[i]['AnzFahrzeuge']}",
            ).add_to(m)
        
        # Erstellen einer Heatmap aus den Verkehrsdichte-Daten
        heat_data = [[row['WGS84_Lng'], row['WGS84_Lat'], row['AnzFahrzeuge']] for index, row in verkehrsdichte_df.iterrows()]
        HeatMap(heat_data).add_to(m)

        # Konvertierung der Karte in einen HTML-String zur Einbettung in die Webseite
        m = m._repr_html_()
        
        # Rückgabe der gerenderten Seite mit der interaktiven Karte
        return render_template('simulator.html', m=m)


def create_map_with_markers():
    """
    Erstellt eine interaktive Karte mit Markern für Verkehrsmessstellen.
    
    Funktion:
    - Holt Daten zu Verkehrsmessstellen aus der Datenbank.
    - Erzeugt eine Folium-Karte zentriert auf Zürich.
    - Platziert Marker auf der Karte für jede Messstelle, die in der Datenbank gefunden wurde.
    
    Rückgabe:
    - Gibt die Karte als HTML-String zurück, der direkt in HTML-Seiten eingebettet werden kann.
    """
    # Abruf der Standortdaten der Verkehrsmessstellen aus der Datenbank
    standorte_df = get_traffic_sites(db_file)
    
    # Initialisierung der Karte mit einem Startpunkt und Zoomlevel
    m = folium.Map(location=[47.3769, 8.5417], zoom_start=12)
    
    # Schleife über die Datenrahmen-Zeilen, um Marker für jede Verkehrsmessstelle zu setzen
    for i in range(len(standorte_df)):
        # Erstellung eines Markers an der Position jeder Messstelle
        folium.Marker(
            location=[standorte_df.iloc[i]['WGS84_Lng'], standorte_df.iloc[i]['WGS84_Lat']],
            popup=f"MSID: {standorte_df.iloc[i]['MSID']}"  # Popup-Fenster, das zusätzliche Informationen anzeigt
        ).add_to(m)
    
    # Konvertierung der Karte in einen HTML-String, um sie in eine Web-Seite einbetten zu können
    return m._repr_html_()


@app.route('/map')
def map():
    """
    Route zur Anzeige der Karten-Seite der Webanwendung.
    
    Funktion:
    - Ruft die Funktion 'create_map_with_markers()' auf, um eine interaktive Karte zu generieren,
      die Marker für verschiedene Verkehrsmessstellen enthält.
    - Rendert die 'map.html' Vorlage und übergibt die generierte Karte als HTML-String.

    Rückgabe:
    - Gibt die gerenderte HTML-Seite zurück, die die interaktive Karte enthält, eingebettet in das Layout der Anwendung.
    """
    # Generiere die Karte mit Markern für die Verkehrsmessstellen
    map_html = create_map_with_markers()
    
    # Rendere die Vorlage 'map.html' mit der erstellten Karte
    return render_template('map.html', m=map_html)


@app.route('/statistics')
def statistics():
    """
    Route zur Anzeige der Statistik-Seite der Webanwendung.
    
    Funktion:
    - Verwendet dieselbe Funktion 'create_map_with_markers()' wie die Map-Seite, um Konsistenz in den angezeigten
      Verkehrsinformationen zu gewährleisten.
    - Rendert die 'statistics.html' Vorlage und übergibt die gleiche generierte Karte als HTML-String.

    Rückgabe:
    - Gibt die gerenderte HTML-Seite zurück, die neben statistischen Daten die interaktive Karte enthält.
    """
    # Generiere die Karte mit Markern, die auf der Statistik-Seite verwendet wird
    map_html = create_map_with_markers()
    
    # Rendere die Vorlage 'statistics.html' mit der erstellten Karte
    return render_template('statistics.html', m=map_html)


@app.route('/get_messstellen')
def get_messstellen():
    """
    Route zur Abfrage und Rückgabe aller einzigartigen Messstellen-IDs aus der Verkehrszähldatenbank.
    
    Funktion:
    - Stellt eine Verbindung zur SQLite-Datenbank her und führt eine SQL-Abfrage aus, um alle
      unterschiedlichen Messstellen-IDs (MSID) zu erhalten.
    - Schließt die Datenbankverbindung ordnungsgemäß nach dem Abruf der Daten.
    
    Rückgabe:
    - Gibt eine JSON-Liste der einzigartigen Messstellen-IDs zurück.
    """
    # Verbindung zur Datenbank herstellen
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    # SQL-Abfrage ausführen, um alle einzigartigen MSIDs zu erhalten
    cursor.execute("SELECT DISTINCT MSID FROM Verkehrszählungen")
    messstellen = cursor.fetchall()

    # Vorbereiten der Ergebnisliste, Konvertierung von Tupeln zu einer Liste
    messstellen_list = [msid[0] for msid in messstellen]

    # Freigeben der Datenbankressourcen
    cursor.close()
    conn.close()

    # Rückgabe der Messstellen als JSON
    return jsonify(messstellen=messstellen_list)


@app.route('/get_plot/<msid>')
def get_plot(msid):
    """
    Route zum Senden einer Plot-Datei für eine spezifische Messstellen-ID (MSID) als Bild.
    
    Funktion:
    - Überprüft, ob eine Plot-Datei für die angegebene MSID im 'plots' Verzeichnis vorhanden ist.
    - Wenn die Datei vorhanden ist, wird sie zum Client gesendet.
    - Wenn die Datei nicht gefunden wird, gibt die Route einen 404-Fehler zurück.
    
    Rückgabe:
    - Sendet eine Bilddatei, wenn verfügbar, oder einen 404-Fehler, wenn die Datei nicht gefunden wird.
    """
    # Festlegen des Pfads zum Plot-Verzeichnis und der spezifischen Datei
    plot_folder = os.path.join(repo_base_path, "plots")
    filepath = os.path.join(plot_folder, f'{msid}.png')

    # Überprüfung, ob der spezifische Plot existiert und Rückgabe der Datei
    if os.path.exists(filepath):
        return send_from_directory(plot_folder, f'{msid}.png')
    else:
        return "Plot nicht gefunden", 404


@app.route('/get_combined_plot/combined')
def get_combined_plot():
    """
    Route zum Abrufen und Senden eines kombinierten Plots, der im Verzeichnis 'plots' gespeichert ist.

    Funktion:
    - Überprüft, ob die Datei 'combined.png' im Plot-Verzeichnis vorhanden ist.
    - Sendet die Datei an den Client, wenn sie existiert.
    - Gibt eine Fehlermeldung zurück, wenn die Datei nicht gefunden wird.

    Rückgabe:
    - Sendet die Bilddatei 'combined.png' oder einen 404-Fehler mit einer Fehlermeldung.
    
    Verwendung:
    - Wird von der Frontend-Anwendung aufgerufen, um einen kombinierten Plot für die gesamte Analyse darzustellen,
      der in visuellen Dashboards oder Berichten verwendet wird.
    """
    # Definiere den Pfad zum Verzeichnis und zur Datei
    plot_folder = os.path.join(repo_base_path, "plots")
    filepath = os.path.join(plot_folder, 'combined.png')

    # Überprüfe, ob die Datei vorhanden ist und sende sie zurück oder melde einen Fehler
    if os.path.exists(filepath):
        return send_from_directory(plot_folder, 'combined.png')
    else:
        return "Plot nicht gefunden", 404


@app.route('/get_compared_plot/<msid1>_<msid2>')
def get_compared_plot(msid1, msid2):
    """
    Route zum Abrufen und Senden eines vergleichenden Plots für zwei spezifische Messstellen-IDs (MSID1 und MSID2).

    Funktion:
    - Überprüft, ob eine Plot-Datei, die das Vergleichsergebnis von zwei Messstellen darstellt, vorhanden ist.
    - Der erwartete Dateiname folgt dem Format 'MSID1_MSID2.png'.
    - Sendet die Datei an den Client, wenn sie vorhanden ist.
    - Gibt eine JSON-Antwort mit einem Fehler zurück, wenn die Datei nicht gefunden wird.

    Rückgabe:
    - Sendet die spezifische Bilddatei oder einen JSON-Fehler mit einem 404-Status.

    Verwendung:
    - Ermöglicht es Benutzern, spezifische vergleichende Analysen zwischen zwei Verkehrsdatenpunkten
      über die Webanwendung abzurufen.
    """
    # Definiere den Pfad zum Verzeichnis und zur spezifischen Plot-Datei
    plot_folder = os.path.join(repo_base_path, "plots")
    filename = f'{msid1}_{msid2}.png'
    filepath = os.path.join(plot_folder, filename)

    # Überprüfe, ob der spezifische Plot existiert und sende ihn zurück oder melde einen Fehler
    if os.path.exists(filepath):
        return send_from_directory(plot_folder, filename)
    else:
        return jsonify({"error": "Plot not found"}), 404

