import pytest


@pytest.mark.api
def test_disease_model_status_endpoint(auth_client_for):
    client, _ = auth_client_for("farmer")
    res = client.get("/api/v1/disease-detection/model-status/")
    assert res.status_code == 200
    assert "disease_model" in res.data
    assert "yield_model" in res.data
