import pytest


@pytest.mark.api
def test_reports_overview_and_csv_pdf_exports(auth_client_for):
    client, _ = auth_client_for("farmer")
    assert client.get("/api/v1/reports/").status_code == 200
    assert client.get("/api/v1/reports/disease/").status_code == 200
    assert client.get("/api/v1/reports/yield/").status_code == 200

    csv_res = client.get("/api/v1/reports/export/?type=disease&export_format=csv")
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res["Content-Type"]

    pdf_res = client.get("/api/v1/reports/export/?type=yield&export_format=pdf")
    assert pdf_res.status_code == 200
    assert pdf_res["Content-Type"] == "application/pdf"
