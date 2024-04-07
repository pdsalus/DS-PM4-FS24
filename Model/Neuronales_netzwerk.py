#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sun Apr  7 00:43:58 2024

@author: larsschneckenburger
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, BatchNormalization
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.utils import to_categorical

# Lade df_merged aus der HDF5-Datei
data_model = pd.read_hdf('data_model.h5', 'df_merged')

# Konvertiere 'MessungZeit' zurück in den Datentyp time
data_model['MessungZeit'] = pd.to_datetime(data_model['MessungZeit'], format='%H:%M:%S').dt.time

# Daten vorbereiten
features = data_model[['Wochentag', 'Stunde', 'MSID_numerisch']].copy()
labels = data_model['AnzFahrzeuge'].values

# Wochentag in One-Hot-Encoding umwandeln
wochentag_encoder = OneHotEncoder(sparse=False)
wochentag_encoded = wochentag_encoder.fit_transform(features[['Wochentag']])
features_encoded = np.concatenate([wochentag_encoded, features.drop('Wochentag', axis=1)], axis=1)

# Daten normalisieren
scaler = StandardScaler()
features_scaled = scaler.fit_transform(features_encoded)

# Aufteilen in Trainings- und Testdaten
X_train, X_test, y_train, y_test = train_test_split(features_scaled, labels, test_size=0.2, random_state=42)

# Modell definieren
model = Sequential([
    Dense(128, input_shape=(X_train.shape[1],), activation='relu'),
    BatchNormalization(),
    Dropout(0.2),
    Dense(64, activation='relu'),
    BatchNormalization(),
    Dropout(0.2),
    Dense(32, activation='relu'),
    Dense(1)
])

# Optimierer und Modell kompilieren
optimizer = Adam(learning_rate=0.001)
model.compile(optimizer=optimizer, loss='mse', metrics=['mae'])

# Callbacks definieren
early_stopping = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
reduce_lr = ReduceLROnPlateau(monitor='val_loss', factor=0.2, patience=5, min_lr=0.0001)

# Modell trainieren
history = model.fit(X_train, y_train, epochs=100, batch_size=32, validation_split=0.2, callbacks=[early_stopping, reduce_lr], verbose=1)

# Modellbewertung
test_loss, test_mae = model.evaluate(X_test, y_test, verbose=0)
print(f'Test MAE: {test_mae}')