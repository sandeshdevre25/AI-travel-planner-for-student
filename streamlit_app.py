"""
AI Travel Planner for Students - Streamlit Application
A beautiful, interactive travel planning app powered by AI
"""
import streamlit as st
import json
import os
from datetime import datetime, timedelta
import pandas as pd

# Try to import OpenAI, fallback to demo mode
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# Page configuration
st.set_page_config(
    page_title="AI Travel Planner for Students",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    }
    
    /* Title styling */
    h1 {
        background: linear-gradient(45deg, #4a90e2, #50c878);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
    }
    
    /* Card styling */
    .card {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 15px;
        padding: 20px;
        margin: 10px 0;
        backdrop-filter: blur(10px);
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: rgba(22, 33, 62, 0.95);
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(45deg, #4a90e2, #50c878);
        border: none;
        border-radius: 10px;
        padding: 0.5rem 1rem;
        font-weight: 600;
    }
    
    /* Input styling */
    .stTextInput > div > div {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
    }
    
    /* Metric cards */
    [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 15px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'itinerary' not in st.session_state:
    st.session_state.itinerary = None
if 'generated' not in st.session_state:
    st.session_state.generated = False


def get_api_key():
    """Get OpenAI API key from environment or user input"""
    api_key = os.environ.get('OPENAI_API_KEY', '')
    if not api_key:
        api_key = st.session_state.get('openai_key', '')
    return api_key


def generate_demo_itinerary(destination, start_date, end_date, budget, preferences):
    """Generate a demo itinerary when API is not available"""
    start = datetime.strptime(start_date, '%Y-%m-%d')
    end = datetime.strptime(end_date, '%Y-%m-%d')
    days = (end - start).days + 1
    daily_budget = budget / days
    
    daily_itinerary = []
    
    for day_num in range(1, days + 1):
        current_date = start + timedelta(days=day_num - 1)
        
        day_data = {
            "day": day_num,
            "date": current_date.strftime("%Y-%m-%d"),
            "theme": f"Explore {destination} - Day {day_num}",
            "activities": [
                {
                    "time": "09:00",
                    "name": "City Center Exploration",
                    "description": "Start your day exploring the heart of the city",
                    "category": "sightseeing",
                    "location": "City Center",
                    "estimated_cost": 0,
                    "duration_minutes": 60,
                    "student_discount": False,
                    "free": True
                },
                {
                    "time": "10:30",
                    "name": "Local Museum Visit",
                    "description": "Explore local history and culture with student discount",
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
        
        daily_itinerary.append(day_data)
    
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


def generate_ai_itinerary(destination, start_date, end_date, budget, preferences, api_key):
    """Generate itinerary using OpenAI API"""
    if not api_key:
        return None
    
    try:
        client = openai.OpenAI(api_key=api_key)
        
        days = (datetime.strptime(end_date, '%Y-%m-%d') - 
                datetime.strptime(start_date, '%Y-%m-%d')).days + 1
        
        system_prompt = """You are an expert travel planner specializing in budget travel for students. 
Your goal is to create personalized, detailed, and budget-friendly travel itineraries.

Guidelines:
1. Always prioritize student budgets and suggest ways to save money
2. Include student discounts where applicable
3. Suggest free or low-cost activities
4. Recommend budget accommodations (hostels, Airbnb, couchsurfing)
5. Include local food spots that are affordable
6. Optimize daily schedules for time and cost efficiency
7. Always include transportation options and costs

Output format must be valid JSON that can be parsed."""
        
        user_prompt = f"""Create a {days}-day travel itinerary for {destination} from {start_date} to {end_date}.

Budget: ${budget} total (${budget/days:.0f}/day)
Budget Level: {preferences.get('budget_level', 'budget')}
Travel Style: {preferences.get('travel_style', 'cultural')}
Pace: {preferences.get('pace', 'moderate')}
Group Size: {preferences.get('group_size', 1)}

Provide a detailed JSON itinerary with daily activities, meals, accommodation, and transportation."""
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=4000
        )
        
        content = response.choices[0].message.content
        
        # Try to parse JSON from response
        try:
            itinerary = json.loads(content)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown
            if '```json' in content:
                content = content.split('```json')[1].split('```')[0]
            elif '```' in content:
                content = content.split('```')[1].split('```')[0]
            itinerary = json.loads(content)
        
        return itinerary
        
    except Exception as e:
        st.error(f"Error generating itinerary: {str(e)}")
        return None


def main():
    """Main Streamlit app function"""
    
    # Sidebar
    with st.sidebar:
        st.title("✈️ Travel Settings")
        
        st.markdown("---")
        
        # API Key input
        st.subheader("🔑 API Configuration")
        api_key = st.text_input(
            "OpenAI API Key (optional)",
            type="password",
            help="Leave empty to use demo mode"
        )
        if api_key:
            st.session_state.openai_key = api_key
        
        st.markdown("---")
        
        # Quick destinations
        st.subheader("🌍 Popular Destinations")
        destinations = [
            "Paris, France", "London, UK", "Barcelona, Spain",
            "Amsterdam, Netherlands", "Prague, Czech Republic",
            "Berlin, Germany", "Rome, Italy", "Bangkok, Thailand",
            "Tokyo, Japan", "New York City, USA"
        ]
        for dest in destinations[:5]:
            if st.button(dest, use_container_width=True):
                st.session_state.selected_destination = dest
        
        st.markdown("---")
        
        # Tips
        st.info("💡 Tip: Use demo mode to generate itineraries without an API key!")
    
    # Main content
    st.title("✈️ AI Travel Planner for Students")
    st.markdown("### Plan your perfect budget-friendly trip with AI")
    
    # Get today's date for min values
    today = datetime.now().strftime('%Y-%m-%d')
    
    # Input form
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        destination = st.text_input(
            "🎯 Destination",
            placeholder="e.g., Paris, France",
            value=st.session_state.get('selected_destination', '')
        )
    
    with col2:
        start_date = st.date_input(
            "📅 Start Date",
            min_value=datetime.strptime(today, '%Y-%m-%d'),
            value=datetime.strptime(today, '%Y-%m-%d') + timedelta(days=7)
        )
    
    with col3:
        end_date = st.date_input(
            "📅 End Date",
            min_value=start_date,
            value=start_date + timedelta(days=4)
        )
    
    # Budget section
    st.markdown("### 💰 Budget & Preferences")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        budget = st.number_input(
            "Total Budget ($)",
            min_value=50,
            max_value=5000,
            value=500,
            step=50
        )
    
    with col2:
        budget_level = st.selectbox(
            "Budget Level",
            ["budget", "moderate", "comfortable"],
            format_func=lambda x: x.capitalize()
        )
    
    with col3:
        travel_style = st.selectbox(
            "Travel Style",
            ["cultural", "adventure", "relax", "foodie"],
            format_func=lambda x: x.capitalize()
        )
    
    with col4:
        pace = st.selectbox(
            "Trip Pace",
            ["relaxed", "moderate", "intensive"],
            format_func=lambda x: x.capitalize()
        )
    
    # Additional options
    with st.expander("⚙️ Advanced Options"):
        col1, col2 = st.columns(2)
        with col1:
            group_size = st.number_input("Group Size", min_value=1, max_value=20, value=1)
        with col2:
            include_food = st.checkbox("Include meal recommendations", value=True)
    
    # Generate button
    if st.button("🚀 Generate Itinerary", type="primary", use_container_width=True):
        if not destination:
            st.error("Please enter a destination!")
        elif end_date < start_date:
            st.error("End date must be after start date!")
        else:
            with st.spinner("🤔 AI is creating your perfect itinerary..."):
                preferences = {
                    'budget_level': budget_level,
                    'travel_style': travel_style,
                    'pace': pace,
                    'group_size': group_size
                }
                
                # Try AI first, fallback to demo
                api_key = get_api_key()
                if api_key and OPENAI_AVAILABLE:
                    itinerary = generate_ai_itinerary(
                        destination, 
                        start_date.strftime('%Y-%m-%d'),
                        end_date.strftime('%Y-%m-%d'),
                        budget,
                        preferences,
                        api_key
                    )
                else:
                    itinerary = None
                
                # Use demo if AI failed or no API key
                if itinerary is None:
                    itinerary = generate_demo_itinerary(
                        destination,
                        start_date.strftime('%Y-%m-%d'),
                        end_date.strftime('%Y-%m-%d'),
                        budget,
                        preferences
                    )
                
                st.session_state.itinerary = itinerary
                st.session_state.generated = True
    
    # Display results
    if st.session_state.generated and st.session_state.itinerary:
        itinerary = st.session_state.itinerary
        
        st.markdown("---")
        st.markdown("## 📋 Your Travel Itinerary")
        
        # Trip Summary
        summary = itinerary.get('trip_summary', {})
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📍 Destination", summary.get('destination', 'N/A'))
        with col2:
            st.metric("📅 Duration", f"{summary.get('total_days', 0)} days")
        with col3:
            st.metric("💵 Total Budget", f"${summary.get('total_budget', 0):.0f}")
        with col4:
            st.metric("📊 Daily Budget", f"${summary.get('daily_budget', 0):.0f}")
        
        # Budget breakdown chart
        st.markdown("### 💰 Budget Breakdown")
        
        breakdown = itinerary.get('budget_breakdown', {})
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Create a simple bar chart for budget
            budget_data = {
                'Category': ['Accommodation', 'Food', 'Transportation', 'Activities', 'Misc'],
                'Amount': [
                    breakdown.get('accommodation', 0),
                    breakdown.get('food', 0),
                    breakdown.get('transportation', 0),
                    breakdown.get('activities', 0),
                    breakdown.get('miscellaneous', 0)
                ]
            }
            st.bar_chart(pd.DataFrame(budget_data).set_index('Category'))
        
        with col2:
            st.markdown("#### Budget Details")
            st.write(f"🏨 **Accommodation**: ${breakdown.get('accommodation', 0):.0f}")
            st.write(f"🍽️ **Food & Drinks**: ${breakdown.get('food', 0):.0f}")
            st.write(f"🚌 **Transportation**: ${breakdown.get('transportation', 0):.0f}")
            st.write(f"🎫 **Activities**: ${breakdown.get('activities', 0):.0f}")
            st.write(f"📦 **Miscellaneous**: ${breakdown.get('miscellaneous', 0):.0f}")
            st.markdown(f"**Total: ${breakdown.get('total', 0):.0f}**")
        
        # Student discounts
        st.markdown("### 🎓 Student Discounts")
        
        discounts = itinerary.get('student_discounts', [])
        if discounts:
            for discount in discounts:
                st.success(f"🎫 **{discount.get('location', 'Location')}**: {discount.get('discount', 'Discount')} - {discount.get('how_to_get', 'How to get')}")
        else:
            st.info("No specific student discounts available for this destination")
        
        # Daily itinerary
        st.markdown("### 📅 Daily Itinerary")
        
        daily = itinerary.get('daily_itinerary', [])
        
        for day_data in daily:
            with st.expander(f"**Day {day_data.get('day', 1)}** - {day_data.get('date', '')} - {day_data.get('theme', '')}", expanded=True):
                # Activities
                activities = day_data.get('activities', [])
                
                for activity in activities:
                    col1, col2, col3 = st.columns([1, 4, 1])
                    
                    with col1:
                        st.markdown(f"**{activity.get('time', '')}**")
                    
                    with col2:
                        st.markdown(f"**{activity.get('name', '')}**")
                        st.caption(f"{activity.get('description', '')} | 📍 {activity.get('location', '')} | ⏱️ {activity.get('duration_minutes', 0)} min")
                        if activity.get('student_discount'):
                            st.markdown("🎓 Student discount available!")
                    
                    with col3:
                        if activity.get('free'):
                            st.markdown("**FREE** 🆓")
                        else:
                            st.markdown(f"**${activity.get('estimated_cost', 0):.0f}**")
                
                # Meals
                meals = day_data.get('meals', {})
                if meals:
                    st.markdown("#### 🍽️ Meals")
                    cols = st.columns(3)
                    
                    for idx, (meal_name, meal_data) in enumerate(meals.items()):
                        with cols[idx]:
                            st.markdown(f"**{meal_name.capitalize()}**: {meal_data.get('name', 'N/A')} - ${meal_data.get('cost', 0):.0f}")
                
                # Daily tip
                tips = day_data.get('tips', [])
                if tips:
                    st.info(f"💡 Tip: {tips[0]}")
        
        # Savings tips
        st.markdown("### 💡 Money-Saving Tips")
        
        savings_tips = breakdown.get('savings_tips', [])
        for tip in savings_tips:
            st.write(f"• {tip}")
        
        # Essential info
        essential = itinerary.get('essential_info', {})
        
        with st.expander("📞 Essential Information"):
            st.write(f"**🚇 Best way to get around**: {essential.get('best_way_to_get_around', 'N/A')}")
            st.write(f"**💵 Currency**: {essential.get('currency', 'USD')}")
            st.write(f"**🎓 Student ID Required**: {'Yes' if essential.get('student_id_required') else 'No'}")
            
            emergency = essential.get('emergency_contacts', [])
            if emergency:
                st.write("**📱 Emergency Contacts**:")
                for contact in emergency:
                    st.write(f"  • {contact}")
        
        # Download button
        if st.button("💾 Download Itinerary (JSON)"):
            st.download_button(
                label="Download",
                data=json.dumps(itinerary, indent=2),
                file_name=f"travel_itinerary_{destination.replace(' ', '_')}.json",
                mime="application/json"
            )
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: gray;'>
            <p>✈️ AI Travel Planner for Students | Made with ❤️ for students</p>
            <p>Version 1.0.0 | © 2024 Student Travel AI</p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()

