"""Central ML Model Registry reporting artifact availability and metadata."""

from pathlib import Path

from django.conf import settings

from ml_pipeline.disease_model.inference import get_disease_model_metadata
from ml_pipeline.yield_model.inference import get_yield_model_metadata


def get_registry_status() -> dict:
    art_dir = Path(
        getattr(settings, "ML_ARTIFACTS_DIR", Path(__file__).resolve().parent / "artifacts")
    )
    disease_exists = (art_dir / "disease_classifier.joblib").exists()
    yield_exists = (art_dir / "yield_regressor.joblib").exists()

    return {
        "disease_model": {
            "available": disease_exists,
            "metadata": get_disease_model_metadata() if disease_exists else None,
        },
        "yield_model": {
            "available": yield_exists,
            "metadata": get_yield_model_metadata() if yield_exists else None,
        },
    }
