import pytest


@pytest.mark.api
def test_crop_varieties_list_endpoint(auth_client_for):
    from apps.farms.models import Crop, CropVariety

    crop = Crop.objects.create(name="Groundnut", category="Oilseed")
    CropVariety.objects.create(crop=crop, name="TAG-24")
    client, _ = auth_client_for("farmer")
    res = client.get("/api/v1/crop-varieties/")
    assert res.status_code == 200
    assert res.data["count"] == 1
