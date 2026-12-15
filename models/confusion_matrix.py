import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator

import numpy as np
import matplotlib.pyplot as plt

from sklearn.metrics import confusion_matrix, classification_report

import os
import json


DATASET_PATH = "data/raw/food-101/images"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32

MODEL_PATH = "models/food_model_test.keras"
CLASS_PATH = "models/class_names.json"

PLOT_PATH = "data/processed/plots/confusion_matrix.png"



os.makedirs(
    "data/processed/plots",
    exist_ok=True
)



print("\nLoading trained model...")

trained_model = tf.keras.models.load_model(
    MODEL_PATH
)

print("Model loaded successfully!")



with open(CLASS_PATH, "r") as f:
    selected_classes = json.load(f)

print("\nClasses:")

for food_class in selected_classes:
    print("-", food_class)


datagen = ImageDataGenerator(
    rescale=1.0 / 255,
    validation_split=0.2
)


validation_generator = datagen.flow_from_directory(
    DATASET_PATH,
    target_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    classes=selected_classes,
    subset="validation",
    class_mode="categorical",
    shuffle=False
)


print(
    "\nValidation images:",
    validation_generator.samples
)


print("\nGenerating predictions...")

validation_generator.reset()

predictions = trained_model.predict(
    validation_generator
)


predicted_classes = np.argmax(
    predictions,
    axis=1
)

true_classes = validation_generator.classes

class_names = list(
    validation_generator.class_indices.keys()
)



cm = confusion_matrix(
    true_classes,
    predicted_classes
)


print("\nConfusion matrix generated!")


plt.figure(figsize=(10, 8))

plt.imshow(cm)

plt.title("Confusion Matrix")

plt.colorbar()

plt.xticks(
    range(len(class_names)),
    class_names,
    rotation=90
)

plt.yticks(
    range(len(class_names)),
    class_names
)

plt.xlabel("Predicted Class")

plt.ylabel("True Class")

plt.tight_layout()


# Save plot

plt.savefig(
    PLOT_PATH,
    dpi=150,
    bbox_inches="tight"
)

plt.show()


print(
    "\nConfusion matrix saved as:",
    PLOT_PATH
)



report = classification_report(
    true_classes,
    predicted_classes,
    target_names=class_names
)


print("\n=========================================")
print("Classification Report")
print("=========================================\n")

print(report)


print("\nEvaluation completed successfully!")