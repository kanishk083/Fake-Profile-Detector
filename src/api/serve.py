"""
src/api/serve.py
----------------
Simple Flask app for the bot detector prototype.
Serves the prediction API and the frontend HTML page.

Run:
    python src/api/serve.py
"""

from __future__ import annotations

import sys
import os
from pathlib import Path

# Allow imports from src/
sys.path.insert(0, str(Path(__file__).parent.parent))

import pickle
import numpy as np
from flask import Flask, request, jsonify, send_from_directory
from features.extractor import FEATURE_COLS

# ── Setup ─────────────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).parent.parent.parent
MODEL_PATH = PROJECT_ROOT / "models" / "bot_model.pkl"
FRONTEND_DIR = PROJECT_ROOT / "src" / "frontend"

app = Flask(__name__, static_folder=str(FRONTEND_DIR))

# Load model once at startup
print(f"[api] Loading model from {MODEL_PATH} ...")
with open(MODEL_PATH, "rb") as f:
    model_data = pickle.load(f)
scaler = model_data["scaler"]
clf = model_data["clf"]
print(f"[api] Model loaded. Features: {len(FEATURE_COLS)}")


# ── API Endpoints ─────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory(str(FRONTEND_DIR), "index.html")


@app.route("/<path:filename>")
def serve_static(filename):
    return send_from_directory(str(FRONTEND_DIR), filename)


@app.route("/api/predict", methods=["POST"])
def predict():
    """Accept a feature dict, return bot probability and verdict."""
    try:
        data = request.get_json(force=True)
        features = data.get("features", data)

        # Build feature vector in the correct order
        vector = []
        for col in FEATURE_COLS:
            val = features.get(col, 0.0)
            vector.append(float(val))

        X = np.array([vector], dtype=np.float32)
        X_scaled = scaler.transform(X)
        prob = float(clf.predict_proba(X_scaled)[0][1])
        pred = int(clf.predict(X_scaled)[0])

        # Verdict
        if prob >= 0.75:
            verdict = "BOT"
            risk = "HIGH"
        elif prob >= 0.45:
            verdict = "SUSPICIOUS"
            risk = "MEDIUM"
        else:
            verdict = "HUMAN"
            risk = "LOW"

        return jsonify({
            "success": True,
            "bot_probability": round(prob, 4),
            "prediction": pred,
            "verdict": verdict,
            "risk_tier": risk,
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@app.route("/api/features", methods=["GET"])
def get_features():
    """Return the list of expected feature columns."""
    return jsonify({"features": FEATURE_COLS})


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model_loaded": clf is not None})


# ── Run ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print(f"[api] Frontend dir: {FRONTEND_DIR}")
    print(f"[api] Starting server at http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
