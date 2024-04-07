#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Neuronales Netzwerk

Nur mit Laden der benötigten Daten

Created on Sun Apr  7 00:43:58 2024

@author: larsschneckenburger
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, BatchNormalization
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
from tensorflow.keras.optimizers import Adam
from google.colab import drive

# Definiere die Liste der Spalten, die geladen werden sollen
cols_to_use = ['MSIDNumerisch', 'Stunde', 'WochentagNumerisch', 'Kalenderwoche', 'Jahr', 'IstFerientag', 'RainDur', 'T', 'AnzFahrzeuge']

# Lade den DataFrame mit den spezifizierten Spalten
data = pd.read_hdf('/content/drive/MyDrive/PM4/data_model.h5', 'df_merged', columns=cols_to_use)

# Konversion zu einem präziseren Datentyp
data['RainDur'] = data['RainDur'].astype('float32')
data['T'] = data['T'].astype('float32')
data['AnzFahrzeuge'] = data['AnzFahrzeuge'].astype('int16')

# Feature-Engineering und -Auswahl
features = data[['MSIDNumerisch', 'Stunde', 'WochentagNumerisch', 'Kalenderwoche', 'Jahr', 'IstFerientag', 'RainDur', 'T']].copy()
labels = data['AnzFahrzeuge'].values

# One-Hot-Encoding für kategoriale Features
categorical_features = ['WochentagNumerisch', 'Stunde', 'MSIDNumerisch', 'Kalenderwoche']
one_hot_encoder = OneHotEncoder(sparse=True)

# Numerische Features normalisieren
numerical_features = ['Jahr', 'IstFerientag', 'RainDur', 'T']
scaler = StandardScaler()

preprocessor = ColumnTransformer(
    transformers=[
        ('num', StandardScaler(), numerical_features),
        ('cat', one_hot_encoder, categorical_features)
    ])

# Vorverarbeitete Features
X_processed = preprocessor.fit_transform(features)

# Aufteilen in Trainings- und Testdaten
X_train, X_test, y_train, y_test = train_test_split(X_processed, labels, test_size=0.2, random_state=42)

# Teile die Trainingsdaten erneut auf, um ein Validierungsset zu erstellen
X_train_part, X_val, y_train_part, y_val = train_test_split(X_train, y_train, test_size=0.2, random_state=42)

# Modell definieren
model = Sequential([
    Dense(128, input_shape=(X_train.shape[1],), activation='relu'),
    BatchNormalization(),
    Dropout(0.3),
    Dense(64, activation='relu'),
    BatchNormalization(),
    Dropout(0.3),
    Dense(32, activation='relu'),
    BatchNormalization(),
    Dropout(0.3),
    Dense(1)
])

# Optimierer und Modell kompilieren
optimizer = Adam(learning_rate=0.001)
model.compile(optimizer=optimizer, loss='mse', metrics=['mae'])

# Callbacks definieren
early_stopping = EarlyStopping(monitor='val_loss', patience=15, restore_best_weights=True)
reduce_lr = ReduceLROnPlateau(monitor='val_loss', factor=0.2, patience=10, min_lr=0.00001)

# Modell trainieren
history = model.fit(X_train_part, y_train_part, epochs=150, batch_size=64, validation_data=(X_val, y_val), callbacks=[early_stopping, reduce_lr], verbose=2)

# Modell mit Testdaten evaluieren
test_loss, test_mae = model.evaluate(X_test, y_test, verbose=2)

print(f"Testverlust: {test_loss:.4f}")
print(f"Test MAE: {test_mae:.4f}")

