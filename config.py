# config.py
# This file holds the configuration settings for the Flask application.

import os
import urllib.parse


class Config:
    """Base configuration class."""

    # SECRET_KEY is used by Flask for session management, CSRF protection, etc.
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'a-hard-to-guess-string'

    # --- Database Configuration ---
    DB_USERNAME = 'root'

    # Use urllib.parse.quote_plus to safely encode special characters like @, #, %
    RAW_DB_PASSWORD = 'kl35B1855@'
    DB_PASSWORD = urllib.parse.quote_plus(RAW_DB_PASSWORD)

    DB_HOST = 'localhost'
    DB_NAME = 'social_trend_analyzer'

    # Corrected connection string
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{DB_USERNAME}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
    )

    # Disable SQLAlchemy event system (saves resources)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
