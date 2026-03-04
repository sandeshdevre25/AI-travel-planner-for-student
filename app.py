"""
AI Travel Planner for Students - Main Flask Application
"""
import os
import json
import logging
from datetime import datetime, date
from flask import Flask, request, jsonify
from flask_cors import CORS

import config
from models import db, User, UserPreference, Trip, Activity, Expense, Destination
from ai_service import AIService, ai_service

# Configure logging
logging.basicConfig(
    level=config.LOG_LEVEL,
    format=config.LOG_FORMAT
)
logger = logging.getLogger(__name__)


def create_app():
    """Create and configure the Flask application"""
    app = Flask(__name__)
    
    # Load configuration
    app.config['SECRET_KEY'] = config.SECRET_KEY
    app.config['SQLALCHEMY_DATABASE_URI'] = config.DATABASE_URL
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['DEBUG'] = config.DEBUG
    
    # Initialize extensions
    db.init_app(app)
    CORS(app, origins=config.CORS_ORIGINS)
    
    # Register routes
    register_routes(app)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        # Add sample destinations
        if not Destination.query.first():
            add_sample_destinations()
    
    return app


def register_routes(app):
    """Register all API routes"""
    
    @app.route('/')
    def index():
        """Home endpoint"""
        return jsonify({
            'message': 'AI Travel Planner for Students API',
            'version': '1.0.0',
            'endpoints': {
                'health': '/api/health',
                'generate_itinerary': '/api/itinerary/generate',
                'get_trips': '/api/trips',
                'get_trip': '/api/trips/<id>',
                'destinations': '/api/destinations'
            }
        })
    
    @app.route('/api/health')
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat()
        })
    
    # ==================== Itinerary Routes ====================
    
    @app.route('/api/itinerary/generate', methods=['POST'])
    def generate_itinerary():
        """
        Generate a new travel itinerary
        
        Request body:
        {
            "destination": "Paris, France",
            "start_date": "2024-06-01",
            "end_date": "2024-06-05",
            "budget": 500,
            "preferences": {
                "budget_level": "budget",
                "travel_style": "cultural",
                "pace": "moderate",
                "group_size": 1
            }
        }
        """
        try:
            data = request.get_json()
            
            # Validate required fields
            required_fields = ['destination', 'start_date', 'end_date', 'budget']
            for field in required_fields:
                if field not in data:
                    return jsonify({'error': f'Missing required field: {field}'}), 400
            
            # Extract data
            destination = data['destination']
            start_date = data['start_date']
            end_date = data['end_date']
            budget = float(data['budget'])
            preferences = data.get('preferences', {})
            
            # Validate budget
            if budget < config.MIN_BUDGET or budget > config.MAX_BUDGET:
                return jsonify({
                    'error': f'Budget must be between ${config.MIN_BUDGET} and ${config.MAX_BUDGET}'
                }), 400
            
            # Generate itinerary using AI
            itinerary = ai_service.generate_itinerary(
                destination=destination,
                start_date=start_date,
                end_date=end_date,
                budget=budget,
                preferences=preferences
            )
            
            # Save trip to database if user is authenticated
            # (For demo, we'll skip user authentication)
            
            return jsonify({
                'success': True,
                'itinerary': itinerary
            })
            
        except ValueError as e:
            return jsonify({'error': str(e)}), 400
        except Exception as e:
            logger.error(f"Error generating itinerary: {e}")
            return jsonify({'error': 'Failed to generate itinerary'}), 500
    
    @app.route('/api/itinerary/optimize', methods=['POST'])
    def optimize_itinerary():
        """
        Optimize an existing itinerary
        
        Request body:
        {
            "itinerary": {...},
            "new_budget": 400,
            "new_days": 3
        }
        """
        try:
            data = request.get_json()
            
            itinerary = data.get('itinerary')
            new_budget = data.get('new_budget')
            new_days = data.get('new_days')
            
            if not itinerary:
                return jsonify({'error': 'Itinerary is required'}), 400
            
            optimized = ai_service.optimize_itinerary(
                itinerary=itinerary,
                new_budget=new_budget,
                new_days=new_days
            )
            
            return jsonify({
                'success': True,
                'itinerary': optimized
            })
            
        except Exception as e:
            logger.error(f"Error optimizing itinerary: {e}")
            return jsonify({'error': 'Failed to optimize itinerary'}), 500
    
    @app.route('/api/budget/suggestions', methods=['GET'])
    def get_budget_suggestions():
        """
        Get budget suggestions for a destination
        
        Query params:
        - destination: str
        - days: int
        - budget: float
        """
        try:
            destination = request.args.get('destination', '')
            days = int(request.args.get('days', 3))
            budget = float(request.args.get('budget', 100))
            
            suggestions = ai_service.get_budget_suggestions(
                destination=destination,
                days=days,
                current_budget=budget
            )
            
            return jsonify({
                'success': True,
                'suggestions': suggestions
            })
            
        except Exception as e:
            logger.error(f"Error getting suggestions: {e}")
            return jsonify({'error': 'Failed to get suggestions'}), 500
    
    # ==================== Trip Routes ====================
    
    @app.route('/api/trips', methods=['GET'])
    def get_trips():
        """Get all trips"""
        try:
            trips = Trip.query.order_by(Trip.created_at.desc()).all()
            return jsonify({
                'success': True,
                'trips': [trip.to_dict() for trip in trips]
            })
        except Exception as e:
            logger.error(f"Error getting trips: {e}")
            return jsonify({'error': 'Failed to get trips'}), 500
    
    @app.route('/api/trips/<int:trip_id>', methods=['GET'])
    def get_trip(trip_id):
        """Get a specific trip with full itinerary"""
        try:
            trip = Trip.query.get(trip_id)
            if not trip:
                return jsonify({'error': 'Trip not found'}), 404
            
            # Get activities
            activities = Activity.query.filter_by(trip_id=trip_id).order_by(Activity.day, Activity.time).all()
            
            return jsonify({
                'success': True,
                'trip': trip.to_dict(),
                'activities': [a.to_dict() for a in activities]
            })
        except Exception as e:
            logger.error(f"Error getting trip: {e}")
            return jsonify({'error': 'Failed to get trip'}), 500
    
    @app.route('/api/trips', methods=['POST'])
    def create_trip():
        """Create a new trip"""
        try:
            data = request.get_json()
            
            # Parse dates
            start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
            end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()
            
            trip = Trip(
                destination=data['destination'],
                start_date=start_date,
                end_date=end_date,
                trip_name=data.get('trip_name'),
                total_budget=data['budget'],
                itinerary_json=json.dumps(data.get('itinerary', {})),
                status='planning'
            )
            
            db.session.add(trip)
            db.session.commit()
            
            # Save activities if provided
            if 'activities' in data:
                for activity_data in data['activities']:
                    activity = Activity(
                        trip_id=trip.id,
                        day=activity_data.get('day', 1),
                        time=activity_data.get('time'),
                        name=activity_data['name'],
                        description=activity_data.get('description'),
                        category=activity_data.get('category'),
                        location_name=activity_data.get('location'),
                        estimated_cost=activity_data.get('estimated_cost', 0),
                        duration=activity_data.get('duration_minutes', 60)
                    )
                    db.session.add(activity)
                
                db.session.commit()
            
            return jsonify({
                'success': True,
                'trip': trip.to_dict()
            }), 201
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error creating trip: {e}")
            return jsonify({'error': 'Failed to create trip'}), 500
    
    @app.route('/api/trips/<int:trip_id>', methods=['PUT'])
    def update_trip(trip_id):
        """Update a trip"""
        try:
            trip = Trip.query.get(trip_id)
            if not trip:
                return jsonify({'error': 'Trip not found'}), 404
            
            data = request.get_json()
            
            # Update fields
            if 'destination' in data:
                trip.destination = data['destination']
            if 'trip_name' in data:
                trip.trip_name = data['trip_name']
            if 'total_budget' in data:
                trip.total_budget = data['total_budget']
            if 'status' in data:
                trip.status = data['status']
            if 'itinerary_json' in data:
                trip.itinerary_json = json.dumps(data['itinerary_json'])
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'trip': trip.to_dict()
            })
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error updating trip: {e}")
            return jsonify({'error': 'Failed to update trip'}), 500
    
    @app.route('/api/trips/<int:trip_id>', methods=['DELETE'])
    def delete_trip(trip_id):
        """Delete a trip"""
        try:
            trip = Trip.query.get(trip_id)
            if not trip:
                return jsonify({'error': 'Trip not found'}), 404
            
            db.session.delete(trip)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Trip deleted'
            })
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error deleting trip: {e}")
            return jsonify({'error': 'Failed to delete trip'}), 500
    
    # ==================== Destination Routes ====================
    
    @app.route('/api/destinations', methods=['GET'])
    def get_destinations():
        """Get all destinations"""
        try:
            search = request.args.get('search', '')
            
            if search:
                destinations = Destination.query.filter(
                    Destination.name.ilike(f'%{search}%')
                ).all()
            else:
                destinations = Destination.query.all()
            
            return jsonify({
                'success': True,
                'destinations': [d.to_dict() for d in destinations]
            })
            
        except Exception as e:
            logger.error(f"Error getting destinations: {e}")
            return jsonify({'error': 'Failed to get destinations'}), 500
    
    @app.route('/api/destinations/<int:dest_id>', methods=['GET'])
    def get_destination(dest_id):
        """Get a specific destination"""
        try:
            destination = Destination.query.get(dest_id)
            if not destination:
                return jsonify({'error': 'Destination not found'}), 404
            
            return jsonify({
                'success': True,
                'destination': destination.to_dict()
            })
            
        except Exception as e:
            logger.error(f"Error getting destination: {e}")
            return jsonify({'error': 'Failed to get destination'}), 500
    
    # ==================== Expense Routes ====================
    
    @app.route('/api/trips/<int:trip_id>/expenses', methods=['GET'])
    def get_expenses(trip_id):
        """Get all expenses for a trip"""
        try:
            expenses = Expense.query.filter_by(trip_id=trip_id).all()
            
            return jsonify({
                'success': True,
                'expenses': [e.to_dict() for e in expenses]
            })
            
        except Exception as e:
            logger.error(f"Error getting expenses: {e}")
            return jsonify({'error': 'Failed to get expenses'}), 500
    
    @app.route('/api/trips/<int:trip_id>/expenses', methods=['POST'])
    def add_expense(trip_id):
        """Add an expense to a trip"""
        try:
            trip = Trip.query.get(trip_id)
            if not trip:
                return jsonify({'error': 'Trip not found'}), 404
            
            data = request.get_json()
            
            expense = Expense(
                trip_id=trip_id,
                category=data['category'],
                description=data.get('description'),
                amount=data['amount'],
                currency=data.get('currency', 'USD'),
                payment_method=data.get('payment_method')
            )
            
            db.session.add(expense)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'expense': expense.to_dict()
            }), 201
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error adding expense: {e}")
            return jsonify({'error': 'Failed to add expense'}), 500
    
    # ==================== Error Handlers ====================
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Resource not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500


def add_sample_destinations():
    """Add sample destinations to the database"""
    destinations = [
        Destination(
            name="Paris",
            country="France",
            latitude=48.8566,
            longitude=2.3522,
            description="The City of Light, known for art, fashion, and culture",
            avg_daily_cost=120,
            budget_daily_cost=60,
            moderate_daily_cost=100,
            comfortable_daily_cost=200,
            student_discounts_available=True,
            best_time_to_visit="April to June, September to November"
        ),
        Destination(
            name="London",
            country="United Kingdom",
            latitude=51.5074,
            longitude=-0.1278,
            description="A global city with history, culture, and entertainment",
            avg_daily_cost=150,
            budget_daily_cost=70,
            moderate_daily_cost=120,
            comfortable_daily_cost=250,
            student_discounts_available=True,
            best_time_to_visit="May to September"
        ),
        Destination(
            name="Barcelona",
            country="Spain",
            latitude=41.3851,
            longitude=2.1734,
            description="Vibrant city with stunning architecture and beaches",
            avg_daily_cost=100,
            budget_daily_cost=50,
            moderate_daily_cost=80,
            comfortable_daily_cost=150,
            student_discounts_available=True,
            best_time_to_visit="May to June, September to October"
        ),
        Destination(
            name="Amsterdam",
            country="Netherlands",
            latitude=52.3676,
            longitude=4.9041,
            description="Picturesque city with canals and cycling culture",
            avg_daily_cost=130,
            budget_daily_cost=65,
            moderate_daily_cost=100,
            comfortable_daily_cost=200,
            student_discounts_available=True,
            best_time_to_visit="April to May, September to October"
        ),
        Destination(
            name="Prague",
            country="Czech Republic",
            latitude=50.0755,
            longitude=14.4378,
            description="Beautiful medieval city with affordable prices",
            avg_daily_cost=70,
            budget_daily_cost=40,
            moderate_daily_cost=60,
            comfortable_daily_cost=120,
            student_discounts_available=True,
            best_time_to_visit="April to May, September to October"
        ),
        Destination(
            name="Berlin",
            country="Germany",
            latitude=52.5200,
            longitude=13.4050,
            description="Historic city with vibrant nightlife and art scene",
            avg_daily_cost=90,
            budget_daily_cost=45,
            moderate_daily_cost=75,
            comfortable_daily_cost=150,
            student_discounts_available=True,
            best_time_to_visit="May to September"
        ),
        Destination(
            name="Rome",
            country="Italy",
            latitude=41.9028,
            longitude=12.4964,
            description="Ancient city with incredible history and cuisine",
            avg_daily_cost=110,
            budget_daily_cost=55,
            moderate_daily_cost=90,
            comfortable_daily_cost=180,
            student_discounts_available=True,
            best_time_to_visit="April to June, September to October"
        ),
        Destination(
            name="Bangkok",
            country="Thailand",
            latitude=13.7563,
            longitude=100.5018,
            description="Exotic city with temples, food, and nightlife",
            avg_daily_cost=50,
            budget_daily_cost=25,
            moderate_daily_cost=45,
            comfortable_daily_cost=100,
            student_discounts_available=True,
            best_time_to_visit="November to February"
        ),
        Destination(
            name="Tokyo",
            country="Japan",
            latitude=35.6762,
            longitude=139.6503,
            description="Modern metropolis blending tradition and technology",
            avg_daily_cost=130,
            budget_daily_cost=70,
            moderate_daily_cost=110,
            comfortable_daily_cost=250,
            student_discounts_available=True,
            best_time_to_visit="March to May, September to November"
        ),
        Destination(
            name="New York City",
            country="USA",
            latitude=40.7128,
            longitude=-74.0060,
            description="The city that never sleeps with endless attractions",
            avg_daily_cost=200,
            budget_daily_cost=100,
            moderate_daily_cost=175,
            comfortable_daily_cost=350,
            student_discounts_available=True,
            best_time_to_visit="April to June, September to November"
        )
    ]
    
    db.session.bulk_save_objects(destinations)
    db.session.commit()
    logger.info("Sample destinations added to database")


# Create the application
app = create_app()


if __name__ == '__main__':
    logger.info(f"Starting AI Travel Planner on {config.HOST}:{config.PORT}")
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)

