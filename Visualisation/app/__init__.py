#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Init File

This script initializes the Flask application. It creates an instance of the Flask 
class which acts as the central object for the application. After creating this instance, 
it imports the routes from the 'routes' module, which are the different URLs that the 
application implements and responds to.

@author: larsschneckenburger
"""

# Importing the Flask class from the flask package
from flask import Flask
import os

secret_key = os.urandom(16)

# Creating an instance of the Flask class
# This instance acts as the WSGI application and is the central object of our Flask application
app = Flask(__name__)
app.secret_key = secret_key

# Importing the routes module
# This import is placed here to avoid circular imports, as routes also need to import the 'app' instance
# The routes module contains the different URL rules the application will respond to
from app import routes
