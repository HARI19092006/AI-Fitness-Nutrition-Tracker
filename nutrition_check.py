import json


# =========================================
# File Paths
# =========================================

CLASS_NAMES_PATH = "models/final_class_names.json"
NUTRITION_PATH = "data/nutrition/nutrition_data.json"


# =========================================
# Load Food Classes
# =========================================

with open(CLASS_NAMES_PATH, "r") as f:
    class_names = json.load(f)


# =========================================
# Load Nutrition Data
# =========================================

with open(NUTRITION_PATH, "r") as f:
    nutrition_data = json.load(f)


# =========================================
# Find Missing Foods
# =========================================

missing_foods = []

for food in class_names:

    if food not in nutrition_data:

        missing_foods.append(food)


# =========================================
# Display Result
# =========================================

print("\n=========================================")
print("       NUTRITION DATABASE CHECK")
print("=========================================")

print("Total Food-101 classes:", len(class_names))

print(
    "Nutrition entries:",
    len(nutrition_data)
)

print(
    "Missing entries:",
    len(missing_foods)
)


if missing_foods:

    print("\nMissing foods:")

    for food in missing_foods:

        print("-", food)

else:

    print("\nAll 101 foods have nutrition data! ✅")


print("=========================================")