#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Run Program

Erstellt: 16. Oktober 2023
Autor: Lars Schneckenburger

Beschreibung:
Dieses Skript startet den Webserver für die Flask-basierte Webanwendung,
die im Modul `app` definiert ist. Der Server wird im Produktionsmodus gestartet,
wobei der Debug-Modus standardmäßig deaktiviert ist.

Verwendung:
Das Skript sollte direkt ausgeführt werden. Bei Ausführung in einer Entwicklungsumgebung
kann der Debug-Modus manuell aktiviert werden, indem `debug=True` gesetzt wird.
"""

# Importiert die Flask-Instanz aus dem Modul `app`.
from app import app

# Überprüft, ob das Skript direkt ausgeführt wird, um sicherzustellen, dass es nicht versehentlich
# als Modul in einem anderen Skript ausgeführt wird. Dies schützt vor unerwünschten Nebeneffekten
# durch automatisches Ausführen des Servers.
if __name__ == "__main__":
    # Startet den Flask-Server im Produktionsmodus.
    # Der Debug-Modus ist deaktiviert, um Sicherheit und Performance in der Produktionsumgebung zu gewährleisten.
    app.run(debug=False)
