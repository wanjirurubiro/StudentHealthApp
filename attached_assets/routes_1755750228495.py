import json
from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from urllib.parse import urlparse
from app import app, db
from models import User, UserProfile, Recommendation, Favorite, MealPlan
from forms import LoginForm, RegistrationForm, UserProfileForm, RecommendationRequestForm
from ai_recommendations import generate_personalized_recommendations, generate_meal_plan

@app.route('/')
def index():
    """Homepage - shows landing page for anonymous users, dashboard for logged in users"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        # Check if username or email already exists
        user = User.query.filter_by(username=form.username.data).first()
        if user:
            flash('Username already exists. Please choose a different one.', 'danger')
            return render_template('register.html', form=form)
        
        user = User.query.filter_by(email=form.email.data).first()
        if user:
            flash('Email already registered. Please use a different email.', 'danger')
            return render_template('register.html', form=form)
        
        # Create new user
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password', 'danger')
            return render_template('login.html', form=form)
        
        login_user(user)
        next_page = request.args.get('next')
        if not next_page or urlparse(next_page).netloc != '':
            next_page = url_for('dashboard')
        
        flash(f'Welcome back, {user.username}!', 'success')
        return redirect(next_page)
    
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard showing overview and recent recommendations"""
    # Get user's recent recommendations
    recent_recommendations = Recommendation.query.filter_by(user_id=current_user.id)\
                                                .order_by(Recommendation.created_at.desc())\
                                                .limit(5).all()
    
    # Get user's favorites count
    favorites_count = Favorite.query.filter_by(user_id=current_user.id).count()
    
    # Get active meal plan
    active_meal_plan = MealPlan.query.filter_by(user_id=current_user.id, is_active=True).first()
    
    # Check if user has completed their profile
    profile_complete = current_user.profile is not None
    
    return render_template('dashboard.html', 
                         recent_recommendations=recent_recommendations,
                         favorites_count=favorites_count,
                         active_meal_plan=active_meal_plan,
                         profile_complete=profile_complete)

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """User profile management"""
    form = UserProfileForm()
    
    # Get or create user profile
    user_profile = current_user.profile
    if not user_profile:
        user_profile = UserProfile(user_id=current_user.id)
        db.session.add(user_profile)
    
    if form.validate_on_submit():
        # Update profile with form data
        user_profile.age = form.age.data
        user_profile.gender = form.gender.data
        user_profile.height = form.height.data
        user_profile.weight = form.weight.data
        user_profile.activity_level = form.activity_level.data
        user_profile.dietary_restrictions = form.dietary_restrictions.data
        user_profile.allergies = form.allergies.data
        user_profile.health_goals = form.health_goals.data
        user_profile.university = form.university.data
        user_profile.year_of_study = form.year_of_study.data
        user_profile.budget_range = form.budget_range.data
        user_profile.cooking_experience = form.cooking_experience.data
        user_profile.preferred_cuisines = form.preferred_cuisines.data
        user_profile.meal_frequency = form.meal_frequency.data
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))
    
    # Pre-populate form with existing data
    if user_profile:
        form.age.data = user_profile.age
        form.gender.data = user_profile.gender
        form.height.data = user_profile.height
        form.weight.data = user_profile.weight
        form.activity_level.data = user_profile.activity_level
        form.dietary_restrictions.data = user_profile.dietary_restrictions
        form.allergies.data = user_profile.allergies
        form.health_goals.data = user_profile.health_goals
        form.university.data = user_profile.university
        form.year_of_study.data = user_profile.year_of_study
        form.budget_range.data = user_profile.budget_range
        form.cooking_experience.data = user_profile.cooking_experience
        form.preferred_cuisines.data = user_profile.preferred_cuisines
        form.meal_frequency.data = user_profile.meal_frequency
    
    return render_template('profile.html', form=form, user_profile=user_profile)

@app.route('/recommendations', methods=['GET', 'POST'])
@login_required
def recommendations():
    """Get new AI-powered recommendations"""
    form = RecommendationRequestForm()
    
    if form.validate_on_submit():
        try:
            # Generate recommendations using AI
            ai_recommendations = generate_personalized_recommendations(
                current_user.profile,
                form.focus_area.data,
                form.specific_request.data
            )
            
            # Save recommendations to database
            saved_recommendations = []
            for rec_data in ai_recommendations:
                recommendation = Recommendation(
                    user_id=current_user.id,
                    recommendation_type=form.focus_area.data,
                    title=rec_data.get('title', 'Health Recommendation'),
                    content=rec_data.get('content', ''),
                    priority=rec_data.get('priority', 'medium'),
                    tags=json.dumps(rec_data.get('tags', [])),
                    ai_generated=True
                )
                db.session.add(recommendation)
                saved_recommendations.append(recommendation)
            
            db.session.commit()
            flash(f'Generated {len(saved_recommendations)} personalized recommendations!', 'success')
            
            return render_template('recommendations.html', 
                                 form=form, 
                                 recommendations=saved_recommendations,
                                 new_recommendations=True)
            
        except Exception as e:
            flash('Sorry, we couldn\'t generate recommendations at this time. Please try again later.', 'danger')
            app.logger.error(f"Error generating recommendations: {str(e)}")
    
    return render_template('recommendations.html', form=form)

@app.route('/meal-plan')
@login_required  
def meal_plan():
    """View and generate meal plans"""
    # Get user's meal plans
    meal_plans = MealPlan.query.filter_by(user_id=current_user.id)\
                              .order_by(MealPlan.created_at.desc()).all()
    
    # Get active meal plan
    active_plan = MealPlan.query.filter_by(user_id=current_user.id, is_active=True).first()
    
    return render_template('meal_plan.html', meal_plans=meal_plans, active_plan=active_plan)

@app.route('/generate-meal-plan', methods=['POST'])
@login_required
def generate_meal_plan_route():
    """Generate a new AI-powered meal plan"""
    duration = request.form.get('duration', 7, type=int)
    
    try:
        # Generate meal plan using AI
        meal_plan_data = generate_meal_plan(current_user.profile, duration)
        
        # Save meal plan to database
        meal_plan = MealPlan(
            user_id=current_user.id,
            name=f"{duration}-Day Personalized Meal Plan",
            description="AI-generated meal plan based on your profile and preferences",
            meal_data=json.dumps(meal_plan_data),
            duration_days=duration,
            is_active=True
        )
        
        # Deactivate other meal plans
        MealPlan.query.filter_by(user_id=current_user.id, is_active=True).update({'is_active': False})
        
        db.session.add(meal_plan)
        db.session.commit()
        
        flash(f'Generated a new {duration}-day meal plan!', 'success')
        
    except Exception as e:
        flash('Sorry, we couldn\'t generate a meal plan at this time. Please try again later.', 'danger')
        app.logger.error(f"Error generating meal plan: {str(e)}")
    
    return redirect(url_for('meal_plan'))

@app.route('/history')
@login_required
def history():
    """View recommendation history and favorites"""
    # Get all user recommendations
    all_recommendations = Recommendation.query.filter_by(user_id=current_user.id)\
                                            .order_by(Recommendation.created_at.desc()).all()
    
    # Get user favorites
    favorites = db.session.query(Recommendation).join(Favorite)\
                         .filter(Favorite.user_id == current_user.id)\
                         .order_by(Favorite.created_at.desc()).all()
    
    return render_template('history.html', 
                         recommendations=all_recommendations,
                         favorites=favorites)

@app.route('/toggle-favorite/<int:recommendation_id>', methods=['POST'])
@login_required
def toggle_favorite(recommendation_id):
    """Toggle favorite status of a recommendation"""
    recommendation = Recommendation.query.get_or_404(recommendation_id)
    
    # Check if recommendation belongs to current user
    if recommendation.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('history'))
    
    # Check if already favorited
    favorite = Favorite.query.filter_by(user_id=current_user.id, 
                                       recommendation_id=recommendation_id).first()
    
    if favorite:
        # Remove from favorites
        db.session.delete(favorite)
        flash('Removed from favorites.', 'info')
    else:
        # Add to favorites
        favorite = Favorite(user_id=current_user.id, 
                          recommendation_id=recommendation_id)
        db.session.add(favorite)
        flash('Added to favorites!', 'success')
    
    db.session.commit()
    
    # Redirect back to the referring page
    return redirect(request.referrer or url_for('history'))

@app.route('/activate-meal-plan/<int:plan_id>', methods=['POST'])
@login_required
def activate_meal_plan(plan_id):
    """Activate a specific meal plan"""
    meal_plan = MealPlan.query.get_or_404(plan_id)
    
    # Check if meal plan belongs to current user
    if meal_plan.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('meal_plan'))
    
    # Deactivate all other meal plans
    MealPlan.query.filter_by(user_id=current_user.id, is_active=True).update({'is_active': False})
    
    # Activate this meal plan
    meal_plan.is_active = True
    db.session.commit()
    
    flash(f'Activated meal plan: {meal_plan.name}', 'success')
    return redirect(url_for('meal_plan'))

@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('500.html'), 500
