import pytest
from apps.disease_detection.models import DiseaseCategory


@pytest.mark.unit
def test_disease_category_str(db):
    cat = DiseaseCategory.objects.create(name="Fungal")
    assert str(cat) == "Fungal"
