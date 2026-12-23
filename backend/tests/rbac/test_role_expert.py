import pytest


@pytest.mark.rbac
def test_expert_can_view_all_diseases_and_recommendations(auth_client_for):
    client, _ = auth_client_for("agricultural_expert")
    assert client.get("/api/v1/disease-detection/history/").status_code == 200
    assert client.get("/api/v1/recommendations/").status_code == 200


@pytest.mark.rbac
def test_expert_cannot_manage_users_or_rbac(auth_client_for):
    client, _ = auth_client_for("agricultural_expert")
    assert client.get("/api/v1/users/").status_code == 403
    assert client.post("/api/v1/roles/", {"code": "x", "name": "X"}, format="json").status_code == 403
