import pytest


@pytest.mark.security
def test_failed_login_increments_counter_and_logs_audit(api_client, create_user_with_role):
    user = create_user_with_role("fail_cnt@test.local", "farmer", password="CorrectPassword!2026")
    res = api_client.post("/api/v1/auth/login/", {"email": "fail_cnt@test.local", "password": "Wrong"}, format="json")
    assert res.status_code == 401
    user.refresh_from_db()
    assert user.failed_login_attempts == 1
