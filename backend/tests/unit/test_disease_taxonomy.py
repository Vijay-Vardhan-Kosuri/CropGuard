import pytest
from ml_pipeline.datasets.disease_taxonomy import DISEASE_CLASSES, DISEASE_CLASS_MAP, SUPPORTED_CROPS


@pytest.mark.unit
def test_disease_taxonomy_covers_ten_crops():
    assert len(SUPPORTED_CROPS) == 10
    assert len(DISEASE_CLASSES) >= 20
    assert "Tomato___Early_Blight" in DISEASE_CLASS_MAP
