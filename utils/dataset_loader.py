import json
import os
from typing import Dict, List, Optional

class DatasetLoader:
    """Utility class to load and access the nutrition datasets"""
    
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        self._foods = None
        self._universities = None
        self._recipes = None
        self._budgets = None
        self._nutrition_goals = None
        self._meal_plans = None
    
    def _load_json(self, filename: str) -> Dict:
        """Load JSON file from data directory"""
        filepath = os.path.join(self.data_dir, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Dataset file not found: {filename}")
            return {}
        except json.JSONDecodeError:
            print(f"Invalid JSON in file: {filename}")
            return {}
    
    @property
    def foods(self) -> Dict:
        """Get Kenyan foods dataset"""
        if self._foods is None:
            self._foods = self._load_json('kenyan_foods.json')
        return self._foods
    
    @property 
    def universities(self) -> Dict:
        """Get Kenyan universities dataset"""
        if self._universities is None:
            self._universities = self._load_json('kenyan_universities.json')
        return self._universities
    
    @property
    def recipes(self) -> Dict:
        """Get student recipes dataset"""
        if self._recipes is None:
            self._recipes = self._load_json('student_recipes.json')
        return self._recipes
    
    @property
    def budgets(self) -> Dict:
        """Get student budgets dataset"""
        if self._budgets is None:
            self._budgets = self._load_json('student_budgets.json')
        return self._budgets
    
    @property
    def nutrition_goals(self) -> Dict:
        """Get nutrition goals dataset"""
        if self._nutrition_goals is None:
            self._nutrition_goals = self._load_json('nutrition_goals.json')
        return self._nutrition_goals
    
    @property
    def meal_plans(self) -> Dict:
        """Get meal plans dataset"""
        if self._meal_plans is None:
            self._meal_plans = self._load_json('meal_plans.json')
        return self._meal_plans
    
    def get_foods_by_category(self, category: str) -> List[Dict]:
        """Get all foods in a specific category"""
        foods_data = self.foods
        return foods_data.get(category, [])
    
    def get_budget_friendly_foods(self, max_price_kes: int = 100) -> List[Dict]:
        """Get foods within a specific price range"""
        budget_foods = []
        for category, foods in self.foods.items():
            for food in foods:
                if food.get('price_kes', float('inf')) <= max_price_kes:
                    budget_foods.append({**food, 'category': category})
        return sorted(budget_foods, key=lambda x: x['price_kes'])
    
    def get_high_protein_foods(self, min_protein_g: float = 10.0) -> List[Dict]:
        """Get foods with high protein content"""
        protein_foods = []
        for category, foods in self.foods.items():
            for food in foods:
                if food.get('protein_g', 0) >= min_protein_g:
                    protein_foods.append({**food, 'category': category})
        return sorted(protein_foods, key=lambda x: x['protein_g'], reverse=True)
    
    def get_university_by_name(self, name: str) -> Optional[Dict]:
        """Find university data by name"""
        unis = self.universities
        for category in ['public_universities', 'private_universities']:
            for uni in unis.get(category, []):
                if uni['name'].lower() == name.lower() or uni['code'].lower() == name.lower():
                    return {**uni, 'type': category.replace('_universities', '')}
        return None
    
    def get_recipes_by_difficulty(self, difficulty: str = 'easy') -> List[Dict]:
        """Get recipes filtered by difficulty level"""
        recipes_data = self.recipes
        filtered_recipes = []
        for category, recipes in recipes_data.items():
            for recipe in recipes:
                if recipe.get('difficulty', '').lower() == difficulty.lower():
                    filtered_recipes.append({**recipe, 'category': category})
        return filtered_recipes
    
    def get_budget_info(self, weekly_budget_kes: int) -> Optional[Dict]:
        """Get appropriate budget category and recommendations"""
        budgets_data = self.budgets
        for category in budgets_data.get('budget_categories', []):
            range_min = category['weekly_range_kes']['min']
            range_max = category['weekly_range_kes']['max']
            if range_min <= weekly_budget_kes <= range_max:
                return category
        return None
    
    def get_nutrition_goal_info(self, goal_name: str) -> Optional[Dict]:
        """Get detailed information about a nutrition goal"""
        goals_data = self.nutrition_goals
        for goal in goals_data.get('common_student_goals', []):
            if goal['goal'].lower() == goal_name.lower():
                return goal
        return None
    
    def get_meal_plan_by_budget(self, budget_category: str) -> Optional[Dict]:
        """Get meal plan for specific budget category"""
        plans_data = self.meal_plans
        for plan in plans_data.get('weekly_meal_plans', []):
            if plan['budget_category'].lower() == budget_category.lower():
                return plan
        return None

# Create a global instance for easy import
dataset = DatasetLoader()

# Convenience functions for easy access
def get_foods_by_category(category: str) -> List[Dict]:
    return dataset.get_foods_by_category(category)

def get_budget_friendly_foods(max_price_kes: int = 100) -> List[Dict]:
    return dataset.get_budget_friendly_foods(max_price_kes)

def get_university_info(name: str) -> Optional[Dict]:
    return dataset.get_university_by_name(name)

def get_budget_recommendations(weekly_budget_kes: int) -> Optional[Dict]:
    return dataset.get_budget_info(weekly_budget_kes)