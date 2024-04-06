#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Mar 21 20:23:02 2024

@author: larsschneckenburger
"""

import subprocess
import os

# Setze den Basispfad zum Repository
repo_base_path = "/Users/larsschneckenburger/GitHub/Repository/DS-PM4-FS24"

# Setze die Pfade zu den Skripten
verkehr_path = os.path.join(repo_base_path, "Datenbank", "Skripts", "database_loader_verkehrszählung.py")
wetter_path = os.path.join(repo_base_path, "Datenbank", "Skripts", "database_loader_wetterdaten.py")
schulferien_path = os.path.join(repo_base_path, "Datenbank", "Skripts", "database_loader_schulferien.py")

def run_script(script_path):
    subprocess.run(["python", script_path], check=True)

if __name__ == "__main__":
    try:
        # Führe das Skript für Verkehrszählung aus
        print(f"Starte {verkehr_path}")
        run_script(verkehr_path)
        
        # Führe das Skript für Wetterdaten aus
        print(f"Starte {wetter_path}")
        run_script(wetter_path)
        
        # Führe das Skript für Schulferien aus
        print(f"Starte {wetter_path}")
        run_script(schulferien_path)
        
        print("Skripte wurden erfolgreich ausgeführt.")
        
    except subprocess.CalledProcessError as e:
        print(f"Fehler beim Ausführen des Skripts: {e}")
