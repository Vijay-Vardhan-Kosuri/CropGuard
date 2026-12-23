import pytest
from apps.farms.serializers import CropCycleSerializer, SoilRecordSerializer


@pytest.mark.unit
def test_soil_ph_validation():
    s = SoilRecordSerializer(data={"ph": 15.0, "recorded_date": "2026-12-01"})
    assert not s.is_valid()
    assert "ph" in s.errors


@pytest.mark.unit
def test_crop_cycle_harvest_before_sowing_rejected():
    s = CropCycleSerializer(
        data={"sowing_date": "2026-12-10", "expected_harvest_date": "2026-12-01"},
        partial=True,
    )
    assert not s.is_valid()
    assert "expected_harvest_date" in s.errors
