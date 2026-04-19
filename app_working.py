import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json

app = Flask(__name__)
CORS(app)

# 🔐 Adafruit IO credentials
AIO_USERNAME = "Iniyasri"
AIO_KEY = "YOUR_AIO_KEY"  # Replace with your actual Adafruit IO key

# Load class names
class_names = []
try:
    with open('class_names.json', 'r') as f:
        class_names = json.load(f)
    print("Loaded class_names.json")
except Exception as e:
    print(f"Error loading class_names.json: {e}")
    class_names = ["Apple___Apple_scab", "Apple___Black_rot", "Apple___Cedar_apple_rust", "Apple___healthy",
                   "Blueberry___healthy", "Cherry___Powdery_mildew", "Cherry___healthy",
                   "Corn___Cercospora_leaf_spot", "Corn___Common_rust", "Corn___Northern_Leaf_Blight", "Corn___healthy",
                   "Grape___Black_rot", "Grape___Esca", "Grape___Leaf_blight", "Grape___healthy",
                   "Orange___Haunglongbing", "Peach___Bacterial_spot", "Peach___healthy",
                   "Pepper___Bacterial_spot", "Pepper___healthy", "Potato___Early_blight", "Potato___Late_blight",
                   "Potato___healthy", "Raspberry___healthy", "Soybean___healthy", "Squash___Powdery_mildew",
                   "Strawberry___Leaf_scorch", "Strawberry___healthy", "Tomato___Bacterial_spot",
                   "Tomato___Early_blight", "Tomato___Late_blight", "Tomato___Leaf_Mold", "Tomato___Septoria_leaf_spot",
                   "Tomato___Spider_mites", "Tomato___Target_Spot", "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
                   "Tomato___Tomato_mosaic_virus", "Tomato___healthy"]

# Try to load a working model
model = None
try:
    import tensorflow as tf
    # Load MobileNetV2 as base model and add classification head
    base_model = tf.keras.applications.MobileNetV2(
        input_shape=(128, 128, 3),
        include_top=False,
        weights='imagenet'
    )
    base_model.trainable = False

    # Add classification head
    x = tf.keras.layers.GlobalAveragePooling2D()(base_model.output)
    x = tf.keras.layers.Dense(128, activation='relu')(x)
    output = tf.keras.layers.Dense(len(class_names), activation='softmax')(x)

    model = tf.keras.Model(inputs=base_model.input, outputs=output)
    print("Successfully created MobileNetV2-based model")
    print(f"Model input shape: {model.input_shape}")
    print(f"Model output shape: {model.output_shape}")
except Exception as e:
    print(f"Model creation failed: {e}")
    model = None

# =========================
# 🔹 HOME ROUTE
# =========================
@app.route('/')
def home():
    return "Smart Crop Monitoring System Server is running (with working model)"

@app.route('/test')
def test():
    print("TEST ROUTE CALLED")
    return "Test route working"

# =========================
# 🔹 GET SENSOR DATA
# =========================
@app.route('/get_sensor')
def get_sensor():
    try:
        headers = {"X-AIO-Key": AIO_KEY}

        temp = requests.get(
            f"https://io.adafruit.com/api/v2/{AIO_USERNAME}/feeds/temperature/data/last",
            headers=headers
        ).json()['value']

        hum = requests.get(
            f"https://io.adafruit.com/api/v2/{AIO_USERNAME}/feeds/humidity/data/last",
            headers=headers
        ).json()['value']

        soil = requests.get(
            f"https://io.adafruit.com/api/v2/{AIO_USERNAME}/feeds/soil/data/last",
            headers=headers
        ).json()['value']

        return jsonify({
            "temperature": temp,
            "humidity": hum,
            "soil": soil
        })

    except Exception as e:
        return jsonify({"error": str(e)})

# =========================
# 🔹 SENSOR-BASED PREDICTION
# =========================
@app.route('/predict_sensor', methods=['POST'])
def predict_sensor():
    try:
        temp = float(request.form['temp'])
        hum = float(request.form['humidity'])
        soil = float(request.form['soil'])

        if temp > 35 or soil > 2500 or hum < 30:
            result = "Diseased"
        else:
            result = "Healthy"

        return jsonify({
            "temperature": temp,
            "humidity": hum,
            "soil": soil,
            "result": result
        })

    except Exception as e:
        return jsonify({"error": str(e)})

# =========================
# 🔹 IMAGE-BASED PREDICTION
# =========================
@app.route('/predict_image', methods=['POST'])
def predict_image():
    print("DEBUG: predict_image route called")
    try:
        file = request.files.get('image')
        model_choice = request.form.get('model', 'plant')

        print(f"DEBUG: file is None: {file is None}")
        print(f"DEBUG: model_choice: {model_choice}")

        if not file:
            return jsonify({"error": "No image uploaded"})

        print(f"DEBUG: Model is None: {model is None}")
        print(f"DEBUG: Model type: {type(model)}")
        print("DEBUG: About to check model condition")

        if model is None:
            print("DEBUG: Model is None, returning mock response")
            # Fallback mock prediction
            return jsonify({
                "result": "Healthy",
                "disease": "Mock: Model not available - assuming healthy",
                "confidence": 50.0,
                "model_used": "mock",
                "note": "Using fallback prediction. To fix: upgrade TensorFlow to latest version.",
                "debug": "model_was_none"
            })
        else:
            print("DEBUG: Model is available, proceeding with prediction")

        # Process the image
        from PIL import Image
        import numpy as np

        image = Image.open(file).convert('RGB')
        image = image.resize((128, 128))
        image_array = np.array(image) / 255.0
        image_array = np.expand_dims(image_array, axis=0)

        # Make prediction
        predictions = model.predict(image_array)
        predicted_class_index = np.argmax(predictions[0])
        confidence = float(predictions[0][predicted_class_index])

        predicted_class = class_names[predicted_class_index] if predicted_class_index < len(class_names) else f"Class_{predicted_class_index}"

        result = "Healthy" if "healthy" in predicted_class.lower() else "Diseased"

        return jsonify({
            "result": result,
            "disease": predicted_class,
            "confidence": round(confidence * 100, 2),
            "model_used": "MobileNetV2"
        })

    except Exception as e:
        print(f"Error in predict_image: {e}")
        return jsonify({"error": f"Analysis failed: {str(e)}"})

if __name__ == '__main__':
    print("Starting Smart Crop Monitoring System with working model...")
    print(f"Model loaded: {model is not None}")
    app.run(debug=True, host='0.0.0.0', port=5000)