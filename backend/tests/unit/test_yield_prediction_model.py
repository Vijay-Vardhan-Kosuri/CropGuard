import pytest
from apps.yield_prediction.models import YieldPrediction, YieldPredictionInput


@pytest.mark.unit
def test_yield_prediction_model_persistence(create_user_with_role):
    u = create_user_with_role("ypm@test.local", "farmer")
    inp = YieldPredictionInput.objects.create(
        user=u, crop_name="Wheat", area_hectares=2.0, soil_type="loam", irrigation_method="drip",
        rainfall_mm=600, temperature_c=24, humidity_pct=60
    )
    yp = YieldPrediction.objects.create(
        user=u, input_record=inp, crop_name="Wheat", predicted_yield_kg_per_hectare=3800,
        expected_total_production_kg=7600, uncertainty_low_kg_ha=3500, uncertainty_high_kg_ha=4100,
        model_name="CropGuard-Yield", model_version="1.0.0"
    )
    assert yp.expected_total_production_kg == 7600
