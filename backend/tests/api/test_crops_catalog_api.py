import pytest
from apps.farms.models import Crop


@pytest.mark.api
def test_crops_catalog_list_and_search(auth_client_for):
    Crop.objects.create(name="Sugarcane", category="Cash Crop")
    client, _ = auth_client_for("farmer")
    res = client.get("/api/v1/crops/?search=Sugarcane")
    assert res.status_code == 200
    assert res.data["count"] == 1
