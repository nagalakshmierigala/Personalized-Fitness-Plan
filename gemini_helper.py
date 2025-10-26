import os
from google import genai
from google.genai import types
from PIL import Image
import io

# IMPORTANT: KEEP THIS COMMENT
# Follow these instructions when using this blueprint:
# - Note that the newest Gemini model series is "gemini-2.5-flash" or gemini-2.5-pro"
#   - do not change this unless explicitly requested by the user

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def analyze_gym_equipment(image_bytes: bytes, mime_type: str = "image/jpeg") -> str:
    """Analyze gym equipment images and return a detailed list of available equipment."""
    response = client.models.generate_content(
        model="gemini-2.5-pro",
        contents=[
            types.Part.from_bytes(
                data=image_bytes,
                mime_type=mime_type,
            ),
            "Analyze this image and list all gym equipment visible. For each item, specify the type of equipment and what exercises it can be used for. Be specific and detailed."
        ],
    )
    return response.text if response.text else "No equipment detected"

def analyze_pantry(image_bytes: bytes, mime_type: str = "image/jpeg") -> str:
    """Analyze pantry images and return a detailed list of available food items."""
    response = client.models.generate_content(
        model="gemini-2.5-pro",
        contents=[
            types.Part.from_bytes(
                data=image_bytes,
                mime_type=mime_type,
            ),
            "Analyze this image and list all food items and ingredients visible. Categorize them by type (proteins, carbs, vegetables, etc.) and note any dietary-relevant information. Be specific and detailed."
        ],
    )
    return response.text if response.text else "No food items detected"

def validate_goal(user_profile: dict) -> dict:
    """Use AI to validate if the user's goal is realistic based on their profile."""
    prompt = f"""
You are a certified fitness and nutrition expert. Analyze the following user profile and determine if their goal is realistic and safe.

User Profile:
- Gender: {user_profile.get('gender', 'Not specified')}
- Age: {user_profile['age']} years
- Current Weight: {user_profile['weight']} kg
- Height: {user_profile['height']} cm
- Target Goal: {user_profile['target_goal']}
- Timeline: {user_profile['timeline']} weeks
- Health Info: {user_profile['health_info']}
- Dietary Preference: {user_profile['dietary_preference']}

Provide your analysis in the following format:
1. Is this goal realistic? (Yes/No)
2. Risk level (Low/Medium/High)
3. Recommended Daily Calorie Intake: [specific number based on gender, age, weight, height, and goal]
4. Recommended adjustment (if needed)
5. Brief explanation (2-3 sentences)

Be honest and prioritize the user's health and safety. Consider gender-specific metabolic rates when recommending calorie intake.
"""
    
    response = client.models.generate_content(
        model="gemini-2.5-pro",
        contents=prompt
    )
    
    return {
        "validation_text": response.text if response.text else "Unable to validate goal",
        "timestamp": user_profile.get('timestamp', '')
    }

def generate_meal_plan(user_profile: dict, pantry_analysis: str) -> str:
    """Generate a personalized 7-day meal plan based on user profile and pantry contents."""
    prompt = f"""
You are a certified nutritionist. Create a detailed 7-day personalized meal plan with precise calorie calculations.

User Profile:
- Gender: {user_profile.get('gender', 'Not specified')}
- Age: {user_profile['age']} years
- Weight: {user_profile['weight']} kg
- Height: {user_profile['height']} cm
- Target Goal: {user_profile['target_goal']}
- Timeline: {user_profile['timeline']} weeks
- Dietary Preference: {user_profile['dietary_preference']}
- Health Info: {user_profile['health_info']}

Available Pantry Items:
{pantry_analysis}

IMPORTANT: Calculate the recommended daily calorie intake based on:
1. Gender-specific basal metabolic rate (BMR)
2. Activity level and goal (weight loss, maintenance, or gain)
3. Timeline to reach the goal safely

Create a 7-day meal plan with the following format:

RECOMMENDED DAILY CALORIE TARGET: [Calculate specific number] calories
(Based on gender, age, weight, height, and goal)

DAY 1 - Monday
Breakfast: [meal details] - [specific calories, e.g., 450 cal]
Lunch: [meal details] - [specific calories, e.g., 550 cal]
Dinner: [meal details] - [specific calories, e.g., 600 cal]
Snacks: [snack details] - [specific calories, e.g., 200 cal]
Total Daily Calories: [exact sum, e.g., 1800 cal]

[Continue for all 7 days]

NUTRITIONAL SUMMARY:
- Daily Calorie Target: [specific number] calories
- Average Daily Calories (Week): [number] calories
- Daily Macro Breakdown: Protein [X]g ([X]%), Carbs [X]g ([X]%), Fats [X]g ([X]%)
- Weekly calorie deficit/surplus: [number] calories

SHOPPING LIST:
[List any additional items needed beyond what's in the pantry]

Make meals practical, delicious, and aligned with their dietary preferences and available ingredients.
"""
    
    response = client.models.generate_content(
        model="gemini-2.5-pro",
        contents=prompt
    )
    
    return response.text if response.text else "Unable to generate meal plan"

def generate_workout_plan(user_profile: dict, equipment_analysis: str) -> str:
    """Generate a personalized 7-day workout plan based on user profile and available equipment."""
    prompt = f"""
You are a certified personal trainer. Create a detailed 7-day personalized workout plan with calorie burn estimates.

User Profile:
- Gender: {user_profile.get('gender', 'Not specified')}
- Age: {user_profile['age']} years
- Weight: {user_profile['weight']} kg
- Height: {user_profile['height']} cm
- Target Goal: {user_profile['target_goal']}
- Timeline: {user_profile['timeline']} weeks
- Health Info: {user_profile['health_info']}

Available Equipment:
{equipment_analysis}

Create a 7-day workout plan with the following format:

DAY 1 - [Day of week]
Focus: [e.g., Upper Body, Lower Body, Cardio, etc.]
Warm-up: [5-10 minutes]

Main Workout:
1. [Exercise name] - [Sets] x [Reps] - [Equipment needed]
2. [Exercise name] - [Sets] x [Reps] - [Equipment needed]
[Continue for 5-8 exercises]

Cool-down: [5-10 minutes]
Duration: [Total workout time]
Estimated Calories Burned: [approximate calories based on gender, weight, and intensity]

[Continue for all 7 days with rest days as appropriate]

WEEKLY SUMMARY:
- Total workout days: [number]
- Focus areas covered: [list]
- Total weekly calorie burn: [approximate total based on gender and weight]
- Average calories per workout session: [number]

CALORIE BALANCE:
- Daily calorie burn from exercise: [average number]
- Combined with meal plan for optimal results

SAFETY NOTES:
[Any important safety considerations based on health info and gender-specific considerations]

Make the plan progressive, safe, and achievable with the available equipment. Consider gender-specific strength and endurance factors.
"""
    
    response = client.models.generate_content(
        model="gemini-2.5-pro",
        contents=prompt
    )
    
    return response.text if response.text else "Unable to generate workout plan"

def estimate_timeline(user_profile: dict) -> str:
    """Estimate a realistic timeline to achieve the goal."""
    prompt = f"""
You are a fitness expert. Estimate a realistic timeline for achieving the following goal with calorie considerations.

User Profile:
- Gender: {user_profile.get('gender', 'Not specified')}
- Age: {user_profile['age']} years
- Weight: {user_profile['weight']} kg
- Height: {user_profile['height']} cm
- Target Goal: {user_profile['target_goal']}
- Desired Timeline: {user_profile['timeline']} weeks
- Health Info: {user_profile['health_info']}

Provide:
1. Realistic Timeline: [X weeks/months]
2. Expected Weekly Progress: [specific metrics like kg/week]
3. Calorie Strategy: [daily calorie target and deficit/surplus needed]
4. Milestone Checkpoints: [List 3-4 key milestones with timeframes]
5. Success Factors: [2-3 key factors for success]

Consider gender-specific metabolic rates and realistic progress expectations. Be realistic and evidence-based.
"""
    
    response = client.models.generate_content(
        model="gemini-2.5-pro",
        contents=prompt
    )
    
    return response.text if response.text else "Unable to estimate timeline"
