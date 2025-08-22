# app/__init__.py
# This file contains the application factory function.

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager

# Initialize extensions
# These are created here but will be configured for a specific app instance
# inside the create_app function.
db = SQLAlchemy()
bcrypt = Bcrypt()
login_manager = LoginManager()

# Configure the login manager
# 'auth.login' is the endpoint (route) for the login page.
# If a user tries to access a protected page without being logged in,
# they will be redirected here.
login_manager.login_view = 'auth.login'

def create_app():
    """
    Application factory function. Creates and configures the Flask app.
    """
    app = Flask(__name__)
    
    # Load configuration from the config.py file
    app.config.from_object('config.Config')
    
    # Initialize the extensions with the app instance
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    
    # Import and register blueprints
    # Blueprints help organize the application into smaller, reusable components.
    from .auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint)
    
    from .main import main as main_blueprint
    app.register_blueprint(main_blueprint)

    return app
