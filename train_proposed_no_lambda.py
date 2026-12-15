import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

import os
import json


# ============================================================
# Configuration
# ============================================================

DATASET_PATH = "data/raw/food-101/images"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32

MAX_CLASSES = 101

INITIAL_EPOCHS = 5
FINE_TUNE_EPOCHS = 5

FINE_TUNE_LAYERS = 30

MODEL_DIR = "models/proposed"

os.makedirs(MODEL_DIR, exist_ok=True)


# ============================================================
# Get Food Classes
# ============================================================

all_classes = sorted([
    folder
    for folder in os.listdir(DATASET_PATH)
    if os.path.isdir(os.path.join(DATASET_PATH, folder))
])

selected_classes = all_classes[:MAX_CLASSES]

print("\n=========================================")
print("AE-MobileNetV2 Proposed Model")
print("Serialization-safe CBAM (NO Lambda)")
print("=========================================")
print("\nNumber of classes:", len(selected_classes))


# ============================================================
# Data Generators
# ============================================================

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
print("Validation images:", validation_generator.samples)


# ============================================================
# Serialization-safe CBAM Spatial Attention
# ============================================================

@tf.keras.utils.register_keras_serializable(
    package="AE_MobileNetV2"
)
class CBAMSpatialAttention(tf.keras.layers.Layer):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.conv = tf.keras.layers.Conv2D(
            filters=1,
            kernel_size=7,
            strides=1,
            padding="same",
            activation="sigmoid",
            kernel_initializer="he_normal",
            use_bias=False
        )

    def call(self, inputs):

        avg_pool = tf.reduce_mean(
            inputs,
            axis=-1,
            keepdims=True
        )

        max_pool = tf.reduce_max(
            inputs,
            axis=-1,
            keepdims=True
        )

        concat = tf.concat(
            [avg_pool, max_pool],
            axis=-1
        )

        attention = self.conv(concat)

        return inputs * attention

    def get_config(self):
        return super().get_config()


# ============================================================
# CBAM Channel Attention
# ============================================================

def channel_attention(input_feature, ratio=8):

    channel = int(input_feature.shape[-1])

    shared_dense_1 = tf.keras.layers.Dense(
        channel // ratio,
        activation="relu",
        kernel_initializer="he_normal",
        use_bias=True
    )

    shared_dense_2 = tf.keras.layers.Dense(
        channel,
        kernel_initializer="he_normal",
        use_bias=True
    )

    avg_pool = tf.keras.layers.GlobalAveragePooling2D(
        keepdims=True
    )(input_feature)

    avg_pool = shared_dense_1(avg_pool)
    avg_pool = shared_dense_2(avg_pool)

    max_pool = tf.keras.layers.GlobalMaxPooling2D(
        keepdims=True
    )(input_feature)

    max_pool = shared_dense_1(max_pool)
    max_pool = shared_dense_2(max_pool)

    attention = tf.keras.layers.Add()(
        [avg_pool, max_pool]
    )

    attention = tf.keras.layers.Activation(
        "sigmoid"
    )(attention)

    return tf.keras.layers.Multiply()(
        [input_feature, attention]
    )


# ============================================================
# CBAM Module
# ============================================================

def cbam_block(input_feature):

    x = channel_attention(input_feature)

    x = CBAMSpatialAttention(
        name="cbam_spatial_attention"
    )(x)

    return x


# ============================================================
# Create MobileNetV2 Backbone
# ============================================================

print("\nLoading MobileNetV2...")

base_model = tf.keras.applications.MobileNetV2(
    weights="imagenet",
    include_top=False,
    input_shape=(224, 224, 3)
)

base_model.trainable = False


# ============================================================
# Proposed Model
# ============================================================

inputs = tf.keras.Input(
    shape=(224, 224, 3)
)

features = base_model(inputs)

print(
    "\nMobileNetV2 output shape:",
    features.shape
)

attention_features = cbam_block(features)

x = tf.keras.layers.GlobalAveragePooling2D()(
    attention_features
)

x = tf.keras.layers.Dense(
    256,
    activation="relu"
)(x)

x = tf.keras.layers.Dropout(0.5)(x)

outputs = tf.keras.layers.Dense(
    MAX_CLASSES,
    activation="softmax"
)(x)

proposed_model = tf.keras.Model(
    inputs=inputs,
    outputs=outputs,
    name="AE_MobileNetV2"
)


# ============================================================
# Compile - Initial Training
# ============================================================

proposed_model.compile(
    optimizer=tf.keras.optimizers.Adam(
        learning_rate=0.001
    ),
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)


# ============================================================
# Model Information
# ============================================================

print("\n=========================================")
print("AE-MobileNetV2 created successfully!")
print("=========================================")

print(
    "Total parameters:",
    proposed_model.count_params()
)

print(
    "Trainable parameters:",
    sum(
        tf.keras.backend.count_params(w)
        for w in proposed_model.trainable_weights
    )
)


# ============================================================
# Stage 1
# ============================================================

print("\n=========================================")
print("STAGE 1 TRAINING")
print("MobileNetV2 frozen")
print("=========================================")

history_stage1 = proposed_model.fit(
    train_generator,
    validation_data=validation_generator,
    epochs=INITIAL_EPOCHS
)


# ============================================================
# Stage 2 - Fine-Tuning Last 30 Layers
# ============================================================

print("\n=========================================")
print("STAGE 2 - FINE-TUNING")
print("Unfreezing last 30 MobileNetV2 layers")
print("=========================================")

base_model.trainable = True

for layer in base_model.layers:
    layer.trainable = False

for layer in base_model.layers[-FINE_TUNE_LAYERS:]:
    layer.trainable = True

for layer in base_model.layers:
    if isinstance(layer, tf.keras.layers.BatchNormalization):
        layer.trainable = False


# ============================================================
# Recompile
# ============================================================

proposed_model.compile(
    optimizer=tf.keras.optimizers.Adam(
        learning_rate=1e-5
    ),
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)

print(
    "\nTrainable MobileNetV2 layers:",
    sum(
        layer.trainable
        for layer in base_model.layers
    )
)


# ============================================================
# Fine-Tune
# ============================================================

history_stage2 = proposed_model.fit(
    train_generator,
    validation_data=validation_generator,
    epochs=FINE_TUNE_EPOCHS
)


# ============================================================
# Combine History
# ============================================================

history = {}

for key in history_stage1.history:
    history[key] = (
        history_stage1.history[key]
        +
        history_stage2.history[key]
    )


# ============================================================
# Save History
# ============================================================

history_path = os.path.join(
    MODEL_DIR,
    "ae_training_history.json"
)

with open(history_path, "w") as f:
    json.dump(history, f)

print(
    "\nTraining history saved:",
    history_path
)


# ============================================================
# Save Class Names
# ============================================================

class_path = os.path.join(
    MODEL_DIR,
    "ae_class_names.json"
)

with open(class_path, "w") as f:
    json.dump(selected_classes, f)

print(
    "Class names saved:",
    class_path
)



model_path = os.path.join(
    MODEL_DIR,
    "ae_mobilenetv2.keras"
)

proposed_model.save(model_path)

print("\n=========================================")
print("PROPOSED MODEL TRAINING COMPLETED")
print("NO LAMBDA MODEL SAVED")
print("=========================================")

print("Model:", model_path)
print("History:", history_path)
print("Classes:", class_path)
