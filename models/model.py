import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import GlobalAveragePooling2D, Dense, Dropout
from tensorflow.keras.models import Model


IMAGE_SIZE = (224, 224)
NUM_CLASSES = 101



base_model = MobileNetV2(
    weights="imagenet",
    include_top=False,
    input_shape=(224, 224, 3)
)


base_model.trainable = False



x = base_model.output

x = GlobalAveragePooling2D()(x)

x = Dense(256, activation="relu")(x)

x = Dropout(0.5)(x)

output = Dense(NUM_CLASSES, activation="softmax")(x)



model = Model(
    inputs=base_model.input,
    outputs=output
)



model.compile(
    optimizer="adam",
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)



print("MobileNetV2 model created successfully!")

print("Number of classes:", NUM_CLASSES)

print("Input image size:", IMAGE_SIZE)

print("Model parameters:", model.count_params())

model.summary()