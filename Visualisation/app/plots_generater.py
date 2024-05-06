import os
import matplotlib.pyplot as plt
import pandas as pd
import sqlite3
import seaborn as sns
import itertools
from statsmodels.tsa.seasonal import seasonal_decompose


def generate_and_save_plots():
    repo_base_path = "C:/Users/Colly/OneDrive - ZHAW/Desktop/zhaw/2406_Semester 6.0/pm4 big data/DS-PM4-FS24-main"
    db_file = os.path.join(repo_base_path, "Datenbank", "DB_PM4.db")
    conn = sqlite3.connect(db_file)
    df = pd.read_sql_query('SELECT * FROM Verkehrszählungen', conn)
    conn.close()

    # Vorbereitung der Zeitinformationen
    df['MessungDatum'] = pd.to_datetime(df['MessungDatum'])
    df['MessungZeit'] = pd.to_datetime(df['MessungZeit'], format='%H:%M:%S').dt.time
    df['Monat'] = df['MessungDatum'].dt.month
    df['Wochentag'] = df['MessungDatum'].dt.day_name().map({
        'Monday': 'Montag', 'Tuesday': 'Dienstag', 'Wednesday': 'Mittwoch', 
        'Thursday': 'Donnerstag', 'Friday': 'Freitag', 'Saturday': 'Samstag', 
        'Sunday': 'Sonntag'
    })
    df['Stunde'] = pd.to_datetime(df['MessungZeit'], format='%H:%M:%S').dt.hour
    df['Kalenderwoche'] = df['MessungDatum'].dt.isocalendar().week.astype(int)

    output_folder = os.path.join(repo_base_path, "plots")
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    for msid in df['MSID'].unique():
        df_msid = df[df['MSID'] == msid]

        # Titel und Achsenbeschriftungen Größen
        title_size = 24  # Größe für die Titel
        label_size = 18  # Größe für die Achsenlabels

        fig, axes = plt.subplots(nrows=4, ncols=1, figsize=(18, 42))  # 4 Subplots für stündlich, täglich, wöchentlich, monatlich

        # Stündlicher Durchschnitt
        hour_palette = sns.color_palette("viridis", n_colors=df_msid['Stunde'].nunique())
        sns.boxplot(ax=axes[0], data=df_msid, x='Stunde', y='AnzFahrzeuge', palette=hour_palette)
        axes[0].set_title(f'Stündlicher Durchschnittsverkehr für Messstelle {msid}', fontsize=title_size)
        axes[0].set_xlabel('Stunde des Tages', fontsize=label_size)
        axes[0].set_ylabel('Anzahl Fahrzeuge', fontsize=label_size)
        axes[1].tick_params(axis='x', labelsize=16)
        axes[1].tick_params(axis='y', labelsize=16)
        fig.text(0.5, -0.1, f'Boxplot zur stündliche Verkehrsfluss-Analyse für Messstelle {msid} basierend auf Open Data der Stadt Zürich. Visualisiert die Variation der Fahrzeuganzahl über die Tagesstunden.', wrap=True, horizontalalignment='center', fontsize=10)


        # Täglicher Durchschnitt
        order_days = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag']
        day_palette = sns.color_palette("viridis", n_colors=7)  # 7 Tage
        sns.boxplot(ax=axes[1], data=df_msid, x='Wochentag', y='AnzFahrzeuge', order=order_days, palette=day_palette)
        axes[1].set_title(f'Täglicher Durchschnittsverkehr für Messstelle {msid}', fontsize=title_size)
        axes[1].set_xlabel('Tag der Woche', fontsize=label_size)
        axes[1].set_ylabel('Anzahl Fahrzeuge', fontsize=label_size)
        axes[1].tick_params(axis='x', rotation=45, labelsize=16)
        axes[1].tick_params(axis='y', labelsize=16)
        fig.text(0.5, -0.1, f'Boxplot zur tagesübergreifenden Verkehrsdichte für die Messstelle {msid}. Stellt die täglichen Spitzen und Tiefen des Verkehrsaufkommens dar. Datenquelle: Stadt Zürich Open Data.', wrap=True, horizontalalignment='center', fontsize=10)

        # Wöchentlicher Durchschnitt
        week_palette = sns.color_palette("viridis", n_colors=df_msid['Kalenderwoche'].nunique())
        sns.boxplot(ax=axes[2], data=df_msid, x='Kalenderwoche', y='AnzFahrzeuge', palette=week_palette)
        axes[2].set_title(f'Wöchentlicher Durchschnittsverkehr für Messstelle {msid}', fontsize=title_size)
        axes[2].set_xlabel('Kalenderwoche des Jahres', fontsize=label_size)
        axes[2].set_ylabel('Anzahl Fahrzeuge', fontsize=label_size)
        axes[1].tick_params(axis='x', labelsize=16)
        axes[1].tick_params(axis='y', labelsize=16)
        fig.text(0.5, -0.1, f'Boxplot zur Wochenanalyse des Verkehrsaufkommens für Messstelle {msid}. Zeigt die Schwankungen der Verkehrsdichte über die Kalenderwochen, basierend auf Open Data der Stadt Zürich.', wrap=True, horizontalalignment='center', fontsize=10)

        # Monatlicher Durchschnitt
        month_palette = sns.color_palette("viridis", n_colors=12)  # 12 Monate
        sns.boxplot(ax=axes[3], data=df_msid, x='Monat', y='AnzFahrzeuge', palette=month_palette)
        axes[3].set_title(f'Monatlicher Durchschnittsverkehr für Messstelle {msid}', fontsize=title_size)
        axes[3].set_xlabel('Monat des Jahres', fontsize=label_size)
        axes[3].set_ylabel('Anzahl Fahrzeuge', fontsize=label_size)
        axes[1].tick_params(axis='x', labelsize=16)
        axes[1].tick_params(axis='y', labelsize=16)
        fig.text(0.5, -0.1, f'Boxplot zur monatliche Verkehrsmuster für Messstelle {msid}. Die Grafik stellt die Veränderungen im Verkehrsvolumen über die Monate dar, unterstützt durch Daten von der Stadt Zürich Open Data Plattform.', wrap=True, horizontalalignment='center', fontsize=10)


        plt.tight_layout()
        plt.savefig(os.path.join(output_folder, f'{msid}.png'))
        plt.close()

def generate_overall_plots_and_save():
    repo_base_path = "C:/Users/Colly/OneDrive - ZHAW/Desktop/zhaw/2406_Semester 6.0/pm4 big data/DS-PM4-FS24-main"
    db_file = os.path.join(repo_base_path, "Datenbank", "DB_PM4.db")
    conn = sqlite3.connect(db_file)
    df = pd.read_sql_query('SELECT * FROM Verkehrszählungen', conn)
    conn.close()

    # Prepare time information
    df['MessungDatum'] = pd.to_datetime(df['MessungDatum'])
    df['MessungZeit'] = pd.to_datetime(df['MessungZeit'], format='%H:%M:%S').dt.time
    df['Stunde'] = pd.to_datetime(df['MessungZeit'], format='%H:%M:%S').dt.hour
    df['Wochentag'] = df['MessungDatum'].dt.day_name().map({
        'Monday': 'Montag', 'Tuesday': 'Dienstag', 'Wednesday': 'Mittwoch',
        'Thursday': 'Donnerstag', 'Friday': 'Freitag', 'Saturday': 'Samstag',
        'Sunday': 'Sonntag'
    })
    df['Kalenderwoche'] = df['MessungDatum'].dt.isocalendar().week
    df['Monat'] = df['MessungDatum'].dt.month

    output_folder = os.path.join(repo_base_path, "plots")
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Titel und Achsenbeschriftungen Größen
    title_size = 24  # Größe für die Titel
    label_size = 18  # Größe für die Achsenlabels

    fig, axes = plt.subplots(nrows=4, ncols=1, figsize=(18, 42))
    plt.subplots_adjust(hspace=0.5)

    # Hourly average
    hour_palette = sns.color_palette("viridis", n_colors=df['Stunde'].nunique())
    sns.boxplot(ax=axes[0], data=df, x='Stunde', y='AnzFahrzeuge', palette=hour_palette)
    axes[0].set_title('Stündlicher Durchschnittsverkehr über alle Messstellen', fontsize=title_size)
    axes[0].set_xlabel('Stunde des Tages', fontsize=label_size)
    axes[0].set_ylabel('Anzahl Fahrzeuge', fontsize=label_size)
    axes[1].tick_params(axis='x', labelsize=16)
    axes[1].tick_params(axis='y', labelsize=16)
    fig.text(0.5, -0.76, 'Visualisierung des stündlichen Verkehrsaufkommens auf der Basis von Open Data der Stadt Zürich.', ha='center', fontsize=10)

    # Daily average
    order_days = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag']
    day_palette = sns.color_palette("viridis", n_colors=7)  # 7 Tage
    sns.boxplot(ax=axes[1], data=df, x='Wochentag', y='AnzFahrzeuge', order=order_days, palette=day_palette)
    axes[1].set_title('Täglicher Durchschnittsverkehr über alle Messstellen', fontsize=title_size)
    axes[1].set_xlabel('Tag der Woche', fontsize=label_size)
    axes[1].set_ylabel('Anzahl Fahrzeuge', fontsize=label_size)
    axes[1].tick_params(axis='x', rotation=45, labelsize=16)
    axes[1].tick_params(axis='y', labelsize=16)
    fig.text(0.5, -0.53, 'Tägliche Verkehrsmuster, differenziert nach Wochentagen. Datenquelle: Stadt Zürich Open Data.', ha='center', fontsize=10)

    # Weekly average
    week_palette = sns.color_palette("viridis", n_colors=df['Kalenderwoche'].nunique())
    sns.boxplot(ax=axes[2], data=df, x='Kalenderwoche', y='AnzFahrzeuge', palette=week_palette)
    axes[2].set_title('Wöchentlicher Durchschnittsverkehr über alle Messstellen', fontsize=title_size)
    axes[2].set_xlabel('Kalenderwoche des Jahres', fontsize=label_size)
    axes[2].set_ylabel('Anzahl Fahrzeuge', fontsize=label_size)
    axes[1].tick_params(axis='x', labelsize=16)
    axes[1].tick_params(axis='y', labelsize=16)
    fig.text(0.5, -0.3, 'Analyse der kalenderwöchentlichen Verkehrsdichte über das Jahr, basierend auf den Daten von Stadt Zürich Open Data.', ha='center', fontsize=10)

    # Monthly average
    month_palette = sns.color_palette("viridis", n_colors=12)  # 12 months
    sns.boxplot(ax=axes[3], data=df, x='Monat', y='AnzFahrzeuge', palette=month_palette)
    axes[3].set_title('Monatlicher Durchschnittsverkehr über alle Messstellen', fontsize=title_size)
    axes[3].set_xlabel('Monat des Jahres', fontsize=label_size)
    axes[3].set_ylabel('Anzahl Fahrzeuge', fontsize=label_size)
    axes[1].tick_params(axis='x', labelsize=16)
    axes[1].tick_params(axis='y', labelsize=16)
    fig.text(0.5, -0.07, 'Monatliche Trends im Verkehrsaufkommen, basierend auf städtischen Open Data von Zürich.', ha='center', fontsize=10)

    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, 'combined.png'))
    plt.close()

def plot_comparison():
    # Pfad- und Datenbankkonfiguration
    repo_base_path = "C:/Users/Colly/OneDrive - ZHAW/Desktop/zhaw/2406_Semester 6.0/pm4 big data/DS-PM4-FS24-main"
    db_file = os.path.join(repo_base_path, "Datenbank", "DB_PM4.db")

    # Verbindung zur Datenbank
    conn = sqlite3.connect(db_file)
    df = pd.read_sql_query('SELECT * FROM Verkehrszählungen', conn)
    conn.close()

    
    # Schriftgrößen
    title_size = 24
    label_size = 18

    # Datums- und Zeitinformationen vorbereiten
    df['MessungDatum'] = pd.to_datetime(df['MessungDatum'])
    df['MessungZeit'] = pd.to_datetime(df['MessungZeit'], format='%H:%M:%S').dt.time
    df['Stunde'] = pd.to_datetime(df['MessungZeit'], format='%H:%M:%S').dt.hour
    df['Wochentag'] = df['MessungDatum'].dt.day_name().map({
        'Monday': 'Montag', 'Tuesday': 'Dienstag', 'Wednesday': 'Mittwoch',
        'Thursday': 'Donnerstag', 'Friday': 'Freitag', 'Saturday': 'Samstag',
        'Sunday': 'Sonntag'
    })
    df['Kalenderwoche'] = df['MessungDatum'].dt.isocalendar().week
    df['Monat'] = df['MessungDatum'].dt.month

    # Ausgabeordner vorbereiten
    output_folder = os.path.join(repo_base_path, "plots")
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Alle einzigartigen MSID-Paare erstellen
    unique_msids = df['MSID'].unique()
    pairs = list(itertools.combinations(unique_msids, 2))
    palette2 = sns.color_palette("viridis", n_colors=2)

    # Plots für jedes Paar erstellen
    for msid1, msid2 in pairs:
        fig, axes = plt.subplots(nrows=4, ncols=1, figsize=(20, 40))

        for i, (time_period, label) in enumerate(zip(['Stunde', 'Wochentag', 'Kalenderwoche', 'Monat'],
                                                     ['Stunde des Tages', 'Tag der Woche', 'Kalenderwoche des Jahres', 'Monat des Jahres'])):
            sns.lineplot(ax=axes[i], x=time_period, y='AnzFahrzeuge', hue='MSID', data=df[df['MSID'].isin([msid1, msid2])], ci=None, palette=palette2)
            axes[i].set_title(f'Vergleich der {label}', fontsize=title_size)
            axes[i].set_xlabel(label, fontsize=label_size)
            axes[i].set_ylabel('Anzahl Fahrzeuge', fontsize=label_size)
            axes[i].legend(title='Messstelle')

        # Speichern der Plots
        output_filename = f"{msid1}_{msid2}.png"
        output_path = os.path.join(output_folder, output_filename)
        plt.tight_layout()
        plt.savefig(output_path)
        plt.close()

'''
MACHT NICHT SO VIEL SINN....
def detect_outliers():
    # Pfad- und Datenbankkonfiguration
    repo_base_path = "C:/Users/Colly/OneDrive - ZHAW/Desktop/zhaw/2406_Semester 6.0/pm4 big data/DS-PM4-FS24-main"
    db_file = os.path.join(repo_base_path, "Datenbank", "DB_PM4.db")

    # Verbindung zur Datenbank
    conn = sqlite3.connect(db_file)
    df = pd.read_sql_query('SELECT * FROM Verkehrszählungen', conn)
    conn.close()
    
    # Schriftgrößen
    title_size = 24
    label_size = 18

    # Datums- und Zeitinformationen vorbereiten
    df['MessungDatum'] = pd.to_datetime(df['MessungDatum'])
    df['MessungZeit'] = pd.to_datetime(df['MessungZeit'], format='%H:%M:%S').dt.time
    df['Stunde'] = pd.to_datetime(df['MessungZeit'], format='%H:%M:%S').dt.hour
    df['Wochentag'] = df['MessungDatum'].dt.day_name().map({
        'Monday': 'Montag', 'Tuesday': 'Dienstag', 'Wednesday': 'Mittwoch',
        'Thursday': 'Donnerstag', 'Friday': 'Freitag', 'Saturday': 'Samstag',
        'Sunday': 'Sonntag'
    })
    df['Kalenderwoche'] = df['MessungDatum'].dt.isocalendar().week
    df['Monat'] = df['MessungDatum'].dt.month

    # Z-Score für Ausreißererkennung berechnen
    df['z_score'] = (df['AnzFahrzeuge'] - df['AnzFahrzeuge'].mean()) / df['AnzFahrzeuge'].std()
    outliers_z = df[df['z_score'].abs() > 3]

    # Saisonale Dekomposition
    result = seasonal_decompose(df['AnzFahrzeuge'], model='additive', period=24)
    seasonal_plot = result.plot()

    # Ausgabeordner vorbereiten
    output_folder = os.path.join(repo_base_path, "plots")
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    for msid in df['MSID'].unique():
        fig, axes = plt.subplots(nrows=5, ncols=1, figsize=(12, 24), sharex=False)
        
        # Stündliche Ausreißer
        sns.scatterplot(ax=axes[0], x='Stunde', y='AnzFahrzeuge', data=df[df['MSID'] == msid])
        axes[0].set_title(f'Stündliche Ausreisser für Messstelle {msid}', fontsize=title_size)
        axes[0].set_xlabel('Stunde des Tages', fontsize=label_size)
        axes[0].set_ylabel('AnzFahrzeuge', fontsize=label_size)

        sns.violinplot(x='Stunde', y='AnzFahrzeuge', data=df)
        axes[1].set_title(f'Stündliche Ausreisser für Messstelle {msid}', fontsize=title_size)
        axes[1].set_xlabel('Stunde des Tages', fontsize=label_size)
        axes[1].set_ylabel('AnzFahrzeuge', fontsize=label_size)

        # Plot 2: Saisonale Dekomposition - Trend
        axes[2].plot(result.trend)
        axes[2].set_title(f'Saisonaler Trend für Messstelle {msid}', fontsize=14)
        axes[2].set_xlabel('Zeit')
        axes[2].set_ylabel('Trend')

        # Plot 3: Saisonale Dekomposition - Saisonalität
        axes[3].plot(result.seasonal)
        axes[3].set_title(f'Saisonale Komponente für Messstelle {msid}', fontsize=14)
        axes[3].set_xlabel('Zeit')
        axes[3].set_ylabel('Saisonale Schwankungen')

        # Plot 4: Saisonale Dekomposition - Residuen
        axes[4].plot(result.resid)
        axes[4].set_title(f'Residuen für Messstelle {msid}', fontsize=14)
        axes[4].set_xlabel('Zeit')
        axes[4].set_ylabel('Residuen')


        # Speichern der Plots
        #plt.savefig(os.path.join(output_folder, f'{msid}_outliers.png'))
        #plt.close()
        plt.show()

'''

if __name__ == "__main__":
    # Funktion aufrufen
    generate_and_save_plots()
    generate_overall_plots_and_save()
    plot_comparison()
    #detect_outliers()
