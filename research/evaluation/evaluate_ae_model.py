
import os
import json
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt

from backend.cbam_layer import CBAMSpatialAttention
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)


# ============================================================
# CONFIGURATION
# ============================================================

DATASET_PATH = "data/raw/food-101/images"
MODEL_PATH = "models/proposed/ae_mobilenetv2.keras"
CLASS_NAMES_PATH = "models/proposed/ae_class_names.json"
OUTPUT_DIR = "models/proposed/evaluation"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ============================================================
# LOAD CLASS NAMES
# ============================================================

with open(CLASS_NAMES_PATH, "r") as f:
    class_names = json.load(f)

print("\nNumber of classes:", len(class_names))


# ============================================================
# LOAD MODEL WITH CUSTOM CBAM LAYER
# ============================================================

print("\nLoading AE-MobileNetV2 model...")

model = tf.keras.models.load_model(
    MODEL_PATH,
    custom_objects={
        "CBAMSpatialAttention": CBAMSpatialAttention,
        "AE_MobileNetV2>CBAMSpatialAttention": CBAMSpatialAttention,
    },
    compile=False
)

print("Model loaded successfully!")


# ============================================================
# VALIDATION DATA GENERATOR
# ============================================================

datagen = ImageDataGenerator(
    preprocessing_function=preprocess_input,
    validation_split=0.2
)

validation_generator = datagen.flow_from_directory(
    DATASET_PATH,
    target_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    class_mode="categorical",
    subset="validation",
    shuffle=False
)

# Check class order
generator_class_names = list(
    validation_generator.class_indices.keys()
)

if class_names != generator_class_names:
    raise ValueError(
        "Class name order mismatch!\n"
        "Check ae_class_names.json and the dataset class order."
    )

print("Validation images:", validation_generator.samples)
print("Number of validation classes:",
      len(validation_generator.class_indices))


# ============================================================
# MODEL PREDICTION
# ============================================================

print("\nGenerating predictions...")

predictions = model.predict(
    validation_generator,
    verbose=1
)

if predictions.shape[1] != len(class_names):
    raise ValueError(
        f"Model predicts {predictions.shape[1]} classes, "
        f"but class_names.json contains {len(class_names)} classes."
    )

y_pred = np.argmax(predictions, axis=1)
y_true = validation_generator.classes


# ============================================================
# CALCULATE METRICS
# ============================================================

accuracy = accuracy_score(y_true, y_pred)

precision = precision_score(
    y_true, y_pred,
    average="weighted",
    zero_division=0
)

recall = recall_score(
    y_true, y_pred,
    average="weighted",
    zero_division=0
)

f1 = f1_score(
    y_true, y_pred,
    average="weighted",
    zero_division=0
)


# ============================================================
# PRINT RESULTS
# ============================================================

print("\n" + "=" * 60)
print("AE-MOBILENETV2 EVALUATION RESULTS")
print("=" * 60)

print(f"Accuracy : {accuracy:.4f} ({accuracy * 100:.2f}%)")
print(f"Precision: {precision:.4f} ({precision * 100:.2f}%)")
print(f"Recall   : {recall:.4f} ({recall * 100:.2f}%)")
print(f"F1-Score : {f1:.4f} ({f1 * 100:.2f}%)")

print("=" * 60)


# ============================================================
# CLASSIFICATION REPORT
# ============================================================

report = classification_report(
    y_true,
    y_pred,
    labels=np.arange(len(class_names)),
    target_names=class_names,
    zero_division=0
)

print("\nCLASSIFICATION REPORT")
print("=" * 60)
print(report)

report_path = os.path.join(
    OUTPUT_DIR,
    "classification_report.txt"
)

with open(report_path, "w") as f:
    f.write("AE-MobileNetV2 Evaluation Results\n")
    f.write("=" * 60 + "\n\n")
    f.write(f"Accuracy : {accuracy:.4f} ({accuracy * 100:.2f}%)\n")
    f.write(f"Precision: {precision:.4f} ({precision * 100:.2f}%)\n")
    f.write(f"Recall   : {recall:.4f} ({recall * 100:.2f}%)\n")
    f.write(f"F1-Score : {f1:.4f} ({f1 * 100:.2f}%)\n\n")
    f.write("Classification Report\n")
    f.write("=" * 60 + "\n")
    f.write(report)


# ============================================================
# CONFUSION MATRIX
# ============================================================

print("\nGenerating confusion matrix...")

cm = confusion_matrix(
    y_true,
    y_pred,
    labels=np.arange(len(class_names))
)

plt.figure(figsize=(24, 20))
plt.imshow(cm, interpolation="nearest")
plt.title("AE-MobileNetV2 Confusion Matrix")
plt.xlabel("Predicted Class")
plt.ylabel("True Class")
plt.colorbar()
plt.tight_layout()

cm_path = os.path.join(
    OUTPUT_DIR,
    "confusion_matrix.png"
)

plt.savefig(
    cm_path,
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# SAVE METRICS AS JSON
# ============================================================

metrics = {
    "accuracy": float(accuracy),
    "precision_weighted": float(precision),
    "recall_weighted": float(recall),
    "f1_weighted": float(f1)
}

metrics_path = os.path.join(
    OUTPUT_DIR,
    "evaluation_metrics.json"
)

with open(metrics_path, "w") as f:
    json.dump(metrics, f, indent=4)


# ============================================================
# FINAL
# ============================================================

print("\nEvaluation completed successfully!")

print("\nFiles saved:")
print("Metrics:", metrics_path)
print("Classification report:", report_path)
print("Confusion matrix:", cm_path)
