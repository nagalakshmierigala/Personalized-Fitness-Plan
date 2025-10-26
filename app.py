import streamlit as st
from datetime import datetime
from PIL import Image
import io
import os

# Import custom modules
from gemini_helper import (
    analyze_gym_equipment, analyze_pantry, validate_goal,
    generate_meal_plan, generate_workout_plan, estimate_timeline
)
from database import (
    init_database, save_user_profile, save_generated_plan,
    get_latest_profile, save_progress, get_progress_history, get_all_profiles
)
from email_calendar import create_calendar_file, send_plan_email
from utils import (
    calculate_bmi, get_bmi_category, validate_user_input,
    format_date, calculate_progress_percentage, get_image_mime_type
)

# Initialize database
init_database()

# Page configuration
st.set_page_config(
    page_title="AI Fitness Copilot",
    page_icon="💪",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .warning-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        color: #856404;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'page' not in st.session_state:
    st.session_state.page = 'home'
if 'user_profile' not in st.session_state:
    st.session_state.user_profile = None
if 'generated_plans' not in st.session_state:
    st.session_state.generated_plans = None

# Sidebar navigation
st.sidebar.title("🏋️ Navigation")
page = st.sidebar.radio(
    "Go to",
    ["Home", "Create New Plan", "Progress Tracking", "View History"]
)

# Update page state
st.session_state.page = page.lower().replace(" ", "_")

# HOME PAGE
if st.session_state.page == 'home':
    st.markdown('<div class="main-header">💪 AI Fitness Copilot</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Your Personal AI-Powered Health & Fitness Assistant</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 🎯 Personalized Plans")
        st.write("Get custom 7-day meal and workout plans tailored to your goals, dietary preferences, and available equipment.")
    
    with col2:
        st.markdown("### 🤖 AI-Powered Analysis")
        st.write("Upload images of your gym equipment and pantry. Our AI analyzes them to create realistic, achievable plans.")
    
    with col3:
        st.markdown("### 📊 Progress Tracking")
        st.write("Track your weekly progress, stay motivated, and adjust your plan based on results.")
    
    st.markdown("---")
    
    st.markdown("### ✨ Features")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        - 📝 **Comprehensive Input Form** - Age, weight, height, dietary preferences, and health info
        - 🏋️ **Equipment Analysis** - Upload photos of your gym equipment
        - 🥗 **Pantry Scanning** - Upload photos of your pantry/fridge
        - ✅ **Goal Validation** - AI checks if your goal is realistic and safe
        """)
    
    with col2:
        st.markdown("""
        - 🍽️ **7-Day Meal Plans** - Personalized nutrition with calorie tracking
        - 💪 **7-Day Workout Plans** - Custom exercises based on your equipment
        - 📧 **Email Delivery** - Get your plan sent to your email
        - 📅 **Calendar Reminders** - Download .ics file with workout schedules
        """)
    
    st.markdown("---")
    st.info("👈 Use the sidebar to navigate to 'Create New Plan' and get started!")

# CREATE NEW PLAN PAGE
elif st.session_state.page == 'create_new_plan':
    st.title("🎯 Create Your Personalized Fitness Plan")
    
    # Check for API key
    if not os.environ.get("GEMINI_API_KEY"):
        st.error("⚠️ GEMINI_API_KEY is not set. Please configure your API key to use this application.")
        st.stop()
    
    with st.form("fitness_form"):
        st.markdown("### 👤 Personal Information")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        with col2:
            age = st.number_input("Age (years)", min_value=13, max_value=100, value=30)
        with col3:
            weight = st.number_input("Current Weight (kg)", min_value=30.0, max_value=300.0, value=70.0, step=0.1)
        with col4:
            height = st.number_input("Height (cm)", min_value=100.0, max_value=250.0, value=170.0, step=0.1)
        
        st.markdown("### 🎯 Goals & Preferences")
        
        col1, col2 = st.columns(2)
        
        with col1:
            dietary_preference = st.selectbox(
                "Dietary Preference",
                ["No Restrictions", "Vegetarian", "Vegan", "Pescatarian", "Keto", "Paleo", "Gluten-Free", "Dairy-Free"]
            )
        
        with col2:
            timeline = st.number_input("Timeline (weeks)", min_value=1, max_value=52, value=8)
        
        target_goal = st.text_area(
            "Target Goal (be specific)",
            placeholder="Example: Lose 5kg of fat while maintaining muscle mass, or Gain 3kg of lean muscle",
            height=100
        )
        
        health_info = st.text_area(
            "Health Information & Restrictions",
            placeholder="Any injuries, medical conditions, allergies, or physical limitations we should know about?",
            height=100
        )
        
        st.markdown("### 📸 Upload Images (Optional)")
        st.caption("Upload images for more personalized plans, or skip to get a general plan")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**🏋️ Gym Equipment (Optional)**")
            gym_images = st.file_uploader(
                "Upload images of your gym equipment for tailored workouts",
                type=["jpg", "jpeg", "png"],
                accept_multiple_files=True,
                key="gym"
            )
        
        with col2:
            st.markdown("**🥗 Pantry/Fridge (Optional)**")
            pantry_images = st.file_uploader(
                "Upload images of your pantry/fridge for customized meals",
                type=["jpg", "jpeg", "png"],
                accept_multiple_files=True,
                key="pantry"
            )
        
        st.markdown("### 📧 Email (Optional)")
        email = st.text_input("Email Address", placeholder="your.email@example.com")
        
        submit_button = st.form_submit_button("🚀 Generate My Personalized Plan", use_container_width=True)
    
    # Display uploaded images preview
    if gym_images:
        st.markdown("#### Preview: Gym Equipment Images")
        cols = st.columns(min(len(gym_images), 4))
        for idx, img_file in enumerate(gym_images[:4]):
            with cols[idx]:
                image = Image.open(img_file)
                st.image(image, caption=f"Equipment {idx+1}", use_container_width=True)
                img_file.seek(0)  # Reset file pointer after preview
    
    if pantry_images:
        st.markdown("#### Preview: Pantry Images")
        cols = st.columns(min(len(pantry_images), 4))
        for idx, img_file in enumerate(pantry_images[:4]):
            with cols[idx]:
                image = Image.open(img_file)
                st.image(image, caption=f"Pantry {idx+1}", use_container_width=True)
                img_file.seek(0)  # Reset file pointer after preview
    
    if submit_button:
        # Create user profile
        user_profile = {
            'timestamp': datetime.now().isoformat(),
            'gender': gender,
            'age': age,
            'weight': weight,
            'height': height,
            'dietary_preference': dietary_preference,
            'health_info': health_info if health_info else "None provided",
            'target_goal': target_goal,
            'timeline': timeline,
            'email': email
        }
        
        # Validate input
        is_valid, errors = validate_user_input(user_profile)
        
        if not is_valid:
            st.error("❌ Please fix the following errors:")
            for error in errors:
                st.error(f"• {error}")
            st.stop()
        
        # Show BMI information
        bmi = calculate_bmi(weight, height)
        bmi_category = get_bmi_category(bmi)
        st.info(f"📊 Your BMI: {bmi:.1f} ({bmi_category})")
        
        # Process and generate plan
        spinner_message = "🤖 Generating your personalized plan... This may take a minute."
        if gym_images or pantry_images:
            spinner_message = "🤖 Analyzing your images and generating your personalized plan... This may take a minute."
        
        with st.spinner(spinner_message):
            try:
                # Analyze gym equipment (if uploaded)
                equipment_analysis = ""
                if gym_images:
                    # Reset all file pointers before analysis
                    for img in gym_images:
                        img.seek(0)
                    
                    equipment_analyses = []
                    for gym_img in gym_images:
                        img_bytes = gym_img.read()
                        mime_type = get_image_mime_type(gym_img.name)
                        analysis = analyze_gym_equipment(img_bytes, mime_type)
                        equipment_analyses.append(analysis)
                        gym_img.seek(0)  # Reset file pointer
                    
                    equipment_analysis = "\n\n".join(equipment_analyses)
                else:
                    equipment_analysis = "No gym equipment images provided. Plan will include bodyweight and general exercises."
                
                # Analyze pantry (if uploaded)
                pantry_analysis = ""
                if pantry_images:
                    # Reset all file pointers before analysis
                    for img in pantry_images:
                        img.seek(0)
                    
                    pantry_analyses = []
                    for pantry_img in pantry_images:
                        img_bytes = pantry_img.read()
                        mime_type = get_image_mime_type(pantry_img.name)
                        analysis = analyze_pantry(img_bytes, mime_type)
                        pantry_analyses.append(analysis)
                        pantry_img.seek(0)  # Reset file pointer
                    
                    pantry_analysis = "\n\n".join(pantry_analyses)
                else:
                    pantry_analysis = "No pantry images provided. Plan will include common, widely available ingredients based on dietary preferences."
                
                # Validate goal
                goal_validation = validate_goal(user_profile)
                
                # Generate timeline estimate
                timeline_estimate = estimate_timeline(user_profile)
                
                # Generate meal plan
                meal_plan = generate_meal_plan(user_profile, pantry_analysis)
                
                # Generate workout plan
                workout_plan = generate_workout_plan(user_profile, equipment_analysis)
                
                # Save to database
                profile_id = save_user_profile(user_profile)
                
                plan_data = {
                    'timestamp': datetime.now().isoformat(),
                    'meal_plan': meal_plan,
                    'workout_plan': workout_plan,
                    'timeline_estimate': timeline_estimate,
                    'goal_validation': goal_validation['validation_text'],
                    'equipment_analysis': equipment_analysis,
                    'pantry_analysis': pantry_analysis
                }
                
                plan_id = save_generated_plan(profile_id, plan_data)
                
                # Create calendar file
                calendar_file = create_calendar_file(user_profile, meal_plan, workout_plan)
                
                # Send email (or save email content)
                if email:
                    email_result = send_plan_email(
                        email, user_profile, meal_plan, workout_plan,
                        timeline_estimate, goal_validation['validation_text'], calendar_file
                    )
                
                # Store in session state
                st.session_state.user_profile = user_profile
                st.session_state.user_profile['id'] = profile_id
                st.session_state.generated_plans = plan_data
                
                st.success("✅ Your personalized plan has been generated successfully!")
                
                # Display results
                st.markdown("---")
                st.markdown("## 📋 Your Personalized Fitness Plan")
                
                # Goal Validation
                with st.expander("✅ Goal Validation & Analysis", expanded=True):
                    st.markdown(goal_validation['validation_text'])
                
                # Timeline Estimate
                with st.expander("⏱️ Timeline & Milestones", expanded=True):
                    st.markdown(timeline_estimate)
                
                # Meal Plan
                with st.expander("🍽️ 7-Day Meal Plan", expanded=False):
                    st.markdown(meal_plan)
                
                # Workout Plan
                with st.expander("💪 7-Day Workout Plan", expanded=False):
                    st.markdown(workout_plan)
                
                # Equipment Analysis
                with st.expander("🏋️ Available Equipment Analysis", expanded=False):
                    st.markdown(equipment_analysis)
                
                # Pantry Analysis
                with st.expander("🥗 Available Food Items", expanded=False):
                    st.markdown(pantry_analysis)
                
                # Download options
                st.markdown("---")
                st.markdown("### 📥 Download Your Plan")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Download calendar file
                    if os.path.exists(calendar_file):
                        with open(calendar_file, 'rb') as f:
                            st.download_button(
                                label="📅 Download Calendar Reminders (.ics)",
                                data=f.read(),
                                file_name=calendar_file,
                                mime="text/calendar"
                            )
                
                with col2:
                    # Download full plan as text
                    full_plan = f"""
AI FITNESS COPILOT - PERSONALIZED PLAN
Generated: {format_date(user_profile['timestamp'])}

═══════════════════════════════════════════════
YOUR PROFILE
═══════════════════════════════════════════════
Gender: {gender}
Age: {age} years
Weight: {weight} kg
Height: {height} cm
BMI: {bmi:.1f} ({bmi_category})
Target Goal: {target_goal}
Timeline: {timeline} weeks
Dietary Preference: {dietary_preference}

═══════════════════════════════════════════════
GOAL VALIDATION
═══════════════════════════════════════════════
{goal_validation['validation_text']}

═══════════════════════════════════════════════
TIMELINE ESTIMATE
═══════════════════════════════════════════════
{timeline_estimate}

═══════════════════════════════════════════════
7-DAY MEAL PLAN
═══════════════════════════════════════════════
{meal_plan}

═══════════════════════════════════════════════
7-DAY WORKOUT PLAN
═══════════════════════════════════════════════
{workout_plan}

═══════════════════════════════════════════════
EQUIPMENT AVAILABLE
═══════════════════════════════════════════════
{equipment_analysis}

═══════════════════════════════════════════════
PANTRY ITEMS
═══════════════════════════════════════════════
{pantry_analysis}
"""
                    st.download_button(
                        label="📄 Download Full Plan (TXT)",
                        data=full_plan,
                        file_name="my_fitness_plan.txt",
                        mime="text/plain"
                    )
                
                if email:
                    st.info(f"📧 Plan details have been prepared for email delivery to: {email}")
                    if os.path.exists("plan_email.txt"):
                        with open("plan_email.txt", 'r') as f:
                            email_content = f.read()
                        st.text_area("Email Content Preview", email_content, height=200)
                
            except Exception as e:
                st.error(f"❌ An error occurred: {str(e)}")
                st.error("Please check your API key and try again.")

# PROGRESS TRACKING PAGE
elif st.session_state.page == 'progress_tracking':
    st.title("📊 Weekly Progress Tracking")
    
    # Get latest profile
    latest_profile = get_latest_profile()
    
    if not latest_profile:
        st.warning("⚠️ No profile found. Please create a new plan first.")
        st.stop()
    
    st.markdown(f"### Tracking progress for: **{latest_profile['target_goal']}**")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Gender", latest_profile.get('gender', 'Not specified'))
    with col2:
        st.metric("Age", f"{latest_profile['age']} years")
    with col3:
        st.metric("Initial Weight", f"{latest_profile['weight']} kg")
    with col4:
        st.metric("Timeline", f"{latest_profile['timeline']} weeks")
    
    st.markdown(f"**Started:** {format_date(latest_profile['timestamp'])}")
    
    st.markdown("---")
    
    # Get progress history
    progress_history = get_progress_history(latest_profile['id'])
    
    if progress_history:
        st.markdown("### 📈 Progress History")
        
        # Display progress chart
        import pandas as pd
        
        df = pd.DataFrame(progress_history)
        df['week_number'] = df['week_number'].astype(int)
        
        st.line_chart(df.set_index('week_number')['current_weight'])
        
        # Display table
        st.dataframe(
            df[['week_number', 'current_weight', 'notes', 'timestamp']],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No progress entries yet. Add your first weekly update below!")
    
    st.markdown("---")
    st.markdown("### ➕ Add Weekly Progress")
    
    with st.form("progress_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            week_number = st.number_input(
                "Week Number",
                min_value=1,
                max_value=52,
                value=len(progress_history) + 1
            )
        
        with col2:
            current_weight = st.number_input(
                "Current Weight (kg)",
                min_value=30.0,
                max_value=300.0,
                value=latest_profile['weight'],
                step=0.1
            )
        
        notes = st.text_area(
            "Notes (optional)",
            placeholder="How are you feeling? Any challenges or wins this week?",
            height=100
        )
        
        submit_progress = st.form_submit_button("💾 Save Progress", use_container_width=True)
    
    if submit_progress:
        save_progress(latest_profile['id'], week_number, current_weight, notes)
        st.success(f"✅ Progress for Week {week_number} saved successfully!")
        st.rerun()

# VIEW HISTORY PAGE
elif st.session_state.page == 'view_history':
    st.title("📚 Plan History")
    
    all_profiles = get_all_profiles()
    
    if not all_profiles:
        st.warning("⚠️ No plans found. Create your first plan to get started!")
        st.stop()
    
    st.markdown(f"### Total Plans Created: {len(all_profiles)}")
    
    for idx, profile in enumerate(all_profiles):
        with st.expander(f"Plan {idx + 1}: {profile['target_goal']} - {format_date(profile['timestamp'])}", expanded=(idx == 0)):
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Gender", profile.get('gender', 'Not specified'))
                st.metric("Age", f"{profile['age']} years")
            
            with col2:
                st.metric("Weight", f"{profile['weight']} kg")
                st.metric("Height", f"{profile['height']} cm")
            
            with col3:
                bmi = calculate_bmi(profile['weight'], profile['height'])
                st.metric("BMI", f"{bmi:.1f}")
                st.metric("Timeline", f"{profile['timeline']} weeks")
            
            with col4:
                st.metric("Diet", profile['dietary_preference'])
                st.write("")
            
            st.markdown(f"**Target Goal:** {profile['target_goal']}")
            st.markdown(f"**Health Info:** {profile['health_info']}")
            
            # Show progress
            progress_data = get_progress_history(profile['id'])
            if progress_data:
                st.markdown(f"**Progress Entries:** {len(progress_data)}")
