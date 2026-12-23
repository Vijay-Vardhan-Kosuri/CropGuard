import pytest


@pytest.mark.rbac
def test_research_analyst_can_evaluate_ml_and_export_reports(auth_client_for):
    client, _ = auth_client_for("research_analyst")
    assert client.get("/api/v1/ml-models/").status_code == 200
    assert client.get("/api/v1/reports/").status_code == 200
    assert client.get("/api/v1/reports/export/?type=disease&export_format=csv").status_code == 200
    assert client.post("/api/v1/ml-models/", {}, format="json").status_code == 403
