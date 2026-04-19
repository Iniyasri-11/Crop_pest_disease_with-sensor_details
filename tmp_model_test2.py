import os
import tensorflow as tf
print('TF', tf.__version__)
for name in ['plant_model.keras', 'clean_model.keras']:
    print('TESTING', name)
    print('exists', os.path.exists(name))
    try:
        tf.keras.models.load_model(name)
        print(name, 'loaded')
    except Exception as e:
        print(name, 'load error', type(e).__name__, e)
