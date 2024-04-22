#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sun Apr 21 22:49:18 2024

@author: larsschneckenburger
"""

import os
import pandas as pd
from tensorflow.keras.models import load_model
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from joblib import load

# Basispfad zum Repository
repo_base_path = "/Users/larsschneckenburger/GitHub/Repository/DS-PM4-FS24"

# Modell laden
model_path = os.path.join(repo_base_path, "Model", "modell_verkehrsprognose_zh.h5")
model = load_model(model_path)

# Preprocessor laden
preprocessor_path = os.path.join(repo_base_path, "Model", "preprocessor.joblib")
preprocessor = load(preprocessor_path)

# Vorverarbeitungs-Transformer, der während des Trainings verwendet wurde
categorical_features = ['MSIDNumerisch', 'Stunde', 'WochentagNumerisch', 'Kalenderwoche']
numerical_features = ['Jahr']

preprocessor = ColumnTransformer(
    transformers=[
        ('num', StandardScaler(), numerical_features),
        ('cat', OneHotEncoder(sparse=True), categorical_features)
    ])

# Daten vorbereiten
new_data = pd.DataFrame({
    'MSIDNumerisch': ['001001'],
    'Stunde': [0],
    'WochentagNumerisch': [6],
    'Kalenderwoche': [52],
    'Jahr': [2023]
})

# Vorverarbeitungsprozess auf die neuen Daten anwenden
X_new = preprocessor.transform(new_data)

# Vorhersage mit dem geladenen Modell
prediction = model.predict(X_new)
print('Vorhergesagte Fahrzeuganzahl:', prediction[0][0])