"""Training and evaluation pipeline for CropGuard Plant Disease Detection."""

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

from ml_pipeline.datasets.disease_taxonomy import DISEASE_CLASSES, SUPPORTED_CROPS
from ml_pipeline.datasets.generators import generate_disease_feature_dataset

DEFAULT_ARTIFACTS_DIR = Path(__file__).resolve().parent.parent / "artifacts"


def train_disease_model(artifacts_dir: Path | None = None, version: str = "1.0.0") -> dict:
    """Train RandomForest disease classifier, evaluate metrics, and persist artifact + metadata."""
    out_dir = Path(artifacts_dir or DEFAULT_ARTIFACTS_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)

    X, y = generate_disease_feature_dataset(samples_per_class=90, seed=42)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    clf = RandomForestClassifier(
        n_estimators=160,
        max_depth=16,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    )
    clf.fit(X_train, y_train)
    preds = clf.predict(X_test)

    metrics = {
        "accuracy": round(float(accuracy_score(y_test, preds)), 4),
        "macro_f1": round(float(f1_score(y_test, preds, average="macro")), 4),
        "macro_precision": round(float(precision_score(y_test, preds, average="macro")), 4),
        "macro_recall": round(float(recall_score(y_test, preds, average="macro")), 4),
        "train_samples": int(len(X_train)),
        "test_samples": int(len(X_test)),
        "num_classes": len(DISEASE_CLASSES),
    }

    model_path = out_dir / "disease_classifier.joblib"
    joblib.dump(clf, model_path)

    metadata = {
        "model_name": "CropGuard-LeafRF-v1",
        "model_version": version,
        "architecture": "RandomForestClassifier (24-D Color/HSV/Lesion/Texture + Crop Context)",
        "training_dataset": "PlantVillage-Aligned CropGuard Feature Benchmark (10 crops, 26 classes)",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "supported_crops": SUPPORTED_CROPS,
        "classes": [c["label"] for c in DISEASE_CLASSES],
        "metrics": metrics,
        "known_limitations": (
            "Evaluated on controlled color/lesion feature distributions; real-world field lighting, "
            "occlusions, or novel pathogens may reduce confidence. Low-confidence predictions are flagged "
            "as Uncertain and require agricultural expert review."
        ),
    }
    (out_dir / "disease_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata
