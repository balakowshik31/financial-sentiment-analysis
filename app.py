"""
Flask Web Application for Financial News Sentiment Analysis.

Provides a beautiful web interface for:
- Analyzing sentiment of financial news text
- Viewing model performance metrics
- Visualizing results
"""

import os
import json
import joblib
from flask import Flask, render_template, request, jsonify
from src.preprocess import preprocess_pipeline

app = Flask(__name__)

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")

# Load model and vectorizer at startup
model = None
vectorizer = None
model_info = None
lr_metrics = None
nb_metrics = None


def load_models():
    """Load the trained model and vectorizer."""
    global model, vectorizer, model_info, lr_metrics, nb_metrics

    try:
        model = joblib.load(os.path.join(MODELS_DIR, "best_model.pkl"))
        vectorizer = joblib.load(os.path.join(MODELS_DIR, "tfidf_vectorizer.pkl"))

        with open(os.path.join(MODELS_DIR, "best_model_info.json"), "r") as f:
            model_info = json.load(f)

        # Load individual metrics
        lr_metrics_path = os.path.join(MODELS_DIR, "logistic_regression_metrics.json")
        nb_metrics_path = os.path.join(MODELS_DIR, "naive_bayes_metrics.json")

        if os.path.exists(lr_metrics_path):
            with open(lr_metrics_path, "r") as f:
                lr_metrics = json.load(f)

        if os.path.exists(nb_metrics_path):
            with open(nb_metrics_path, "r") as f:
                nb_metrics = json.load(f)

        print("✅ Models loaded successfully!")
    except FileNotFoundError as e:
        print(f"⚠️ Model files not found: {e}")
        print("   Run 'python src/train.py' first to train models.")


@app.route("/")
def index():
    """Render the main page."""
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    """Analyze sentiment of input text."""
    if model is None or vectorizer is None:
        return jsonify({"error": "Models not loaded. Please train models first."}), 500

    data = request.get_json()
    text = data.get("text", "").strip()

    if not text:
        return jsonify({"error": "Please provide text to analyze."}), 400

    # Preprocess the text
    processed_text = preprocess_pipeline(text)

    # Vectorize
    text_vector = vectorizer.transform([processed_text])

    # Predict
    prediction = model.predict(text_vector)[0]

    # Get prediction probabilities if available
    probabilities = {}
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(text_vector)[0]
        classes = model.classes_
        probabilities = {
            str(cls): round(float(prob) * 100, 2)
            for cls, prob in zip(classes, proba)
        }

    return jsonify({
        "sentiment": prediction,
        "confidence": probabilities,
        "processed_text": processed_text,
        "original_text": text,
    })


@app.route("/metrics")
def metrics():
    """Return model performance metrics."""
    if lr_metrics is None and nb_metrics is None:
        return jsonify({"error": "Metrics not available."}), 404

    return jsonify({
        "model_info": model_info,
        "logistic_regression": lr_metrics,
        "naive_bayes": nb_metrics,
    })


@app.route("/batch_analyze", methods=["POST"])
def batch_analyze():
    """Analyze sentiment of multiple texts."""
    if model is None or vectorizer is None:
        return jsonify({"error": "Models not loaded."}), 500

    data = request.get_json()
    texts = data.get("texts", [])

    if not texts:
        return jsonify({"error": "Please provide texts to analyze."}), 400

    results = []
    for text in texts[:50]:  # Limit to 50 texts
        processed = preprocess_pipeline(text)
        vector = vectorizer.transform([processed])
        prediction = model.predict(vector)[0]

        proba = {}
        if hasattr(model, "predict_proba"):
            p = model.predict_proba(vector)[0]
            proba = {str(c): round(float(v) * 100, 2) for c, v in zip(model.classes_, p)}

        results.append({
            "text": text,
            "sentiment": prediction,
            "confidence": proba,
        })

    return jsonify({"results": results})


if __name__ == "__main__":
    load_models()
    app.run(debug=True, port=5000)
