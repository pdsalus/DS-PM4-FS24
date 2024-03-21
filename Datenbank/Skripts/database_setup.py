#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Initialisierung Datenbank


Created on Tue Mar 19 21:09:00 2024

@author: larsschneckenburger
"""

import os
from datetime import datetime
from pony.orm import *


# Basispfad zum Repository
repo_base_path = "/Users/larsschneckenburger/GitHub/Repository/DS-PM4-FS24"

# Konfiguriere die Pfade für spezifische Dateien basierend auf dem Repositorypfad
db_file = os.path.join(repo_base_path, "Datenbank","DB_PM4.db")


# Definiere den Pfad und den Namen deiner SQLite-Datenbank
db = Database()


# Definierung Entitäten (Tabellen)
class Standorte(db.Entity):
    StandortID = PrimaryKey(str)
    StandortName = Required(str)
    Zählstellen = Set('Zählstellen')  # Jeder Standort kann mehrere Zählstellen haben
    Messungen = Set('Messungen')  # Optional, wenn Umweltdaten an Standorten erfasst werden

class Zählstellen(db.Entity):
    ZSID = PrimaryKey(str)
    ZSName = Required(str)
    Standort = Required(Standorte)  # Fremdschlüssel, verweist auf Standorte
    Messstellen = Set('Messstellen')  # Eine Zählstelle kann mehrere Messstellen haben

class Messstellen(db.Entity):
    MSID = PrimaryKey(str)
    MSName = Required(str)
    Achse = Optional(str)
    HNr = Optional(str)
    Hoehe = Optional(str)
    EKoord = Optional(float)
    NKoord = Optional(float)
    Richtung = Optional(str)
    Knummer = Optional(int)
    Kname = Optional(str)
    AnzDetektoren = Optional(int)
    D1ID = Optional(str)
    D2ID = Optional(str)
    D3ID = Optional(str)
    D4ID = Optional(str)
    Zählstelle = Required(Zählstellen)  # Jede Messstelle ist genau einer Zählstelle zugeordnet
    Verkehrszählungen = Set('Verkehrszählungen')  # Eine Messstelle kann mehrere Verkehrszählungen haben

class Verkehrszählungen(db.Entity):
    MessungID = PrimaryKey(str)
    MessungDatZeit = Required(datetime)
    LieferDat = Required(datetime)
    AnzFahrzeuge = Required(int)
    AnzFahrzeugeStatus = Required(str)
    Messstelle = Required(Messstellen)  # Fremdschlüssel, verweist auf Messstellen

class Messungen(db.Entity):
    MessungID = PrimaryKey(str)
    Datum = Required(datetime)
    Parameter = Required(str)
    Intervall = Required(str)
    Einheit = Required(str)
    Wert = Required(float)
    Status = Required(str)
    Standort = Required(Standorte)  # Fremdschlüssel, verweist auf Standorte

class Ereignisse(db.Entity):
    EreignisID = PrimaryKey(str)
    StartDatum = Required(datetime)
    EndDatum = Required(datetime)
    Zusammenfassung = Required(str)

# Datenbank binden und Mapping generieren
def bind_and_generate_mapping(db_file):
    db.bind(provider='sqlite', filename=db_file, create_db=True)
    db.generate_mapping(create_tables=True)


if __name__ == "__main__":
    bind_and_generate_mapping(db_file)

