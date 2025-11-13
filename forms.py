from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField, IntegerField, FloatField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional, NumberRange
from utils.dataset_loader import dataset

# Load university choices from kenyan_universities.json
universities_data = dataset.universities
universities_list = []
if universities_data:
    public_unis = [(uni['name'], uni['name']) for uni in universities_data.get('public_universities', [])]
    private_unis = [(uni['name'], uni['name']) for uni in universities_data.get('private_universities', [])]
    # Create a single sorted list for the dropdown
    universities_list = [('', 'Select your university...')] + sorted(public_unis + private_unis)

# Load budget choices from student_budgets.json
budgets_data = dataset.budgets
budgets_list = []
if budgets_data:
    budgets_list = [
        # The first item is the value stored in the DB, the second is the text shown to the user
        (cat['category'], f"{cat['category']} (KES {cat['weekly_range_kes']['min']} - {cat['weekly_range_kes']['max']}/week)")
        for cat in budgets_data.get('budget_categories', [])
    ]
    budgets_list.insert(0, ('', 'Select your weekly budget...'))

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
    university = SelectField('University', choices=universities_list, validators=[Optional()])
    budget_range = SelectField('Weekly Food Budget (KES)', choices=budgets_list, validators=[Optional()])
    
    year_of_study = SelectField('Year of Study', choices=[
        ('', 'Select year'),
        ('first_year', 'First Year'),
        ('second_year', 'Second Year'),
        ('third_year', 'Third Year'),
        ('fourth_year', 'Fourth Year'),
        ('postgraduate', 'Postgraduate')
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
