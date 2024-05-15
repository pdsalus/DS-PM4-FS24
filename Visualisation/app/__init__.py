#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Init File

Autor: Lars Schneckenburger

Dieses Skript initialisiert die Flask-Anwendung. Es erstellt eine Instanz der Flask-Klasse,
die als zentrales Objekt für die Anwendung dient. Nachdem diese Instanz erstellt wurde,
werden die Routen aus dem Modul 'routes' importiert, welche die verschiedenen URLs
darstellen, auf die die Anwendung reagiert.
"""

# Import der Flask-Klasse aus dem Flask-Paket
from flask import Flask
import os

# Erstellen eines zufälligen Geheimschlüssels für die Sitzungsverwaltung
secret_key = os.urandom(16)

# Erstellen einer Instanz der Flask-Klasse
# Diese Instanz fungiert als WSGI-Anwendung und ist das zentrale Objekt unserer Flask-Anwendung
app = Flask(__name__)
app.secret_key = secret_key  # Setzen des Geheimschlüssels für sichere Client-Sitzungen

# Import des Routenmoduls
# Dieser Import befindet sich hier, um zirkuläre Importe zu vermeiden, da 'routes' ebenfalls die 'app'-Instanz importieren muss
# Das Modul 'routes' enthält die verschiedenen URL-Regeln, auf die die Anwendung reagieren wird
from app import routes
