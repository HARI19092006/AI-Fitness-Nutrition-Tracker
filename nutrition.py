import json


# =========================================
# Configuration
# =========================================

NUTRITION_PATH = "data/nutrition/nutrition_data.json"


# =========================================
# Load Nutrition Database
# =========================================

with open(NUTRITION_PATH, "r") as f:
    nutrition_data = json.load(f)


# =========================================
# Get Nutrition Information
# =========================================

def get_nutrition(food_name):

    food_name = food_name.lower()

    if food_name in nutrition_data:

        return nutrition_data[food_name]

    return None


# =========================================
# Test Nutrition Database
# =========================================

if __name__ == "__main__":

    food = "pizza"

    nutrition = get_nutrition(food)

    if nutrition:

        print("\n=================================")
        print("       NUTRITION INFORMATION")
        print("=================================")

        print("Food:", food)
        print("Serving size:", nutrition["serving_size"])
        print("Calories:", nutrition["calories"], "kcal")
        print("Protein:", nutrition["protein"], "g")
        print("Carbohydrates:", nutrition["carbohydrates"], "g")
        print("Fat:", nutrition["fat"], "g")

        print("=================================")

    else:

        print(
            "Nutrition information not available."
        )