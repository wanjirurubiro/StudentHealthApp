# Overview

NutriStudent is an AI-powered health and nutrition platform specifically designed for university students in Kenya. The application provides personalized nutrition recommendations, meal planning, and health advice tailored to student lifestyle constraints including limited budgets, basic cooking facilities, and busy schedules. Built with Flask and featuring OpenAI integration for intelligent recommendations, the platform helps students maintain healthy eating habits while managing their academic responsibilities.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Backend Architecture
The application follows a Flask-based MVC architecture with the following key components:

- **Flask Framework**: Core web framework handling routing, templating, and request processing
- **SQLAlchemy ORM**: Database abstraction layer with declarative models for user management, profiles, recommendations, and meal plans
- **Flask-Login**: User session management and authentication system
- **Flask-WTF**: Form handling and validation with CSRF protection

## Database Design
The system uses a relational database structure with the following core entities:

- **User**: Authentication and basic account information
- **UserProfile**: Detailed user preferences including demographics, dietary restrictions, student-specific data (university, budget, cooking experience)
- **Recommendation**: AI-generated health and nutrition advice linked to users
- **MealPlan**: Structured meal planning data with JSON storage for flexible meal structures
- **Favorite**: User-saved recommendations for quick access

The database is configured to support both SQLite (development) and PostgreSQL (production) through environment variable configuration.

## Frontend Architecture
The frontend implements a responsive Bootstrap-based design with:

- **Dark Theme**: Optimized for student users with reduced eye strain
- **Progressive Enhancement**: JavaScript features that enhance but don't break core functionality
- **Mobile-First Design**: Responsive layouts suitable for various devices
- **Interactive Elements**: Real-time form validation, dynamic content loading, and smooth animations

## AI Integration
The system integrates with OpenAI's GPT-4 model for generating personalized recommendations:

- **Context-Aware Prompts**: User profile data is processed to create relevant prompts for the AI model
- **Structured Response Handling**: JSON response format ensures consistent data processing
- **Fallback Mechanisms**: Default recommendations provided when AI service is unavailable
- **Focus Area Specialization**: Different prompt strategies for various health and nutrition topics

## Authentication & Authorization
User security is managed through:

- **Password Hashing**: Werkzeug's secure password hashing for user credentials
- **Session Management**: Flask-Login handles user sessions and login state
- **CSRF Protection**: Flask-WTF provides cross-site request forgery protection
- **Access Control**: Login-required decorators protect authenticated routes

## Form Processing & Validation
The application uses a comprehensive form system:

- **WTForms Integration**: Type-safe form definitions with validation rules
- **Multi-Step Profiles**: Complex user profile forms with optional field validation
- **Real-Time Feedback**: Client-side validation enhances user experience
- **Data Sanitization**: Server-side validation ensures data integrity

# External Dependencies

## Core Framework Dependencies
- **Flask**: Web application framework and routing
- **SQLAlchemy**: Database ORM and query management
- **Flask-Login**: User authentication and session management
- **Flask-WTF**: Form handling and CSRF protection
- **WTForms**: Form validation and rendering

## AI & Machine Learning
- **OpenAI API**: GPT-4 integration for generating personalized health recommendations and meal plans
- **JSON Processing**: Native Python JSON handling for AI response parsing

## Frontend Technologies
- **Bootstrap 5**: CSS framework for responsive design and component styling
- **Feather Icons**: Lightweight icon system for UI elements
- **Custom CSS**: Enhanced dark theme and student-focused design elements
- **Vanilla JavaScript**: Progressive enhancement features and form validation

## Database Support
- **SQLite**: Default development database (file-based)
- **PostgreSQL**: Production database support through environment configuration
- **Database Migrations**: SQLAlchemy model-based schema management

## Environment & Configuration
- **python-dotenv**: Environment variable management for configuration
- **Werkzeug**: WSGI utilities and security features including password hashing and proxy fixes
- **OS Environment Variables**: Configuration for database URLs, API keys, and session secrets

## Development & Deployment
- **Logging**: Python's built-in logging system for debugging and monitoring
- **ProxyFix**: Werkzeug middleware for handling reverse proxy headers
- **Debug Mode**: Flask development server with hot reloading capabilities