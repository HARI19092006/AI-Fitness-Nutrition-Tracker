import tensorflow as tf
import numpy as np
import json
import sys

from tensorflow.keras.utils import load_img, img_to_array
from nutrition import get_nutrition


MODEL_PATH = "models/food_model_finetuned.keras"
CLASS_NAMES_PATH = "models/final_class_names.json"

IMAGE_SIZE = (224, 224)


if len(sys.argv) < 2:

    print("\nUsage:")
    print('python predict.py "path/to/image.jpg"')
    sys.exit()


IMAGE_PATH = sys.argv[1]



print("\nLoading fine-tuned model...")

model = tf.keras.models.load_model(
    MODEL_PATH
)

print("Model loaded successfully!")



with open(CLASS_NAMES_PATH, "r") as f:
    class_names = json.load(f)

print("Number of classes:", len(class_names))



print("\nLoading image...")

image = load_img(
    IMAGE_PATH,
    target_size=IMAGE_SIZE
)




image_array = img_to_array(image)

image_array = image_array / 255.0

image_array = np.expand_dims(
    image_array,
    axis=0
)




print("Making prediction...")

predictions = model.predict(
    image_array,
    verbose=0
)




top_3_indices = np.argsort(
    predictions[0]
)[-3:][::-1]


# =========================================
# Display Top 3 Predictions
# =========================================

print("\n=========================================")
print("          TOP 3 FOOD PREDICTIONS")
print("=========================================")

for rank, index in enumerate(
    top_3_indices,
    start=1
):

    food_name = class_names[index]

    confidence = predictions[0][index] * 100

    print(
        f"{rank}. {food_name:<25} "
        f"{confidence:.2f}%"
    )


# =========================================
# Get Best Prediction
# =========================================

best_index = top_3_indices[0]

predicted_food = class_names[best_index]

confidence = predictions[0][best_index] * 100


# =========================================
# Get Nutrition Information
# =========================================

nutrition = get_nutrition(
    predicted_food
)


# =========================================
# Display Nutrition
# =========================================

if nutrition:

    print("\n=========================================")
    print("       NUTRITION INFORMATION")
    print("=========================================")

    print(
        "Food:",
        predicted_food
    )

    print(
        "Confidence:",
        f"{confidence:.2f}%"
    )

    print(
        "Serving Size:",
        nutrition["serving_size"]
    )

    print(
        "Calories:",
        nutrition["calories"],
        "kcal"
    )

    print(
        "Protein:",
        nutrition["protein"],
        "g"
    )

    print(
        "Carbohydrates:",
        nutrition["carbohydrates"],
        "g"
    )

    print(
        "Fat:",
        nutrition["fat"],
        "g"
    )

    print("=========================================")

else:

    print("\n=========================================")
    print("       NUTRITION INFORMATION")
    print("=========================================")

    print(
        "Nutrition information not available"
    )

    print(
        "for:",
        predicted_food
    )

    print("=========================================")