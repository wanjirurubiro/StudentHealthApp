from app import app
import routes  # noqa: F401
from dotenv import load_dotenv
from utils.dataset_loader import dataset

load_dotenv()

# load all datasets at startup
print("🔄 Loading datasets...")

foods = dataset.foods
universities = dataset.universities
recipes = dataset.recipes
budgets = dataset.budgets
nutrition_goals = dataset.nutrition_goals
meal_plans = dataset.meal_plans

print(f"✅ Foods dataset loaded: {list(foods.keys())}")
print(f"✅ Universities dataset loaded: "
      f"{len(universities.get('public_universities', []))} public, "
      f"{len(universities.get('private_universities', []))} private")
print(f"✅ Recipes dataset loaded: {len(recipes) if recipes else 0}")
print(f"✅ Budgets dataset loaded: {len(budgets) if budgets else 0}")
print(f"✅ Nutrition goals dataset loaded: {len(nutrition_goals) if nutrition_goals else 0}")
print(f"✅ Meal plans dataset loaded: {len(meal_plans) if meal_plans else 0}")

# Make datasets available
app.config["foods"] = foods
app.config["universities"] = universities
app.config["recipes"] = recipes
app.config["budgets"] = budgets
app.config["nutrition_goals"] = nutrition_goals
app.config["meal_plans"] = meal_plans

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
