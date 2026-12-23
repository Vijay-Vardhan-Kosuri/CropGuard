import pytest


@pytest.mark.api
def test_dashboard_metrics_for_admin_and_research_analyst(auth_client_for):
    admin_client, _ = auth_client_for("admin")
    a_res = admin_client.get("/api/v1/dashboard/")
    assert a_res.status_code == 200
    assert "admin_metrics" in a_res.data

    res_client, _ = auth_client_for("research_analyst")
    r_res = res_client.get("/api/v1/dashboard/")
    assert r_res.status_code == 200
    assert "research_metrics" in r_res.data
