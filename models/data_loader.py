import random
from pathlib import Path


DATASET_PATH = Path("data/raw/food-101/images")

TRAIN_RATIO = 0.80
VALIDATION_RATIO = 0.10
TEST_RATIO = 0.10

RANDOM_SEED = 42


def get_food_classes():
    classes = []

    for folder in DATASET_PATH.iterdir():
        if folder.is_dir():
            classes.append(folder.name)

    classes.sort()

    return classes


def get_all_images():
    image_paths = []
    labels = []

    classes = get_food_classes()

    for food_class in classes:
        class_folder = DATASET_PATH / food_class

        for image in class_folder.glob("*.jpg"):
            image_paths.append(str(image))
            labels.append(food_class)

    return image_paths, labels


def split_dataset(image_paths, labels):
    combined = list(zip(image_paths, labels))

    random.seed(RANDOM_SEED)
    random.shuffle(combined)

    total = len(combined)

    train_end = int(total * TRAIN_RATIO)
    validation_end = int(
        total * (TRAIN_RATIO + VALIDATION_RATIO)
    )

    train_data = combined[:train_end]
    validation_data = combined[train_end:validation_end]
    test_data = combined[validation_end:]

    train_paths = [item[0] for item in train_data]
    train_labels = [item[1] for item in train_data]

    validation_paths = [item[0] for item in validation_data]
    validation_labels = [item[1] for item in validation_data]

    test_paths = [item[0] for item in test_data]
    test_labels = [item[1] for item in test_data]

    return (
        train_paths,
        train_labels,
        validation_paths,
        validation_labels,
        test_paths,
        test_labels
    )


if __name__ == "__main__":
    print("Loading Food-101 dataset...")

    classes = get_food_classes()

    print("Number of classes:", len(classes))

    image_paths, labels = get_all_images()

    print("Total images:", len(image_paths))

    (
        train_paths,
        train_labels,
        validation_paths,
        validation_labels,
        test_paths,
        test_labels
    ) = split_dataset(image_paths, labels)

    print("\nDataset Split Results")
    print("---------------------")
    print(
        f"Training images:   {len(train_paths)} "
        f"({len(train_paths) / len(image_paths) * 100:.2f}%)"
    )
    print(
        f"Validation images: {len(validation_paths)} "
        f"({len(validation_paths) / len(image_paths) * 100:.2f}%)"
    )
    print(
        f"Testing images:    {len(test_paths)} "
        f"({len(test_paths) / len(image_paths) * 100:.2f}%)"
    )

    print("\nFirst 10 classes:")

    for food_class in classes[:10]:
        print("-", food_class)

    print("\nDataset splitting completed successfully!")