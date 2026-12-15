import os
import matplotlib.pyplot as plt


# -----------------------------------------
# Dataset Path
# -----------------------------------------

DATASET_PATH = "data/raw/food-101"
IMAGE_PATH = os.path.join(DATASET_PATH, "images")
META_PATH = os.path.join(DATASET_PATH, "meta")


# -----------------------------------------
# Get Food Classes
# -----------------------------------------

classes = []

for folder in os.listdir(IMAGE_PATH):

    folder_path = os.path.join(IMAGE_PATH, folder)

    if os.path.isdir(folder_path) and not folder.startswith("."):
        classes.append(folder)


classes.sort()


# -----------------------------------------
# Total Classes
# -----------------------------------------

print("=" * 50)
print("FOOD-101 DATASET ANALYSIS")
print("=" * 50)

print("Total Food Classes:", len(classes))


# -----------------------------------------
# Count Images Per Class
# -----------------------------------------

image_counts = {}

total_images = 0

for food_class in classes:

    class_path = os.path.join(IMAGE_PATH, food_class)

    images = [
        file for file in os.listdir(class_path)
        if file.lower().endswith((".jpg", ".jpeg", ".png"))
    ]

    image_counts[food_class] = len(images)

    total_images += len(images)


print("Total Images:", total_images)


# -----------------------------------------
# Train / Test Count
# -----------------------------------------

train_file = os.path.join(META_PATH, "train.txt")
test_file = os.path.join(META_PATH, "test.txt")


with open(train_file, "r") as file:
    train_images = file.readlines()


with open(test_file, "r") as file:
    test_images = file.readlines()


print("Training Images:", len(train_images))
print("Testing Images:", len(test_images))


# -----------------------------------------
# Dataset Summary
# -----------------------------------------

print("\nDataset Summary")
print("-" * 50)

print("Classes          :", len(classes))
print("Total Images     :", total_images)
print("Training Images  :", len(train_images))
print("Testing Images   :", len(test_images))


# -----------------------------------------
# Display First 10 Classes
# -----------------------------------------

print("\nFirst 10 Food Classes:")

for food_class in classes[:10]:
    print("-", food_class)


# -----------------------------------------
# Create Plot Folder
# -----------------------------------------

PLOT_PATH = "data/processed/plots"

os.makedirs(PLOT_PATH, exist_ok=True)


# -----------------------------------------
# Plot 1 - Images Per Class
# -----------------------------------------

plt.figure(figsize=(18, 6))

plt.bar(
    list(image_counts.keys()),
    list(image_counts.values())
)

plt.xlabel("Food Classes")
plt.ylabel("Number of Images")
plt.title("Number of Images Per Food Class")

plt.xticks(rotation=90)

plt.tight_layout()

plt.savefig(
    os.path.join(PLOT_PATH, "images_per_class.png")
)

plt.show()


# -----------------------------------------
# Plot 2 - Train vs Test
# -----------------------------------------

plt.figure(figsize=(7, 5))

labels = ["Training", "Testing"]
values = [len(train_images), len(test_images)]

plt.bar(labels, values)

plt.xlabel("Dataset Type")
plt.ylabel("Number of Images")
plt.title("Training vs Testing Images")

plt.tight_layout()

plt.savefig(
    os.path.join(PLOT_PATH, "train_test_distribution.png")
)

plt.show()


print("\nPlots saved successfully!")
print("Location:", PLOT_PATH)

# -----------------------------------------
# Plot 3 - Top 10 Food Classes
# -----------------------------------------

top_10 = sorted(
    image_counts.items(),
    key=lambda x: x[1],
    reverse=True
)[:10]

top_names = [item[0] for item in top_10]
top_counts = [item[1] for item in top_10]

plt.figure(figsize=(12, 6))

plt.bar(top_names, top_counts)

plt.xlabel("Food Classes")
plt.ylabel("Number of Images")
plt.title("Top 10 Food Classes by Image Count")

plt.xticks(rotation=45)

plt.tight_layout()

plt.savefig(
    os.path.join(PLOT_PATH, "top_10_classes.png")
)

plt.show()


# -----------------------------------------
# Plot 4 - Train vs Test Pie Chart
# -----------------------------------------

plt.figure(figsize=(7, 7))

plt.pie(
    [len(train_images), len(test_images)],
    labels=["Training", "Testing"],
    autopct="%1.1f%%"
)

plt.title("Food-101 Train-Test Distribution")

plt.tight_layout()

plt.savefig(
    os.path.join(PLOT_PATH, "train_test_pie.png")
)

plt.show()