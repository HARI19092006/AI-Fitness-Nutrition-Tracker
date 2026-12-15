import os
import json
import tensorflow as tf

from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import (
    ModelCheckpoint,
    EarlyStopping,
    ReduceLROnPlateau
)


DATASET_PATH = "data/raw/food-101/images"
MODEL_PATH = "models/food_model_final.keras"
OUTPUT_PATH = "models/food_model_finetuned.keras"
CLASS_NAMES_PATH = "models/final_class_names.json"
HISTORY_PATH = "models/fine_tuning_history.json"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 10
FINE_TUNE_LAYERS = 30
SEED = 42

os.makedirs("models", exist_ok=True)


print("\nLoading existing model...")

model = tf.keras.models.load_model(
    MODEL_PATH,
    compile=False
)

print("Model loaded successfully!")
model.summary()


def find_backbone(layer, path=None):
    if path is None:
        path = []

    current_path = path + [layer]

    if isinstance(layer, tf.keras.Model):
        if any(
            sublayer.name == "out_relu"
            for sublayer in layer.layers
        ):
            return layer, current_path

        for sublayer in layer.layers:
            result = find_backbone(sublayer, current_path)

            if result is not None:
                return result

    return None


result = find_backbone(model)

if result is None:
    raise ValueError(
        "Could not find a nested MobileNetV2 backbone "
        "containing the 'out_relu' layer. "
        "Inspect model.summary() before changing the model."
    )

backbone, backbone_path = result

print("\nBackbone found:", backbone.name)
print("Backbone layers:", len(backbone.layers))


def freeze_recursively(layer):
    layer.trainable = False

    if isinstance(layer, tf.keras.Model):
        for child in layer.layers:
            freeze_recursively(child)


freeze_recursively(model)

for layer in backbone_path:
    layer.trainable = True

backbone.trainable = True

for layer in backbone.layers:
    layer.trainable = False

for layer in backbone.layers[-FINE_TUNE_LAYERS:]:
    if not isinstance(
        layer,
        tf.keras.layers.BatchNormalization
    ):
        layer.trainable = True

for layer in model.layers:
    if layer not in backbone_path:
        layer.trainable = True

backbone.trainable = True

for layer in backbone.layers:
    layer.trainable = False

for layer in backbone.layers[-FINE_TUNE_LAYERS:]:
    if not isinstance(
        layer,
        tf.keras.layers.BatchNormalization
    ):
        layer.trainable = True

print("\nFine-tuning the last", FINE_TUNE_LAYERS,
      "backbone layers.")

print(
    "Trainable parameters:",
    sum(
        tf.keras.backend.count_params(w)
        for w in model.trainable_weights
    )
)


train_datagen = ImageDataGenerator(
    rescale=1.0 / 255,
    validation_split=0.2,
    rotation_range=15,
    width_shift_range=0.1,
    height_shift_range=0.1,
    zoom_range=0.15,
    horizontal_flip=True
)

validation_datagen = ImageDataGenerator(
    rescale=1.0 / 255,
    validation_split=0.2
)

with open(CLASS_NAMES_PATH, "r") as f:
    class_names = json.load(f)

train_generator = train_datagen.flow_from_directory(
    DATASET_PATH,
    target_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    classes=class_names,
    subset="training",
    class_mode="categorical",
    shuffle=True,
    seed=SEED
)

validation_generator = validation_datagen.flow_from_directory(
    DATASET_PATH,
    target_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    classes=class_names,
    subset="validation",
    class_mode="categorical",
    shuffle=False,
    seed=SEED
)

if train_generator.class_indices != validation_generator.class_indices:
    raise ValueError("Training and validation class order differs.")

if train_generator.num_classes != model.output_shape[-1]:
    raise ValueError(
        "Class count does not match model output. "
        f"Dataset: {train_generator.num_classes}, "
        f"Model: {model.output_shape[-1]}"
    )

print("\nTraining images:", train_generator.samples)
print("Validation images:", validation_generator.samples)
print("Number of classes:", train_generator.num_classes)


model.compile(
    optimizer=tf.keras.optimizers.Adam(
        learning_rate=1e-5
    ),
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)


callbacks = [
    ModelCheckpoint(
        OUTPUT_PATH,
        monitor="val_accuracy",
        save_best_only=True,
        mode="max",
        verbose=1
    ),

    ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.2,
        patience=2,
        min_lr=1e-7,
        verbose=1
    ),

    EarlyStopping(
        monitor="val_loss",
        patience=4,
        restore_best_weights=True,
        verbose=1
    )
]


print("\nStarting fine-tuning...")

history = model.fit(
    train_generator,
    validation_data=validation_generator,
    epochs=EPOCHS,
    callbacks=callbacks
)


with open(HISTORY_PATH, "w") as f:
    json.dump(history.history, f, indent=4)

print("\nFine-tuning completed!")
print("Best checkpoint:", OUTPUT_PATH)
print("Training history:", HISTORY_PATH)


best_val_accuracy = max(history.history["val_accuracy"])

print(
    f"Best validation accuracy: "
    f"{best_val_accuracy * 100:.2f}%"
)
