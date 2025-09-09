#!/usr/bin/env python3
import os, json, secrets
import numpy as np
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.utils import secure_filename
import tensorflow as tf

UPLOAD_DIR = "uploads"
MODELS_DIR = "models"
DEFAULT_MODEL = os.path.join(MODELS_DIR, "iris_ann.h5")
CLASS_NAMES_PATH = os.path.join(MODELS_DIR, "class_names.json")

os.makedirs(UPLOAD_DIR, exist_ok=True)

# Ranges from the original Iris dataset
RANGES = {
    "sepal_length": (4.3, 7.9),
    "sepal_width":  (2.0, 4.4),
    "petal_length": (1.0, 6.9),
    "petal_width":  (0.1, 2.5)
}

# Fun facts and friendly phrases
SPECIES_FACTS = {
    "setosa": "Iris setosa is petite with bluish‑violet petals—one of the smallest in the iris family.",
    "versicolor": "Iris versicolor (blue flag) loves wetlands and shows a dreamy violet‑blue gradient.",
    "virginica": "Iris virginica grows taller with bold purple blooms, often found near marshes."
}
PHRASES = [
    "The result is **{label}**.",
    "You have a lovely **{label}** 🌸",
    "It looks like **{label}**—so elegant!",
    "Prediction: **{label}**. Dainty and refined.",
    "Our best guess: **{label}** ✨"
]

def load_class_names():
    default_names = ["setosa", "versicolor", "virginica"]
    try:
        with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default_names

def load_model(path: str):
    return tf.keras.models.load_model(path)

app = Flask(__name__)
app.secret_key = "iris-secret-key-" + secrets.token_hex(8)  # per run

def _session_last():
    return session.get("last_inputs", {})

def _model_path():
    p = session.get("model_path")
    if p and os.path.exists(p):
        return p
    return DEFAULT_MODEL

@app.route("/", methods=["GET"])
def index():
    class_names = load_class_names()
    last = _session_last()
    image_url = session.get("image_url")
    model_used = os.path.basename(_model_path()) if os.path.exists(_model_path()) else "None"
    return render_template("index.html",
                           ranges=RANGES,
                           class_names=class_names,
                           prediction=None,
                           last=last,
                           image_url=image_url,
                           model_used=model_used)

@app.route("/predict", methods=["POST"])
def predict():
    # helper
    def get_float(name):
        v = request.form.get(name, "").strip()
        return float(v) if v else None

    features = {
        "sepal_length": get_float("sepal_length"),
        "sepal_width":  get_float("sepal_width"),
        "petal_length": get_float("petal_length"),
        "petal_width":  get_float("petal_width"),
    }
    if any(v is None for v in features.values()):
        flash("Please fill all four numeric inputs.")
        return redirect(url_for("index"))

    # persist inputs
    session["last_inputs"] = features

    # handle illustrative flower image (optional, preview on the main page)
    img = request.files.get("flower_image")
    if img and img.filename:
        imgname = secure_filename(img.filename)
        imgpath = os.path.join(UPLOAD_DIR, imgname)
        img.save(imgpath)
        session["image_url"] = "/" + imgpath  # served by Flask dev server

    # model handling: use uploaded or keep previous or default
    file = request.files.get("model_file")
    if file and file.filename:
        filename = secure_filename(file.filename)
        model_path = os.path.join(UPLOAD_DIR, filename)
        file.save(model_path)
        session["model_path"] = model_path  # persist choice
    else:
        model_path = _model_path()

    if not os.path.exists(model_path):
        flash("No model found. Please upload a .h5 model or train one with train.py.")
        return redirect(url_for("index"))

    # predict
    model = load_model(model_path)
    x = np.array([[features["sepal_length"], features["sepal_width"],
                   features["petal_length"], features["petal_width"]]], dtype="float32")
    probs = model.predict(x, verbose=0)[0]
    idx = int(np.argmax(probs))
    class_names = load_class_names()
    label = class_names[idx] if idx < len(class_names) else str(idx)
    conf = float(probs[idx])

    # friendly copy & facts
    key = label.lower()
    fact = SPECIES_FACTS.get(key, "")
    import random
    phrase_tpl = random.choice(PHRASES)
    message = phrase_tpl.format(label=label)

    # derived features for fun
    petal_ratio = features["petal_length"] / max(features["petal_width"], 1e-6)
    sepal_ratio  = features["sepal_length"] / max(features["sepal_width"], 1e-6)
    petal_area_approx = features["petal_length"] * features["petal_width"]

    # info
    model_used = os.path.basename(model_path)
    image_url = session.get("image_url")

    return render_template(
        "index.html",
        ranges=RANGES,
        class_names=class_names,
        prediction={
            "label": label,
            "confidence": conf,
            "probs": probs.tolist(),
            "message": message,
            "fact": fact,
            "model_used": model_used,
            "derived": {
                "petal_ratio": petal_ratio,
                "sepal_ratio": sepal_ratio,
                "petal_area": petal_area_approx
            },
            "image_url": image_url
        },
        last=session.get("last_inputs", {}),
        image_url=image_url,
        model_used=model_used
    )
    
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
