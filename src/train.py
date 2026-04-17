"""
Model Training Module for Financial News Sentiment Analysis.

Trains and evaluates:
- Logistic Regression
- Multinomial Naive Bayes

Saves the best performing model for deployment.
"""

import os
import sys
import json
import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import cross_val_score, GridSearchCV
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
)
import warnings

warnings.filterwarnings("ignore")

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from src.preprocess import load_and_preprocess_data


def train_logistic_regression(X_train, y_train):
    """Train Logistic Regression with hyperparameter tuning."""
    print("\n" + "=" * 60)
    print("🔹 LOGISTIC REGRESSION")
    print("=" * 60)

    param_grid = {
        "C": [0.1, 1, 10],
        "penalty": ["l2"],
        "solver": ["lbfgs"],
        "max_iter": [1000],
    }

    grid_search = GridSearchCV(
        LogisticRegression(random_state=42),
        param_grid,
        cv=5,
        scoring="accuracy",
        n_jobs=-1,
        verbose=0,
    )

    grid_search.fit(X_train, y_train)

    best_model = grid_search.best_estimator_
    print(f"   Best parameters: {grid_search.best_params_}")
    print(f"   Best CV accuracy: {grid_search.best_score_:.4f}")

    # Cross-validation scores
    cv_scores = cross_val_score(best_model, X_train, y_train, cv=5, scoring="accuracy")
    print(f"   CV Accuracy: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

    return best_model


def train_naive_bayes(X_train, y_train):
    """Train Multinomial Naive Bayes with hyperparameter tuning."""
    print("\n" + "=" * 60)
    print("🔹 MULTINOMIAL NAIVE BAYES")
    print("=" * 60)

    param_grid = {
        "alpha": [0.01, 0.1, 0.5, 1.0, 2.0],
        "fit_prior": [True, False],
    }

    grid_search = GridSearchCV(
        MultinomialNB(),
        param_grid,
        cv=5,
        scoring="accuracy",
        n_jobs=-1,
        verbose=0,
    )

    grid_search.fit(X_train, y_train)

    best_model = grid_search.best_estimator_
    print(f"   Best parameters: {grid_search.best_params_}")
    print(f"   Best CV accuracy: {grid_search.best_score_:.4f}")

    cv_scores = cross_val_score(best_model, X_train, y_train, cv=5, scoring="accuracy")
    print(f"   CV Accuracy: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

    return best_model


def evaluate_model(model, X_test, y_test, model_name):
    """Evaluate model and return detailed metrics."""
    y_pred = model.predict(X_test)

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average="weighted")
    recall = recall_score(y_test, y_pred, average="weighted")
    f1 = f1_score(y_test, y_pred, average="weighted")
    conf_matrix = confusion_matrix(y_test, y_pred)
    class_report = classification_report(y_test, y_pred, output_dict=True)

    print(f"\n📈 {model_name} — Test Set Performance:")
    print(f"   Accuracy:  {accuracy:.4f}")
    print(f"   Precision: {precision:.4f}")
    print(f"   Recall:    {recall:.4f}")
    print(f"   F1-Score:  {f1:.4f}")
    print(f"\n   Classification Report:")
    print(classification_report(y_test, y_pred))
    print(f"   Confusion Matrix:")
    print(f"   {conf_matrix}")

    return {
        "model_name": model_name,
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "confusion_matrix": conf_matrix.tolist(),
        "classification_report": class_report,
    }


def save_model(model, model_name, metrics, models_dir):
    """Save trained model and its metrics."""
    model_path = os.path.join(models_dir, f"{model_name}.pkl")
    metrics_path = os.path.join(models_dir, f"{model_name}_metrics.json")

    joblib.dump(model, model_path)

    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"   💾 Model saved → {model_path}")
    print(f"   💾 Metrics saved → {metrics_path}")

    return model_path


def main():
    """Main training pipeline."""
    print("🚀 Financial News Sentiment Analysis — Model Training")
    print("=" * 60)

    # Paths
    base_dir = os.path.dirname(os.path.dirname(__file__))
    data_path = os.path.join(base_dir, "data", "financial_news.csv")
    models_dir = os.path.join(base_dir, "models")
    os.makedirs(models_dir, exist_ok=True)

    # Load and preprocess data
    X_train, X_test, y_train, y_test, vectorizer, df = load_and_preprocess_data(data_path)

    # Train models
    lr_model = train_logistic_regression(X_train, y_train)
    nb_model = train_naive_bayes(X_train, y_train)

    # Evaluate models
    lr_metrics = evaluate_model(lr_model, X_test, y_test, "Logistic Regression")
    nb_metrics = evaluate_model(nb_model, X_test, y_test, "Naive Bayes")

    # Save models
    print("\n" + "=" * 60)
    print("💾 Saving Models")
    print("=" * 60)
    save_model(lr_model, "logistic_regression", lr_metrics, models_dir)
    save_model(nb_model, "naive_bayes", nb_metrics, models_dir)

    # Determine best model
    best_metrics = max([lr_metrics, nb_metrics], key=lambda x: x["accuracy"])
    best_model = lr_model if lr_metrics["accuracy"] >= nb_metrics["accuracy"] else nb_model
    best_name = "logistic_regression" if lr_metrics["accuracy"] >= nb_metrics["accuracy"] else "naive_bayes"

    # Save best model reference
    best_model_path = os.path.join(models_dir, "best_model.pkl")
    joblib.dump(best_model, best_model_path)

    best_info = {
        "best_model": best_name,
        "accuracy": best_metrics["accuracy"],
        "all_results": {
            "logistic_regression": lr_metrics["accuracy"],
            "naive_bayes": nb_metrics["accuracy"],
        },
    }
    with open(os.path.join(models_dir, "best_model_info.json"), "w") as f:
        json.dump(best_info, f, indent=2)

    print(f"\n🏆 Best Model: {best_name} (Accuracy: {best_metrics['accuracy']:.4f})")
    print("\n✅ Training pipeline complete!")


if __name__ == "__main__":
    main()
