# run.py
# This is the main entry point for the application.
# To run the app, you will execute `python run.py` in your terminal.

from app import create_app, db

# Create the Flask application instance using the factory function
app = create_app()

if __name__ == '__main__':
    # The with app.app_context() block ensures that the application context
    # is available for the database operations.
    with app.app_context():
        # This will create the database tables based on your models
        # if they don't exist already.
        db.create_all()
    
    # Run the Flask development server.
    # debug=True will auto-reload the server on code changes and show detailed errors.
    # In a production environment, you would set debug=False.
    app.run(debug=True)
