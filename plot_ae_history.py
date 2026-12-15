import json
import os
import matplotlib.pyplot as plt

HISTORY_PATH = "models/proposed/ae_training_history.json"
OUTPUT_DIR = "models/proposed/plots"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load training history
with open(HISTORY_PATH, "r") as f:
    history = json.load(f)

accuracy = history["accuracy"]
val_accuracy = history["val_accuracy"]
loss = history["loss"]
val_loss = history["val_loss"]

epochs = range(1, len(accuracy) + 1)

# -------------------------------
# Accuracy Graph
# -------------------------------
plt.figure(figsize=(10, 6))

plt.plot(epochs, accuracy, marker="o", label="Training Accuracy")
plt.plot(epochs, val_accuracy, marker="o", label="Validation Accuracy")

plt.title("AE-MobileNetV2 Training and Validation Accuracy")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.xticks(list(epochs))
plt.legend()
plt.grid(True)

accuracy_path = os.path.join(
    OUTPUT_DIR,
    "ae_accuracy.png"
)

plt.savefig(accuracy_path, dpi=300, bbox_inches="tight")
plt.close()

# -------------------------------
# Loss Graph
# -------------------------------
plt.figure(figsize=(10, 6))

plt.plot(epochs, loss, marker="o", label="Training Loss")
plt.plot(epochs, val_loss, marker="o", label="Validation Loss")

plt.title("AE-MobileNetV2 Training and Validation Loss")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.xticks(list(epochs))
plt.legend()
plt.grid(True)

loss_path = os.path.join(
    OUTPUT_DIR,
    "ae_loss.png"
)

plt.savefig(loss_path, dpi=300, bbox_inches="tight")
plt.close()

print("Graphs generated successfully!")
print("Accuracy graph:", accuracy_path)
print("Loss graph:", loss_path)