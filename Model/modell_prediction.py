#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modell Prediction


Dieses Skript implementiert eine Klasse zur Vorhersage der Verkehrszählungen an einem spezifischen Messpunkt (MSID)
zu einem gegebenen Datum und Uhrzeit. Es nutzt ein vortrainiertes Keras-Modell und ein Vorverarbeitungsobjekt,
welches mit joblib geladen wird, um die Daten vor der Modellvorhersage entsprechend vorzubereiten.
"""

import os
import pandas as pd
from joblib import load
from tensorflow.keras.models import load_model
from datetime import datetime

class Verkehrsprognose:
    def __init__(self, model_path, preprocessor_path):
        """
        Initialisiert die Verkehrsprognoseklasse mit Modell- und Vorverarbeitungspfad.

        Args:
            model_path (str): Pfad zur Datei des gespeicherten Keras-Modells.
            preprocessor_path (str): Pfad zur Datei des Vorverarbeitungswerkzeugs.
        """
        self.model = load_model(model_path)
        self.preprocessor = load(preprocessor_path)

    def process_datetime(self, datum, zeit):
        """
        Wandelt das übergebene Datum und die Zeit in eine datetime-Objekt um und extrahiert relevante Merkmale.
        
        Args:
            datum (str): Datum im Format 'YYYY-MM-DD'.
            zeit (str): Zeit im Format 'HH:MM:SS'.
        
        Returns:
            dict: Enthält Stunde, WochentagNumerisch, Kalenderwoche und Jahr des Datums.
        """
        # Datum und Zeit in erforderliche Merkmale umwandeln
        datum_zeit_str = f"{datum} {zeit}"
        datum_zeit_obj = datetime.strptime(datum_zeit_str, '%Y-%m-%d %H:%M:%S')
        return {
            'Stunde': datum_zeit_obj.hour,
            'WochentagNumerisch': datum_zeit_obj.weekday(),
            'Kalenderwoche': datum_zeit_obj.isocalendar()[1],
            'Jahr': datum_zeit_obj.year
        }

    def prepare_data(self, msid, datum, zeit):
        """
        Bereitet die Daten für die Modellvorhersage vor.
        
        Args:
            msid (str): Messstellen-ID, von der die Verkehrszahlen vorhergesagt werden sollen.
            datum (str): Datum der Messung.
            zeit (str): Uhrzeit der Messung.
        
        Returns:
            DataFrame: Enthält vorverarbeitete Merkmale zur Eingabe in das Modell.
        """
        # MSID verarbeiten, um MSIDNumerisch zu extrahieren
        msid_numerisch = msid[1:4] + msid[5:8]
        
        # Datum und Zeit verarbeiten
        datetime_features = self.process_datetime(datum, zeit)
        
        data_dict = {
            'MSIDNumerisch': [msid_numerisch],
            **{k: [v] for k, v in datetime_features.items()}
        }
        new_data = pd.DataFrame(data_dict)
        return self.preprocessor.transform(new_data)

    def predict(self, msid, datum, zeit):
        """
        Führt die Verkehrszahlvorhersage durch.

        Args:
            msid (str): Messstellen-ID, von der die Verkehrszahlen vorhergesagt werden sollen.
            datum (str): Datum der Messung.
            zeit (str): Uhrzeit der Messung.

        Returns:
            float: Vorhergesagte Anzahl von Fahrzeugen.
        """
        X_new = self.prepare_data(msid, datum, zeit)
        prediction = self.model.predict(X_new)
        return prediction[0][0]


if __name__ == "__main__":
    # Basispfad zum Repository
    repo_base_path = "/Users/larsschneckenburger/GitHub/Repository/DS-PM4-FS24"
    model_path = os.path.join(repo_base_path, "Model", "Model 2", "modell_verkehrsprognose_zh.h5")
    preprocessor_path = os.path.join(repo_base_path, "Model", "Model 2", "preprocessor.joblib")

    # Vorhersage Klasse erstellen
    verkehrs_model = Verkehrsprognose(model_path, preprocessor_path)
    
    # Vorhersage Daten
    msid = "Z001M001"
    datum = "2023-01-01"
    zeit = "00:00:00"

    # Vorhersage
    prediction = verkehrs_model.predict(msid, datum, zeit)
    print('Vorhergesagte Fahrzeuganzahl:', prediction)
