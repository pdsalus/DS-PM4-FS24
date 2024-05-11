#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sun Apr 21 22:49:18 2024

@author: larsschneckenburger
"""

import os
import pandas as pd
from joblib import load
from tensorflow.keras.models import load_model
from datetime import datetime
from tensorflow.keras.losses import MeanSquaredError




class Verkehrsprognose:
    def __init__(self, model_path, preprocessor_path):
        self.model = load_model(model_path, custom_objects={'mse': mse_loss})
        self.preprocessor = load(preprocessor_path)

    def process_datetime(self, datum, zeit):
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
        # MSID verarbeiten, um MSIDNumerisch zu extrahieren
        msid_numerisch = msid[1:4] + msid[5:8]
        
        # Datum und Zeit verarbeiten
        datetime_features = self.process_datetime(datum, zeit)
        
        data_dict = {
            'MSIDNumerisch': [msid_numerisch],
            **{k: [v] for k, v in datetime_features.items()}
        }
        new_data = pd.DataFrame(data_dict)
        print(new_data)
        return self.preprocessor.transform(new_data)

    def predict(self, msid, datum, zeit):
        X_new = self.prepare_data(msid, datum, zeit)
        prediction = self.model.predict(X_new)
        return prediction[0][0]


if __name__ == "__main__":
   # Definiere die Verlustfunktion explizit
    mse_loss = MeanSquaredError()
   
   # Basispfad zum Repository
    repo_base_path = "C:/Users/Colly/OneDrive - ZHAW/Desktop/zhaw/2406_Semester 6.0/pm4 big data/DS-PM4-FS24-main"
    model_path = os.path.join(repo_base_path, "Model", "Model 2", "modell_verkehrsprognose_zh.h5")
    preprocessor_path = os.path.join(repo_base_path, "Model", "Model 2", "preprocessor.joblib")

    # Vorhersage Klasse erstellen
    verkehrs_model = Verkehrsprognose(model_path, preprocessor_path)
    
    # Vorhersage Daten
    msid = "Z103M002"
    datum = "2023-01-01"
    zeit = "00:00:00"

    # Vorhersage
    prediction = verkehrs_model.predict(msid, datum, zeit)
    print('Vorhergesagte Fahrzeuganzahl:', prediction)
