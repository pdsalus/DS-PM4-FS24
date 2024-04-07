#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Neuronales Netzwerk

Mit Daten-Generator

Created on Sun Apr  7 00:43:58 2024

@author: larsschneckenburger
"""

import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, BatchNormalization
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
from tensorflow.keras.optimizers import Adam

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
one_hot_encoder = OneHotEncoder(sparse=False)

# Numerische Features normalisieren
numerical_features = ['Jahr', 'IstFerientag', 'RainDur', 'T']
scaler = StandardScaler()

preprocessor = ColumnTransformer(
    transformers=[
        ('num', scaler, numerical_features),
        ('cat', one_hot_encoder, categorical_features)
    ])

# Vorverarbeitete Features
X_processed = preprocessor.fit_transform(features)

# Aufteilen in Trainings- und Testdaten
X_train, X_test, y_train, y_test = train_test_split(X_processed, labels, test_size=0.2, random_state=42)

# TensorFlow Dataset-Objekte erstellen
def make_dataset(features, labels, batch_size, shuffle=False):
    dataset = tf.data.Dataset.from_tensor_slices((features, labels))
    if shuffle:
        dataset = dataset.shuffle(buffer_size=len(features))
    dataset = dataset.batch(batch_size).prefetch(tf.data.AUTOTUNE)
    return dataset

batch_size = 64
train_dataset = make_dataset(X_train, y_train, batch_size, shuffle=True)
test_dataset = make_dataset(X_test, y_test, batch_size)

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
history = model.fit(train_dataset, epochs=150, validation_data=test_dataset, callbacks=[early_stopping, reduce_lr], verbose=2)


