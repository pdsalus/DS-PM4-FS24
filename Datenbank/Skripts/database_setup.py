#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Datenbank Setup


Created on Tue Mar 19 21:09:00 2024

@author: larsschneckenburger
"""

import os
from datetime import date, datetime, time
from pony.orm import *

# Basispfad zum Repository
repo_base_path = "/Users/larsschneckenburger/GitHub/Repository/DS-PM4-FS24"

# Konfiguriere den Pfad zur SQLite-Datenbank
db_file = os.path.join(repo_base_path, "Datenbank", "DB_PM4.db")

# Initialisiere die Pony ORM Datenbank
db = Database()

# Definition der Entitäten
class Standorte(db.Entity):
    StandortID = PrimaryKey(str)  # Primärschlüssel
    StandortName = Required(str)
    Strasse = Required(str)
    HNr = Required(str)
    EKoord = Required(float)
    NKoord = Required(float)
    Messobjekt = Required(str)
    Messstelle = Set('Messstellen')  # Set von Messstellen
    Umweltdaten = Set('Umweltdaten')  # Set von Umweltdaten

class Messgruppe(db.Entity):
    Knummer = PrimaryKey(int)  # Primärschlüssel
    Kname = Required(str)
    Messstelle = Set('Messstellen')  # Set von Messstellen

class Zählstellen(db.Entity):
    ZSID = PrimaryKey(str)  # Primärschlüssel
    ZSName = Required(str)
    Messstelle = Set('Messstellen')  # Set von Messstellen

class Messstellen(db.Entity):
    MSID = PrimaryKey(str)  # Primärschlüssel
    Hoehe = Optional(str)
    Richtung = Optional(str)
    AnzDetektoren = Optional(int)
    D1ID = Optional(str)
    D2ID = Optional(str)
    D3ID = Optional(str)
    D4ID = Optional(str)
    StandortID = Required(Standorte)  # Fremdschlüssel, verweist auf Standorte
    Knummer = Required(Messgruppe)  # Fremdschlüssel, verweist auf Messgruppe
    ZSID = Required(Zählstellen)  # Fremdschlüssel, verweist auf Zählstelle
    Verkehrszählung = Set('Verkehrszählungen')  # Set von Verkehrszählungen

class Verkehrszählungen(db.Entity):
    MessungID = PrimaryKey(str)  # Primärschlüssel
    MessungDatum = Required(date)
    MessungZeit = Required(time)
    LieferDat = Required(datetime)
    AnzFahrzeuge = Required(int)
    AnzFahrzeugeStatus = Required(str)
    MSID = Required(Messstellen)  # Fremdschlüssel, verweist auf Messstellen

class Umweltdaten(db.Entity):
    MessungID = PrimaryKey(str)  # Primärschlüssel
    MessungDatum = Required(date)
    MessungZeit = Optional(time)
    Parameter = Required(str)
    Intervall = Required(str)
    Einheit = Required(str)
    Wert = Optional(float)
    Status = Required(str)
    StandortID = Required(Standorte)  # Fremdschlüssel, verweist auf Standorte

class Ereignisse(db.Entity):
    EreignisID = PrimaryKey(str)  # Primärschlüssel
    StartDatum = Required(datetime)
    EndDatum = Required(datetime)
    Zusammenfassung = Required(str)

# Datenbank an eine physische SQLite-Datei binden und das Mapping generieren
def bind_and_generate_mapping(db_file):
    db.bind(provider='sqlite', filename=db_file, create_db=True)
    db.generate_mapping(create_tables=True)

if __name__ == "__main__":
    bind_and_generate_mapping(db_file)

