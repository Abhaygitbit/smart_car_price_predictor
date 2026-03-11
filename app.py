# app.py
# Car Price Prediction - Flask Web Application
# Routes:
#   GET  /          → Serve the prediction form (index.html)
#   POST /predict   → Accept form data, run model, return predicted price
#   GET  /api/data  → Return dropdown data as JSON (used by frontend JS)

import os
import pickle
import numpy as np
from flask import Flask, render_template, request, jsonify

# App Setup
app = Flask(__name__)

# Load the trained model on startup
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")

print("[app.py] Loading model from model.pkl ...")
try:
    with open(MODEL_PATH, "rb") as f:
        model_data = pickle.load(f)

    MODEL           = model_data["model"]
    ENCODER_CLASSES = model_data["encoder_classes"]   # {col: [class1, ...]}
    FEATURE_COLS    = model_data["feature_cols"]
    CATEGORICAL_COLS = model_data["categorical_cols"]
    print("[app.py] ✓ Model loaded successfully!")
except FileNotFoundError:
    raise RuntimeError(
        "model.pkl not found! Run  python training_model.py  first."
    )


# Helper: encode a single value using stored LabelEncoder classes
def encode_value(col: str, value: str) -> int:
    """
    Convert a string category to its integer label.
    Returns -1 (unknown) if value not found — model handles gracefully.
    """
    classes = ENCODER_CLASSES.get(col, [])
    if value in classes:
        return classes.index(value)
    return 0   # fallback to 0 for unknown values


# Helper: build feature vector from form data
def build_features(form: dict) -> np.ndarray:
    """
    Converts raw form data into the feature array expected by the model.
    Returns numpy array of shape (1, n_features).
    """
    brand        = form.get("brand", "")
    model_name   = form.get("model", "")
    year         = int(form.get("year", 2015))
    fuel         = form.get("fuel", "")
    transmission = form.get("transmission", "")
    km_driven    = float(form.get("km_driven", 50000))
    owner        = form.get("owner", "")
    city         = form.get("city", "")

    car_age    = 2024 - year
    km_per_year = km_driven / (car_age + 1)

    # Encode categoricals
    brand_enc        = encode_value("brand",        brand)
    model_enc        = encode_value("model",        model_name)
    fuel_enc         = encode_value("fuel",         fuel)
    transmission_enc = encode_value("transmission", transmission)
    owner_enc        = encode_value("owner",        owner)
    city_enc         = encode_value("city",         city)

    # Feature order must match FEATURE_COLS from training
    features = [
        brand_enc, model_enc, year, fuel_enc, transmission_enc,
        km_driven, owner_enc, city_enc, car_age, km_per_year
    ]
    return np.array(features).reshape(1, -1)


# Route: Homepage
@app.route("/")
def home():
    """Render the main prediction form page."""
    return render_template(
        "index.html",
        brands        = ENCODER_CLASSES["brand"],
        models        = ENCODER_CLASSES["model"],
        fuels         = ENCODER_CLASSES["fuel"],
        transmissions = ENCODER_CLASSES["transmission"],
        owners        = ENCODER_CLASSES["owner"],
        cities        = ENCODER_CLASSES["city"],
        years         = list(range(2024, 2004, -1)),
    )


# Route: Prediction (AJAX POST from JavaScript)
@app.route("/predict", methods=["POST"])
def predict():
    """
    Accepts JSON or form POST, runs prediction, returns JSON with price.
    """
    try:
        # Support both JSON (fetch API) and form submission
        if request.is_json:
            form = request.get_json()
        else:
            form = request.form.to_dict()

        # Validate required fields
        required = ["brand", "model", "year", "fuel",
                    "transmission", "km_driven", "owner", "city"]
        missing = [f for f in required if not form.get(f)]
        if missing:
            return jsonify({
                "success": False,
                "error": f"Missing fields: {', '.join(missing)}"
            }), 400

        # Build features & predict
        features = build_features(form)
        log_price = MODEL.predict(features)[0]
        price     = np.expm1(log_price)   # reverse log-transform

        # Format price
        price_inr = round(float(price), 2)

        return jsonify({
            "success"   : True,
            "price"     : price_inr,
            "price_fmt" : f"₹{price_inr:,.0f}",
            "brand"     : form.get("brand"),
            "model"     : form.get("model"),
            "year"      : form.get("year"),
        })

    except ValueError as e:
        return jsonify({"success": False, "error": f"Invalid input: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# Route: API data (dropdown options for dynamic JS, optional)
@app.route("/api/data")
def api_data():
    """Returns all dropdown options as JSON."""
    return jsonify({
        "brands"       : ENCODER_CLASSES["brand"],
        "models"       : ENCODER_CLASSES["model"],
        "fuels"        : ENCODER_CLASSES["fuel"],
        "transmissions": ENCODER_CLASSES["transmission"],
        "owners"       : ENCODER_CLASSES["owner"],
        "cities"       : ENCODER_CLASSES["city"],
        "years"        : list(range(2024, 2004, -1)),
    })


# Run app
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    print(f"[app.py] Starting Flask server on http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=debug)
