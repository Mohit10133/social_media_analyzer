# app/models.py
# This file defines the database models for the application.

from . import db
from flask_login import UserMixin
from . import login_manager
from datetime import datetime, timezone

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    user_type = db.Column(db.String(20), nullable=False)
    niche = db.Column(db.String(50), default='General')
    followers_instagram = db.Column(db.Integer, default=0)
    followers_tiktok = db.Column(db.Integer, default=0)
    followers_youtube = db.Column(db.Integer, default=0)

    # --- Relationships ---
    brand_profile = db.relationship('BrandProfile', backref='user', uselist=False, cascade="all, delete-orphan")
    advertisements = db.relationship('Advertisement', backref='brand', lazy=True, cascade="all, delete-orphan")
    applications = db.relationship('Application', backref='influencer', lazy=True, cascade="all, delete-orphan")
    sent_collaborations = db.relationship('Collaboration', foreign_keys='Collaboration.requester_id', backref='requester', lazy=True)
    received_collaborations = db.relationship('Collaboration', foreign_keys='Collaboration.recipient_id', backref='recipient', lazy=True)
    notifications = db.relationship('Notification', backref='user', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f'<User {self.username}>'

class Author(db.Model):
    __tablename__ = 'authors'
    id = db.Column(db.Integer, primary_key=True)
    author_id_str = db.Column(db.String(100), unique=True, nullable=False)
    followers = db.Column(db.Integer, nullable=False)
    niche = db.Column(db.String(50), nullable=False)
    audience_age_group = db.Column(db.String(20), nullable=False)
    audience_location = db.Column(db.String(50), nullable=False)

class Trend(db.Model):
    __tablename__ = 'trends'
    id = db.Column(db.Integer, primary_key=True)
    hashtag = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    platform = db.Column(db.String(50), nullable=False)
    post_sentiment = db.Column(db.Float, nullable=False)
    engagement_count = db.Column(db.Integer, nullable=False) # Represents likes
    timestamp = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    author_id = db.Column(db.Integer, db.ForeignKey('authors.id'), nullable=False)
    author = db.relationship('Author', backref=db.backref('trends', lazy=True))
    post_type = db.Column(db.String(20), nullable=False)
    caption = db.Column(db.Text, nullable=True)
    secondary_keywords = db.Column(db.String(255), nullable=False)
    comment_sentiment = db.Column(db.Float, nullable=False)
    virality_score = db.Column(db.Float, nullable=False)
    ctr = db.Column(db.Float, nullable=False)
    
    # --- NEW: Fields for Predictive Analytics ---
    share_count = db.Column(db.Integer, default=0)
    comment_count = db.Column(db.Integer, default=0)

class BrandProfile(db.Model):
    __tablename__ = 'brand_profiles'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    brand_name = db.Column(db.String(100), nullable=False)
    website = db.Column(db.String(200), nullable=True)
    description = db.Column(db.Text, nullable=True)

class Advertisement(db.Model):
    __tablename__ = 'advertisements'
    id = db.Column(db.Integer, primary_key=True)
    brand_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    niche = db.Column(db.String(50), nullable=False)
    compensation_type = db.Column(db.String(50), nullable=False)
    date_posted = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    start_date = db.Column(db.DateTime, nullable=True)
    end_date = db.Column(db.DateTime, nullable=True)
    budget = db.Column(db.String(100), nullable=True)
    deliverables = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(50), nullable=False, default='Active')
    applications = db.relationship('Application', backref='advertisement', lazy=True, cascade="all, delete-orphan")

class Application(db.Model):
    __tablename__ = 'applications'
    id = db.Column(db.Integer, primary_key=True)
    advertisement_id = db.Column(db.Integer, db.ForeignKey('advertisements.id'), nullable=False)
    influencer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(50), nullable=False, default='Submitted')
    date_applied = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

class Collaboration(db.Model):
    __tablename__ = 'collaborations'
    id = db.Column(db.Integer, primary_key=True)
    requester_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(50), nullable=False, default='pending')
    message = db.Column(db.Text, nullable=True)
    date_requested = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    link = db.Column(db.String(255), nullable=True)
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    timestamp = db.Column(db.DateTime, index=True, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Notification {self.message}>'
