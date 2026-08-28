import tensorflow as tf
import numpy as np

# Load TFLite model
interpreter = tf.lite.Interpreter(
    model_path="model/sentiment_lstm_deployment.tflite"
)

interpreter.allocate_tensors()

input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

print("Input:")
print(input_details)

print("\nOutput:")
print(output_details)


# --------------------------------------------------
# Create test input
# --------------------------------------------------

input_shape = input_details[0]["shape"]

print("\nInput shape:", input_shape)

test_input = np.zeros(
    input_shape,
    dtype=input_details[0]["dtype"]
)


# --------------------------------------------------
# Prediction
# --------------------------------------------------

interpreter.set_tensor(
    input_details[0]["index"],
    test_input
)

interpreter.invoke()

output = interpreter.get_tensor(
    output_details[0]["index"]
)

print("\nPrediction:")
print(output)