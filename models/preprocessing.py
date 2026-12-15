import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator


IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32


train_datagen = ImageDataGenerator(
    rescale=1.0 / 255,
    rotation_range=20,
    width_shift_range=0.1,
    height_shift_range=0.1,
    zoom_range=0.2,
    horizontal_flip=True
)


validation_datagen = ImageDataGenerator(
    rescale=1.0 / 255
)


print("Image preprocessing configuration loaded successfully.")

print("Image Size:", IMAGE_SIZE)
print("Batch Size:", BATCH_SIZE)
print("Normalization: Pixel values scaled to 0-1")
print("Data Augmentation: Enabled for training data")