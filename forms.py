from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField, IntegerField, FloatField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional, NumberRange

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(), 
        Length(min=4, max=20, message='Username must be between 4 and 20 characters')
    ])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[
        DataRequired(), 
        Length(min=6, message='Password must be at least 6 characters')
    ])
    password2 = PasswordField('Confirm Password', validators=[
        DataRequired(), 
        EqualTo('password', message='Passwords must match')
    ])

class ProfileForm(FlaskForm):
    # Basic info
    age = IntegerField('Age', validators=[Optional(), NumberRange(min=16, max=100)])
    gender = SelectField('Gender', choices=[
        ('', 'Prefer not to say'),
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ], validators=[Optional()])
    height = FloatField('Height (cm)', validators=[Optional(), NumberRange(min=100, max=250)])
    weight = FloatField('Weight (kg)', validators=[Optional(), NumberRange(min=30, max=300)])
    activity_level = SelectField('Activity Level', choices=[
        ('', 'Select activity level'),
        ('sedentary', 'Sedentary (little/no exercise)'),
        ('light', 'Light (light exercise 1-3 days/week)'),
        ('moderate', 'Moderate (moderate exercise 3-5 days/week)'),
        ('active', 'Active (hard exercise 6-7 days/week)'),
        ('very_active', 'Very Active (very hard exercise, physical job)')
    ], validators=[Optional()])
    
    # Student info
    university = StringField('University', validators=[Optional()])
    year_of_study = SelectField('Year of Study', choices=[
        ('', 'Select year'),
        ('first_year', 'First Year'),
        ('second_year', 'Second Year'),
        ('third_year', 'Third Year'),
        ('fourth_year', 'Fourth Year'),
        ('postgraduate', 'Postgraduate')
    ], validators=[Optional()])
    budget_range = SelectField('Weekly Food Budget (KES)', choices=[
        ('', 'Select budget range'),
        ('1500-2500', 'KES 1,500 - 2,500 (Very Low)'),
        ('2500-3500', 'KES 2,500 - 3,500 (Low)'),
        ('3500-4500', 'KES 3,500 - 4,500 (Moderate)'),
        ('4500-6000', 'KES 4,500 - 6,000 (Comfortable)'),
        ('6000+', 'KES 6,000+ (High)')
    ], validators=[Optional()])
    cooking_experience = SelectField('Cooking Experience', choices=[
        ('', 'Select experience level'),
        ('beginner', 'Beginner (basic cooking skills)'),
        ('intermediate', 'Intermediate (can follow recipes)'),
        ('advanced', 'Advanced (comfortable with complex recipes)')
    ], validators=[Optional()])
    
    # Dietary info
    dietary_restrictions = TextAreaField('Dietary Restrictions', 
        description='E.g., vegetarian, vegan, halal, low-carb, etc.')
    allergies = TextAreaField('Food Allergies', 
        description='List any food allergies or intolerances')
    health_goals = TextAreaField('Health Goals', 
        description='E.g., weight loss, muscle gain, energy boost, better focus')
    preferred_cuisines = TextAreaField('Preferred Cuisines', 
        description='E.g., Kenyan, Indian, Mediterranean, Asian, etc.')
    meal_frequency = SelectField('Preferred Meal Frequency', choices=[
        ('', 'Select frequency'),
        ('3_meals', '3 meals per day'),
        ('3_meals_2_snacks', '3 meals + 2 snacks'),
        ('5_small_meals', '5 small meals'),
        ('intermittent_fasting', 'Intermittent fasting (2 meals)')
    ], validators=[Optional()])

class RecommendationForm(FlaskForm):
    focus_area = SelectField('Focus Area', choices=[
        ('nutrition', 'General Nutrition'),
        ('meal_planning', 'Meal Planning'),
        ('budget_eating', 'Budget-Friendly Eating'),
        ('quick_meals', 'Quick & Easy Meals'),
        ('healthy_snacks', 'Healthy Snacks'),
        ('cooking_tips', 'Cooking Tips'),
        ('exercise_nutrition', 'Exercise & Nutrition')
    ], validators=[DataRequired()])
    specific_request = TextAreaField('Specific Request', 
        description='Describe what specific advice or recommendations you need')

class MealPlanForm(FlaskForm):
    duration = SelectField('Plan Duration', choices=[
        ('3', '3 Days'),
        ('7', '7 Days (1 Week)'),
        ('14', '14 Days (2 Weeks)')
    ], validators=[DataRequired()], default='7')
    focus = SelectField('Focus', choices=[
        ('balanced', 'Balanced Nutrition'),
        ('budget', 'Budget-Friendly'),
        ('quick', 'Quick & Easy'),
        ('weight_loss', 'Weight Loss'),
        ('muscle_gain', 'Muscle Gain'),
        ('exam_prep', 'Brain Food for Exams')
    ], validators=[DataRequired()], default='balanced')
    special_requirements = TextAreaField('Special Requirements',
        description='Any specific dietary needs or preferences for this meal plan')
