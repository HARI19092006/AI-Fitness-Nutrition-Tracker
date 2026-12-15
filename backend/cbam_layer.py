import tensorflow as tf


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
            use_bias=False,
        )

    def build(self, input_shape):
        self.conv.build(
            (
                input_shape[0],
                input_shape[1],
                input_shape[2],
                2,
            )
        )
        super().build(input_shape)

    def call(self, inputs):
        avg_pool = tf.reduce_mean(
            inputs,
            axis=-1,
            keepdims=True,
        )

        max_pool = tf.reduce_max(
            inputs,
            axis=-1,
            keepdims=True,
        )

        concat = tf.concat(
            [avg_pool, max_pool],
            axis=-1,
        )

        attention = self.conv(concat)

        return inputs * attention

    def get_config(self):
        config = super().get_config()
        return config
