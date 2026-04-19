import os
import tensorflow as tf
print('TF', tf.__version__)
print('plant exists', os.path.exists('plant_model.keras'))
print('clean exists', os.path.exists('clean_model.keras'))
for name in ['plant_model.keras','clean_model.keras']:
    try:
        tf.keras.models.load_model(name)
        print(name, 'loaded')
    except Exception as e:
        print(name, 'load error', repr(e))
