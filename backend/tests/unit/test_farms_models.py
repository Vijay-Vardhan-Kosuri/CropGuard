import pytest
from tests.factories import create_sample_farm_bundle


@pytest.mark.unit
def test_farm_field_crop_str_representations(create_user_with_role):
    farmer = create_user_with_role("f_str@test.local", "farmer")
    farm, field, crop, cycle = create_sample_farm_bundle(farmer, "Oak Farm")
    assert "Oak Farm" in str(farm)
    assert "Plot 1" in str(field)
    assert "Tomato" in str(crop)
    assert "Tomato" in str(cycle)
