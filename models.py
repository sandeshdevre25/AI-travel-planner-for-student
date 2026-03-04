"""
Database Models for AI Travel Planner
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    """User model for storing user preferences"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    trips = db.relationship('Trip', backref='user', lazy=True, cascade='all, delete-orphan')
    preferences = db.relationship('UserPreference', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class UserPreference(db.Model):
    """User preferences for travel planning"""
    __tablename__ = 'user_preferences'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Budget preferences
    daily_budget = db.Column(db.Float, default=50.0)
    budget_level = db.Column(db.String(20), default='budget')  # budget, moderate, comfortable
    
    # Travel preferences
    travel_style = db.Column(db.String(50), default='cultural')  # cultural, adventure, relax, foodie
    pace = db.Column(db.String(20), default='moderate')  # relaxed, moderate, intensive
    group_size = db.Column(db.Integer, default=1)
    
    # Accommodation preferences
    accommodation_type = db.Column(db.String(50), default='hostel')
    preferred_locations = db.Column(db.Text)  # JSON string of locations
    
    # Food preferences
    food_budget_level = db.Column(db.String(20), default='budget')
    dietary_restrictions = db.Column(db.Text)  # JSON string
    
    # Transport preferences
    preferred_transport = db.Column(db.String(50), default='public')
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'daily_budget': self.daily_budget,
            'budget_level': self.budget_level,
            'travel_style': self.travel_style,
            'pace': self.pace,
            'group_size': self.group_size,
            'accommodation_type': self.accommodation_type,
            'food_budget_level': self.food_budget_level,
            'preferred_transport': self.preferred_transport
        }


class Trip(db.Model):
    """Trip model for storing travel itineraries"""
    __tablename__ = 'trips'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Trip details
    destination = db.Column(db.String(200), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    trip_name = db.Column(db.String(200))
    
    # Budget
    total_budget = db.Column(db.Float, nullable=False)
    
    # AI Generated itinerary
    itinerary_json = db.Column(db.Text)  # JSON string of itinerary
    
    # Status
    status = db.Column(db.String(20), default='planning')  # planning, confirmed, completed, cancelled
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    activities = db.relationship('Activity', backref='trip', lazy=True, cascade='all, delete-orphan')
    expenses = db.relationship('Expense', backref='trip', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Trip {self.trip_name or self.destination}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'destination': self.destination,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'trip_name': self.trip_name,
            'total_budget': self.total_budget,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Activity(db.Model):
    """Activity model for daily activities in a trip"""
    __tablename__ = 'activities'
    
    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey('trips.id'), nullable=False)
    
    # Activity details
    day = db.Column(db.Integer, nullable=False)
    time = db.Column(db.String(10))  # e.g., "09:00"
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50))  # museum, food, transport, sightsee, etc.
    
    # Location
    location_name = db.Column(db.String(200))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    
    # Cost
    estimated_cost = db.Column(db.Float, default=0.0)
    actual_cost = db.Column(db.Float)
    currency = db.Column(db.String(10), default='USD')
    
    # Duration in minutes
    duration = db.Column(db.Integer, default=60)
    
    # Student discount applicable
    student_discount_available = db.Column(db.Boolean, default=False)
    discount_percentage = db.Column(db.Float, default=0.0)
    
    # Notes
    notes = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Activity {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'trip_id': self.trip_id,
            'day': self.day,
            'time': self.time,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'location_name': self.location_name,
            'estimated_cost': self.estimated_cost,
            'duration': self.duration,
            'student_discount_available': self.student_discount_available,
            'discount_percentage': self.discount_percentage
        }


class Expense(db.Model):
    """Expense tracking model"""
    __tablename__ = 'expenses'
    
    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey('trips.id'), nullable=False)
    
    # Expense details
    category = db.Column(db.String(50), nullable=False)  # accommodation, food, transport, activities, misc
    description = db.Column(db.String(200))
    amount = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(10), default='USD')
    
    # Date
    expense_date = db.Column(db.Date)
    
    # Payment method
    payment_method = db.Column(db.String(50))
    
    # Receipt
    receipt_url = db.Column(db.String(500))
    
    # Notes
    notes = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Expense {self.category}: {self.amount}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'trip_id': self.trip_id,
            'category': self.category,
            'description': self.description,
            'amount': self.amount,
            'currency': self.currency,
            'expense_date': self.expense_date.isoformat() if self.expense_date else None
        }


class Destination(db.Model):
    """Popular destinations database"""
    __tablename__ = 'destinations'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    country = db.Column(db.String(100), nullable=False)
    
    # Coordinates
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    
    # Description
    description = db.Column(db.Text)
    highlights = db.Column(db.Text)  # JSON string
    
    # Budget info (daily costs in USD)
    avg_daily_cost = db.Column(db.Float)
    budget_daily_cost = db.Column(db.Float)
    moderate_daily_cost = db.Column(db.Float)
    comfortable_daily_cost = db.Column(db.Float)
    
    # Student-friendly info
    student_discounts_available = db.Column(db.Boolean, default=True)
    best_time_to_visit = db.Column(db.String(100))
    avg_flight_cost = db.Column(db.Float)  # from major hubs
    
    # Attractions (JSON string of popular attractions)
    attractions = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Destination {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'country': self.country,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'avg_daily_cost': self.avg_daily_cost,
            'budget_daily_cost': self.budget_daily_cost,
            'student_discounts_available': self.student_discounts_available,
            'best_time_to_visit': self.best_time_to_visit
        }

