
import tensorflow as tf
from pathlib import Path

from backend.cbam_layer import CBAMSpatialAttention

model_path = Path("models/proposed/ae_mobilenetv2.keras")

print("Model exists:", model_path.exists())

try:
    model = tf.keras.models.load_model(
        str(model_path),
        custom_objects={
            "CBAMSpatialAttention": CBAMSpatialAttention,
            "AE_MobileNetV2>CBAMSpatialAttention": CBAMSpatialAttention,
        },
        compile=False,
        safe_mode=True,
    )

    print("\nMODEL LOADED SUCCESSFULLY!")
    print("Input shape:", model.input_shape)
    print("Output shape:", model.output_shape)
    model.summary()

except Exception as error:
    print("\nMODEL LOADING ERROR:")
    print(type(error).__name__, error)
