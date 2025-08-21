import json
import os
from openai import OpenAI


OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
openai = OpenAI(api_key=OPENAI_API_KEY)

def generate_personalized_recommendations(user_profile, focus_area, specific_request=None):
    """Generate AI-powered personalized health and nutrition recommendations"""
    
    # Build user context from profile
    context = build_user_context(user_profile)
    
    # Create prompt based on focus area
    prompt = create_recommendation_prompt(context, focus_area, specific_request)
    
    try:
        response = openai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": "You are a qualified nutritionist and health expert specializing in advice for university students. "
                             + "Provide practical, evidence-based, and student-budget-friendly recommendations. "
                             + "Always consider the unique challenges students face: limited time, budget constraints, "
                             + "limited cooking facilities, and busy schedules. "
                             + "Respond with JSON in this format: "
                             + "{'recommendations': [{'title': 'string', 'content': 'string', 'priority': 'high|medium|low', 'tags': ['tag1', 'tag2']}]}"
                },
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            max_tokens=2000
        )
        
        content = response.choices[0].message.content
        if content:
            result = json.loads(content)
            return result.get('recommendations', [])
        return get_fallback_recommendations(focus_area)
        
    except Exception as e:
        # Fallback recommendations if API fails
        return get_fallback_recommendations(focus_area)

def generate_meal_plan(user_profile, duration_days=7):
    """Generate a personalized meal plan for the specified duration"""
    
    context = build_user_context(user_profile)
    
    prompt = f"""
    Based on this student's profile: {context}
    
    Create a {duration_days}-day meal plan that is:
    - Budget-friendly and practical for students
    - Nutritionally balanced
    - Takes into account their dietary restrictions and preferences
    - Includes simple recipes they can make in a dorm/apartment
    - Considers their cooking experience level
    - Includes shopping list suggestions
    
    Please provide specific meal suggestions for breakfast, lunch, dinner, and healthy snacks.
    Include estimated prep times and basic nutritional benefits.
    """
    
    try:
        response = openai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": "You are a meal planning expert for university students. Create practical, "
                             + "budget-friendly meal plans that students can actually follow. "
                             + "Respond with JSON in this format: "
                             + "{'meal_plan': {'days': [{'day': 1, 'breakfast': {'name': 'string', 'ingredients': ['string'], 'prep_time': 'string', 'instructions': 'string'}, 'lunch': {...}, 'dinner': {...}, 'snacks': [{'name': 'string', 'description': 'string'}]}]}, 'shopping_list': ['item1', 'item2'], 'total_estimated_cost': 'string', 'nutrition_summary': 'string'}"
                },
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            max_tokens=3000
        )
        
        content = response.choices[0].message.content
        if content:
            result = json.loads(content)
            return result
        return get_fallback_meal_plan(duration_days)
        
    except Exception as e:
        return get_fallback_meal_plan(duration_days)

def build_user_context(user_profile):
    """Build a context string from user profile for AI prompts"""
    if not user_profile:
        return "No profile information available"
    
    context_parts = []
    
    # Basic info
    if user_profile.age:
        context_parts.append(f"Age: {user_profile.age}")
    if user_profile.gender:
        context_parts.append(f"Gender: {user_profile.gender}")
    if user_profile.height and user_profile.weight:
        bmi = user_profile.weight / ((user_profile.height / 100) ** 2)
        context_parts.append(f"Height: {user_profile.height}cm, Weight: {user_profile.weight}kg (BMI: {bmi:.1f})")
    
    # Lifestyle
    if user_profile.activity_level:
        context_parts.append(f"Activity level: {user_profile.activity_level}")
    
    # Dietary info
    if user_profile.dietary_restrictions:
        restrictions = user_profile.dietary_restrictions.strip().split('\n')
        context_parts.append(f"Dietary restrictions: {', '.join([r.strip() for r in restrictions if r.strip()])}")
    
    if user_profile.allergies:
        allergies = user_profile.allergies.strip().split('\n')
        context_parts.append(f"Food allergies: {', '.join([a.strip() for a in allergies if a.strip()])}")
    
    if user_profile.health_goals:
        goals = user_profile.health_goals.strip().split('\n')
        context_parts.append(f"Health goals: {', '.join([g.strip() for g in goals if g.strip()])}")
    
    # Student info
    if user_profile.university:
        context_parts.append(f"University: {user_profile.university}")
    if user_profile.year_of_study:
        context_parts.append(f"Year of study: {user_profile.year_of_study}")
    if user_profile.budget_range:
        context_parts.append(f"Food budget: {user_profile.budget_range}")
    if user_profile.cooking_experience:
        context_parts.append(f"Cooking experience: {user_profile.cooking_experience}")
    
    # Preferences
    if user_profile.preferred_cuisines:
        cuisines = user_profile.preferred_cuisines.strip().split('\n')
        context_parts.append(f"Preferred cuisines: {', '.join([c.strip() for c in cuisines if c.strip()])}")
    
    if user_profile.meal_frequency:
        context_parts.append(f"Prefers {user_profile.meal_frequency} meals per day")
    
    return "; ".join(context_parts) if context_parts else "Limited profile information"

def create_recommendation_prompt(context, focus_area, specific_request):
    """Create a focused prompt based on the recommendation focus area"""
    
    base_prompt = f"User profile: {context}\n\n"
    
    focus_prompts = {
        'nutrition': "Provide general nutrition advice tailored to this student's needs and lifestyle.",
        'meal_planning': "Give meal planning strategies and suggestions that work for student life.",
        'budget_eating': "Focus on budget-friendly nutrition tips and affordable healthy eating strategies.",
        'quick_meals': "Suggest quick and easy meal ideas that fit a busy student schedule.",
        'healthy_snacks': "Recommend healthy snack options that are portable and student-friendly.",
        'cooking_tips': "Provide cooking tips and techniques suitable for student cooking facilities.",
        'exercise_nutrition': "Give advice on nutrition to support physical activity and exercise."
    }
    
    prompt = base_prompt + focus_prompts.get(focus_area, focus_prompts['nutrition'])
    
    if specific_request:
        prompt += f"\n\nSpecific request: {specific_request}"
    
    prompt += "\n\nProvide 3-5 practical, actionable recommendations with clear titles and detailed content."
    
    return prompt

def get_fallback_recommendations(focus_area):
    """Provide fallback recommendations if AI service is unavailable"""
    fallbacks = {
        'nutrition': [
            {
                'title': 'Stay Hydrated',
                'content': 'Drink at least 8 glasses of water daily. Keep a water bottle with you during classes and study sessions.',
                'priority': 'high',
                'tags': ['hydration', 'basic']
            },
            {
                'title': 'Eat Regular Meals',
                'content': 'Don\'t skip meals, especially breakfast. Regular eating helps maintain energy levels and focus.',
                'priority': 'high',
                'tags': ['meal-timing', 'energy']
            }
        ],
        'budget_eating': [
            {
                'title': 'Buy in Bulk',
                'content': 'Purchase rice, beans, oats, and pasta in bulk to save money on staple foods.',
                'priority': 'medium',
                'tags': ['budget', 'shopping']
            },
            {
                'title': 'Cook in Batches',
                'content': 'Prepare large portions and freeze leftovers to save time and money.',
                'priority': 'medium',
                'tags': ['meal-prep', 'budget']
            }
        ]
    }
    
    return fallbacks.get(focus_area, fallbacks['nutrition'])

def get_fallback_meal_plan(duration_days):
    """Provide a basic fallback meal plan if AI service is unavailable"""
    return {
        'meal_plan': {
            'days': [
                {
                    'day': 1,
                    'breakfast': {
                        'name': 'Oatmeal with Banana',
                        'ingredients': ['oats', 'banana', 'milk', 'honey'],
                        'prep_time': '5 minutes',
                        'instructions': 'Cook oats with milk, top with sliced banana and honey'
                    },
                    'lunch': {
                        'name': 'Peanut Butter Sandwich',
                        'ingredients': ['bread', 'peanut butter', 'banana'],
                        'prep_time': '2 minutes',
                        'instructions': 'Spread peanut butter on bread, add banana slices'
                    },
                    'dinner': {
                        'name': 'Pasta with Tomato Sauce',
                        'ingredients': ['pasta', 'tomato sauce', 'vegetables'],
                        'prep_time': '15 minutes',
                        'instructions': 'Cook pasta, heat sauce, mix with steamed vegetables'
                    },
                    'snacks': [
                        {'name': 'Apple with Peanut Butter', 'description': 'Protein and fiber for sustained energy'}
                    ]
                }
            ]
        },
        'shopping_list': ['oats', 'bananas', 'milk', 'bread', 'peanut butter', 'pasta', 'tomato sauce', 'mixed vegetables', 'apples'],
        'total_estimated_cost': '$25-35 for the week',
        'nutrition_summary': 'Balanced plan with carbohydrates, protein, and essential nutrients'
    }
