import pytest


@pytest.mark.security
def test_super_admin_cannot_deactivate_self(auth_client_for):
    client, sa = auth_client_for("super_admin")
    res = client.post(f"/api/v1/users/{sa.id}/deactivate/")
    assert res.status_code == 400
