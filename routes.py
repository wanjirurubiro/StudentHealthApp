import os
import json
from openai import OpenAI
from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app import app, db
from models import User, UserProfile, Recommendation, MealPlan, Favorite
from forms import LoginForm, RegistrationForm, ProfileForm, RecommendationForm, MealPlanForm

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", "your-openai-api-key"))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash('Welcome back!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid username or password', 'error')
    
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        # Check if username or email already exists
        if User.query.filter_by(username=form.username.data).first():
            flash('Username already exists', 'error')
            return render_template('register.html', form=form)
        
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered', 'error')
            return render_template('register.html', form=form)
        
        # Create new user
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        
        # Create empty profile
        profile = UserProfile(user_id=user.id)
        db.session.add(profile)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Get recent recommendations
    recent_recommendations = Recommendation.query.filter_by(
        user_id=current_user.id
    ).order_by(Recommendation.created_at.desc()).limit(3).all()
    
    # Get active meal plan
    active_plan = MealPlan.query.filter_by(
        user_id=current_user.id, is_active=True
    ).first()
    
    # Get favorites count
    favorites_count = Favorite.query.filter_by(user_id=current_user.id).count()
    
    return render_template('dashboard.html', 
                         recommendations=recent_recommendations,
                         active_plan=active_plan,
                         favorites_count=favorites_count)

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    profile = current_user.profile
    if not profile:
        profile = UserProfile(user_id=current_user.id)
        db.session.add(profile)
        db.session.commit()
    
    form = ProfileForm(obj=profile)
    
    if form.validate_on_submit():
        form.populate_obj(profile)
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))
    
    return render_template('profile.html', form=form)

@app.route('/recommendations', methods=['GET', 'POST'])
@login_required
def recommendations():
    form = RecommendationForm()
    new_recommendations = []
    
    if form.validate_on_submit():
        # Generate AI recommendations
        new_recommendations = generate_ai_recommendations(
            current_user, 
            form.focus_area.data, 
            form.specific_request.data
        )
        flash(f'Generated {len(new_recommendations)} personalized recommendations!', 'success')
    
    return render_template('recommendations.html', 
                         form=form, 
                         recommendations=new_recommendations,
                         new_recommendations=bool(new_recommendations))

@app.route('/meal-plans', methods=['GET', 'POST'])
@login_required
def meal_plans():
    form = MealPlanForm()
    
    if form.validate_on_submit():
        # Generate meal plan
        meal_plan = generate_meal_plan(
            current_user,
            int(form.duration.data),
            form.focus.data,
            form.special_requirements.data
        )
        if meal_plan:
            flash('New meal plan generated successfully!', 'success')
            return redirect(url_for('meal_plans'))
    
    # Get all meal plans
    all_plans = MealPlan.query.filter_by(
        user_id=current_user.id
    ).order_by(MealPlan.created_at.desc()).all()
    
    # Get active plan
    active_plan = MealPlan.query.filter_by(
        user_id=current_user.id, is_active=True
    ).first()
    
    return render_template('meal_plan.html', 
                         form=form,
                         meal_plans=all_plans,
                         active_plan=active_plan)

@app.route('/history')
@login_required
def history():
    # Get all recommendations
    all_recommendations = Recommendation.query.filter_by(
        user_id=current_user.id
    ).order_by(Recommendation.created_at.desc()).all()
    
    # Get favorites
    favorite_recs = db.session.query(Recommendation).join(Favorite).filter(
        Favorite.user_id == current_user.id
    ).order_by(Favorite.created_at.desc()).all()
    
    return render_template('history.html',
                         recommendations=all_recommendations,
                         favorites=favorite_recs)

@app.route('/toggle-favorite/<int:recommendation_id>', methods=['POST'])
@login_required
def toggle_favorite(recommendation_id):
    recommendation = Recommendation.query.get_or_404(recommendation_id)
    
    # Check if already favorited
    favorite = Favorite.query.filter_by(
        user_id=current_user.id,
        recommendation_id=recommendation_id
    ).first()
    
    if favorite:
        db.session.delete(favorite)
        flash('Removed from favorites', 'info')
    else:
        favorite = Favorite(user_id=current_user.id, recommendation_id=recommendation_id)
        db.session.add(favorite)
        flash('Added to favorites', 'success')
    
    db.session.commit()
    return redirect(request.referrer or url_for('recommendations'))

@app.route('/activate-meal-plan/<int:plan_id>', methods=['POST'])
@login_required
def activate_meal_plan(plan_id):
    # Deactivate all current plans
    MealPlan.query.filter_by(user_id=current_user.id, is_active=True).update({'is_active': False})
    
    # Activate selected plan
    plan = MealPlan.query.get_or_404(plan_id)
    if plan.user_id == current_user.id:
        plan.is_active = True
        db.session.commit()
        flash('Meal plan activated!', 'success')
    
    return redirect(url_for('meal_plans'))

def generate_ai_recommendations(user, focus_area, specific_request):
    """Generate AI-powered recommendations using OpenAI"""
    try:
        # Get user profile info
        profile = user.profile
        profile_context = ""
        
        if profile:
            profile_context = f"""
User Profile:
- Age: {profile.age or 'Not specified'}
- Budget: {profile.budget_range or 'Not specified'} KES per week
- Cooking Experience: {profile.cooking_experience or 'Not specified'}
- Dietary Restrictions: {profile.dietary_restrictions or 'None'}
- Health Goals: {profile.health_goals or 'None'}
- University: {profile.university or 'Not specified'}
"""
        
        prompt = f"""
You are a nutrition expert specializing in helping Kenyan university students. 
Generate 3-4 practical, actionable recommendations for the following request:

Focus Area: {focus_area.replace('_', ' ').title()}
Specific Request: {specific_request or 'General advice needed'}

{profile_context}

Requirements:
- Recommendations should be practical for university students in Kenya
- Consider typical Kenyan foods and local availability
- Include specific costs in Kenyan Shillings (KES) when relevant
- Be mindful of student budgets (typically KES 1,500-6,000 per week for food)
- Provide actionable, specific advice
- Consider dorm/shared accommodation constraints

For each recommendation, provide:
1. A clear, compelling title
2. Detailed explanation with specific steps
3. Cost estimates in KES where applicable
4. Priority level (high/medium/low)
5. Relevant tags

Format as JSON with this structure:
{
  "recommendations": [
    {
      "title": "Recommendation Title",
      "content": "Detailed content with specific advice...",
      "priority": "high/medium/low",
      "tags": ["tag1", "tag2", "tag3"]
    }
  ]
}
"""
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2000,
            temperature=0.7
        )
        
        result = json.loads(response.choices[0].message.content)
        saved_recommendations = []
        
        for rec_data in result.get('recommendations', []):
            recommendation = Recommendation(
                user_id=user.id,
                title=rec_data['title'],
                content=rec_data['content'],
                recommendation_type=focus_area,
                priority=rec_data.get('priority', 'medium'),
                tags=json.dumps(rec_data.get('tags', []))
            )
            db.session.add(recommendation)
            saved_recommendations.append(recommendation)
        
        db.session.commit()
        return saved_recommendations
        
    except Exception as e:
        app.logger.error(f"Error generating recommendations: {e}")
        # Return fallback recommendations
        return generate_fallback_recommendations(user, focus_area)

def generate_fallback_recommendations(user, focus_area):
    """Generate fallback recommendations when AI is not available"""
    fallback_data = {
        'nutrition': [
            {
                'title': 'Affordable Protein Sources for Students',
                'content': 'Focus on eggs (KES 15-20 each), beans (KES 150/kg), and milk (KES 80/500ml). These provide complete proteins essential for concentration and energy during studies.',
                'priority': 'high',
                'tags': ['protein', 'budget', 'energy']
            },
            {
                'title': 'Essential Vitamins from Local Foods',
                'content': 'Include spinach (KES 20/bunch), carrots (KES 100/kg), and oranges (KES 10 each) for vitamins A and C. These boost immunity and support brain function.',
                'priority': 'medium',
                'tags': ['vitamins', 'immunity', 'brain-health']
            }
        ],
        'meal_planning': [
            {
                'title': 'Weekly Meal Prep on KES 3,000 Budget',
                'content': 'Plan around rice (KES 150/kg), beans (KES 150/kg), vegetables (KES 500/week), and proteins (KES 800/week). Cook in batches on Sundays.',
                'priority': 'high',
                'tags': ['meal-prep', 'budget', 'planning']
            }
        ]
    }
    
    recommendations = fallback_data.get(focus_area, fallback_data['nutrition'])
    saved_recommendations = []
    
    for rec_data in recommendations:
        recommendation = Recommendation(
            user_id=user.id,
            title=rec_data['title'],
            content=rec_data['content'],
            recommendation_type=focus_area,
            priority=rec_data['priority'],
            tags=json.dumps(rec_data['tags'])
        )
        db.session.add(recommendation)
        saved_recommendations.append(recommendation)
    
    db.session.commit()
    return saved_recommendations

def generate_meal_plan(user, duration, focus, special_requirements):
    """Generate a meal plan using AI"""
    try:
        profile = user.profile
        budget_info = f"Budget: {profile.budget_range} KES per week" if profile and profile.budget_range else "Budget: KES 3,000-4,000 per week"
        
        json_format = '''{{
  "meal_plan": {{
    "days": [
      {{
        "day": 1,
        "breakfast": {{"name": "...", "cost_kes": 100, "prep_time": "10 mins"}},
        "lunch": {{"name": "...", "cost_kes": 200, "prep_time": "20 mins"}},
        "dinner": {{"name": "...", "cost_kes": 250, "prep_time": "30 mins"}},
        "snacks": [{{"name": "...", "cost_kes": 50}}]
      }}
    ]
  }},
  "shopping_list": ["item 1", "item 2"],
  "total_estimated_cost": "KES 2,500",
  "nutrition_summary": "Balanced plan providing..."
}}'''
        
        prompt = f"""Create a {duration}-day meal plan for a Kenyan university student.

Focus: {focus.replace('_', ' ').title()}
Special Requirements: {special_requirements or 'None'}
{budget_info}

Include:
- Breakfast, lunch, dinner, and 2 snacks per day
- Kenyan and accessible international foods
- Specific costs in KES for each meal
- Preparation times and difficulty levels
- Shopping list with estimated costs
- Nutritional balance appropriate for students

Format as JSON:
{json_format}"""
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=3000,
            temperature=0.7
        )
        
        meal_data = json.loads(response.choices[0].message.content)
        
        # Deactivate current active plans
        MealPlan.query.filter_by(user_id=user.id, is_active=True).update({'is_active': False})
        
        # Create new meal plan
        plan_name = f"{duration}-Day {focus.replace('_', ' ').title()} Plan"
        meal_plan = MealPlan(
            user_id=user.id,
            name=plan_name,
            description=f"AI-generated {duration}-day meal plan focused on {focus.replace('_', ' ')}",
            duration_days=duration,
            meal_data=json.dumps(meal_data),
            is_active=True
        )
        
        db.session.add(meal_plan)
        db.session.commit()
        
        return meal_plan
        
    except Exception as e:
        app.logger.error(f"Error generating meal plan: {e}")
        return None
