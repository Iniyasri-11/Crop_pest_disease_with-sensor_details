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
AIO_KEY = "YOUR_ADAFRUIT_IO_KEY"  # Replace with your actual Adafruit IO key

# Load class names
class_names = []
try:
    with open('class_names.json', 'r') as f:
        class_names = json.load(f)
    print("Loaded class_names.json")
except Exception as e:
    print(f"Error loading class_names.json: {e}")
    class_names = []

# Model loading with fallback
model = None
clean_model = None
models_loaded = False

def load_models():
    global model, clean_model, models_loaded
    if models_loaded:
        return True

    try:
        import tensorflow as tf
        import numpy as np
        from PIL import Image

        def load_model_safely(model_path):
            try:
                return tf.keras.models.load_model(model_path, compile=False)
            except Exception as e1:
                print(f"Loading {model_path} failed: {e1}")
                try:
                    return tf.keras.models.load_model(model_path, compile=False, safe_mode=False)
                except Exception as e2:
                    print(f"Safe mode loading failed: {e2}")
                    return None

        model = load_model_safely('plant_model.keras')
        clean_model = load_model_safely('clean_model.keras')

        if model or clean_model:
            models_loaded = True
            print("At least one model loaded successfully")
            return True
        else:
            print("No models could be loaded")
            return False

    except ImportError as e:
        print(f"TensorFlow import failed: {e}")
        return False
    except Exception as e:
        print(f"Model loading error: {e}")
        return False

# Try to load models on startup
load_models()

# =========================
# 🔹 HOME ROUTE
# =========================
@app.route('/')
def home():
    return "Smart Crop Monitoring System Server is running"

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
    try:
        file = request.files.get('image')
        model_choice = request.form.get('model', 'plant')

        if not file:
            return jsonify({"error": "No image uploaded"})

        # Try to load models if not loaded
        if not models_loaded:
            load_models()

        selected_model = model if model_choice == 'plant' and model else (clean_model if clean_model else None)

        if selected_model is None:
            # Fallback: Mock prediction for testing
            return jsonify({
                "result": "Healthy",  # Default to healthy for testing
                "disease": "Mock: Unable to load model - assuming healthy",
                "confidence": 50.0,
                "model_used": "mock",
                "note": "Models failed to load due to compatibility issues. Please check TensorFlow/Keras versions."
            })

        # Process the image
        from PIL import Image
        import numpy as np

        image = Image.open(file).convert('RGB')
        image = image.resize((128, 128))  # Model expects 128x128 input
        image_array = np.array(image) / 255.0  # Normalize
        image_array = np.expand_dims(image_array, axis=0)

        # Make prediction
        predictions = selected_model.predict(image_array)
        predicted_class_index = np.argmax(predictions[0])
        confidence = float(predictions[0][predicted_class_index])

        predicted_class = class_names[predicted_class_index] if class_names and predicted_class_index < len(class_names) else f"Class_{predicted_class_index}"

        result = "Healthy" if "healthy" in predicted_class.lower() else "Diseased"

        return jsonify({
            "result": result,
            "disease": predicted_class,
            "confidence": round(confidence * 100, 2),
            "model_used": model_choice
        })

    except Exception as e:
        print(f"Error in predict_image: {e}")
        return jsonify({"error": f"Analysis failed: {str(e)}"})

if __name__ == '__main__':
    print("Starting Smart Crop Monitoring System...")
    print(f"Models loaded: {models_loaded}")
    app.run(debug=True, host='0.0.0.0', port=5000)