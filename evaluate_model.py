
import os
import json
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt

from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay,
)

# Project paths
DATASET_PATH = "data/raw/food-101/images"
MODEL_PATH = "models/proposed/ae_mobilenetv2.keras"
CLASS_NAMES_PATH = "models/proposed/ae_class_names.json"
OUTPUT_DIR = "evaluation_results"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Check required files
for path in [DATASET_PATH, MODEL_PATH, CLASS_NAMES_PATH]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Required path not found: {path}")

print("Loading class names...")

with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as file:
    class_names = json.load(file)

if isinstance(class_names, dict):
    class_names = list(class_names.keys())

print("Number of classes:", len(class_names))

print("\nLoading trained model...")
model = tf.keras.models.load_model(
    MODEL_PATH,
    compile=False
)

print("Model loaded successfully!")

# Use the same 80/20 validation split as training.
# Validation images are not augmented.
datagen = ImageDataGenerator(
    rescale=1.0 / 255.0,
    validation_split=0.2
)

validation_data = datagen.flow_from_directory(
    DATASET_PATH,
    target_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    class_mode="categorical",
    subset="validation",
    shuffle=False,
)

if len(validation_data.class_indices) != len(class_names):
    raise ValueError(
        "Class count mismatch between dataset and class names JSON."
    )

# Ensure dataset labels use the model's class order.
expected_mapping = {
    name: index for index, name in enumerate(class_names)
}

if validation_data.class_indices != expected_mapping:
    raise ValueError(
        "Class order mismatch! Check ae_class_names.json "
        "against the class order used during model training."
    )

print("\nEvaluating validation images...")
probabilities = model.predict(
    validation_data,
    verbose=1
)

y_pred = np.argmax(probabilities, axis=1)
y_true = validation_data.classes

if len(y_pred) != len(y_true):
    raise ValueError("Prediction count does not match label count.")

accuracy = np.mean(y_pred == y_true)

print("\n" + "=" * 55)
print("AE-MobileNetV2 + CBAM EVALUATION RESULTS")
print("=" * 55)
print(f"Validation images: {len(y_true)}")
print(f"Validation accuracy: {accuracy * 100:.2f}%")

report = classification_report(
    y_true,
    y_pred,
    labels=list(range(len(class_names))),
    target_names=class_names,
    zero_division=0,
    output_dict=True,
)

print("\nClassification report:")
print(
    classification_report(
        y_true,
        y_pred,
        labels=list(range(len(class_names))),
        target_names=class_names,
        zero_division=0,
    )
)

# Save metrics
with open(
    os.path.join(OUTPUT_DIR, "classification_report.json"),
    "w",
    encoding="utf-8",
) as file:
    json.dump(report, file, indent=2)

with open(
    os.path.join(OUTPUT_DIR, "evaluation_summary.txt"),
    "w",
    encoding="utf-8",
) as file:
    file.write(f"Validation images: {len(y_true)}\n")
    file.write(f"Validation accuracy: {accuracy * 100:.2f}%\n")

# Save confusion matrix
cm = confusion_matrix(
    y_true,
    y_pred,
    labels=list(range(len(class_names))),
)

fig, ax = plt.subplots(figsize=(20, 20))

display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=class_names,
)

display.plot(
    ax=ax,
    xticks_rotation="vertical",
    include_values=False,
    colorbar=False,
)

ax.set_title("AE-MobileNetV2 + CBAM Confusion Matrix")
plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_DIR, "confusion_matrix.png"),
    dpi=200,
    bbox_inches="tight",
)
plt.close()

# Save top-1 accuracy chart
plt.figure(figsize=(7, 5))
plt.bar(["Validation Accuracy"], [accuracy * 100])
plt.ylim(0, 100)
plt.ylabel("Accuracy (%)")
plt.title("AE-MobileNetV2 + CBAM")
plt.tight_layout()

plt.savefig(
    os.path.join(OUTPUT_DIR, "validation_accuracy.png"),
    dpi=200,
)
plt.close()

print("\nEvaluation completed!")
print("Results saved in:", OUTPUT_DIR)
print("- evaluation_summary.txt")
print("- classification_report.json")
print("- confusion_matrix.png")
print("- validation_accuracy.png")
