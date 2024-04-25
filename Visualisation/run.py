#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Run Program

Created on Mon Oct 16 18:17:00 2023

@author: larsschneckenburger
"""

# Importing the Flask application instance from the app module
from app import app

# This block ensures that the script runs only when executed directly,
# and not when imported as a module.
if __name__ == "__main__":
    # Starts the Flask application server
    # 'debug=True' enables the debugger and reloader during development.
    app.run(debug=True)
