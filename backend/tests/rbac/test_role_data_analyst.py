import pytest


@pytest.mark.rbac
def test_data_analyst_can_view_dashboards_and_export_reports(auth_client_for):
    client, _ = auth_client_for("data_analyst")
    assert client.get("/api/v1/dashboard/").status_code == 200
    assert client.get("/api/v1/reports/yield/").status_code == 200
    assert client.get("/api/v1/reports/export/?type=yield&export_format=csv").status_code == 200
    assert client.get("/api/v1/audit-logs/").status_code == 403
