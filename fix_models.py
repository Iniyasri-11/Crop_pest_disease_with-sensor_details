import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

# Script to fix Keras model compatibility issues
def fix_model_compatibility():
    """
    This script helps fix Keras model loading compatibility issues.
    Run this to diagnose and potentially fix model loading problems.
    """
    print("=== Keras Model Compatibility Fix ===")

    try:
        import tensorflow as tf
        print(f"TensorFlow version: {tf.__version__}")
        try:
            print(f"Keras version: {tf.keras.__version__}")
        except AttributeError:
            print("Keras version: Integrated with TensorFlow")
    except ImportError as e:
        print(f"TensorFlow import failed: {e}")
        print("Please install TensorFlow: pip install tensorflow")
        return

    # Try loading models with different methods
    model_paths = ['plant_model.keras', 'clean_model.keras']

    for model_path in model_paths:
        if not os.path.exists(model_path):
            print(f"Model file {model_path} not found")
            continue

        print(f"\nTesting {model_path}:")

        # Method 1: Standard loading
        try:
            model = tf.keras.models.load_model(model_path)
            print(f"  ✓ Standard loading: SUCCESS")
            print(f"    Input shape: {model.input_shape}")
            print(f"    Output shape: {model.output_shape}")
            model.save(f"{model_path}_fixed.keras")
            print(f"    Saved fixed version as {model_path}_fixed.keras")
            continue
        except Exception as e:
            print(f"  ✗ Standard loading failed: {str(e)[:100]}...")

        # Method 2: Load without compilation
        try:
            model = tf.keras.models.load_model(model_path, compile=False)
            print(f"  ✓ Compile=False loading: SUCCESS")
            print(f"    Input shape: {model.input_shape}")
            print(f"    Output shape: {model.output_shape}")
            model.save(f"{model_path}_fixed.keras")
            print(f"    Saved fixed version as {model_path}_fixed.keras")
            continue
        except Exception as e:
            print(f"  ✗ Compile=False loading failed: {str(e)[:100]}...")

        # Method 3: Safe mode
        try:
            model = tf.keras.models.load_model(model_path, compile=False, safe_mode=False)
            print(f"  ✓ Safe mode loading: SUCCESS")
            print(f"    Input shape: {model.input_shape}")
            print(f"    Output shape: {model.output_shape}")
            model.save(f"{model_path}_fixed.keras")
            print(f"    Saved fixed version as {model_path}_fixed.keras")
            continue
        except Exception as e:
            print(f"  ✗ Safe mode loading failed: {str(e)[:100]}...")

        print(f"  ❌ All loading methods failed for {model_path}")
        print("  Recommendation: Retrain the model with current TensorFlow version")

if __name__ == "__main__":
    fix_model_compatibility()