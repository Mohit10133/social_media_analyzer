# app/auth.py
# This file contains the routes and logic for user authentication.

from flask import Blueprint, render_template, redirect, url_for, flash, request
from .models import User
from . import db, bcrypt
from flask_login import login_user, logout_user, login_required

# Create a Blueprint for authentication routes
auth = Blueprint('auth', __name__)

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Get form data
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        user_type = request.form.get('user_type')

        # Check if user already exists
        user_by_username = User.query.filter_by(username=username).first()
        user_by_email = User.query.filter_by(email=email).first()

        if user_by_username:
            flash('Username already exists.', 'danger')
            return redirect(url_for('auth.register'))
        
        if user_by_email:
            flash('Email already registered.', 'danger')
            return redirect(url_for('auth.register'))

        # Hash the password for security
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        
        # Create a new user
        new_user = User(
            username=username,
            email=email,
            password_hash=hashed_password,
            user_type=user_type
        )

        # Add the new user to the database
        db.session.add(new_user)
        db.session.commit()

        flash('Account created successfully! You can now log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')


@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Find the user by username
        user = User.query.filter_by(username=username).first()

        # Check if user exists and password is correct
        if user and bcrypt.check_password_hash(user.password_hash, password):
            login_user(user)
            # Redirect to the main landing page after successful login
            return redirect(url_for('main.landing_page'))
        else:
            flash('Login Unsuccessful. Please check username and password.', 'danger')

    return render_template('auth/login.html')


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))
