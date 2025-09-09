#!/usr/bin/env python3
"""
Train an ANN on the Iris dataset and save a single self-contained .h5 model.
The model includes a Normalization layer so you DON'T need to upload a scaler.
Outputs:
  - models/iris_ann.h5
  - models/class_names.json
"""
import os, json
import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, models
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split

RANDOM_STATE = 42

def build_model(input_dim: int, num_classes: int) -> tf.keras.Model:
    norm = layers.Normalization(name="input_normalization")
    model = models.Sequential([
        norm,
        layers.Dense(16, activation='relu'),
        layers.Dropout(0.2),
        layers.Dense(16, activation='relu'),
        layers.Dense(num_classes, activation='softmax')
    ])
    model.compile(optimizer='adam',
                  loss='sparse_categorical_crossentropy',
                  metrics=['accuracy'])
    return model, norm

def main():
    iris = load_iris()
    X = iris.data.astype("float32")
    y = iris.target.astype("int64")
    class_names = iris.target_names.tolist()  # ['setosa', 'versicolor', 'virginica']

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    model, norm = build_model(input_dim=X.shape[1], num_classes=len(class_names))
    # Adapt normalization on training data
    norm.adapt(X_train)

    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_accuracy", patience=25, restore_best_weights=True
        )
    ]

    history = model.fit(
        X_train, y_train,
        validation_split=0.2,
        epochs=300,
        batch_size=16,
        callbacks=callbacks,
        verbose=1
    )

    test_loss, test_acc = model.evaluate(X_test, y_test, verbose=0)
    print(f"Test accuracy: {test_acc:.4f}")

    # Save artifacts
    out_dir = os.path.join("models")
    os.makedirs(out_dir, exist_ok=True)
    model_path = os.path.join(out_dir, "iris_ann.h5")
    model.save(model_path)
    with open(os.path.join(out_dir, "class_names.json"), "w", encoding="utf-8") as f:
        json.dump(class_names, f, ensure_ascii=False, indent=2)

    # quick sanity prediction
    probs = model.predict(X_test[:3])
    preds = probs.argmax(axis=1)
    print("Sample preds:", [class_names[i] for i in preds])

if __name__ == "__main__":
    main()
