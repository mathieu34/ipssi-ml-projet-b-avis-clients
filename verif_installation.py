import sys, pandas, sklearn, fastapi, streamlit

print(sys.version.split()[0], pandas.__version__, sklearn.__version__, fastapi.__version__, streamlit.__version__)
try:
    import tensorflow as tf; print("tensorflow", tf.__version__)
except ImportError:
    print("TensorFlow absent : repli MLPClassifier au Jour 3, ou Google Colab")