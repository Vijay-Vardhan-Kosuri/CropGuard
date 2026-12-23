import pytest
from ml_pipeline.disease_model.trainer import train_disease_model


@pytest.mark.ml
def test_disease_trainer_produces_valid_metrics(tmp_path):
    meta = train_disease_model(artifacts_dir=tmp_path, version="test-1.0")
    assert meta["metrics"]["accuracy"] >= 0.75
    assert (tmp_path / "disease_classifier.joblib").exists()
    assert (tmp_path / "disease_metadata.json").exists()
