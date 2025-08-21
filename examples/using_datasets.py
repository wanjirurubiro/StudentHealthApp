"""
Examples of how to use the NutriStudent datasets in the application
This file demonstrates practical usage of the dataset_loader utility
"""

import sys
import os

# Add parent directory to path so we can import from utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.dataset_loader import dataset, get_budget_recommendations, get_university_info

def example_food_recommendations():
    """Example: Get food recommendations based on budget"""
    print("=== BUDGET-FRIENDLY FOODS (Under 50 KES) ===")
    affordable_foods = dataset.get_budget_friendly_foods(max_price_kes=50)
    
    for food in affordable_foods[:5]:  # Show first 5
        print(f"• {food['name']} ({food['category']}) - KES {food['price_kes']}")
        print(f"  Protein: {food['protein_g']}g, Calories: {food['calories_per_100g']}")
        print(f"  {food['description']}\n")

def example_university_meal_costs():
    """Example: Get meal cost info for different universities"""
    print("=== UNIVERSITY MEAL COSTS ===")
    test_unis = ["University of Nairobi", "Moi University", "Strathmore University"]
    
    for uni_name in test_unis:
        uni_info = get_university_info(uni_name)
        if uni_info:
            print(f"• {uni_info['name']} ({uni_info['location']})")
            print(f"  Average campus meal: KES {uni_info['campus_meal_average_kes']}")
            print(f"  Student population: {uni_info['student_population']:,}")
            print(f"  Type: {uni_info['type'].title()}\n")

def example_budget_planning():
    """Example: Get budget recommendations for different spending levels"""
    print("=== BUDGET PLANNING RECOMMENDATIONS ===")
    test_budgets = [1200, 2800, 5000]  # Weekly budgets in KES
    
    for weekly_budget in test_budgets:
        budget_info = get_budget_recommendations(weekly_budget)
        if budget_info:
            print(f"Weekly Budget: KES {weekly_budget}")
            print(f"Category: {budget_info['category']}")
            print(f"Daily Average: KES {budget_info['daily_average_kes']}")
            print("Meal Breakdown:")
            breakdown = budget_info['meal_breakdown']
            for meal, cost in breakdown.items():
                print(f"  - {meal.title()}: KES {cost}")
            print("\nRecommended Foods:")
            for food in budget_info['recommended_foods'][:3]:
                print(f"  • {food}")
            print("\n" + "="*50 + "\n")

def example_recipe_suggestions():
    """Example: Get easy recipes for students"""
    print("=== EASY STUDENT RECIPES ===")
    easy_recipes = dataset.get_recipes_by_difficulty('easy')
    
    for recipe in easy_recipes[:3]:  # Show first 3
        print(f"Recipe: {recipe['name']}")
        print(f"Cost: KES {recipe['estimated_cost_kes']} | Cook Time: {recipe['cook_time_minutes']} mins")
        print(f"Serves: {recipe['servings']} people")
        print("Key Ingredients:")
        for ingredient in recipe['ingredients'][:3]:  # Show first 3 ingredients
            print(f"  • {ingredient['item']} ({ingredient['quantity']}) - KES {ingredient['price_kes']}")
        print(f"Tip: {recipe['student_tips']}\n")

def example_high_protein_foods():
    """Example: Find high protein foods for muscle building"""
    print("=== HIGH PROTEIN FOODS (10g+ protein) ===")
    protein_foods = dataset.get_high_protein_foods(min_protein_g=10.0)
    
    for food in protein_foods[:5]:  # Show top 5
        print(f"• {food['name']} - {food['protein_g']}g protein per 100g")
        print(f"  Price: KES {food['price_kes']} | Calories: {food['calories_per_100g']}")
        print(f"  Student-friendly: {'Yes' if food['student_friendly'] else 'No'}\n")

def example_nutrition_goals():
    """Example: Get nutrition goal information"""
    print("=== NUTRITION GOAL: ACADEMIC PERFORMANCE ===")
    goal_info = dataset.get_nutrition_goal_info("Academic Performance")
    
    if goal_info:
        print(f"Goal: {goal_info['goal']}")
        for subcategory in goal_info['subcategories'][:1]:  # Show first subcategory
            print(f"\nFocus Area: {subcategory['name']}")
            print(f"Description: {subcategory['description']}")
            
            if 'key_nutrients' in subcategory:
                print("\nKey Nutrients:")
                for nutrient in subcategory['key_nutrients'][:2]:
                    print(f"• {nutrient['nutrient']}: {', '.join(nutrient['sources'][:3])}")
            
            if 'study_snacks' in subcategory:
                print(f"\nRecommended Study Snacks:")
                for snack in subcategory['study_snacks']:
                    print(f"  • {snack}")

def example_meal_plan():
    """Example: Get a complete meal plan"""
    print("=== SAMPLE MEAL PLAN: ULTRA BUDGET ===")
    meal_plan = dataset.get_meal_plan_by_budget('Very Low')
    
    if meal_plan:
        print(f"Plan: {meal_plan['plan_name']}")
        print(f"Weekly Cost: KES {meal_plan['weekly_cost_kes']}")
        print(f"Daily Average: KES {meal_plan['daily_cost_kes']}")
        print(f"Target Calories: {meal_plan['target_calories_daily']}/day\n")
        
        # Show Monday's meals
        monday = meal_plan['days']['Monday']
        print("SAMPLE DAY (Monday):")
        for meal_time, meal_info in monday.items():
            if meal_time != 'total_daily':
                print(f"  {meal_time.title()}: {meal_info['meal']} (KES {meal_info['cost_kes']}, {meal_info['calories']} cal)")
        
        print(f"\nDaily Total: KES {monday['total_daily']['cost_kes']}, {monday['total_daily']['calories']} calories")
        
        print(f"\nNutrition Analysis:")
        nutrition = meal_plan['nutrition_analysis']
        for key, value in nutrition.items():
            print(f"  • {key.replace('_', ' ').title()}: {value}")

if __name__ == "__main__":
    # Run all examples
    example_food_recommendations()
    example_university_meal_costs()
    example_budget_planning()
    example_recipe_suggestions()
    example_high_protein_foods()
    example_nutrition_goals()
    example_meal_plan()
    
    print("\n" + "="*60)
    print("These datasets can now be integrated into the NutriStudent")
    print("application to provide personalized, authentic recommendations")
    print("for Kenyan university students!")
    print("="*60)