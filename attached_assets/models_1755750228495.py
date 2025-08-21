from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Profile relationships
    profile = db.relationship('UserProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    recommendations = db.relationship('Recommendation', backref='user', lazy=True, cascade='all, delete-orphan')
    favorites = db.relationship('Favorite', backref='user', lazy=True, cascade='all, delete-orphan')
    meal_plans = db.relationship('MealPlan', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

class UserProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Basic info
    age = db.Column(db.Integer)
    gender = db.Column(db.String(20))
    height = db.Column(db.Float)  # in cm
    weight = db.Column(db.Float)  # in kg
    
    # Lifestyle
    activity_level = db.Column(db.String(50))  # sedentary, lightly_active, moderately_active, very_active
    dietary_restrictions = db.Column(db.Text)  # JSON string of restrictions
    allergies = db.Column(db.Text)  # JSON string of allergies
    health_goals = db.Column(db.Text)  # JSON string of goals
    
    # Student-specific
    university = db.Column(db.String(200))
    year_of_study = db.Column(db.String(50))
    budget_range = db.Column(db.String(50))  # low, medium, high
    cooking_experience = db.Column(db.String(50))  # beginner, intermediate, advanced
    
    # Preferences
    preferred_cuisines = db.Column(db.Text)  # JSON string
    meal_frequency = db.Column(db.Integer, default=3)  # meals per day
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Recommendation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    recommendation_type = db.Column(db.String(50), nullable=False)  # nutrition, meal, exercise, general
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    ai_generated = db.Column(db.Boolean, default=True)
    
    # Metadata
    tags = db.Column(db.Text)  # JSON string of tags
    priority = db.Column(db.String(20), default='medium')  # low, medium, high
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Recommendation {self.title}>'

class Favorite(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    recommendation_id = db.Column(db.Integer, db.ForeignKey('recommendation.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    recommendation = db.relationship('Recommendation', backref='favorited_by')

class MealPlan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    meal_data = db.Column(db.Text, nullable=False)  # JSON string with meal plan details
    duration_days = db.Column(db.Integer, default=7)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=False)
    
    def __repr__(self):
        return f'<MealPlan {self.name}>'
