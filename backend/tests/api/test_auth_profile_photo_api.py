import pytest
from tests.factories import uploaded_image_from_bytes


@pytest.mark.api
def test_profile_photo_upload(auth_client_for, make_leaf_image_bytes):
    client, _ = auth_client_for("farmer")
    photo = uploaded_image_from_bytes(make_leaf_image_bytes("JPEG"), "avatar.jpg", "image/jpeg")
    res = client.patch("/api/v1/auth/profile/", {"profile_photo": photo, "full_name": "Updated Name"}, format="multipart")
    assert res.status_code == 200
    assert res.data["full_name"] == "Updated Name"
