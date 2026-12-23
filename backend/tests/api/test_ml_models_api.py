import pytest


@pytest.mark.api
def test_ml_models_list_for_research_analyst(auth_client_for):
    client, _ = auth_client_for("research_analyst")
    res = client.get("/api/v1/ml-models/")
    assert res.status_code == 200
