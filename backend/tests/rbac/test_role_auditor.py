import pytest


@pytest.mark.rbac
def test_auditor_can_read_audit_logs_and_users(auth_client_for):
    client, _ = auth_client_for("read_only_auditor")
    assert client.get("/api/v1/audit-logs/").status_code == 200
    assert client.get("/api/v1/users/").status_code == 200


@pytest.mark.rbac
def test_auditor_cannot_mutate_any_resource(auth_client_for):
    client, _ = auth_client_for("read_only_auditor")
    res = client.post(
        "/api/v1/farms/",
        {"name": "Audit Farm", "location_name": "Pune", "region": "MH", "total_area": 2},
        format="json",
    )
    assert res.status_code == 403
