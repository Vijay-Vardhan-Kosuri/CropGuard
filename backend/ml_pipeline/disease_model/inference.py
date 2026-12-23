"""Inference service for CropGuard Plant Disease Detection."""

import json
from pathlib import Path

import joblib
import numpy as np
from django.conf import settings

from ml_pipeline.datasets.disease_taxonomy import DISEASE_CLASS_MAP, SUPPORTED_CROPS
from ml_pipeline.preprocessing.image_processor import (
    assess_plant_relevance,
    extract_image_features,
    preprocess_image,
)


def _artifacts_dir() -> Path:
    return Path(
        getattr(settings, "ML_ARTIFACTS_DIR", Path(__file__).resolve().parent.parent / "artifacts")
    )


def get_disease_model_metadata() -> dict | None:
    meta_path = _artifacts_dir() / "disease_metadata.json"
    if not meta_path.exists():
        return None
    return json.loads(meta_path.read_text(encoding="utf-8"))


def predict_disease(
    image_bytes: bytes,
    crop_name: str | None = None,
    confidence_threshold: float | None = None,
) -> dict:
    """
    Run real ML inference on uploaded crop image bytes.
    Never fabricates predictions if model artifact is missing or image is invalid/irrelevant.
    """
    art_dir = _artifacts_dir()
    model_path = art_dir / "disease_classifier.joblib"
    if not model_path.exists():
        return {
            "status": "model_unavailable",
            "error": "Disease classification model artifact is not loaded. Run ML training pipeline first.",
            "model_version": None,
        }

    metadata = get_disease_model_metadata() or {}
    threshold = (
        confidence_threshold
        if confidence_threshold is not None
        else float(getattr(settings, "ML_CONFIDENCE_THRESHOLD", 0.55))
    )

    arr = preprocess_image(image_bytes)
    is_plant, relevance_msg, relevance_meta = assess_plant_relevance(arr)
    if not is_plant:
        return {
            "status": "unsupported_image",
            "predicted_label": "Unsupported / Non-Plant Image",
            "crop": crop_name or "Unknown",
            "disease_name": "Unsupported Image",
            "is_healthy": False,
            "is_uncertain": True,
            "confidence": 0.0,
            "severity": "unknown",
            "message": relevance_msg,
            "diagnostics": relevance_meta,
            "model_name": metadata.get("model_name", "CropGuard-LeafRF-v1"),
            "model_version": metadata.get("model_version", "1.0.0"),
        }

    features, diagnostics = extract_image_features(arr)
    crop_idx = float(SUPPORTED_CROPS.index(crop_name)) if crop_name in SUPPORTED_CROPS else 0.0
    x = np.append(features, crop_idx).reshape(1, -1)

    clf = joblib.load(model_path)
    probs = clf.predict_proba(x)[0]
    classes = list(clf.classes_)

    # If user specified a supported crop, prioritize classes for that crop while keeping global probabilities visible
    if crop_name in SUPPORTED_CROPS:
        crop_indices = [i for i, lbl in enumerate(classes) if lbl.startswith(f"{crop_name}___")]
        if crop_indices:
            best_idx = max(crop_indices, key=lambda i: probs[i])
            # Re-normalize within crop or take raw probability
            confidence = float(probs[best_idx])
            predicted_label = classes[best_idx]
        else:
            best_idx = int(np.argmax(probs))
            confidence = float(probs[best_idx])
            predicted_label = classes[best_idx]
    else:
        best_idx = int(np.argmax(probs))
        confidence = float(probs[best_idx])
        predicted_label = classes[best_idx]

    info = DISEASE_CLASS_MAP.get(predicted_label, {})
    is_healthy = bool(info.get("is_healthy", False))
    is_uncertain = confidence < threshold

    # Severity estimation based on lesion ratio
    lesion_ratio = diagnostics.get("lesion_ratio", 0.0)
    if is_uncertain:
        severity = "uncertain"
    elif is_healthy:
        severity = "none"
    elif lesion_ratio >= 0.35:
        severity = "severe"
    elif lesion_ratio >= 0.18:
        severity = "moderate"
    else:
        severity = "mild"

    top_k_indices = np.argsort(probs)[::-1][:3]
    top_predictions = [
        {
            "label": classes[i],
            "disease_name": DISEASE_CLASS_MAP.get(classes[i], {}).get("disease", classes[i]),
            "confidence": round(float(probs[i]), 4),
        }
        for i in top_k_indices
    ]

    return {
        "status": "uncertain" if is_uncertain else "completed",
        "predicted_label": "Unknown / Uncertain" if is_uncertain else predicted_label,
        "raw_top_label": predicted_label,
        "crop": info.get("crop", crop_name or "Unknown"),
        "disease_name": "Uncertain Diagnosis"
        if is_uncertain
        else info.get("disease", predicted_label),
        "is_healthy": is_healthy if not is_uncertain else False,
        "is_uncertain": is_uncertain,
        "confidence": round(confidence, 4),
        "severity": severity,
        "top_predictions": top_predictions,
        "diagnostics": diagnostics,
        "model_name": metadata.get("model_name", "CropGuard-LeafRF-v1"),
        "model_version": metadata.get("model_version", "1.0.0"),
        "disclaimer": (
            "AI-assisted screening only, not a confirmed agricultural or laboratory diagnosis. "
            "Consult a certified agronomist before applying chemical treatments."
        ),
    }
