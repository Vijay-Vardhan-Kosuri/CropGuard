import pytest
from tests.factories import uploaded_image_from_bytes


@pytest.mark.api
def test_disease_analyze_history_and_pdf_report(auth_client_for, make_leaf_image_bytes):
    client, _ = auth_client_for("farmer")
    img = uploaded_image_from_bytes(make_leaf_image_bytes(diseased=True))
    res = client.post(
        "/api/v1/disease-detection/analyze/",
        {"image": img, "crop_name": "Tomato"},
        format="multipart",
    )
    assert res.status_code == 201
    pred_id = res.data["prediction"]["id"]

    hist = client.get("/api/v1/disease-detection/history/")
    assert hist.status_code == 200
    assert hist.data["count"] == 1

    pdf = client.get(f"/api/v1/disease-detection/{pred_id}/report/")
    assert pdf.status_code == 200
    assert pdf["Content-Type"] == "application/pdf"
