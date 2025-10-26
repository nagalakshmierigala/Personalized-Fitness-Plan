import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from ics import Calendar, Event
from datetime import datetime, timedelta
import os

def create_calendar_file(user_profile: dict, meal_plan: str, workout_plan: str) -> str:
    """Create an ICS calendar file with workout and meal prep reminders."""
    calendar = Calendar()
    
    # Starting date is today
    start_date = datetime.now()
    
    # Add 7 daily workout reminders
    for day in range(7):
        event_date = start_date + timedelta(days=day)
        
        # Workout reminder
        workout_event = Event()
        workout_event.name = f"Day {day + 1} Workout Session"
        workout_event.begin = event_date.replace(hour=7, minute=0, second=0)
        workout_event.duration = timedelta(hours=1)
        workout_event.description = f"Complete your Day {day + 1} workout as per your personalized plan.\n\nGoal: {user_profile['target_goal']}"
        calendar.events.add(workout_event)
        
        # Meal prep reminder
        meal_event = Event()
        meal_event.name = f"Day {day + 1} Meal Prep"
        meal_event.begin = event_date.replace(hour=18, minute=0, second=0)
        meal_event.duration = timedelta(minutes=30)
        meal_event.description = f"Prepare meals for Day {day + 1} according to your personalized meal plan."
        calendar.events.add(meal_event)
    
    # Add weekly check-in reminders
    for week in range(1, int(user_profile['timeline']) + 1):
        checkin_date = start_date + timedelta(weeks=week)
        checkin_event = Event()
        checkin_event.name = f"Week {week} Progress Check-in"
        checkin_event.begin = checkin_date.replace(hour=9, minute=0, second=0)
        checkin_event.duration = timedelta(minutes=15)
        checkin_event.description = f"Record your progress for week {week}. Weigh yourself and note any changes."
        calendar.events.add(checkin_event)
    
    # Save to file
    filename = "fitness_plan_calendar.ics"
    with open(filename, 'w') as f:
        f.writelines(calendar.serialize_iter())
    
    return filename

def send_plan_email(recipient_email: str, user_profile: dict, meal_plan: str, 
                    workout_plan: str, timeline: str, validation: str, 
                    calendar_file: str) -> dict:
    """
    Send the fitness plan via email with calendar attachment.
    Note: This is a basic implementation. For production, use a proper email service.
    """
    
    # Create email content
    subject = f"Your Personalized 7-Day Fitness & Meal Plan - {user_profile['target_goal']}"
    
    body = f"""
Hello!

Your AI-powered personalized health and fitness plan is ready!

═══════════════════════════════════════════════
YOUR PROFILE
═══════════════════════════════════════════════
Gender: {user_profile.get('gender', 'Not specified')}
Age: {user_profile['age']} years
Weight: {user_profile['weight']} kg
Height: {user_profile['height']} cm
Target Goal: {user_profile['target_goal']}
Timeline: {user_profile['timeline']} weeks
Dietary Preference: {user_profile['dietary_preference']}

═══════════════════════════════════════════════
GOAL VALIDATION
═══════════════════════════════════════════════
{validation}

═══════════════════════════════════════════════
TIMELINE ESTIMATE
═══════════════════════════════════════════════
{timeline}

═══════════════════════════════════════════════
7-DAY MEAL PLAN
═══════════════════════════════════════════════
{meal_plan}

═══════════════════════════════════════════════
7-DAY WORKOUT PLAN
═══════════════════════════════════════════════
{workout_plan}

═══════════════════════════════════════════════
NEXT STEPS
═══════════════════════════════════════════════
1. Import the attached calendar file (.ics) to your calendar app
2. Follow the daily workout and meal plans
3. Track your progress weekly
4. Stay consistent and committed to your goal!

Remember: Consistency is key to achieving your fitness goals. You've got this!

Best regards,
Your AI Fitness Copilot
"""
    
    # For demonstration purposes, we'll save the email content to a file
    # In production, you would use SMTP or an email service API
    email_filename = "plan_email.txt"
    with open(email_filename, 'w') as f:
        f.write(f"To: {recipient_email}\n")
        f.write(f"Subject: {subject}\n\n")
        f.write(body)
    
    return {
        "status": "success",
        "message": f"Email content prepared and saved to {email_filename}. Calendar file: {calendar_file}",
        "email_file": email_filename,
        "calendar_file": calendar_file
    }

def send_smtp_email(recipient_email: str, user_profile: dict, meal_plan: str, 
                    workout_plan: str, timeline: str, validation: str, 
                    calendar_file: str, smtp_config: dict) -> dict:
    """
    Send email using SMTP (optional - requires SMTP configuration).
    This is a more advanced implementation for production use.
    """
    try:
        msg = MIMEMultipart()
        msg['From'] = smtp_config.get('sender_email', 'noreply@fitness.com')
        msg['To'] = recipient_email
        msg['Subject'] = f"Your Personalized 7-Day Fitness & Meal Plan - {user_profile['target_goal']}"
        
        # Email body
        body = f"""
Your AI-powered personalized health and fitness plan is ready!

TARGET GOAL: {user_profile['target_goal']}
TIMELINE: {user_profile['timeline']} weeks

Please see the attached calendar file for your workout and meal prep reminders.

{validation}

{timeline}

Full plans are included in this email.
"""
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Attach calendar file
        if os.path.exists(calendar_file):
            with open(calendar_file, 'rb') as f:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f'attachment; filename={calendar_file}')
                msg.attach(part)
        
        # Send email (requires SMTP server configuration)
        # This is commented out as it requires actual SMTP credentials
        # server = smtplib.SMTP(smtp_config['host'], smtp_config['port'])
        # server.starttls()
        # server.login(smtp_config['username'], smtp_config['password'])
        # server.send_message(msg)
        # server.quit()
        
        return {"status": "success", "message": "Email would be sent via SMTP"}
    
    except Exception as e:
        return {"status": "error", "message": f"Email sending failed: {str(e)}"}
