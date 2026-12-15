import json
import os

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import tensorflow as tf

from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.metrics import confusion_matrix, classification_report


DATASET_PATH = "data/raw/food-101/images"

MODEL_PATH = "models/food_model_final.keras"
HISTORY_PATH = "models/final_training_history.json"
CLASS_NAMES_PATH = "models/final_class_names.json"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32

PLOTS_PATH = "data/processed/plots"

os.makedirs(PLOTS_PATH, exist_ok=True)


print("\nLoading final Food-101 model...")

model = tf.keras.models.load_model(MODEL_PATH)

print("Final model loaded successfully!")


with open(CLASS_NAMES_PATH, "r") as f:
    class_names = json.load(f)

print("Number of classes:", len(class_names))


with open(HISTORY_PATH, "r") as f:
    history = json.load(f)


accuracy = history["accuracy"]
val_accuracy = history["val_accuracy"]

loss = history["loss"]
val_loss = history["val_loss"]

epochs = range(1, len(accuracy) + 1)


plt.figure(figsize=(8, 5))

plt.plot(
    epochs,
    accuracy,
    marker="o",
    label="Training Accuracy"
)

plt.plot(
    epochs,
    val_accuracy,
    marker="o",
    label="Validation Accuracy"
)

plt.title("Final Model - Training and Validation Accuracy")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.legend()
plt.grid(True)

plt.savefig(
    os.path.join(PLOTS_PATH, "final_accuracy_plot.png"),
    dpi=150,
    bbox_inches="tight"
)

plt.show()

print("Final accuracy plot saved successfully!")


plt.figure(figsize=(8, 5))

plt.plot(
    epochs,
    loss,
    marker="o",
    label="Training Loss"
)

plt.plot(
    epochs,
    val_loss,
    marker="o",
    label="Validation Loss"
)

plt.title("Final Model - Training and Validation Loss")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.legend()
plt.grid(True)

plt.savefig(
    os.path.join(PLOTS_PATH, "final_loss_plot.png"),
    dpi=150,
    bbox_inches="tight"
)

plt.show()

print("Final loss plot saved successfully!")


print("\nLoading validation images...")

eval_datagen = ImageDataGenerator(
    rescale=1.0 / 255,
    validation_split=0.2
)


validation_generator = eval_datagen.flow_from_directory(
    DATASET_PATH,
    target_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    classes=class_names,
    subset="validation",
    class_mode="categorical",
    shuffle=False
)


print(
    "Validation images:",
    validation_generator.samples
)


print("\nEvaluating final model...")

evaluation_result = model.evaluate(
    validation_generator,
    verbose=1
)

final_loss = evaluation_result[0]
final_accuracy = evaluation_result[1]

print("\n=========================================")
print("FINAL MODEL EVALUATION")
print("=========================================")

print("Validation Loss:", round(final_loss, 4))
print("Validation Accuracy:", round(final_accuracy, 4))

print("=========================================")


print("\nGenerating predictions...")

validation_generator.reset()

predictions = model.predict(
    validation_generator,
    verbose=1
)

predicted_classes = np.argmax(
    predictions,
    axis=1
)

true_classes = validation_generator.classes


print("Predictions generated successfully!")


print("\nGenerating confusion matrix...")

cm = confusion_matrix(
    true_classes,
    predicted_classes
)


plt.figure(figsize=(18, 16))

sns.heatmap(
    cm,
    annot=False,
    cmap="Blues",
    xticklabels=class_names,
    yticklabels=class_names
)

plt.title("Food-101 Confusion Matrix")
plt.xlabel("Predicted Class")
plt.ylabel("True Class")

plt.xticks(
    rotation=90,
    fontsize=6
)

plt.yticks(
    rotation=0,
    fontsize=6
)

plt.tight_layout()

plt.savefig(
    os.path.join(PLOTS_PATH, "final_confusion_matrix.png"),
    dpi=200,
    bbox_inches="tight"
)

plt.show()

print("Final confusion matrix saved successfully!")


print("\nGenerating classification report...")

report = classification_report(
    true_classes,
    predicted_classes,
    target_names=class_names,
    digits=4
)

print("\n=========================================")
print("FINAL CLASSIFICATION REPORT")
print("=========================================")

print(report)


with open(
    "models/final_classification_report.txt",
    "w"
) as f:

    f.write(report)


print(
    "\nClassification report saved as:",
    "models/final_classification_report.txt"
)


evaluation_summary = {
    "number_of_classes": len(class_names),
    "validation_images": validation_generator.samples,
    "validation_accuracy": float(final_accuracy),
    "validation_loss": float(final_loss)
}

with open(
    "models/final_evaluation.json",
    "w"
) as f:

    json.dump(
        evaluation_summary,
        f,
        indent=4
    )


print(
    "Evaluation summary saved as:",
    "models/final_evaluation.json"
)


print("\n=========================================")
print("FINAL MODEL EVALUATION COMPLETED!")
print("=========================================")
