#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Datenbank Loader


Dieses Skript automatisiert die Ausführung verschiedener Datenladeskripte für ein Datenanalyseprojekt.
Es lädt Verkehrszählungsdaten, Wetterdaten und Schulferiendaten in eine Datenbank. Die Skripte werden
in einer spezifischen Reihenfolge aufgerufen, um sicherzustellen, dass alle Abhängigkeiten korrekt verwaltet werden.

"""

# Import der benötigten Bibliotheken
import subprocess
import os

# Definiere den Basispfad zum Repository
repo_base_path = "/Users/larsschneckenburger/GitHub/Repository/DS-PM4-FS24"

# Definiere die Pfade zu den Datenladeskripten
verkehr_path = os.path.join(repo_base_path, "Datenbank", "Skripts", "database_loader_verkehrszählung.py")
wetter_path = os.path.join(repo_base_path, "Datenbank", "Skripts", "database_loader_wetterdaten.py")
schulferien_path = os.path.join(repo_base_path, "Datenbank", "Skripts", "database_loader_schulferien.py")

def run_script(script_path):
    """
    Führt ein gegebenes Python-Skript über die subprocess.run-Methode aus.
    Wirft eine Ausnahme, wenn das Skript mit einem Fehler endet.

    Parameter:
    script_path (str): Der Pfad zum auszuführenden Skript.
    """
    subprocess.run(["python", script_path], check=True)

if __name__ == "__main__":
    try:
        # Ausführen des Verkehrszählungsdaten-Skripts
        print(f"Starte {verkehr_path}")
        run_script(verkehr_path)
        
        # Ausführen des Wetterdaten-Skripts
        print(f"Starte {wetter_path}")
        run_script(wetter_path)
        
        # Ausführen des Schulferiendaten-Skripts
        print(f"Starte {schulferien_path}")
        run_script(schulferien_path)
        
        print("Alle Skripte wurden erfolgreich ausgeführt.")
        
    except subprocess.CalledProcessError as e:
        print(f"Fehler beim Ausführen des Skripts: {e}")

