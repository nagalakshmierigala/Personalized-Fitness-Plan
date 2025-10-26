# AI Fitness Copilot

## Overview

AI Fitness Copilot is a personalized fitness and nutrition planning application that leverages Google's Gemini AI to create customized workout and meal plans. The application can optionally analyze user-provided gym equipment and pantry images using computer vision for enhanced personalization, or generate general plans without images. It validates fitness goals based on user profiles, and generates comprehensive 7-day fitness plans with timeline estimates. It includes features for progress tracking, email delivery with calendar integration, and BMI-based health assessments.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application
- **Rationale**: Streamlit provides rapid development of data-driven web apps with Python, ideal for prototyping AI-powered applications without complex frontend frameworks
- **Key Features**: 
  - Wide layout for better UX
  - Custom CSS styling for visual enhancement
  - Multi-step user input flow (profile → images → plan generation)
  - Progress tracking and history visualization

### Backend Architecture
- **Language**: Python
- **AI Integration**: Google Gemini API (gemini-2.5-pro model)
  - Computer vision for equipment and pantry analysis (optional)
  - Natural language processing for goal validation
  - AI-generated personalized meal and workout plans
  - Gender-specific calorie calculations and metabolic rate considerations
  - Timeline estimation based on user goals and gender
- **Design Pattern**: Modular architecture with separation of concerns
  - `gemini_helper.py`: All AI/ML operations
  - `database.py`: Data persistence layer
  - `email_calendar.py`: Communication and scheduling
  - `utils.py`: Shared utility functions
  - `app.py`: Main application orchestration

### Data Storage
- **Database**: SQLite
- **Rationale**: Lightweight, serverless, and sufficient for single-user or small-scale deployments without infrastructure overhead
- **Schema Design**:
  - `user_profiles`: Core user data (gender, age, weight, height, dietary preferences, goals)
  - `generated_plans`: AI-generated meal/workout plans linked to profiles
  - `progress_tracking`: Weekly progress measurements
- **Pros**: No setup required, portable, ACID compliant
- **Cons**: Limited concurrent write scalability (acceptable for this use case)

### Authentication & Authorization
- **Current State**: No authentication implemented
- **Email-based Identification**: Users identified by email for plan delivery
- **Consideration**: Future enhancement could add user accounts and session management

### Image Processing
- **Library**: PIL (Pillow)
- **Optional Feature**: Images are optional; app generates general plans if no images are provided
- **Flow**: Upload → Convert to bytes → MIME type detection → Gemini API processing
- **Supported Formats**: JPEG, PNG (detected via utils.get_image_mime_type)
- **Fallback Behavior**: 
  - No gym images: Plans include bodyweight and general exercises
  - No pantry images: Plans use common, widely available ingredients

### Calendar Integration
- **Library**: ics (iCalendar format)
- **Features**: 
  - Daily workout reminders (7 AM)
  - Meal prep reminders (6 PM)
  - Weekly progress check-ins
- **Delivery**: ICS file attachment via email

### Input Validation
- **Validation Rules**:
  - Gender: Male, Female, or Other
  - Age: 13-100 years
  - Weight: 30-300 kg
  - Height: 100-250 cm
  - Timeline: 1-52 weeks
  - Goal: Minimum 5 characters
- **BMI Calculation**: Standard formula with categorical classification

### Calorie & Nutrition Features
- **Gender-Specific Calculations**: AI considers gender when calculating:
  - Basal Metabolic Rate (BMR)
  - Recommended daily calorie intake
  - Expected workout calorie burn
  - Optimal macro distribution
- **Detailed Calorie Tracking**:
  - Per-meal calorie breakdown
  - Daily total calories
  - Weekly average calories
  - Calorie deficit/surplus calculations
  - Exercise calorie burn estimates

## External Dependencies

### AI/ML Services
- **Google Gemini API**: Primary AI service for image analysis and content generation
  - Model: gemini-2.5-pro (specified as current standard)
  - Authentication: API key via environment variable `GEMINI_API_KEY`
  - Use Cases: Equipment detection, pantry analysis, goal validation, plan generation

### Email Service
- **SMTP**: Email delivery for fitness plans
  - Configuration: Requires SMTP server credentials (not specified in code)
  - Attachments: ICS calendar files, plan documents
  - Library: Python's smtplib with MIME multipart support

### Python Libraries
- **streamlit**: Web application framework
- **google-genai**: Official Google Generative AI Python SDK
- **PIL/Pillow**: Image processing
- **ics**: Calendar file generation
- **sqlite3**: Database operations (Python standard library)

### Environment Variables Required
- `GEMINI_API_KEY`: Google Gemini API authentication
- SMTP credentials (implementation-dependent, not explicitly defined)

### Database
- **SQLite**: Embedded relational database
  - File: `fitness_copilot.db`
  - No external server required
  - Automatic initialization on application start