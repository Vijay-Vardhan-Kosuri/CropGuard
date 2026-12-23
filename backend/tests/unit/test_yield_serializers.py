import pytest
from apps.yield_prediction.serializers import YieldPredictionInputSerializer


@pytest.mark.unit
def test_yield_input_rejects_invalid_crop_and_humidity():
    s = YieldPredictionInputSerializer(
        data={
            "crop_name": "UnicornFruit",
            "area_hectares": 2.0,
            "soil_type": "loam",
            "irrigation_method": "drip",
            "rainfall_mm": 500,
            "temperature_c": 25,
            "humidity_pct": 140,
        }
    )
    assert not s.is_valid()
    assert "crop_name" in s.errors
    assert "humidity_pct" in s.errors
