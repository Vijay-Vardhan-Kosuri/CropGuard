import pytest
from ml_pipeline.registry import get_registry_status


@pytest.mark.ml
def test_ml_registry_reports_both_models_available():
    status = get_registry_status()
    assert status["disease_model"]["available"] is True
    assert status["yield_model"]["available"] is True
