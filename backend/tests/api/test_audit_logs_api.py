import pytest


@pytest.mark.api
def test_audit_logs_filtering(auth_client_for):
    client, _ = auth_client_for("read_only_auditor")
    res = client.get("/api/v1/audit-logs/?severity=info")
    assert res.status_code == 200
