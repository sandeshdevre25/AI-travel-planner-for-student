"""
Configuration Settings for AI Travel Planner
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
GOOGLE_MAPS_API_KEY = os.getenv('GOOGLE_MAPS_API_KEY', '')

# Database Configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///travel_planner.db')

# Flask Configuration
SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
HOST = os.getenv('HOST', '0.0.0.0')
PORT = int(os.getenv('PORT', 5000))

# AI Configuration
AI_MODEL = os.getenv('AI_MODEL', 'gpt-3.5-turbo')
AI_TEMPERATURE = float(os.getenv('AI_TEMPERATURE', '0.7'))
AI_MAX_TOKENS = int(os.getenv('AI_MAX_TOKENS', '2000'))

# Budget Constants (in USD)
DEFAULT_DAILY_BUDGET = 50
STUDENT_DISCOUNT_THRESHOLD = 100
MIN_BUDGET = 10
MAX_BUDGET = 500

# Accommodation Types
ACCOMMODATION_TYPES = {
    'hostel': {'min': 10, 'max': 40, 'avg': 25},
    'budget_hotel': {'min': 40, 'max': 80, 'avg': 60},
    'airbnb': {'min': 30, 'max': 100, 'avg': 65},
    'couchsurfing': {'min': 0, 'max': 10, 'avg': 5}
}

# Transportation Types
TRANSPORTATION_TYPES = {
    'walking': {'cost_per_km': 0, 'time_factor': 1.5},
    'public_transit': {'cost_per_km': 0.1, 'time_factor': 1.2},
    'taxi/ride': {'cost_per_km': 1.5, 'time_factor': 0.8},
    'rental_bike': {'cost_per_km': 0.2, 'time_factor': 1.0},
    'bus': {'cost_per_km': 0.08, 'time_factor': 1.3},
    'train': {'cost_per_km': 0.12, 'time_factor': 1.0}
}

# Food Budget Constants
FOOD_BUDGET = {
    'budget': {'breakfast': 5, 'lunch': 8, 'dinner': 12},
    'moderate': {'breakfast': 10, 'lunch': 15, 'dinner': 25},
    'comfortable': {'breakfast': 15, 'lunch': 25, 'dinner': 40}
}

# Attraction Types with Typical Costs
ATTRACTION_COSTS = {
    'museum': {'free': 5, 'paid': 15, 'avg': 10},
    'park': {'free': 20, 'paid': 5, 'avg': 2},
    'landmark': {'free': 30, 'paid': 20, 'avg': 10},
    'tour': {'free': 0, 'paid': 30, 'avg': 25},
    'activity': {'free': 10, 'paid': 35, 'avg': 20}
}

# Student Discounts
STUDENT_DISCOUNTS = {
    'museum': 0.5,  # 50% off
    'transport': 0.3,  # 30% off
    'attractions': 0.2,  # 20% off
    'food': 0.1  # 10% off
}

# Currency Conversion (to USD)
CURRENCY_RATES = {
    'USD': 1.0,
    'EUR': 1.08,
    'GBP': 1.27,
    'JPY': 0.0067,
    'INR': 0.012,
    'AUD': 0.65,
    'CAD': 0.74
}

# Default Trip Preferences
DEFAULT_PREFERENCES = {
    'budget_level': 'budget',
    'pace': 'moderate',
    'travel_style': 'cultural',
    'group_size': 1,
    'include_food': True,
    'include_accommodation': True,
    'include_transport': True
}

# CORS Settings
CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*')

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

