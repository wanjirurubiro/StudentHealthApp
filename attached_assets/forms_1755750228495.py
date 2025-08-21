from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField, IntegerField, FloatField, BooleanField
from wtforms.validators import DataRequired, Email, Length, EqualTo, NumberRange, Optional
from wtforms.widgets import TextArea

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=20)])
    password = PasswordField('Password', validators=[DataRequired()])

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Repeat Password', validators=[DataRequired(), EqualTo('password')])

class UserProfileForm(FlaskForm):
    # Basic info
    age = IntegerField('Age', validators=[Optional(), NumberRange(min=16, max=100)])
    gender = SelectField('Gender', choices=[('', 'Select Gender'), ('male', 'Male'), ('female', 'Female'), ('other', 'Other')], validators=[Optional()])
    height = FloatField('Height (cm)', validators=[Optional(), NumberRange(min=100, max=250)])
    weight = FloatField('Weight (kg)', validators=[Optional(), NumberRange(min=30, max=200)])
    
    # Lifestyle
    activity_level = SelectField('Activity Level', 
                                choices=[('', 'Select Activity Level'),
                                        ('sedentary', 'Sedentary (little to no exercise)'),
                                        ('lightly_active', 'Lightly Active (light exercise 1-3 days/week)'),
                                        ('moderately_active', 'Moderately Active (moderate exercise 3-5 days/week)'),
                                        ('very_active', 'Very Active (hard exercise 6-7 days/week)')],
                                validators=[Optional()])
    
    dietary_restrictions = TextAreaField('Dietary Restrictions (one per line)', 
                                       widget=TextArea(),
                                       validators=[Optional()],
                                       description='E.g., vegetarian, vegan, gluten-free, etc.')
    
    allergies = TextAreaField('Food Allergies (one per line)', 
                             widget=TextArea(),
                             validators=[Optional()],
                             description='E.g., nuts, dairy, shellfish, etc.')
    
    health_goals = TextAreaField('Health Goals (one per line)', 
                                widget=TextArea(),
                                validators=[Optional()],
                                description='E.g., weight loss, muscle gain, better energy, etc.')
    
    # Student-specific
    university = StringField('University', validators=[Optional(), Length(max=200)])
    year_of_study = SelectField('Year of Study',
                               choices=[('', 'Select Year'),
                                       ('freshman', 'Freshman'),
                                       ('sophomore', 'Sophomore'),
                                       ('junior', 'Junior'),
                                       ('senior', 'Senior'),
                                       ('graduate', 'Graduate Student')],
                               validators=[Optional()])
    
    budget_range = SelectField('Weekly Food Budget',
                              choices=[('', 'Select Budget Range'),
                                      ('low', 'Low ($20-50/week)'),
                                      ('medium', 'Medium ($50-100/week)'),
                                      ('high', 'High ($100+/week)')],
                              validators=[Optional()])
    
    cooking_experience = SelectField('Cooking Experience',
                                   choices=[('', 'Select Experience Level'),
                                           ('beginner', 'Beginner (basic recipes only)'),
                                           ('intermediate', 'Intermediate (can follow most recipes)'),
                                           ('advanced', 'Advanced (comfortable with complex recipes)')],
                                   validators=[Optional()])
    
    # Preferences
    preferred_cuisines = TextAreaField('Preferred Cuisines (one per line)', 
                                     widget=TextArea(),
                                     validators=[Optional()],
                                     description='E.g., Italian, Asian, Mexican, etc.')
    
    meal_frequency = IntegerField('Meals per Day', validators=[Optional(), NumberRange(min=1, max=6)], default=3)

class RecommendationRequestForm(FlaskForm):
    focus_area = SelectField('Focus Area',
                           choices=[('nutrition', 'General Nutrition'),
                                   ('meal_planning', 'Meal Planning'),
                                   ('budget_eating', 'Budget-Friendly Eating'),
                                   ('quick_meals', 'Quick & Easy Meals'),
                                   ('healthy_snacks', 'Healthy Snacks'),
                                   ('cooking_tips', 'Cooking Tips'),
                                   ('exercise_nutrition', 'Exercise & Nutrition')],
                           validators=[DataRequired()])
    
    specific_request = TextAreaField('Specific Question or Request (Optional)',
                                   widget=TextArea(),
                                   validators=[Optional()],
                                   description='Any specific questions or areas you\'d like advice on')
