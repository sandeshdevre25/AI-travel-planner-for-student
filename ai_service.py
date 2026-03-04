"""
AI Service Module for generating travel itineraries
Uses OpenAI GPT API for intelligent itinerary generation
"""
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import config

# Configure logging
logging.basicConfig(level=config.LOG_LEVEL)
logger = logging.getLogger(__name__)


class AIService:
    """AI-powered travel itinerary generation service"""
    
    def __init__(self, api_key: str = None):
        """Initialize the AI service with API key"""
        self.api_key = api_key or config.OPENAI_API_KEY
        self.model = config.AI_MODEL
        self.temperature = config.AI_TEMPERATURE
        self.max_tokens = config.AI_MAX_TOKENS
        
    def _create_system_prompt(self) -> str:
        """Create the system prompt for the AI"""
        return """You are an expert travel planner specializing in budget travel for students. 
Your goal is to create personalized, detailed, and budget-friendly travel itineraries.

Guidelines:
1. Always prioritize student budgets and suggest ways to save money
2. Include student discounts where applicable
3. Suggest free or low-cost activities
4. Recommend budget accommodations (hostels, Airbnb, couchsurfing)
5. Include local food spots that are affordable
6. Optimize daily schedules for time and cost efficiency
7. Always include transportation options and costs
8. Be realistic about timing and travel distances
9. Consider the travel style and pace preferences

Output format must be valid JSON that can be parsed."""
    
    def _create_itinerary_prompt(
        self,
        destination: str,
        start_date: str,
        end_date: str,
        budget: float,
        preferences: Dict[str, Any]
    ) -> str:
        """Create the user prompt for itinerary generation"""
        
        days = (datetime.fromisoformat(end_date) - datetime.fromisoformat(start_date)).days + 1
        
        prompt = f"""Create a {days}-day travel itinerary for {destination} from {start_date} to {end_date}.

Budget: ${budget} total (${budget/days:.0f}/day)
Budget Level: {preferences.get('budget_level', 'budget')}
Travel Style: {preferences.get('travel_style', 'cultural')}
Pace: {preferences.get('pace', 'moderate')}
Group Size: {preferences.get('group_size', 1)}

Please create a detailed itinerary in the following JSON format:
{{
    "trip_summary": {{
        "destination": "destination name",
        "total_days": {days},
        "total_budget": {budget},
        "daily_budget": {budget/days:.2f},
        "travel_style": "{preferences.get('travel_style', 'cultural')}"
    }},
    "daily_itinerary": [
        {{
            "day": 1,
            "date": "YYYY-MM-DD",
            "theme": "theme or focus of the day",
            "activities": [
                {{
                    "time": "HH:MM",
                    "name": "activity name",
                    "description": "brief description",
                    "category": "museum|food|transport|sightseeing|activity|relax",
                    "location": "location name",
                    "estimated_cost": 0.0,
                    "duration_minutes": 60,
                    "student_discount": true/false,
                    "free": true/false
                }}
            ],
            "meals": {{
                "breakfast": {{"name": "place name", "cost": 0, "budget_friendly": true}},
                "lunch": {{"name": "place name", "cost": 0, "budget_friendly": true}},
                "dinner": {{"name": "place name", "cost": 0, "budget_friendly": true}}
            }},
            "accommodation": {{
                "name": "hotel/hostel name",
                "cost_per_night": 0,
                "type": "hostel|budget_hotel|airbnb"
            }},
            "transportation": [
                {{"type": "walk/bus/train/taxi", "from": "location A", "to": "location B", "cost": 0}}
            ],
            "daily_total": 0.0,
            "tips": ["tip1", "tip2"]
        }}
    ],
    "budget_breakdown": {{
        "accommodation": 0,
        "food": 0,
        "transportation": 0,
        "activities": 0,
        "miscellaneous": 0,
        "total": {budget},
        "savings_tips": ["tip1", "tip2"]
    }},
    "student_discounts": [
        {{"location": "place name", "discount": "percentage or description", "how_to_get": "instructions"}}
    ],
    "essential_info": {{
        "best_way_to_get_around": "public transport, walking, etc.",
        "currency": "local currency",
        "emergency_contacts": ["contact1"],
        "student_id_required": true
    }}
}}

Provide realistic costs based on the destination and budget level. Make sure the JSON is valid and can be parsed."""
        
        return prompt
    
    def generate_itinerary(
        self,
        destination: str,
        start_date: str,
        end_date: str,
        budget: float,
        preferences: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate a travel itinerary using AI
        
        Args:
            destination: The travel destination
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            budget: Total budget in USD
            preferences: User preferences dictionary
            
        Returns:
            Dictionary containing the generated itinerary
        """
        if preferences is None:
            preferences = {}
        
        # Validate inputs
        if budget < config.MIN_BUDGET or budget > config.MAX_BUDGET:
            raise ValueError(f"Budget must be between ${config.MIN_BUDGET} and ${config.MAX_BUDGET}")
        
        try:
            start = datetime.fromisoformat(start_date)
            end = datetime.fromisoformat(end_date)
            if end < start:
                raise ValueError("End date must be after start date")
        except ValueError as e:
            raise ValueError(f"Invalid date format: {e}")
        
        logger.info(f"Generating itinerary for {destination}, {start_date} to {end_date}, budget: ${budget}")
        
        # For demo/offline mode when no API key is available
        if not self.api_key or self.api_key == '':
            logger.warning("No API key provided, using demo itinerary")
            return self._generate_demo_itinerary(destination, start_date, end_date, budget, preferences)
        
        try:
            import openai
            
            # Set up the client
            client = openai.OpenAI(api_key=self.api_key)
            
            # Create prompts
            system_prompt = self._create_system_prompt()
            user_prompt = self._create_itinerary_prompt(
                destination, start_date, end_date, budget, preferences
            )
            
            # Make API call
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            # Parse the response
            content = response.choices[0].message.content
            
            # Extract JSON from response
            try:
                itinerary = json.loads(content)
            except json.JSONDecodeError:
                # Try to extract JSON from markdown code block
                if '```json' in content:
                    content = content.split('```json')[1].split('```')[0]
                elif '```' in content:
                    content = content.split('```')[1].split('```')[0]
                itinerary = json.loads(content)
            
            return itinerary
            
        except Exception as e:
            logger.error(f"Error generating itinerary: {e}")
            # Return demo itinerary on error
            return self._generate_demo_itinerary(destination, start_date, end_date, budget, preferences)
    
    def _generate_demo_itinerary(
        self,
        destination: str,
        start_date: str,
        end_date: str,
        budget: float,
        preferences: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate a demo itinerary when API is not available"""
        
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
        days = (end - start).days + 1
        daily_budget = budget / days
        
        daily_itinerary = []
        
        for day_num in range(1, days + 1):
            current_date = start + timedelta(days=day_num - 1)
            
            activity = {
                "day": day_num,
                "date": current_date.strftime("%Y-%m-%d"),
                "theme": f"Explore {destination} - Day {day_num}",
                "activities": [
                    {
                        "time": "09:00",
                        "name": f"Visit Main Square/City Center",
                        "description": "Start your day exploring the heart of the city",
                        "category": "sightseeing",
                        "location": "City Center",
                        "estimated_cost": 0,
                        "duration_minutes": 60,
                        "student_discount": True,
                        "free": True
                    },
                    {
                        "time": "10:30",
                        "name": "Local Museum Visit",
                        "description": "Explore local history and culture",
                        "category": "museum",
                        "location": "Local Museum",
                        "estimated_cost": 5,
                        "duration_minutes": 90,
                        "student_discount": True,
                        "free": False
                    },
                    {
                        "time": "12:30",
                        "name": "Budget Lunch",
                        "description": "Local affordable eatery",
                        "category": "food",
                        "location": "Local Restaurant",
                        "estimated_cost": 8,
                        "duration_minutes": 45,
                        "student_discount": False,
                        "free": False
                    },
                    {
                        "time": "14:00",
                        "name": "Walking Tour",
                        "description": "Explore neighborhoods on foot",
                        "category": "sightseeing",
                        "location": "Various",
                        "estimated_cost": 0,
                        "duration_minutes": 120,
                        "student_discount": False,
                        "free": True
                    },
                    {
                        "time": "17:00",
                        "name": "Parks and Recreation",
                        "description": "Relax at local park",
                        "category": "relax",
                        "location": "Central Park",
                        "estimated_cost": 0,
                        "duration_minutes": 60,
                        "student_discount": False,
                        "free": True
                    },
                    {
                        "time": "18:30",
                        "name": "Dinner",
                        "description": "Budget-friendly dinner",
                        "category": "food",
                        "location": "Street Food Area",
                        "estimated_cost": 10,
                        "duration_minutes": 45,
                        "student_discount": False,
                        "free": False
                    }
                ],
                "meals": {
                    "breakfast": {"name": "Hostel breakfast", "cost": 3, "budget_friendly": True},
                    "lunch": {"name": "Local Restaurant", "cost": 8, "budget_friendly": True},
                    "dinner": {"name": "Street Food Area", "cost": 10, "budget_friendly": True}
                },
                "accommodation": {
                    "name": "City Hostel",
                    "cost_per_night": daily_budget * 0.4,
                    "type": "hostel"
                },
                "transportation": [
                    {"type": "walking", "from": "Hostel", "to": "City Center", "cost": 0}
                ],
                "daily_total": daily_budget * 0.8,
                "tips": [
                    "Get a student ID for discounts",
                    "Walk as much as possible to save money",
                    "Eat at local spots instead of tourist areas"
                ]
            }
            
            daily_itinerary.append(activity)
        
        # Calculate budget breakdown
        accommodation_total = daily_budget * 0.4 * days
        food_total = daily_budget * 0.35 * days
        transport_total = daily_budget * 0.05 * days
        activities_total = daily_budget * 0.15 * days
        
        return {
            "trip_summary": {
                "destination": destination,
                "total_days": days,
                "total_budget": budget,
                "daily_budget": daily_budget,
                "travel_style": preferences.get('travel_style', 'cultural')
            },
            "daily_itinerary": daily_itinerary,
            "budget_breakdown": {
                "accommodation": round(accommodation_total, 2),
                "food": round(food_total, 2),
                "transportation": round(transport_total, 2),
                "activities": round(activities_total, 2),
                "miscellaneous": round(budget - (accommodation_total + food_total + transport_total + activities_total), 2),
                "total": budget,
                "savings_tips": [
                    "Book hostels in advance for best rates",
                    "Use student discounts at museums",
                    "Cook some meals yourself",
                    "Use public transportation",
                    "Travel during off-peak seasons"
                ]
            },
            "student_discounts": [
                {
                    "location": "All museums",
                    "discount": "50% off with student ID",
                    "how_to_get": "Show valid student ID at ticket counter"
                },
                {
                    "location": "Public Transportation",
                    "discount": "30% off student passes",
                    "how_to_get": "Get student pass at transit office"
                },
                {
                    "location": "Various restaurants",
                    "discount": "10% off",
                    "how_to_get": "Show student ID"
                }
            ],
            "essential_info": {
                "best_way_to_get_around": "Walking and public buses",
                "currency": "USD (or local currency)",
                "emergency_contacts": ["Local emergency: 911", "University abroad office"],
                "student_id_required": True
            }
        }
    
    def optimize_itinerary(
        self,
        itinerary: Dict[str, Any],
        new_budget: Optional[float] = None,
        new_days: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Optimize an existing itinerary based on new constraints
        
        Args:
            itinerary: Existing itinerary dictionary
            new_budget: New budget constraint (optional)
            new_days: Number of days to optimize for (optional)
            
        Returns:
            Optimized itinerary
        """
        optimized = itinerary.copy()
        
        if new_budget:
            # Recalculate daily budgets
            total_days = len(optimized.get('daily_itinerary', []))
            if total_days > 0:
                daily_budget = new_budget / total_days
                optimized['trip_summary']['total_budget'] = new_budget
                optimized['trip_summary']['daily_budget'] = daily_budget
                
                # Update budget breakdown
                breakdown = optimized.get('budget_breakdown', {})
                breakdown['total'] = new_budget
                breakdown['accommodation'] = new_budget * 0.4
                breakdown['food'] = new_budget * 0.35
                breakdown['transportation'] = new_budget * 0.05
                breakdown['activities'] = new_budget * 0.15
                breakdown['miscellaneous'] = new_budget * 0.05
                optimized['budget_breakdown'] = breakdown
        
        return optimized
    
    def get_budget_suggestions(
        self,
        destination: str,
        days: int,
        current_budget: float
    ) -> List[Dict[str, str]]:
        """
        Get suggestions for staying within budget
        
        Args:
            destination: Travel destination
            days: Number of days
            current_budget: Current budget
            
        Returns:
            List of suggestions
        """
        daily_budget = current_budget / days
        
        suggestions = []
        
        # Accommodation suggestions
        if daily_budget < 20:
            suggestions.append({
                "category": "accommodation",
                "suggestion": "Consider hostels or Couchsurfing",
                "save_amount": "$10-20/night"
            })
        elif daily_budget < 40:
            suggestions.append({
                "category": "accommodation",
                "suggestion": "Look for budget hostels or shared Airbnbs",
                "save_amount": "$5-15/night"
            })
        
        # Food suggestions
        suggestions.extend([
            {
                "category": "food",
                "suggestion": "Eat street food instead of restaurants",
                "save_amount": "$5-15/meal"
            },
            {
                "category": "food",
                "suggestion": "Cook some meals at hostel kitchen",
                "save_amount": "$10-20/day"
            }
        ])
        
        # Transportation suggestions
        suggestions.extend([
            {
                "category": "transportation",
                "suggestion": "Walk as much as possible",
                "save_amount": "$5-15/day"
            },
            {
                "category": "transportation",
                "suggestion": "Get student transport pass",
                "save_amount": "20-30% off"
            }
        ])
        
        # Activities suggestions
        suggestions.append({
            "category": "activities",
            "suggestion": "Visit free attractions and museums (many offer free entry days)",
            "save_amount": "$10-20/attraction"
        })
        
        return suggestions


# Singleton instance
ai_service = AIService()

