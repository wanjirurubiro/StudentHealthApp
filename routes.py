import os
import json
from openai import OpenAI
from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app import app, db
from models import User, UserProfile, Recommendation, MealPlan, Favorite
from forms import LoginForm, RegistrationForm, ProfileForm, RecommendationForm, MealPlanForm
from utils.dataset_loader import dataset

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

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
        print("🟢 Form submitted successfully!")
        print(f"➡️ Username: {form.username.data}, Email: {form.email.data}")

        try:
            # Check for existing user or email
            if User.query.filter_by(username=form.username.data).first():
                print("⚠️ Username already exists")
                flash('Username already exists', 'error')
                return render_template('register.html', form=form)
            
            if User.query.filter_by(email=form.email.data).first():
                print("⚠️ Email already registered")
                flash('Email already registered', 'error')
                return render_template('register.html', form=form)
            
            # Create and save user
            user = User(username=form.username.data, email=form.email.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.flush()  # ensures user.id is available before commit
            print(f"✅ User created: ID={user.id}, Username={user.username}")

            # Create linked profile
            profile = UserProfile(user_id=user.id)
            db.session.add(profile)
            db.session.commit()
            print("✅ User and profile saved successfully!")

            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))

        except Exception as e:
            db.session.rollback()
            print("❌ Error during registration:", e)
            flash('An error occurred while creating your account.', 'error')
            return render_template('register.html', form=form)
    else:
        if form.errors:
            print("❌ Form validation failed:", form.errors)
    
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route("/dashboard")
@login_required
def dashboard():
    recent_recommendations = Recommendation.query.filter_by(
        user_id=current_user.id
    ).order_by(Recommendation.created_at.desc()).limit(3).all()
    
    active_plan = MealPlan.query.filter_by(
        user_id=current_user.id, is_active=True
    ).first()
    
    favorites_count = Favorite.query.filter_by(user_id=current_user.id).count()

    all_foods_data = dataset.foods
    all_recipes_data = dataset.recipes
    all_universities_data = dataset.universities
    all_budgets_data = dataset.budgets
    all_nutrition_goals_data = dataset.nutrition_goals
    all_meal_plans_data = dataset.meal_plans
    
    foods_list = []
    if all_foods_data:
        for category in all_foods_data.values():
            foods_list.extend(category)

    recipes_list = []
    if all_recipes_data:
        recipes_list.extend(all_recipes_data.get("budget_friendly_recipes", []))
        recipes_list.extend(all_recipes_data.get("quick_snacks", []))

    universities_list = []
    if all_universities_data:
        universities_list.extend(all_universities_data.get("public_universities", []))
        universities_list.extend(all_universities_data.get("private_universities", []))

    budgets_list = all_budgets_data.get("budget_categories", []) if all_budgets_data else []
    
    meal_plans_list = []
    if all_meal_plans_data:
        meal_plans_list.extend(all_meal_plans_data.get("weekly_meal_plans", []))
        meal_plans_list.extend(all_meal_plans_data.get("special_occasion_meals", []))

    return render_template(
        "dashboard.html",
        current_user=current_user,
        recommendations=recent_recommendations,
        active_plan=active_plan,
        favorites_count=favorites_count,
        foods=foods_list,
        recipes=recipes_list,
        universities=universities_list,
        budgets=budgets_list,
        nutrition_goals=all_nutrition_goals_data, 
        meal_plans=meal_plans_list
    )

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
        meal_plan = generate_meal_plan(
            current_user,
            int(form.duration.data),
            form.focus.data,
            form.special_requirements.data
        )
        if meal_plan:
            flash('New meal plan generated successfully!', 'success')
        else:
            flash('Sorry, there was a critical error generating the meal plan.', 'danger')

        return redirect(url_for('meal_plans'))
    
    all_plans = MealPlan.query.filter_by(
        user_id=current_user.id
    ).order_by(MealPlan.created_at.desc()).all()
    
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
    all_recommendations = Recommendation.query.filter_by(
        user_id=current_user.id
    ).order_by(Recommendation.created_at.desc()).all()
    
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
    MealPlan.query.filter_by(user_id=current_user.id, is_active=True).update({'is_active': False})
    
    plan = MealPlan.query.get_or_404(plan_id)
    if plan.user_id == current_user.id:
        plan.is_active = True
        db.session.commit()
        flash('Meal plan activated!', 'success')
    
    return redirect(url_for('meal_plans'))

def generate_ai_recommendations(user, focus_area, specific_request):
    """Generate AI-powered recommendations using OpenAI based on user profile."""
    try:
        profile = user.profile
        profile_context = ""

        if profile:
            profile_context = f"""
User Profile:
- Age: {profile.age or 'Not specified'}
- Gender: {profile.gender or 'Not specified'}
- Height: {profile.height or 'Not specified'} cm
- Weight: {profile.weight or 'Not specified'} kg
- Activity Level: {profile.activity_level or 'Not specified'}
- Budget: {profile.budget_range or 'Not specified'} KES per week
- Cooking Experience: {profile.cooking_experience or 'Not specified'}
- Dietary Restrictions: {profile.dietary_restrictions or 'None'}
- Health Goals: {profile.health_goals or 'None'}
- University: {profile.university or 'Not specified'}
- Year of Study: {profile.year_of_study or 'Not specified'}
"""

        prompt = f"""
You are a nutrition expert helping Kenyan university students.
Generate 3–4 personalized, practical recommendations for the following request:

Focus Area: {focus_area.replace('_', ' ').title()}
Specific Request: {specific_request or 'General advice needed'}

{profile_context}

Context:
- Consider this user’s budget, university location, and food access.
- Include local Kenyan foods, prices in KES, and affordable student-friendly options.
- If they have health goals, tailor suggestions around them.
- If they have restrictions or allergies, exclude those items.
- Ensure the tone is supportive and motivational.

Return the output as JSON with this exact format:
{{
  "recommendations": [
    {{
      "title": "Recommendation Title",
      "content": "Detailed content with local examples and actionable tips.",
      "priority": "high/medium/low",
      "tags": ["tag1", "tag2", "tag3"]
    }}
  ]
}}
"""

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2000,
            temperature=0.9  # increase creativity and variability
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
    """Generate a personalized meal plan using AI based on user profile"""
    try:
        profile = user.profile

        # 🧠 Collect personalized context
        profile_context = ""
        if user.profile:
            profile = user.profile
            profile_context = f"""
User Profile:
- Age: {profile.age or 'Not specified'}
- Gender: {profile.gender or 'Not specified'}
- University: {profile.university or 'Not specified'}
- Budget: {profile.budget_range or 'Not specified'} KES per week
- Dietary Restrictions: {profile.dietary_restrictions or 'None'}
- Health Goals: {profile.health_goals or 'None'}
- Cooking Skill: {profile.cooking_experience or 'Not specified'}
"""

        prompt = f"""Create a {duration}-day meal plan for a Kenyan university student.

Focus: {focus.replace('_', ' ').title()}
Special Requirements: {special_requirements or 'None'}
{budget_info}

{profile_context}

Guidelines:
- Include breakfast, lunch, dinner, and 2 snacks per day
- Tailor the plan to the student’s health goals and restrictions
- Use locally available, affordable foods (e.g., ugali, sukuma wiki, rice, beans, eggs)
- Include meal costs in KES
- Adapt meals to match their budget and cooking skill
- Include a shopping list and nutrition summary

Return JSON in this format:
{json_format}
"""


        # 🧩 Generate plan with OpenAI
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # faster + smarter than gpt-3.5
            messages=[{"role": "user", "content": prompt}],
            max_tokens=3000,
            temperature=0.8
        )

        # 🧮 Parse result
        meal_data = json.loads(response.choices[0].message.content)

        # Deactivate any active plans before saving
        MealPlan.query.filter_by(user_id=user.id, is_active=True).update({'is_active': False})

        plan_name = f"{duration}-Day {focus.replace('_', ' ').title()} Plan for {profile.university or user.username}"
        meal_plan = MealPlan(
            user_id=user.id,
            name=plan_name,
            description=f"Personalized {duration}-day meal plan based on {profile.health_goals or 'general wellness'} goals.",
            duration_days=duration,
            meal_data=json.dumps(meal_data),
            is_active=True
        )

        db.session.add(meal_plan)
        db.session.commit()

        return meal_plan

    except Exception as e:
        app.logger.error(f"Error generating personalized meal plan: {e}")
        return generate_fallback_meal_plan(user, duration, focus)


def generate_fallback_meal_plan(user, duration, focus):
    """Generate a high-quality fallback meal plan when AI is not available."""
    # Deactivate any currently active plans
    MealPlan.query.filter_by(user_id=user.id, is_active=True).update({'is_active': False})

    
    # Base 3-day plan data
    base_days_data = [
      {
        "day": 1,
        "breakfast": {"name": "Two boiled eggs and a banana", "cost_kes": 50, "prep_time": "10 mins"},
        "lunch": {"name": "Githeri (maize and beans) with cabbage", "cost_kes": 120, "prep_time": "45 mins"},
        "dinner": {"name": "Ugali with sukuma wiki and one egg", "cost_kes": 80, "prep_time": "25 mins"},
        "snacks": [{"name": "Roasted groundnuts (50g)", "cost_kes": 30}]
      },
      {
        "day": 2,
        "breakfast": {"name": "Oats porridge with milk", "cost_kes": 60, "prep_time": "15 mins"},
        "lunch": {"name": "Leftover Githeri from Day 1", "cost_kes": 0, "prep_time": "5 mins"},
        "dinner": {"name": "Rice with bean stew", "cost_kes": 100, "prep_time": "40 mins"},
        "snacks": [{"name": "An orange", "cost_kes": 20}]
      },
      {
        "day": 3,
        "breakfast": {"name": "Two slices of bread with avocado", "cost_kes": 55, "prep_time": "5 mins"},
        "lunch": {"name": "Leftover rice and bean stew", "cost_kes": 0, "prep_time": "5 mins"},
        "dinner": {"name": "Chapati (2) with lentil (ndengu) stew", "cost_kes": 110, "prep_time": "50 mins"},
        "snacks": [{"name": "Yogurt", "cost_kes": 60}]
      }
    ]

    # Dynamically build the meal plan to match the requested duration
    final_days = []
    for i in range(duration):
        # Repeat the 3-day cycle
        day_data = base_days_data[i % 3].copy()
        day_data['day'] = i + 1
        final_days.append(day_data)
    

    fallback_data = {
      "meal_plan": { "days": final_days },
      "shopping_list": [
          "Eggs (1 dozen)", "Bananas (1 bunch)", "Maize and Beans (1.5kg Githeri mix)", "Cabbage (1 large)",
          "Maize Flour (2kg)", "Sukuma Wiki (5 bunches)", "Oats (500g)", "Milk (1L)",
          "Rice (2kg)", "Beans (1kg)", "Bread (1 loaf)", "Avocado (4)", "Oranges (4)",
          "Chapati flour (2kg)", "Lentils/Ndengu (1kg)", "Yogurt (3 pots)", "Onions", "Tomatoes", "Cooking Oil"
      ],
      "total_estimated_cost": f"KES {1500 * (duration // 3)} - {2000 * (duration // 3)}",
      "nutrition_summary": f"This is a balanced and affordable {duration}-day plan focusing on essential proteins, carbohydrates, and vitamins perfect for a student budget. It emphasizes cooking in bulk to save time and money."
    }

    plan_name = f"{duration}-Day Fallback {focus.replace('_', ' ').title()} Plan"
    meal_plan = MealPlan(
        user_id=user.id,
        name=plan_name,
        description=f"A pre-written {duration}-day meal plan focused on {focus.replace('_', ' ')}.",
        duration_days=duration,
        meal_data=json.dumps(fallback_data),
        is_active=True
    )
    
    db.session.add(meal_plan)
    db.session.commit()
    
    return meal_plan