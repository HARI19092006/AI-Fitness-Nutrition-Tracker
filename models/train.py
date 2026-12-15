import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

import os
import json


DATASET_PATH = "data/raw/food-101/images"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32

MAX_CLASSES = 101

EPOCHS = 5


all_classes = sorted([
    folder
    for folder in os.listdir(DATASET_PATH)
    if os.path.isdir(
        os.path.join(DATASET_PATH, folder)
    )
])


selected_classes = all_classes[:MAX_CLASSES]


print("\nSelected classes:")

for food_class in selected_classes:
    print("-", food_class)


train_datagen = ImageDataGenerator(

    preprocessing_function=preprocess_input,

    validation_split=0.2,

    rotation_range=20,

    zoom_range=0.2,

    horizontal_flip=True
)


validation_datagen = ImageDataGenerator(

    preprocessing_function=preprocess_input,

    validation_split=0.2
)


train_generator = train_datagen.flow_from_directory(

    DATASET_PATH,

    target_size=IMAGE_SIZE,

    batch_size=BATCH_SIZE,

    classes=selected_classes,

    subset="training",

    class_mode="categorical",

    shuffle=True
)


validation_generator = validation_datagen.flow_from_directory(

    DATASET_PATH,

    target_size=IMAGE_SIZE,

    batch_size=BATCH_SIZE,

    classes=selected_classes,

    subset="validation",

    class_mode="categorical",

    shuffle=False
)


print("\nTraining images:", train_generator.samples)

print(
    "Validation images:",
    validation_generator.samples
)


print("\nLoading MobileNetV2...")


base_model = tf.keras.applications.MobileNetV2(

    weights="imagenet",

    include_top=False,

    input_shape=(224, 224, 3)
)


base_model.trainable = False


x = base_model.output


x = tf.keras.layers.GlobalAveragePooling2D()(x)


x = tf.keras.layers.Dense(

    256,

    activation="relu"
)(x)


x = tf.keras.layers.Dropout(0.5)(x)


output = tf.keras.layers.Dense(

    MAX_CLASSES,

    activation="softmax"
)(x)


training_model = tf.keras.Model(

    inputs=base_model.input,

    outputs=output
)


training_model.compile(

    optimizer="adam",

    loss="categorical_crossentropy",

    metrics=["accuracy"]
)


print("\n=========================================")

print("Training model created successfully!")

print("=========================================")

print(
    "Number of classes:",
    MAX_CLASSES
)

print(
    "Input image size:",
    IMAGE_SIZE
)

print(
    "Total parameters:",
    training_model.count_params()
)


print("\n=========================================")

print("Starting training...")

print("=========================================")


history = training_model.fit(

    train_generator,

    validation_data=validation_generator,

    epochs=EPOCHS
)


with open(
    "models/final_training_history.json",
    "w"
) as f:

    json.dump(
        history.history,
        f
    )


print(
    "\nFinal training history saved successfully!"
)


with open(
    "models/final_class_names.json",
    "w"
) as f:

    json.dump(
        selected_classes,
        f
    )


print(
    "Final class names saved successfully!"
)


training_model.save(

    "models/food_model_final.keras"
)


print("\n=========================================")

print("Final training completed successfully!")

print("=========================================")

print(
    "Model saved as:",
    "models/food_model_final.keras"
)

print(
    "History saved as:",
    "models/final_training_history.json"
)

print(
    "Classes saved as:",
    "models/final_class_names.json"
)
